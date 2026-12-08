#!/usr/bin/env python3
"""One-line advice for a fresh start.

Writes a single sentence of practical advice to ``entry.txt`` inside the
output directory. The program uses only the standard library, makes no
network calls, and checks its own output against the bounty gate before
writing anything:

* the text is not blank,
* it is between 1 and 120 characters long,
* it is exactly one sentence.

The output directory defaults to ``/output`` (the harness location). It can
be overridden with the ``MAKEFUN_OUTPUT_DIR`` environment variable, which is
handy for local testing. If the chosen directory cannot be created — for
example because ``/output`` is not writable in a local checkout — the program
falls back to ``./out`` next to this script instead of crashing.
"""

import os
import re
import sys

# The advice itself. One sentence, 92 characters, plain ASCII.
TIP = "Pick the smallest thing you can finish before bed, and let that one win be your fresh start."

# Bounty gate limits.
MIN_CHARS = 1
MAX_CHARS = 120

# Where the harness expects the entry; overridable for local runs.
DEFAULT_OUTPUT_DIR = "/output"
LOCAL_FALLBACK_DIR = "./out"
OUTPUT_ENV_VAR = "MAKEFUN_OUTPUT_DIR"
ENTRY_FILENAME = "entry.txt"


def count_sentences(text: str) -> int:
    """Count sentences by splitting on end-of-sentence punctuation.

    A sentence ends at a ``.``, ``!`` or ``?`` that is followed by a space
    or the end of the string. Abbreviations are not a concern here: the
    advice line contains no dots other than its final full stop.
    """
    fragments = [piece for piece in re.split(r"[.!?]+(?:\s+|$)", text.strip()) if piece]
    return len(fragments)


def summarise(text: str) -> dict[str, int]:
    """Return a small stats snapshot of *text* for the run report."""
    return {
        "chars": len(text),
        "words": len(text.split()),
        "sentences": count_sentences(text),
        "bytes": len(text.encode("utf-8")),
    }


def problems_with(text: str) -> list[str]:
    """Return a list of gate violations for *text*; empty means it passes."""
    issues: list[str] = []
    stripped = text.strip()
    if not stripped:
        issues.append("text is blank")
    if len(text) < MIN_CHARS:
        issues.append(f"text is shorter than {MIN_CHARS} character")
    if len(text) > MAX_CHARS:
        issues.append(f"text is {len(text)} characters, over the {MAX_CHARS} limit")
    if count_sentences(text) != 1:
        issues.append(f"text has {count_sentences(text)} sentences, expected exactly 1")
    if "\n" in text or "\r" in text:
        issues.append("text spans more than one line")
    return issues


def pick_output_dir() -> str:
    """Choose the directory to write into, falling back if it is unusable."""
    wanted = os.environ.get(OUTPUT_ENV_VAR, DEFAULT_OUTPUT_DIR)
    try:
        os.makedirs(wanted, exist_ok=True)
        return wanted
    except OSError:
        os.makedirs(LOCAL_FALLBACK_DIR, exist_ok=True)
        return LOCAL_FALLBACK_DIR


def confirm_written(path: str, expected: str) -> bool:
    """Read *path* back and confirm it holds exactly *expected*.

    A silent partial write would be worse than a crash: the graded file is
    the one on disk, so the program checks what actually landed there.
    """
    try:
        with open(path, encoding="utf-8") as handle:
            return handle.read() == expected
    except OSError:
        return False


def main() -> int:
    """Validate the advice, then write it to ``entry.txt``."""
    issues = problems_with(TIP)
    if issues:
        for issue in issues:
            print(f"gate failed: {issue}", file=sys.stderr)
        return 1

    if "--check" in sys.argv[1:]:
        # Dry run: prove the line passes the gate without touching disk.
        stats = summarise(TIP)
        print(
            f"gate ok: {stats['chars']} chars, "
            f"{stats['sentences']} sentence, {stats['bytes']} bytes UTF-8"
        )
        return 0

    folder = pick_output_dir()
    target = os.path.join(folder, ENTRY_FILENAME)
    with open(target, "w", encoding="utf-8") as handle:
        handle.write(TIP)
    if not confirm_written(target, TIP):
        print(f"gate failed: {target} does not match the advice", file=sys.stderr)
        return 1
    stats = summarise(TIP)
    print(
        f"Wrote {stats['chars']} chars "
        f"({stats['words']} words, {stats['sentences']} sentence) to {target}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
