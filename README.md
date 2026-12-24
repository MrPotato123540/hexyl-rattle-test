<p align="center"><img src="docs/images/banner.png" alt="hexyl-rattle-test" width="800"></p>

# hexyl-rattle-test

Part of [hexyl](https://github.com/sharkdp/hexyl), the command-line hex viewer, rewritten from scratch in [Rattle](https://github.com/anthropics/rattle), Anthropic's research-preview language for programs that come with proofs. The rewrite is used to test the claims [Rattle's README](https://github.com/anthropics/rattle) makes, mostly in comparison with Rust, on a real, widely used Rust tool.

The Rattle code, its contracts and every proof were written by Claude, Anthropic's AI model, through Claude Duet, with no help by hand. Claude appears as the author of most commits.

This is an independent experiment. It is not affiliated with or endorsed by the hexyl project or by Anthropic.

## Rattle's claims, measured

All figures are from the current code (version 2), measured on GitHub's 4-core `ubuntu-24.04` runners against hexyl v0.17.0 built with its release profile.

| Rattle's claim | What this project found |
|---|---|
| Programs are verified end to end, with memory safety by default | Proved for the whole program: memory safety, no terminal commands in the output, and that the output equals `render`, a readable definition of hexyl's format, for the bytes read, which can be read back. That it equals hexyl's own output is tested, not proved. Parsing the command line is not proved either. No axioms. The proofs rest on Rattle's model of `open`, `read` and `write`, and on the compiler's front end, which Rattle says is trusted. |
| Debug builds ten times faster than Rust's, under 100 ms from an edit to a binary | Without proofs, 21 ms for the Rattle crate against 0.60–0.76 s for hexyl's own crate, and 21 ms after an edit. The two crates are written differently, and hexyl's has more options. With proofs, a rebuild after a one-line edit takes about 20 s, and the first proved build with an empty cache took 786 s. |
| Binaries competitive with LLVM's | Faster than hexyl on all three 100 MB test files: 2.14 s against 4.00 s on random bytes, 1.40 s against 2.50 s on text, 0.028 s against 0.040 s on zeros. The binary is 134,704 bytes against 1,307,608, and uses 264 KiB of memory against about 2,800. The two programs are written differently, so this compares two hex viewers more than two compilers. |
| AI models can help write the proofs | Claude wrote all of them: 28 proved builds for the first five theorems, 11 for the reading layer, 11 for the later changes. |
| (This project's own question) Do the proofs catch real bugs? | Of 13 bugs put into both programs, the proofs stopped 13, hexyl's 56 tests caught 12, and the random comparison caught 12 in the latest run. Only the proof caught H11, a read past the end of a buffer that doesn't change the output; hexyl's tests missed H8, which lets a file send the terminal escape codes. These 13 were chosen to break the output, which makes the tests' job easier. Three more that change the output only in rare cases (R1 to R3) were all stopped by the proofs and missed by hexyl's tests and the fixed suite; the random comparison found them in 461, 16 and 24 of its 100,000 cases. Two of five weakened contracts still left the build green. |

## Same output as hexyl

On 1,196 fixed cases and 100,000 random ones, the two programs print the same bytes and exit with the same status. One of them, from the comparison workflow's log:

```
$ hexyl --panels 2 --color never -n 32 tests/inputs/text_lines.bin
┌────────┬─────────────────────────┬─────────────────────────┬────────┬────────┐
│00000000│ 54 68 65 20 71 75 69 63 ┊ 6b 20 62 72 6f 77 6e 20 │The quic┊k brown │
│00000010│ 66 6f 78 0a 6a 75 6d 70 ┊ 73 20 6f 76 65 72 09 74 │fox_jump┊s over_t│
└────────┴─────────────────────────┴─────────────────────────┴────────┴────────┘
$ rattle --panels 2 --color never -n 32 tests/inputs/text_lines.bin
┌────────┬─────────────────────────┬─────────────────────────┬────────┬────────┐
│00000000│ 54 68 65 20 71 75 69 63 ┊ 6b 20 62 72 6f 77 6e 20 │The quic┊k brown │
│00000010│ 66 6f 78 0a 6a 75 6d 70 ┊ 73 20 6f 76 65 72 09 74 │fox_jump┊s over_t│
└────────┴─────────────────────────┴─────────────────────────┴────────┴────────┘
The two outputs are byte-for-byte identical.
```

The supported options:

```
--panels N   --color always|never   --border unicode|ascii|none
-p/--plain   -P/--no-position   --no-characters   -v/--no-squeezing
-s/--skip N   -n/--length N   -o/--display-offset N
--character-table default|ascii   -g/--group-size 1|2|4|8
FILE or standard input
```

The other character tables, bases, byte order, `--panels auto` and the C-array output are out of scope. [docs/spec.md](docs/spec.md) describes the output exactly.

## What is proved

| Theorem | What it says |
|---|---|
| K0 | No out-of-bounds access, no arithmetic overflow, no division by zero, in the whole program |
| K1 | The output equals `render`, a short, readable definition of hexyl's format |
| K2a, K2b | The input can be read back from `render`'s text |
| K3 | Apart from hexyl's colour codes, no control byte but the newline is ever written |
| K4 | What the program writes is `render` of the bytes `--skip` and `--length` select from what it read; it opens only the named file and makes no other system call |

One behaviour differs from hexyl: a failed `read` ends the input, while hexyl reads again. No test reaches it. [docs/proofs.md](docs/proofs.md) has the full statements, every assumption and the build counts.

## Limits

- Claude wrote the Rattle code, the `render` definition, the proofs and the injected bugs. No one else has reviewed them.
- This is one program. It shows what Rattle did here, not what it does in general.

## Further reading

- [docs/comparison.md](docs/comparison.md): every measurement, version 1 and version 2
- [docs/proofs.md](docs/proofs.md): the theorems and what they assume
- [docs/experiments.md](docs/experiments.md): the injected bugs, edits and weakened contracts
- [docs/findings.md](docs/findings.md): bugs and observations about hexyl, Rattle and this code
- [docs/spec.md](docs/spec.md): what the Rattle version prints, with samples from hexyl

## Running it

Everything runs in GitHub Actions:

| Workflow | What it does |
|---|---|
| `compare.yml` | Builds hexyl and the Rattle version and runs the fixed and random comparisons |
| `prove.yml` | Checks every proof, builds the optimized program and checks that no axiom is accepted |
| `measurements.yml` | Build times, edit-to-binary times, speed, size and memory |
| `experiments.yml` | Applies each bug patch in its own job and records what caught it |
| `build-rattle.yml` | Builds the Rattle compiler from source (started by hand, about five hours) |

Running locally needs the Rattle compiler, built as described in [docs/building-rattle.md](docs/building-rattle.md), and Bazel. The Rust version is pinned in `rust-toolchain.toml`.

## Where things are

| Path | What's there |
|---|---|
| [`rattle/src/`](rattle/src) | The Rattle program |
| [`rattle/specs/`](rattle/specs) | The readable definitions the proofs refer to (`render`, `decode`) |
| [`rattle/proofs/`](rattle/proofs) | Proofs, loop invariants and worked examples |
| [`bench/`](bench) | Comparison harness, test-input generator, timing script, line counter, bug patches |
| [`tests/inputs/`](tests/inputs) | The fixed test inputs |
| [`tools/`](tools) | Scripts that build the Rattle compiler from source |
| [`docs/`](docs) | The write-ups: [spec](docs/spec.md), [comparison](docs/comparison.md), [proofs](docs/proofs.md), [experiments](docs/experiments.md), [findings](docs/findings.md), [building the compiler](docs/building-rattle.md) |
| [`results/`](results) | Raw output of every run the documents quote, with an [index](results/README.md) |

## Thanks

All of this rests on hexyl. Its output is the reference for every test here, and its code was read closely while writing the Rattle version. Thanks to David Peter and everyone who has contributed to hexyl. The compiler-build workflow is adapted from [CS21B043/rattle-bench](https://github.com/CS21B043/rattle-bench).

## Licence

The code written for this repository is licensed like hexyl, under either of [MIT](LICENSE-MIT) or [Apache-2.0](LICENSE-APACHE), at your option. Third-party licences are listed in [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).
