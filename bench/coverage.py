#!/usr/bin/env python3
"""Counts how often the random cases of compare.py reach hexyl's special behaviours.

It regenerates the same seeded cases as `compare.py fuzz`, runs the reference once for each and
counts features in the output, so a zero-mismatch result can be judged by what it covered.
Example: python3 -I bench/coverage.py --ref bin/A -n 100000 --seed 20261222 --out results/raw/x.json
"""
import argparse
import json
import multiprocessing
import os
import random
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compare  # noqa: E402

FEATURES = {
    "squeeze_star_line": lambda out, a: any(l.lstrip(b"\xe2\x94\x82| ").startswith(b"*") or
                                            b"\x1b[90m*" in l for l in out.split(b"\n")),
    "no_content": lambda out, a: b"No content" in out,
    "color_codes": lambda out, a: b"\x1b[" in out,
    "border_ascii": lambda out, a: out.startswith(b"+"),
    "border_unicode": lambda out, a: out.startswith("┌".encode()),
    "border_none_or_plain": lambda out, a: not out.startswith(b"+") and not out.startswith("┌".encode()),
}


def one(job):
    ref, case = job
    stdin = open(case["stdin"], "rb").read() if case["stdin"] else None
    code, out = compare.run(ref, case["args"], stdin)
    hits = [k for k, f in FEATURES.items() if f(out, case["args"])]
    args = case["args"]
    if case["stdin"]:
        hits.append("input_stdin")
    else:
        hits.append("input_file")
    if any(x.startswith("--skip") or (x.startswith("-s") and not x.startswith("--")) for x in args):
        hits.append("skip_given")
    if any(x.startswith("--length") or (x.startswith("-n") and not x.startswith("--")) for x in args):
        hits.append("length_given")
    n = len(bytes.fromhex(case["input_hex"]))
    hits.append("input_empty" if n == 0 else "input_nonempty")
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", required=True)
    ap.add_argument("-n", type=int, default=100000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    tmp = tempfile.mkdtemp(prefix="hexyl-cov-")
    rng = random.Random(a.seed)
    cases = [compare.random_case(rng, tmp, i) for i in range(a.n)]
    counts = {}
    with multiprocessing.Pool(os.cpu_count() or 1) as pool:
        for hits in pool.imap_unordered(one, [(a.ref, c) for c in cases], chunksize=64):
            for h in hits:
                counts[h] = counts.get(h, 0) + 1
    with open(a.out, "w") as f:
        json.dump({"seed": a.seed, "cases": a.n, "feature_counts": dict(sorted(counts.items()))}, f, indent=1)
    print(json.dumps(counts, sort_keys=True))
    for fn in os.listdir(tmp):
        os.remove(os.path.join(tmp, fn))
    os.rmdir(tmp)


if __name__ == "__main__":
    main()
