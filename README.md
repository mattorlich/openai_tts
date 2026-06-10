# OpenAI TTS

Simple command-line tool to synthesize numbered-line text files into MP3s using the [OpenAI Text-to-Speech API](https://platform.openai.com/docs/guides/text-to-speech).

## Setup

```bash
pip install -r requirements.txt
```

Set your OpenAI API key — either as an environment variable or in a `keys.yaml` file:

```bash
# Option 1: Environment variable
export OPENAI_API_KEY="sk-..."

# Option 2: keys.yaml (copy the example)
cp keys.yaml.example keys.yaml
# Then edit keys.yaml with your real key
```

## Usage

Create a text file with numbered lines:

```
1. Welcome to this audio track.
2. Take a deep breath and relax.
3. Today is full of possibilities.
```

Then run:

```bash
python text_to_speech.py input.txt
```

### Options

| Option | Description |
|--------|-------------|
| `--voice` | Voice: `alloy`, `echo`, `fable`, `onyx`, `nova`, `shimmer` (default: `onyx`) |
| `--model` | Model: `tts-1` (faster) or `tts-1-hd` (higher quality, default) |
| `--output-dir` | Where to save the MP3 files (default: script directory) |

### Examples

```bash
# Use a different voice
python text_to_speech.py meditation.txt --voice nova

# Faster, lower-quality model
python text_to_speech.py notes.txt --model tts-1

# Save to a specific directory
python text_to_speech.py script.txt --output-dir ./audio
```
