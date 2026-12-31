import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from readability import Readability
from readability.cli import main


class FakeReadability:
    def __init__(self, text, min_words=100):
        self.text = text
        self.min_words = min_words

    def ari(self):
        return SimpleNamespace(score=5.25)

    def flesch(self):
        return SimpleNamespace(score=72.5)

    def flesch_kincaid(self):
        return SimpleNamespace(score=8.0)


class CliTest(unittest.TestCase):
    def invoke(self, args, text="", factory=FakeReadability):
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            try:
                code = main(args, stdin=io.StringIO(text), stdout=stdout, stderr=stderr,
                            factory=factory)
            except SystemExit as exc:
                code = exc.code
        return code, stdout.getvalue(), stderr.getvalue()

    def test_help(self):
        code, out, err = self.invoke(["--help"])
        self.assertEqual(0, code)
        self.assertIn("--metric", out)
        self.assertIn("--format", out)
        self.assertEqual("", err)

    def test_default_score_from_stdin(self):
        code, out, err = self.invoke([], "Some text.")
        self.assertEqual((0, "ari: 5.25\n", ""), (code, out, err))

    def test_json_metric_selection(self):
        for metric, expected in (("ari", 5.25), ("flesch", 72.5), ("flesch-kincaid", 8.0)):
            with self.subTest(metric=metric):
                code, out, err = self.invoke(["-", "--metric", metric, "--format", "json"], "Example.")
                self.assertEqual(0, code)
                report = json.loads(out)
                self.assertEqual(metric, report["metric"])
                self.assertEqual(expected, report["score"])
                self.assertEqual(100, report["min_words"])
                self.assertNotIn("Example.", out)
                self.assertEqual("", err)

    def test_utf8_bom_file(self):
        seen = []
        def create(text, min_words):
            seen.append((text, min_words))
            return FakeReadability(text, min_words)
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / "example.txt"
            p.write_text("Café.", encoding="utf-8-sig")
            code, _, _ = self.invoke([str(p)], factory=create)
        self.assertEqual(0, code)
        self.assertEqual([("Café.", 100)], seen)

    def test_min_words_forwarded(self):
        seen = []
        def create(text, min_words):
            seen.append(min_words)
            return FakeReadability(text, min_words)
        code, _, _ = self.invoke(["--min-words", "1"], "Example.", create)
        self.assertEqual(0, code)
        self.assertEqual([1], seen)

    def test_invalid_metric(self):
        code, out, err = self.invoke(["--metric", "unknown"], "Example.")
        self.assertEqual(2, code)
        self.assertFalse(out)
        self.assertIn("invalid choice", err)

    def test_invalid_format(self):
        code, out, err = self.invoke(["--format", "xml"], "Example.")
        self.assertEqual(2, code)
        self.assertFalse(out)
        self.assertIn("invalid choice", err)

    def test_invalid_word_minimum(self):
        code, out, err = self.invoke(["--min-words", "0"], "Example.")
        self.assertEqual(2, code)
        self.assertFalse(out)
        self.assertIn("positive integer", err)

    def test_empty_input(self):
        for text in ("", " \n\t"):
            with self.subTest(text=text):
                code, out, err = self.invoke(["-"], text)
                self.assertEqual(2, code)
                self.assertFalse(out)
                self.assertIn("Input is empty", err)

    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as temp:
            code, out, err = self.invoke([str(Path(temp) / "missing.txt")])
        self.assertEqual(2, code)
        self.assertFalse(out)
        self.assertIn("Input error", err)

    def test_invalid_utf8(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "invalid.txt"
            path.write_bytes(b"\xff")
            code, out, err = self.invoke([str(path)])
        self.assertEqual(2, code)
        self.assertEqual("", out)
        self.assertIn("Input error", err)

    def test_oversized_input(self):
        with patch("readability.cli.MAX_CHARS", 10):
            code, out, err = self.invoke(["-"], "a" * 11)
        self.assertEqual(2, code)
        self.assertFalse(out)
        self.assertIn("Input is too large", err)

    def test_missing_tokenizer_data(self):
        def unavailable(*args, **kwargs):
            raise LookupError("missing data")
        code, out, err = self.invoke(["-"], "Example.", unavailable)
        self.assertEqual(1, code)
        self.assertFalse(out)
        self.assertIn("punkt_tab", err)

    def test_scoring_failure(self):
        def bad(*args, **kwargs):
            raise ValueError("scoring failed")
        code, out, err = self.invoke(["-"], "Example.", bad)
        self.assertEqual(1, code)
        self.assertFalse(out)
        self.assertIn("scoring failed", err)

    def test_nonfinite_score(self):
        class Nonfinite(FakeReadability):
            def ari(self):
                return SimpleNamespace(score=float("nan"))
        code, out, err = self.invoke(["-"], "Example.", Nonfinite)
        self.assertEqual(1, code)
        self.assertFalse(out)
        self.assertIn("Non-finite score", err)


class CliIntegrationTest(unittest.TestCase):
    def test_real_metrics_match_api(self):
        text = "The cat sat down. " * 25
        reader = Readability(text)
        for metric, method in (("ari", "ari"), ("flesch", "flesch"), ("flesch-kincaid", "flesch_kincaid")):
            with self.subTest(metric=metric):
                stdout, stderr = io.StringIO(), io.StringIO()
                code = main(["-", "--metric", metric, "--format", "json"], stdin=io.StringIO(text),
                            stdout=stdout, stderr=stderr)
                self.assertEqual(0, code, stderr.getvalue())
                self.assertAlmostEqual(getattr(reader, method)().score, json.loads(stdout.getvalue())["score"])


if __name__ == "__main__":
    unittest.main()
