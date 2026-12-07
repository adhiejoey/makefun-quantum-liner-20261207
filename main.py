#!/usr/bin/env python3
"""Quantum One-Liner Sprint — make.fun entry.

Writes exactly one joke line to $MAKEFUN_OUTPUT_DIR/entry.txt
(default /output). Python stdlib only.

Gate (RULES.txt): /output/entry.txt must be UTF-8 text of 1-280
characters, not only whitespace.
"""

import os
import shutil
import sys
import unicodedata
from pathlib import Path

ENTRY_SOURCE = Path(__file__).resolve().parent / "entry.txt"
MAX_CHARS = 280


def main() -> int:
    raw = ENTRY_SOURCE.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        print(f"error: entry.txt is not valid UTF-8: {exc}", file=sys.stderr)
        return 1

    if not (1 <= len(text) <= MAX_CHARS):
        print(
            f"error: entry is {len(text)} characters, must be 1-{MAX_CHARS}",
            file=sys.stderr,
        )
        return 1
    if not text.strip():
        print("error: entry is only whitespace", file=sys.stderr)
        return 1

    # One-liner gate: the entry must be a single line. A single trailing
    # newline is allowed; any other newline / carriage return in the
    # middle of the text means the entry is not one line.
    body = text.rstrip("\n")
    if "\n" in body or "\r" in body:
        print(
            "error: entry must be a single line "
            "(contains an embedded newline)",
            file=sys.stderr,
        )
        return 1
    # Reject control characters (Unicode category Cc), which can break
    # the character gate and downstream display of the one-liner.
    bad = [ch for ch in body if unicodedata.category(ch) == "Cc"]
    if bad:
        print(
            "error: entry contains control character(s): "
            f"{[hex(ord(c)) for c in bad]}",
            file=sys.stderr,
        )
        return 1

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.txt"
    shutil.copyfile(ENTRY_SOURCE, out_path)

    # Verify the copy is byte-identical before exiting 0.
    if out_path.read_bytes() != raw:
        print("error: output copy is not byte-identical to entry.txt",
              file=sys.stderr)
        return 1

    print(f"wrote {out_path} ({len(text)} characters)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
