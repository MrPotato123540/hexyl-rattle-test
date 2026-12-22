#!/usr/bin/env python3
"""Runs one experiment's example input (bench/mutations/demos.json) on hexyl v0.17.0 and on the
changed builds, and prints each output whole with the first line where it differs from hexyl's.

  python3 -I bench/demo.py NAME --ref bin/A [--cand LABEL=PATH ...] --out FILE.json
"""
import argparse
import json
import os
import subprocess

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
ENV = {k: v for k, v in os.environ.items() if k != "NO_COLOR" and not k.startswith("HEXYL_COLOR_")}
ENV["LC_ALL"] = "C"


def run(binary, args, data):
    try:
        p = subprocess.run([binary] + args, input=data, capture_output=True, env=ENV, timeout=60)
        return p.returncode, p.stdout
    except subprocess.TimeoutExpired:
        return -999, b""


def first_difference(a, b):
    la, lb = a.split(b"\n"), b.split(b"\n")
    for i in range(max(len(la), len(lb))):
        x = la[i] if i < len(la) else None
        y = lb[i] if i < len(lb) else None
        if x != y:
            return {"line": i + 1, "ref": repr(x), "cand": repr(y)}
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("--ref", required=True)
    ap.add_argument("--cand", action="append", default=[])
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    demos = json.load(open(os.path.join(ROOT, "bench", "mutations", "demos.json")))
    demo = demos.get(a.name, demos["base"])
    result = {"name": a.name, "args": demo["args"]}
    if "pair" in demo:
        x, y = (bytes.fromhex(v) for v in demo["pair"])
        rx, ry = run(a.ref, demo["args"], x), run(a.ref, demo["args"], y)
        result.update(inputs=demo["pair"], ref_outputs=[repr(rx[1]), repr(ry[1])], same_output=rx == ry)
    else:
        data = bytes.fromhex(demo["input"])
        status, out = run(a.ref, demo["args"], data)
        result.update(input=demo["input"], ref={"status": status, "stdout": repr(out)}, cands={})
        for c in a.cand:
            label, path = c.split("=", 1)
            if not os.path.exists(path):
                result["cands"][label] = None
                continue
            s, o = run(path, demo["args"], data)
            result["cands"][label] = {"status": s, "stdout": repr(o), "same": (s, o) == (status, out),
                                      "first_difference": first_difference(out, o)}
    json.dump(result, open(a.out, "w"), indent=1)
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
