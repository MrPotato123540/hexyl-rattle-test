#!/usr/bin/env python3
"""Writes the fixed test inputs listed in the task spec (Phase 1, step 2) into tests/inputs/.

Every file is generated here, so the set is reproducible and none of hexyl's own test files is
copied. Run: python3 bench/gen_inputs.py
"""
import os
import sys

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tests", "inputs")


def mixed(n, seed=11):
    """A deterministic mix of every byte category: printable, whitespace, control, NULL, high."""
    pool = b"Hello, world! 0123\x00\x00\t\n\r\x0b\x0c\x01\x1f\x7f\x80\xa9\xff\xfe"
    return bytes(pool[(i * 7 + seed) % len(pool)] for i in range(n))


def cases():
    yield "empty", b""
    for n in (1, 7, 8, 9, 15, 16, 17, 31, 32, 33):
        yield f"len{n:03d}", mixed(n)
    yield "all_bytes", bytes(range(256))
    # Lines that consist of a single byte value. 16 bytes is one line with --panels 2.
    for lines in (2, 3, 100):
        yield f"uniform_zero_{lines}x16", b"\x00" * (16 * lines)
        yield f"uniform_A_{lines}x16", b"A" * (16 * lines)
    # Squeezing that ends in the middle of a line, and exactly at the end of the input.
    yield "squeeze_ends_midline_same", b"\x00" * (16 * 3 + 5)
    yield "squeeze_ends_midline_other", b"\x00" * (16 * 3) + b"ABCDE"
    yield "squeeze_ends_at_eof", b"\x00" * (16 * 4)
    yield "squeeze_then_data_then_squeeze", b"\x00" * 48 + mixed(16) + b"\xff" * 64 + b"tail"
    # Repeated lines that are not a single byte value: hexyl does not squeeze these.
    yield "abab_lines", b"AB" * 64
    # Terminal escape sequences inside the data.
    yield "escape_sequences", (b"\x1b[31mred\x1b[0m plain \x1b]0;title\x07 \x1b[2J\x1b[H"
                               b"\x1b[?1049h\x9b31m\x1bP+q\x1b\\ end\n")
    # Longer mixed data across several lines and panel widths.
    yield "mixed_1000", mixed(1000, seed=3)
    yield "text_lines", b"The quick brown fox\njumps over\tthe lazy dog.\r\n" * 5


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, data in cases():
        with open(os.path.join(OUT, name + ".bin"), "wb") as f:
            f.write(data)
    print(f"wrote {sum(1 for _ in cases())} files to {os.path.normpath(OUT)}", file=sys.stderr)


if __name__ == "__main__":
    main()
