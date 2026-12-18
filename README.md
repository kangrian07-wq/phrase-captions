# phrase-captions

Turn Whisper word timestamps into short **phrase captions** for Shorts,
Reels, and TikTok — each phrase shown once, never a sliding window that
reads like repeated subtitles.

## Try it in 1 minute

No dependencies. Python 3.9+.

```sh
python3 phrase_captions.py examples/whisper.json --script examples/script.txt
```

```text
1
00:00:00,000 --> 00:00:01,300
Halo semua, hari ini

2
00:00:01,300 --> 00:00:02,000
kita belajar.
```

## Why

- Captions come from **your script**, not Whisper's recognised text —
  Whisper only supplies the timing, so names and terms stay correct.
- Chunks of at most 4 words (configurable), breaking early at sentence
  ends and long pauses.
- Output SRT, WebVTT, or JSON for Remotion / FFmpeg / CapCut workflows.

## Usage

```sh
# 1. Transcribe with word timestamps
whisper audio.mp3 --word_timestamps True --output_format json

# 2. Build captions from your exact script
python3 phrase_captions.py audio.json --script script.txt --format vtt -o captions.vtt
```

Options: `--max-words`, `--max-gap`, `--format srt|vtt|json`, `-o FILE`.
If the script word count differs from Whisper's, the tool warns and keeps
the recognised text instead of silently misaligning.

## Tests

```sh
python3 -m unittest -q
```

MIT licensed.
