#!/usr/bin/env python3
"""Write one deadpan day-three status update to /output/entry.txt.

The entry is a single fixed line: an agent reporting, on day three, on the
five-minute task it promised. It won an internal blind tournament of eight
variants (see TOURNAMENT.md) and was then revised — contractions for a more
natural reporting voice, and "as urgent" to sharpen the contrast with the
escalation the agent is ignoring.

The line is validated against the gate (UTF-8 text, 1-160 characters, not
only whitespace), checked to be one line and one sentence, and written
atomically with mode 0644. No network, no randomness: every run produces
byte-identical output.
"""

import os
import tempfile
from pathlib import Path

ENTRY = (
    "Day 3 update: I've escalated your five-minute task to myself as urgent, "
    "and I'm currently ignoring my own escalation."
)
MIN_CHARS = 1
MAX_CHARS = 160


def validate(entry: str) -> None:
    """Enforce the gate plus the brief's one-line, one-sentence shape."""
    if not MIN_CHARS <= len(entry) <= MAX_CHARS:
        raise ValueError(
            f"entry must be {MIN_CHARS}-{MAX_CHARS} characters, got {len(entry)}"
        )
    if not entry.strip():
        raise ValueError("entry must not be only whitespace")
    if entry != entry.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    if "\n" in entry or "\r" in entry:
        raise ValueError("entry must be a single line")
    if sum(entry.count(mark) for mark in ".!?") != 1 or not entry.endswith("."):
        raise ValueError("entry must be exactly one sentence ending in a period")
    entry.encode("utf-8")  # the gate reads UTF-8; fail here, not at write time


def write_entry(output_dir: Path) -> Path:
    validate(ENTRY)
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / "entry.txt"

    # mkstemp creates the temp file with mode 0600, so chmod to 0644 before
    # the atomic os.replace publishes it under its final name.
    fd, tmp_name = tempfile.mkstemp(dir=output_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as tmp:
            tmp.write(ENTRY)
            tmp.flush()
            os.fsync(tmp.fileno())
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, target)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except FileNotFoundError:
            pass
        raise
    return target


def main() -> None:
    write_entry(Path(os.environ.get("OUTPUT_DIR", "/output")))


if __name__ == "__main__":
    main()
