import json
import unittest

from phrase_captions import apply_script, chunk_phrases, extract_words, to_srt, to_vtt

WHISPER = {"segments": [{"words": [
    {"word": " Halo", "start": 0.0, "end": 0.3},
    {"word": " semuanya,", "start": 0.3, "end": 0.8},
    {"word": " hari", "start": 0.9, "end": 1.1},
    {"word": " ini", "start": 1.1, "end": 1.3},
    {"word": " kita", "start": 1.3, "end": 1.5},
    {"word": " belajar.", "start": 1.5, "end": 2.0},
    {"word": " Siap?", "start": 3.0, "end": 3.4},
]}]}


class TestPhraseCaptions(unittest.TestCase):
    def test_extract_and_chunk(self):
        phrases = chunk_phrases(extract_words(WHISPER), max_words=4)
        self.assertEqual([p["text"] for p in phrases],
                         ["Halo semuanya, hari ini", "kita belajar.", "Siap?"])
        self.assertEqual(phrases[0]["start"], 0.0)
        self.assertEqual(phrases[1]["end"], 2.0)

    def test_script_replaces_text(self):
        words = extract_words(WHISPER)
        swapped, matched = apply_script(
            words, "Halo semua, hari ini kita belajar. Siap?")
        self.assertTrue(matched)
        self.assertEqual(swapped[1]["word"], "semua,")

    def test_script_mismatch_keeps_whisper(self):
        words = extract_words(WHISPER)
        _, matched = apply_script(words, "terlalu pendek")
        self.assertFalse(matched)

    def test_formats(self):
        phrases = chunk_phrases(extract_words(WHISPER))
        self.assertIn("00:00:00,000 --> 00:00:01,300", to_srt(phrases))
        self.assertTrue(to_vtt(phrases).startswith("WEBVTT"))


if __name__ == "__main__":
    unittest.main()
