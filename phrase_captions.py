#!/usr/bin/env python3
"""Turn Whisper word timestamps into short phrase captions.

Sliding "last N words" captions read like repeated subtitles. This tool
instead emits each phrase once: chunks of at most N words, timed from the
Whisper word timestamps, breaking early at punctuation or long pauses.

Usage:
    python3 phrase_captions.py whisper.json --format srt -o captions.srt
    python3 phrase_captions.py whisper.json --script script.txt --format vtt

The optional script replaces Whisper's recognised text with your exact
script words (timings still come from Whisper) when the word counts match.
"""
import argparse
import json
import sys


def extract_words(data):
    """Accept Whisper JSON in its common shapes, return [{word,start,end}]."""
    words = []
    if isinstance(data, dict) and isinstance(data.get("words"), list):
        raw = data["words"]
    elif isinstance(data, dict) and isinstance(data.get("segments"), list):
        raw = [w for seg in data["segments"] for w in seg.get("words", [])]
    elif isinstance(data, list):
        raw = data
    else:
        raw = []
    for w in raw:
        text = str(w.get("word", w.get("text", ""))).strip()
        if text:
            words.append({"word": text, "start": float(w["start"]),
                          "end": float(w["end"])})
    return words


def apply_script(words, script_text):
    """Swap in exact script words when counts match; else keep Whisper text."""
    script_words = script_text.split()
    if len(script_words) != len(words):
        return words, False
    return ([{**w, "word": s} for w, s in zip(words, script_words)], True)


def chunk_phrases(words, max_words=4, max_gap=0.6, max_duration=2.5):
    phrases, current = [], []
    for i, w in enumerate(words):
        current.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        ends_sentence = w["word"].rstrip("\"'”’").endswith((".", "!", "?", "…"))
        long_gap = nxt is not None and nxt["start"] - w["end"] > max_gap
        too_long = w["end"] - current[0]["start"] >= max_duration
        if len(current) >= max_words or ends_sentence or long_gap or too_long or nxt is None:
            phrases.append({
                "text": " ".join(x["word"] for x in current),
                "start": current[0]["start"],
                "end": current[-1]["end"],
            })
            current = []
    return phrases


def _stamp(seconds, sep):
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{ms:03d}"


def to_srt(phrases):
    return "\n\n".join(
        f"{i}\n{_stamp(p['start'], ',')} --> {_stamp(p['end'], ',')}\n{p['text']}"
        for i, p in enumerate(phrases, 1)) + "\n"


def to_vtt(phrases):
    body = "\n\n".join(
        f"{_stamp(p['start'], '.')} --> {_stamp(p['end'], '.')}\n{p['text']}"
        for p in phrases)
    return f"WEBVTT\n\n{body}\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("whisper_json", help="Whisper JSON with word timestamps")
    ap.add_argument("--script", help="exact script text file (optional)")
    ap.add_argument("--format", choices=["srt", "vtt", "json"], default="srt")
    ap.add_argument("--max-words", type=int, default=4)
    ap.add_argument("--max-gap", type=float, default=0.6)
    ap.add_argument("-o", "--output", help="write here instead of stdout")
    args = ap.parse_args(argv)

    with open(args.whisper_json, encoding="utf-8") as fh:
        words = extract_words(json.load(fh))
    if not words:
        print("error: no word timestamps found "
              "(run Whisper with --word_timestamps True)", file=sys.stderr)
        return 1
    if args.script:
        with open(args.script, encoding="utf-8") as fh:
            words, matched = apply_script(words, fh.read())
        if not matched:
            print("warning: script word count differs from Whisper; "
                  "keeping recognised text", file=sys.stderr)
    phrases = chunk_phrases(words, max_words=args.max_words, max_gap=args.max_gap)
    out = {"srt": to_srt, "vtt": to_vtt}.get(args.format)
    text = out(phrases) if out else json.dumps(phrases, indent=2, ensure_ascii=False)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
