# Findings

This file records bugs and oddities found in hexyl v0.17.0, in Rattle and in this repository's own code. Bugs in hexyl are not fixed here: the Rattle version reproduces them, because the measure of correctness is byte-for-byte identical output with hexyl. None of these has been reported to hexyl or to Rattle.

## B-001: the column shifts once the position passes 8 digits (hexyl, display)

Once the position passes 0xFFFFFFFF, hexyl writes it with 10 (or more) digits, but the header and footer always draw an 8-character position column, so the separators on those lines don't line up with the header's. This sample was taken on a sparse file of 4,294,967,300 bytes with `--panels 1 --color never -s 4294967296`:

```
┌────────┬─────────────────────────┬────────┐
│0100000000│ 00 00 00 00             │⋄⋄⋄⋄    │
└────────┴─────────────────────────┴────────┘
```

This is not a data error, only an alignment problem: the bytes and the position shown are correct. The Rattle version's definition also writes position 2^32 with 10 digits (`example-position_wide` in `rattle/proofs/Examples.antt`). The fixed suite and the random comparison don't use 4 GiB inputs, so they don't measure this case.

## R-001: Rattle's unproved build doesn't check buffer bounds at run time (Rattle, observation)

**Source:** [experiments.md](experiments.md), H11; log `results/experiments/H11.log` (run 51313579913).

When the `Source::fill` loop was changed to run one byte too far (`filled <= line.len()`), the proved build stopped at K0's array-bounds goal. The unproved build of the same code (`rattle build --unproved`) instead exited with status 0 on the input `0123456789abcdef0123`, with no error, having silently lost the first byte of the second line (a difference in 57,786 of 100,000 random cases). The same bug in hexyl crashed on Rust's bounds check (exit status 101; a difference in 82,557 cases). In Rattle, memory safety comes from the proof, not from a runtime check, and the unproved build doesn't carry that protection. This isn't a bug report, but an observation that the unproved build is meant for development only.

## R-002: the `Source` invariant names the buffer size as a number, not by the constant (this repository's code)

**Source:** `rattle/src/main.rt`, lines 25 and 363.

The invariant of the `Source` type in `rattle/src/main.rt` says `end ≤ 8192`, not `end ≤ CHUNK`. So making the `CHUNK` constant smaller breaks K0 although it doesn't change the output: knowing `start < end ≤ 8192` doesn't give `start < CHUNK`. This showed up in the first attempt to change `CHUNK` while setting up the measurements; the log of that attempt wasn't kept. The code was frozen before the experiments, so it wasn't fixed; the measurements use `LARGEST_COUNT` as the one-line constant edit instead (`bench/edit.py`). Writing the invariant with `CHUNK` would remove the problem.

## T-001: hexyl's tests don't catch a raw ESC written to the character column (hexyl's tests)

**Source:** [experiments.md](experiments.md), H8; log `results/experiments/H8.log` (run 51313579913).

With hexyl's character table changed to write `0x1B` raw, all 10 `--lib`, 5 `--bins` and 41 integration tests passed. Such a change lets a displayed file send the terminal commands. This isn't a bug in hexyl's code, but a gap in its tests.
