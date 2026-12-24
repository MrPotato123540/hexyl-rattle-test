# hexyl and the Rattle version, side by side

Every number in this document comes from building both programs from source in this repository's workflows. The raw output is under `results/`, and each table names the file it comes from.

**What is compared**

- **hexyl** v0.17.0, commit `8eb6d4771ce1ec7af65d06bd335457783b77d557`, built with its own `release` profile (`lto = true`, `codegen-units = 1`). The speed tests also include a copy of the same profile with overflow checks turned on.
- **The Rattle version**, the code in `rattle/` in this repository, built two ways:
  - **Unproved**: `rattle build --unproved`, the fast build used during development. It checks no proof.
  - **Proved**: `bazel build //:hexview`, the build that checks every proof and produces optimized code (O3).

The Rattle compiler was built from source in this repository, from `anthropics/rattle` commit `3237c1496bb7566637d2bacf51c67d8c984d4e56`. How is described in [building-rattle.md](building-rattle.md).

**Machine:** GitHub Actions `ubuntu-24.04` (4 cores, about 15 GiB of memory), rustc 1.100.1, the version that `rust-toolchain.toml` now pins. The runners are shared, so each table's measurements were taken one after another on one machine; different tables may come from different machines. Timings were taken with hyperfine 1.19.0, built from source, with 10 runs after one warm-up run. Each figure is the median, with the minimum and maximum in brackets.

## The latest measurement

The current code, version 2 with all its options, measured in run 51540741752 of `measurements.yml` and run 51540738914 of `compare.yml`. Medians of 10 runs, with the minimum and maximum in brackets.

| | hexyl | Rattle |
|---|---|---|
| Output, fixed suite and random cases | | 0 of 1,196 and 0 of 100,000 differ |
| 100 MB of zeros | 0.040 s (0.039–0.041) | 0.028 s (0.027–0.029) |
| 100 MB of random bytes | 3.999 s (3.980–4.035) | 2.136 s (2.120–2.138) |
| 100 MB of text | 2.502 s (2.448–2.536) | 1.395 s (1.373–1.407) |
| Binary size (stripped) | 1,307,608 B (1,068,072 B) | 134,704 B (120,104 B) |
| Peak memory (zeros / random / text) | 2,808 / 2,892 / 2,888 KiB | 264 / 264 / 264 KiB |
| Debug build of the crate alone, debug info on / off | 0.764 s / 0.597 s | 0.0215 s, unproved |
| Debug build with dependencies, debug info on / off | 5.749 s / 5.250 s | 7.523 s for Rattle's standard library |
| After a one-line edit (constant / body / signature) | 0.802 s / 0.782 s / 0.773 s | unproved 0.021 s each; proved 19.62 s / 20.06 s / 20.14 s |
| First proved build, empty cache | | 786 s |

The proved rebuild after an edit took about 14 seconds in version 1 and about 20 now; the code, contracts, definitions and proofs it checks grew from about 2,600 lines to about 3,900. hexyl with overflow checks on took 0.043 s, 3.981 s and 2.469 s on the three files.

*Raw output: `results/v2/final/` (`speed-`, `builds-` and `proofs-run51540741752.log`, `compare-run51540738914.log`).*

The sections below give each measurement's history, from version 1 on.

## Is the output the same?

Yes. `bench/compare.py` ran both programs and compared standard output and exit status byte for byte.

| Set | Cases | Different output |
|---|---|---|
| Fixed suite: the 26 inputs in `tests/inputs/`, 23 option sets, from a file and from standard input | 1,196 | 0 |
| Random: 100,000 random inputs and option sets (seed 20261222) | 100,000 | 0 |

The same workflow also compares hexyl with itself, and there too both sets show no difference, so the harness doesn't make up differences on its own. The bug-injection experiments show that it does catch real ones ([experiments.md](experiments.md)). The supported options are listed in [spec.md](spec.md).

