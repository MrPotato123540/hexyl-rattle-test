#!/usr/bin/env python3
"""Compares a candidate hex viewer with the reference hexyl, byte for byte.

Two modes:
  suite  runs the fixed test set (tests/inputs x a list of option sets, from a file and from
         standard input) and compares stdout and the exit status.
  fuzz   runs N random input/option pairs, drawn from a seeded generator, and compares the same.

Every run gets a clean environment: NO_COLOR and HEXYL_COLOR_* are removed, and the options
always give --panels and --color explicitly, so the terminal's width and colour support play no
part. Results, including every mismatch with a way to reproduce it, are written as JSON.

Examples:
  python3 -I bench/compare.py suite --ref bin/A --cand bin/A --out out/suite_A_vs_A.json
  python3 -I bench/compare.py fuzz --ref bin/A --cand bin/A -n 100000 --seed 1 \
      --out out/fuzz_A_vs_A.json
"""
import argparse
import hashlib
import json
import multiprocessing
import os
import random
import shlex
import subprocess
import sys
import tempfile
import time

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
INPUTS = os.path.join(ROOT, "tests", "inputs")


def clean_env():
    env = {k: v for k, v in os.environ.items()
           if k != "NO_COLOR" and not k.startswith("HEXYL_COLOR_")}
    env["LC_ALL"] = "C"
    return env


ENV = clean_env()


def run(binary, args, stdin_bytes):
    """Runs one case. A run that takes over a minute counts as exit status -999 with no output."""
    try:
        p = subprocess.run([binary] + args, input=stdin_bytes, capture_output=True, env=ENV,
                           timeout=60)
    except subprocess.TimeoutExpired:
        return -999, b""
    return p.returncode, p.stdout


def first_difference(ref_out, cand_out):
    """The first line where two outputs differ, as Python literals, for a log."""
    r_lines, c_lines = ref_out.split(b"\n"), cand_out.split(b"\n")
    for i in range(max(len(r_lines), len(c_lines))):
        r = r_lines[i] if i < len(r_lines) else None
        c = c_lines[i] if i < len(c_lines) else None
        if r != c:
            return f"line {i + 1}: ref {r!r} / cand {c!r}"
    return "outputs are the same"


# ---------------------------------------------------------------------------------------------
# The fixed suite

def suite_option_sets():
    """Option sets for the fixed suite. Each always names --panels and --color."""
    sets = []
    for color in ("always", "never"):
        for border in ("unicode", "ascii", "none"):
            sets.append(["--panels", "2", "--color", color, "--border", border])
    for panels in ("1", "3", "4"):
        sets.append(["--panels", panels, "--color", "always"])
    sets += [
        ["--panels", "2", "--color", "always", "-P"],
        ["--panels", "2", "--color", "always", "--no-characters"],
        ["--panels", "2", "--color", "always", "-P", "--no-characters"],
        ["--panels", "2", "--color", "always", "-v"],
        ["--panels", "2", "--color", "never", "-p"],
        ["--panels", "2", "--color", "always", "-p"],
        ["--panels", "3", "--color", "always", "-P", "--border", "ascii"],
        ["--panels", "1", "--color", "never", "-v", "--no-characters"],
        ["--panels", "2", "--color", "always", "-s", "5"],
        ["--panels", "2", "--color", "always", "-n", "20"],
        ["--panels", "2", "--color", "always", "-s", "3", "-n", "17"],
        ["--panels", "2", "--color", "always", "-n", "0"],
        ["--panels", "2", "--color", "always", "-s", "100000"],
        ["--panels", "2", "--color", "always", "-P", "-s", "16"],
    ]
    return sets


def suite_cases():
    for name in sorted(os.listdir(INPUTS)):
        path = os.path.join(INPUTS, name)
        for opts in suite_option_sets():
            yield {"input": name, "args": opts + [path], "stdin": None}
            yield {"input": name, "args": opts, "stdin": path}


# ---------------------------------------------------------------------------------------------
# The random generator

def random_bytes(rng, n):
    out = bytearray()
    while len(out) < n:
        kind = rng.random()
        k = min(n - len(out), rng.choice([1, 3, 7, 8, 9, 16, 24, 32, 40, 64, 100]))
        if kind < 0.35:
            # A run of one value, sometimes long enough to trigger squeezing.
            out += bytes([rng.choice([0, 0, 0x41, 0xff, rng.randrange(256)])]) * k
        elif kind < 0.6:
            out += bytes(rng.randrange(256) for _ in range(k))
        elif kind < 0.85:
            out += bytes(rng.choice(b"AB \t\n\x00\x1b\x7f\x80\xff") for _ in range(k))
        else:
            out += bytes(rng.randrange(0x20, 0x7f) for _ in range(k))
    return bytes(out[:n])


def random_length(rng):
    r = rng.random()
    if r < 0.05:
        return 0
    if r < 0.45:
        return rng.randrange(1, 41)
    if r < 0.9:
        return rng.randrange(41, 301)
    return rng.randrange(301, 2001)


def opt_value(rng, long, short, value):
    """One of the spellings that hexyl's command line accepts for an option with a value."""
    forms = [[long, value], [long + "=" + value]]
    if short:
        forms += [[short, value], [short + value]]
    return rng.choice(forms)


