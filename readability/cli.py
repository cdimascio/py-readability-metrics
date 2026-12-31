"""Command-line interface for the existing Readability API."""

import argparse
import json
import math
import sys
from pathlib import Path

MAX_CHARS = 1_000_000
METRICS = {"ari": "ari", "flesch": "flesch", "flesch-kincaid": "flesch_kincaid"}


def _positive_int(value):
    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError("must be a positive integer")
    if number < 1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return number


def _read_text(file_name, stdin):
    if file_name == "-":
        text = stdin.read(MAX_CHARS + 1)
        if text.startswith("\ufeff"):
            text = text[1:]
    else:
        with Path(file_name).open("r", encoding="utf-8-sig") as stream:
            text = stream.read(MAX_CHARS + 1)
    if len(text) > MAX_CHARS:
        raise ValueError("Input is too large (maximum 1,000,000 characters).")
    if not text.strip():
        raise ValueError("Input is empty.")
    return text


def main(argv=None, *, stdin=None, stdout=None, stderr=None, factory=None):
    stdin = sys.stdin if stdin is None else stdin
    stdout = sys.stdout if stdout is None else stdout
    stderr = sys.stderr if stderr is None else stderr
    parser = argparse.ArgumentParser(
        prog="py-readability-metrics",
        description="Calculate a readability score from a UTF-8 text file or stdin.",
        epilog="English readability formulas; not a validated individual reading assessment.",
    )
    parser.add_argument("file", nargs="?", default="-", help="UTF-8 text file, or - for stdin (default)")
    parser.add_argument("--min-words", type=_positive_int, default=100,
                        help="minimum word count (default: 100; short results may be unreliable)")
    parser.add_argument("--metric", choices=list(METRICS), default="ari",
                        help="readability measurement (default: ari)")
    parser.add_argument("--format", choices=("text", "json"), default="text",
                        help="output format (default: text)")
    args = parser.parse_args(argv)
    metric = args.metric
    output_format = args.format
    try:
        text = _read_text(args.file, stdin)
    except (OSError, UnicodeError, ValueError) as error:
        print("Input error: " + str(error), file=stderr)
        return 2

    try:
        if factory is None:
            from . import Readability
            factory = Readability
        reader = factory(text, min_words=args.min_words)
        result = getattr(reader, METRICS[metric])()
        score = float(result.score)
        if not math.isfinite(score):
            raise ValueError("Non-finite score")
    except (ModuleNotFoundError, ImportError, LookupError):
        print("Scoring dependencies unavailable. Check NLTK and its punkt_tab data; "
              "no automatic download is performed.", file=stderr)
        return 1
    except Exception as error:
        print("Scoring error (" + type(error).__name__ + "): " + str(error)[:200], file=stderr)
        return 1

    report = {"metric": metric, "score": score, "min_words": args.min_words,
              "scope": "English readability formulas; not an individual reading assessment"}
    if output_format == "json":
        print(json.dumps(report, ensure_ascii=False, allow_nan=False), file=stdout)
    else:
        print(f"{metric}: {score:.6g}", file=stdout)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