Version 2 ran the comparison again after each of its parts. After part C, the random cases also use the three options it added: of the 100,000, 25,151 have `--display-offset`, 25,033 have `--character-table` (16,803 of them ending with `ascii`), and 30,167 have `--group-size` (22,575 with a size other than 1). Both sets still show no difference.

*Raw output for version 2's last run: `results/compare/run-51436577868.log`.*

The first version was compared the same way, before and after Rust was pinned to 1.100.1, with the same result: 0 differences in both sets.

*Raw output for version 1: `results/compare/run-51313579915.log`, and with the pinned Rust `results/compare/run-51344376532.log`.*

## Speed

Three 100 MB files, `--panels 2 --color always`, output to `/dev/null`. For each file, the complete output of all three programs was also compared, and it was identical.

### Version 2, before part C

Version 2 changed the Rattle program twice: part A replaced the reading layer with the proved one, and part B made `is_filled_with`, the check for a repeated line, compare eight bytes at a time as one 64-bit word, as hexyl does. Each was measured in its own run of `measurements.yml`. The runs landed on different machines (hexyl itself took 3.98 s on random bytes in the first and 6.05 s in the second), so the column that compares them is the Rattle time divided by hexyl's time on the same machine.

| File | Part A: hexyl | Part A: Rattle | Rattle ÷ hexyl | Part B: hexyl | Part B: Rattle | Rattle ÷ hexyl |
|---|---|---|---|---|---|---|
| Zeros | 0.039 s | 0.049 s | 1.26 | 0.057 s | 0.038 s | 0.67 |
| Random bytes | 3.983 s | 1.957 s | 0.49 | 6.045 s | 2.403 s | 0.40 |
| Text | 2.513 s | 1.289 s | 0.51 | 4.504 s | 1.645 s | 0.37 |

Medians of 10 runs. On zeros, version 1 took 4.3 times as long as hexyl; part A's reading layer, which hands whole buffers of lines to the renderer, brought that to 1.26, and part B's word compare to 0.67, so the Rattle version is now faster than hexyl on all three files. The word compare also helps on random bytes and text, because the program checks every line for the start of a repeat. Part C, which added three options afterwards, was not measured for speed.

*Raw output: `results/v2/measurements/speed-run51414460799.log` (part A) and `results/v2/measurements/speed-run51420985260.log` (part B).*

### Version 1

The first measurement, of version 1, on one machine:

| File | hexyl | hexyl, overflow checks on | Rattle, proved |
|---|---|---|---|
| Zeros | 0.043 s (0.043–0.043) | 0.048 s (0.047–0.048) | 0.186 s (0.179–0.190) |
| Random bytes | 4.002 s (3.957–4.046) | 4.015 s (3.995–4.036) | 2.073 s (2.068–2.084) |
| Text | 2.540 s (2.496–2.619) | 2.480 s (2.467–2.500) | 1.333 s (1.327–1.341) |

On random bytes the Rattle version gets through about 48 MB a second and hexyl about 25 MB; on text, 75 MB against 39 MB. On the file of zeros it's the other way round, and hexyl is more than four times faster. There hexyl writes almost nothing after the first line (the repeated lines fold into a single `*` line), and hexyl compares lines eight bytes at a time while version 1 of the Rattle program compared them one byte at a time.

The gap can't be put down to the compilers alone. The two programs give the same output but are not written the same way: hexyl looks each byte up in tables of prepared text and writes through a `BufWriter`, while the Rattle version formats each byte straight into a buffer. hexyl also carries options the Rattle version doesn't support. Overflow checks made no measurable difference to hexyl's speed.

*Raw output: `results/measurements/speed-run51313579779.log`.*

## File size and memory

Measured with version 1. Version 2's proved binary is 134,656 bytes and still peaks at 264 KiB (`results/v2/measurements/speed-run51420985260.log`).

