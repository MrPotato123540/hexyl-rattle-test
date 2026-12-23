#!/usr/bin/env python3
"""Counts the lines of code in the Rattle version and in hexyl, without blank lines and comments.

Usage: python3 bench/count_lines.py [HEXYL_SRC]

In `rattle/src/*.rt`, a contract line is a line of a `requires`, `ensures` or `ghost` clause, from
its keyword to the line where its braces close. Everything else that is not blank and not a `//`
comment is code. In `.antt` files, `--` lines are comments. For hexyl, `src/lib.rs` is counted up
to its test module.
"""

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def rattle_source():
    code = contracts = 0
    for path in sorted((ROOT / "rattle" / "src").glob("*.rt")):
        depth = 0
        in_contract = False
        for line in path.read_text(encoding="utf-8").splitlines():
            text = line.strip()
            if not text or text.startswith("//"):
                continue
            if not in_contract and text.split(" ", 1)[0] in ("requires", "ensures", "ghost"):
                in_contract = True
                depth = 0
            if in_contract:
                contracts += 1
                depth += text.count("{") - text.count("}")
                if depth <= 0:
                    in_contract = False
            else:
                code += 1
    return code, contracts


def antt(paths):
    total = 0
    for path in paths:
        for line in path.read_text(encoding="utf-8").splitlines():
            text = line.strip()
            if text and not text.startswith("--"):
                total += 1
    return total


def rust(path, stop_at_tests):
    total = 0
    for line in path.read_text(encoding="utf-8").splitlines():
        text = line.strip()
        if stop_at_tests and text.startswith("#[cfg(test)]"):
            break
        if text and not text.startswith("//"):
            total += 1
    return total


def main():
    code, contracts = rattle_source()
    specs = antt(sorted((ROOT / "rattle" / "specs").glob("*.antt")))
    proofs = antt(sorted((ROOT / "rattle" / "proofs").glob("*.antt")))
    print(f"rattle code {code}")
    print(f"rattle contracts {contracts}")
    print(f"rattle specs {specs}")
    print(f"rattle proofs {proofs}")
    for path in sorted((ROOT / "rattle" / "proofs").glob("*.antt")):
        print(f"  {path.name} {antt([path])}")
    if len(sys.argv) > 1:
        src = pathlib.Path(sys.argv[1])
        total = rust(src / "lib.rs", True)
        for name in ("main.rs", "input.rs", "colors.rs"):
            total += rust(src / name, False)
        print(f"hexyl code {total}")


if __name__ == "__main__":
    main()
