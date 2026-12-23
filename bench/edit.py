#!/usr/bin/env python3
"""Makes one of the one-line edits that bench/measure.sh times, with a new value on each call, so
that no build tool can reuse an earlier result. The output of the program stays the same.

  python3 -I bench/edit.py KIND ROOT     KIND: rust-const, rust-body, rust-signature,
                                               rattle-const, rattle-body, rattle-signature

ROOT is hexyl's source tree for rust-* and this repository for rattle-*. The counter lives in
ROOT/.edit-counter. Each kind changes the line(s) named below and nothing else.
"""
import os
import re
import sys

kind, root = sys.argv[1], sys.argv[2]
counter = os.path.join(root, ".edit-counter")
n = int(open(counter).read()) + 1 if os.path.exists(counter) else 1
open(counter, "w").write(str(n))


def sub(path, pattern, repl, count=1):
    p = os.path.join(root, path)
    text = open(p, encoding="utf-8").read()
    new, k = re.subn(pattern, repl, text)
    if k != count:
        sys.exit(f"{kind}: {path}: {k} matches for {pattern!r}, wanted {count}")
    open(p, "w", encoding="utf-8").write(new)


if kind == "rust-const":
    # A colour of the gradient scheme, which the measured runs don't use.
    sub("src/colors.rs", r"COLOR_DEL: &\[u8\] = &rgb_bytes\(64, 128, \d+\);", f"COLOR_DEL: &[u8] = &rgb_bytes(64, 128, {n % 200});")
elif kind == "rust-body":
    sub("src/lib.rs", r"1 \+ group_sz \* group_per_panel(?: \+ 0 \* \d+)?\n", f"1 + group_sz * group_per_panel + 0 * {n}\n")
elif kind == "rust-signature":
    # A parameter that nothing reads; its three calls pass the counter.
    sub("src/lib.rs", r"fn panel_sz\(&self(?:, _run: u32)?\) -> usize", "fn panel_sz(&self, _run: u32) -> usize")
    sub("src/lib.rs", r"self\.panel_sz\((?:\d+)?\)", f"self.panel_sz({n})", count=3)
elif kind == "rattle-const":
    # The largest count that --skip and --length take. Only counts near 2^63 see the change. (The
    # buffer size CHUNK would be the obvious constant, but the Source invariant names 8192 itself,
    # so changing CHUNK breaks the memory-safety proof; see docs/findings.md.)
    sub("rattle/src/main.rt", r"const LARGEST_COUNT: u64 = \d+;", f"const LARGEST_COUNT: u64 = {9223372036854775807 - n};")
elif kind == "rattle-body":
    sub("rattle/src/render.rt", r"(\{\n    let mut done = )0(?: \* \d+)?;(\n    while done < count \{\n        out\.text\(piece\);)", rf"\g<1>0 * {n};\g<2>")
elif kind == "rattle-signature":
    sub("rattle/src/render.rt", r"fn space\((?:_run: u64)?\) -> &'static \[u8\]", "fn space(_run: u64) -> &'static [u8]")
    sub("rattle/src/render.rt", r"(?<!fn )space\((?:\d+)?\)", f"space({n})", count=5)
else:
    sys.exit(f"unknown kind {kind}")
print(f"{kind}: change {n}")