| | File | Stripped | Peak memory (zeros / random / text) |
|---|---|---|---|
| hexyl | 1,307,608 B | 1,068,072 B | 2,900 / 2,866 / 2,876 KiB |
| hexyl, overflow checks on | 1,298,552 B | 1,058,784 B | 2,876 / 2,844 / 2,860 KiB |
| Rattle, proved | 147,432 B | 133,496 B | 264 / 264 / 264 KiB |

Memory is the peak resident set size reported by GNU time (`%M`), the median of 10 runs. On the same machine GNU time reported 1,324 KiB for `true`, which is about what the smallest program linked against the C library needs. Rattle's Bazel rules start a program that calls no foreign code without the C library, and that is likely most of the reason the Rattle version needs a tenth of hexyl's memory. hexyl's size also includes clap (its command-line parser) and features the Rattle version doesn't have.

*Raw output: `results/measurements/speed-run51313579779.log`.*

## Build time

Measured with version 1.

Debug builds, after removing everything built before:

| | Time |
|---|---|
| hexyl with its dependencies, debug info on | 5.836 s (5.725–5.905) |
| hexyl with its dependencies, debug info off | 5.321 s (5.262–5.399) |
| hexyl's own crate only, debug info on | 0.774 s (0.767–0.783) |
| hexyl's own crate only, debug info off | 0.608 s (0.601–0.612) |
| Rattle's standard library code (after `bazel clean`) | 7.477 s (7.019–8.552) |
| The Rattle version's own crate only, unproved | 0.021 s (0.019–0.022) |
| The Rattle version, proved, with an empty Bazel cache (including the standard library's proofs, one run) | 628 s |

Comparing their own crates only, Rattle's unproved build is 30 to 38 times faster than hexyl's. Rattle's standard library is proved once, on the first build, and comes from the cache after that.

*Raw output: `results/measurements/builds-run51313579779.log`, `results/proofs/prove-run51313579956.log`.*

## After a one-line edit

Measured with version 1.

Three kinds of edit were made the same way in both programs: the value of a constant, the body of a function, and the signature of a function (a new, unused parameter and its call sites). Each run used a new value, so no tool could reuse an earlier result. Where and how the edits are made is in `bench/edit.py`. After each kind of edit, the unproved build's output was compared with hexyl's on the 26 test inputs, and it was the same.

| | Constant | Body | Signature |
|---|---|---|---|
| hexyl (`cargo build`) | 0.786 s | 0.785 s | 0.781 s |
| Rattle, unproved | 0.020 s | 0.020 s | 0.020 s |
| Rattle, checking every proof again | 13.68 s (13.45–13.83) | 13.67 s (13.40–14.06) | 13.62 s (13.37–13.94) |

The unproved Rattle build stays far below 100 ms for every edit. The proved build checks all of the crate's proofs again, so it takes about 14 seconds whatever the edit.

The first attempt used the read buffer's size, `CHUNK`, as the constant. Making it smaller doesn't change the output, but it broke the memory-safety proof, because a type invariant names the buffer size as the number `8192` rather than by the constant's name ([findings.md](findings.md), R-002). So the measurement changes the largest number `--skip` and `--length` accept instead.

*Raw output: `results/measurements/builds-run51313579779.log`, `results/measurements/proofs-run51313579779.log`.*

## Code size

Blank lines and comments are not counted. The counts come from `bench/count_lines.py`, whose output is in `results/line-counts.txt`. They are version 1's; [proofs.md](proofs.md#line-counts) has the counts after each part of version 2.

| | Lines |
|---|---|
| hexyl: `src/lib.rs` (up to its tests), `src/main.rs`, `src/input.rs`, `src/colors.rs` | 1,584 |
| The Rattle version: `rattle/src/`, without contracts | 997 |
| The Rattle version's contracts, definitions and proofs | 1,616 |

hexyl's code also carries options the Rattle version doesn't support (other bases, three more character tables, byte order, output as a C array) and clap's configuration, so this is a rough comparison. The breakdown of the proof lines is in [proofs.md](proofs.md).
