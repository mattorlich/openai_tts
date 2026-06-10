"""
OpenAI TTS — synthesize numbered-line text files into MP3s.

Usage:
    python text_to_speech.py input.txt
    python text_to_speech.py input.txt --voice nova --model tts-1
    python text_to_speech.py input.txt --output-dir ./audio

Input files should have numbered lines like:
    1. First line of text to speak.
    2. Second line of text to speak.

Requires an OpenAI API key set via OPENAI_API_KEY env var or keys.yaml.
"""

import argparse
import datetime
import json
import os
import re
import sys
from pathlib import Path
from typing import List

import requests
import yaml


def load_api_key() -> str:
    """Return the OpenAI API key from env var or keys.yaml."""
    key = os.getenv("OPENAI_API_KEY")
    if key:
        return key

    # Look for keys.yaml next to this script.
    keys_path = Path(__file__).with_name("keys.yaml")
    if not keys_path.exists():
        sys.exit(
            "Missing OPENAI_API_KEY environment variable and keys.yaml file.\n"
            "Copy keys.yaml.example to keys.yaml and add your OpenAI API key."
        )

    with open(keys_path, "r", encoding="utf-8") as file:
        keys = yaml.safe_load(file) or {}

    key = keys.get("api_key")
    if not key:
        sys.exit("keys.yaml does not contain an api_key field.")
    return key


def extract_list_from_file(file_path: str) -> List[str]:
    """Extract numbered lines (e.g. '1. some text') from a text file."""
    with open(file_path, "r", encoding="utf-8") as file:
        content = file.read()

    pattern = re.compile(r"^\d+\.\s+(.*)$", re.MULTILINE)
    matches = pattern.findall(content)
    if not matches:
        sys.exit(f"No numbered lines found in {file_path}. Use '1. text' format.")
    return matches


def synthesize_speech(
    text: str,
    output_path: Path,
    api_key: str,
    model: str = "tts-1-hd",
    voice: str = "onyx",
) -> None:
    """Call OpenAI TTS API and write the resulting MP3 to output_path."""
    url = "https://api.openai.com/v1/audio/speech"
    payload = {
        "model": model,
        "voice": voice,
        "input": text,
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    with requests.post(url, headers=headers, data=json.dumps(payload), stream=True) as resp:
        try:
            resp.raise_for_status()
        except requests.HTTPError as exc:
            detail = resp.text
            raise SystemExit(f"TTS request failed: {exc}\n{detail}") from exc

        with open(output_path, "wb") as file:
            for chunk in resp.iter_content(chunk_size=8192):
                if chunk:
                    file.write(chunk)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Synthesize numbered-line text files into MP3s via OpenAI TTS."
    )
    parser.add_argument(
        "input",
        help="Path to a text file with numbered lines (e.g. '1. some text').",
    )
    parser.add_argument(
        "--voice",
        default="onyx",
        choices=["alloy", "echo", "fable", "onyx", "nova", "shimmer"],
        help="TTS voice to use (default: onyx).",
    )
    parser.add_argument(
        "--model",
        default="tts-1-hd",
        choices=["tts-1", "tts-1-hd"],
        help="TTS model to use (default: tts-1-hd).",
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        help="Directory for output MP3s (default: same directory as the script).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        sys.exit(f"Input file not found: {args.input}")

    items = extract_list_from_file(str(input_path))
    print(f"Found {len(items)} lines to synthesize.")

    api_key = load_api_key()

    output_dir = Path(args.output_dir) if args.output_dir else Path(__file__).parent
    output_dir.mkdir(parents=True, exist_ok=True)

    input_name = input_path.stem
    output_prefix = input_name.lower().replace(" ", "_")

    for index, text in enumerate(items):
        formatted_index = f"{index:03}"
        speech_file_path = output_dir / f"{output_prefix}_{formatted_index}.mp3"
        timestamp = datetime.datetime.now().isoformat()
        print(f"[{timestamp}] -> {speech_file_path.name}")
        synthesize_speech(text, speech_file_path, api_key, model=args.model, voice=args.voice)

    print("Done.")


if __name__ == "__main__":
    main()
