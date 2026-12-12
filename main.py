#!/usr/bin/env python3
"""Write a single-sentence real-life error message to entry.txt."""

import os
import re
import tempfile
from pathlib import Path

ENTRY = (
    "ERROR 507: Insufficient storage: clean laundry now lives on "
    "the chair, and the wardrobe has been deprecated."
)
ERROR_CODE = re.compile(r"^ERROR [1-9][0-9]{2}: ")
MAX_CHARS = 180
MAX_WORDS = 25


def validate(text: str) -> None:
    if not text.strip():
        raise ValueError("entry must not be blank")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if len(text) > MAX_CHARS:
        raise ValueError(f"entry exceeds {MAX_CHARS} characters")
    if len(text.split()) > MAX_WORDS:
        raise ValueError(f"entry exceeds {MAX_WORDS} words")
    if not ERROR_CODE.match(text):
        raise ValueError("entry must open with a three-digit error code")
    if text != text.strip() or "  " in text:
        raise ValueError("entry must not have stray or doubled spaces")
    if sum(text.count(mark) for mark in ".!?") != 1 or not text.endswith("."):
        raise ValueError("entry must be exactly one sentence")
    text.encode("utf-8")  # raises if not encodable as UTF-8


def output_dir() -> Path:
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if configured:
        return Path(configured)
    default = Path("/output")
    try:
        default.mkdir(parents=True, exist_ok=True)
        probe = default / ".write-probe"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink()
        return default
    except OSError:
        return Path("./output")


def main() -> None:
    validate(ENTRY)
    target_dir = output_dir()
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / "entry.txt"
    fd, tmp_name = tempfile.mkstemp(dir=target_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(ENTRY + "\n")
        os.replace(tmp_name, target)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    written = target.read_text(encoding="utf-8")
    if written != ENTRY + "\n":
        raise RuntimeError("read-back verification failed")


if __name__ == "__main__":
    main()