def random_case(rng, tmpdir, i):
    data = random_bytes(rng, random_length(rng))
    groups = [opt_value(rng, "--panels", None, str(rng.choice([1, 1, 2, 2, 2, 3, 4, 5, 8]))),
              opt_value(rng, "--color", None, rng.choice(["always", "never"]))]
    if rng.random() < 0.5:
        groups.append(opt_value(rng, "--border", None, rng.choice(["unicode", "ascii", "none"])))
    for flag, short, p in (("--no-position", "-P", 0.2), ("--no-characters", None, 0.2),
                           ("--plain", "-p", 0.12), ("--no-squeezing", "-v", 0.2)):
        if rng.random() < p:
            groups.append([rng.choice([flag, short]) if short else flag])
    if rng.random() < 0.4:
        groups.append(opt_value(rng, "--skip", "-s", str(rng.randrange(0, len(data) + 24))))
    if rng.random() < 0.4:
        groups.append(opt_value(rng, "--length", "-n", str(rng.randrange(0, len(data) + 24))))
    if rng.random() < 0.25:
        offset = rng.choice([0, 1, 7, 16, 255, 4096, 2**32 - 3, rng.randrange(0, 2**40), 2**63 - 1])
        groups.append(opt_value(rng, "--display-offset", "-o", str(offset)))
    if rng.random() < 0.25:
        groups.append(opt_value(rng, "--character-table", None, rng.choice(["ascii", "ascii", "default"])))
    if rng.random() < 0.3:
        groups.append(opt_value(rng, rng.choice(["--group-size", "--groupsize"]), "-g", rng.choice(["1", "2", "4", "8"])))
    use_stdin = rng.random() < 0.5
    path = os.path.join(tmpdir, f"in{i}.bin")
    with open(path, "wb") as f:
        f.write(data)
    if use_stdin:
        if rng.random() < 0.3:
            groups.append(["-"])
    else:
        groups.append([path])
    rng.shuffle(groups)
    args = [a for g in groups for a in g]
    return {"args": args, "stdin": path if use_stdin else None, "path": path,
            "input_hex": data.hex()}


# ---------------------------------------------------------------------------------------------

def compare_one(job):
    ref, cand, case = job
    stdin_bytes = None
    if case["stdin"]:
        with open(case["stdin"], "rb") as f:
            stdin_bytes = f.read()
    r_code, r_out = run(ref, case["args"], stdin_bytes)
    c_code, c_out = run(cand, case["args"], stdin_bytes)
    same = r_code == c_code and r_out == c_out
    return same, case, r_code, c_code, hashlib.sha256(r_out).hexdigest(), \
        hashlib.sha256(c_out).hexdigest(), len(r_out)


def describe(case):
    cmd = " ".join(shlex.quote(a) for a in case["args"])
    return cmd + (f" < {case['stdin']}" if case["stdin"] else "")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("mode", choices=["suite", "fuzz"])
    ap.add_argument("--ref", required=True, help="reference binary (hexyl v0.17.0)")
    ap.add_argument("--cand", required=True, help="candidate binary")
    ap.add_argument("-n", type=int, default=100000, help="number of random cases (fuzz)")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    ap.add_argument("--out", required=True, help="JSON file for the results")
    ap.add_argument("--show", type=int, default=0,
                    help="print the first differing line of this many mismatches")
    a = ap.parse_args()

    started = time.time()
    tmpdir = tempfile.mkdtemp(prefix="hexyl-compare-")
    if a.mode == "suite":
        cases = list(suite_cases())
    else:
        rng = random.Random(a.seed)
        cases = [random_case(rng, tmpdir, i) for i in range(a.n)]

    mismatches = []
    codes = {}
    total_bytes = 0
    with multiprocessing.Pool(a.jobs) as pool:
        for same, case, r_code, c_code, r_hash, c_hash, n in pool.imap_unordered(
                compare_one, [(a.ref, a.cand, c) for c in cases], chunksize=64):
            codes[str(r_code)] = codes.get(str(r_code), 0) + 1
            total_bytes += n
            if not same:
                case = dict(case)
                case.pop("path", None)
                mismatches.append({"command": describe(case), "case": case,
                                   "ref_exit": r_code, "cand_exit": c_code,
                                   "ref_sha256": r_hash, "cand_sha256": c_hash})
    result = {
        "mode": a.mode, "ref": a.ref, "cand": a.cand, "seed": a.seed if a.mode == "fuzz" else None,
        "cases": len(cases), "mismatches": len(mismatches),
        "reference_exit_codes": codes, "reference_output_bytes": total_bytes,
        "seconds": round(time.time() - started, 1),
        "first_mismatches": mismatches[:50],
    }
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w") as f:
        json.dump(result, f, indent=1)
    print(f"{a.mode}: {len(cases)} cases, {len(mismatches)} mismatches, "
          f"{result['seconds']} s -> {a.out}")
    for m in mismatches[:5]:
        print("  MISMATCH:", m["command"], file=sys.stderr)
    for m in mismatches[:a.show]:
        case = m["case"]
        stdin_bytes = bytes.fromhex(case["input_hex"]) if case["stdin"] and "input_hex" in case else None
        if case["stdin"] and stdin_bytes is None:
            with open(case["stdin"], "rb") as f:
                stdin_bytes = f.read()
        _, r_out = run(a.ref, case["args"], stdin_bytes)
        _, c_out = run(a.cand, case["args"], stdin_bytes)
        print(f"  SHOW {m['command']} (exit ref {m['ref_exit']}, cand {m['cand_exit']}): "
              f"{first_difference(r_out, c_out)}", file=sys.stderr)
    for root, _, files in os.walk(tmpdir):
        for fn in files:
            os.remove(os.path.join(root, fn))
    os.rmdir(tmpdir)
    sys.exit(1 if mismatches else 0)


if __name__ == "__main__":
    main()
