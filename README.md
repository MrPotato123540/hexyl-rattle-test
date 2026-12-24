# hexyl-rattle-test

Part of [hexyl](https://github.com/sharkdp/hexyl), the command-line hex viewer, rewritten from scratch in [Rattle](https://github.com/anthropics/rattle), with machine-checked proofs about the rewrite and a measured comparison against the original.

This is an independent experiment. It is not affiliated with or endorsed by the hexyl project or by Anthropic.

## The question

Rattle is Anthropic's research-preview language for programs that come with proofs: the compiler won't build a program until every proof checks. Most published Rattle work uses small programs written for the purpose. This project tries it on a real, widely used tool and asks:

1. What does it cost, in money and effort, to get a version of hexyl with proofs?
2. What do those proofs actually guarantee, and where do they stop?
3. How does the result compare with the original in output, speed, size and build time?
4. Do the proofs catch real bugs that tests miss, and what gets past them?

## The short answer

- **Same output.** On 1,196 fixed cases and 100,000 random ones, the Rattle version and hexyl v0.17.0 print the same bytes and exit with the same status.
- **Cost.** About 29 USD of Claude Duet credit and 28 proved builds for version 1's five theorems, and about 86 USD for version 1 as a whole, from building the Rattle compiler to the experiments. Proving the reading layer in version 2 (K4) took about 25 USD and 11 proved builds more. Comparing eight bytes at a time and adding `--display-offset`, `--character-table ascii` and `--group-size` afterwards took about 27 USD together, and 3, 3, 2 and 3 proved builds. Nobody helped with the proofs by hand.
- **What's proved.** Memory safety for the whole program, and that no file can make it send the terminal a command. Since version 2, also that what the program writes to standard output equals a readable definition of hexyl's format applied to the bytes that `--skip` and `--length` select from what it read, and that those bytes can be read back from the text. This rests on Rattle's model of the `open`, `read` and `write` system calls; see [What the proofs cover](#what-the-proofs-cover).
- **Speed and size.** Version 2 of the Rattle program is faster than hexyl on all three 100 MB test files: it takes about two fifths of hexyl's time on random bytes and text, and two thirds on zeros. Version 1 had been four times slower on zeros, because it compared repeated lines one byte at a time. The Rattle binary is a tenth of hexyl's size and uses a tenth of its memory.
- **Bugs.** Of thirteen bug variants put into both programs, version 1's proofs stopped twelve. The one that got through was in the then unproved reading layer; version 2's proofs stop it. hexyl's own tests missed a bug that lets a file send the terminal escape codes; the proofs caught it.

## What it does

The Rattle version prints exactly what hexyl v0.17.0 prints, byte for byte, for this subset of hexyl's options:

```
--panels N   --color always|never   --border unicode|ascii|none
-p/--plain   -P/--no-position   --no-characters   -v/--no-squeezing
-s/--skip N   -n/--length N   -o/--display-offset N
--character-table default|ascii   -g/--group-size 1|2|4|8
FILE or standard input
```

The other character tables, bases, byte order, `--panels auto` and the C-array output are out of scope. [docs/spec.md](docs/spec.md) describes the output exactly, with samples taken from hexyl.

## What the proofs cover

The program has three parts. `rattle/src/render.rt` turns lines of bytes into hexyl's text and does no input or output. `rattle/src/output.rt` holds the text waiting to be written. `rattle/src/main.rt` parses the arguments, opens the file, reads the input into a buffer of whole lines, applies `--skip` and `--length`, hands each full buffer to `render.rt` and writes the result.

| Theorem | What it says | Where it holds |
|---|---|---|
| K0 | No out-of-bounds access, no arithmetic overflow, no division by zero | The whole program |
| K3 | Apart from hexyl's colour codes, no control byte but the newline is ever written | Everything the program writes |
| K1 | The text equals `render`, a short, readable definition of hexyl's format | `render_bytes`, and through K4 the program's output |
| K4 | If the program exits with status 0, the bytes it wrote to standard output are `render` of the bytes `--skip` and `--length` select from what its `read` calls returned; it opened only the named file, then only read that and wrote to standard output | `run`, the function the program actually runs |
| K2a, K2b | The input can be recovered from `render`'s text, with folding off, and with folding on while positions are shown | The definition, so as far as K1 and K4 reach |

K4 is a statement about the log of system calls as Rattle's standard library describes them: `read` hands back at most a buffer's worth, `write` says how much it took, and so on. That the bytes `read` returns are really the file's contents is up to the operating system, and the compiler and the library's system-call wrappers are trusted. One behaviour is worth knowing: a `read` that fails is treated like the end of the input, so the program shows what it has and exits with status 0. hexyl ignores such an error and reads again (`if let Ok(n) = buf.read(…)` in `print_all`), so the two programs can differ there; no test reaches that case. [docs/proofs.md](docs/proofs.md#what-k4-assumes-about-the-system) lists every assumption.

Version 1 (commit `9a3e154`) proved K1 only for `render_bytes`, which the program doesn't call, and left the reading loop to testing. Version 2 replaced that loop with one written to be proved and proved it.

No proof uses an axiom; the proved build refuses one, and `prove.yml` checks that on every run. The full account, including what each theorem cost, is in [docs/proofs.md](docs/proofs.md).

## Results in more detail

Measured on GitHub's 4-core `ubuntu-24.04` runners, hexyl built with its own release profile and Rust 1.100.1. Times are medians of 10 runs.

Version 1's figures; version 2's are in [docs/comparison.md](docs/comparison.md#version-2).

| | hexyl | Rattle (proved) |
|---|---|---|
| 100 MB of random bytes | 4.00 s | 2.07 s |
| 100 MB of text | 2.54 s | 1.33 s |
| 100 MB of zeros | 0.04 s | 0.19 s |
| Binary size | 1,307,608 bytes | 147,432 bytes |
| Peak memory | about 2,900 KiB | 264 KiB |
| Rebuild after a one-line edit | 0.79 s | 0.02 s without proofs, 13.7 s with them |
| First proved build, empty cache | | 628 s |

The two programs are written differently, so the speed gap says as much about the code as about the compilers. In version 1, hexyl compared repeated lines eight bytes at a time and the Rattle version one byte at a time, which is why hexyl won on zeros; version 2 does it hexyl's way. hexyl also carries features and a command-line parser the Rattle version doesn't. [docs/comparison.md](docs/comparison.md) has all the measurements.

[docs/experiments.md](docs/experiments.md) has the bug-injection results: twelve bugs in both programs, three edits that don't change the output (two of them broke the proofs and were each repaired in one try), and five weakened contracts (two of them left the build green while the guarantee shrank).

## Cost

The cost figures are differences between Claude Duet usage readings, rounded to the dollar, taken at the start and end of each part; other work may have run at the same time, so they are approximate.

| Part | Approximate credit |
|---|---|
| Building the Rattle compiler from source, licences, set-up | 23 USD |
| Spec and test harness | 8 USD |
| Rattle version without proofs | 7 USD |
| Proof build set-up | 5 USD |
| The five proofs (K0 2, K3 3, K1 11, K2a 5, K2b 8) | 29 USD |
| Pull requests and notes | 3 USD |
| Experiments and measurements | 11 USD |
| **Total measured for version 1** | **86 USD** |
| Version 2, part A: proving the reading layer (K4), with its comparison, experiments and write-up | 25 USD |
| Version 2, parts B and C: comparing eight bytes at a time, and three more options, each with its comparison, and the write-up | 27 USD |
| **Total measured** | **138 USD** |

No reading was taken between parts B and C, so they share one figure. Their end reading was taken the morning after the work ended, so it may include other Claude Duet use.

The first half hour, before the first reading, and the later clean-up of this repository are not included. The readings are in [results/project-cost.csv](results/project-cost.csv) and [results/proof-cost.csv](results/proof-cost.csv).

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

## Earlier work

Several people have measured Rattle before. [RattleProof](https://wpnews.pro/news/rattleproof-benchmarking-anthropic-s-rattle-and-proving-a-policy-gate) proved a policy checker and saw all 11 injected bugs rejected; [weklund/rattle-bench](https://github.com/weklund/rattle-bench) caught 8 of 8 generic bug probes; [iiviie/rattle-vs-rust](https://github.com/iiviie/rattle-vs-rust) compared speed and build times over 21 programs; [johnpyp/rattle-libs](https://github.com/johnpyp/rattle-libs) ported ripgrep and Tokei without proofs; and [Rattle issue #369](https://github.com/anthropics/rattle/issues/369) showed weak AI-written contracts letting bugs through. As far as we know, this project is the first to combine a proved, byte-for-byte identical version of a popular tool, a functional "no byte is lost" proof for its output, a cost per theorem, and an experiment that weakens the contracts on purpose. How the results relate to each of these is at the end of [docs/experiments.md](docs/experiments.md).

## How it was made

The Rattle code, contracts and proofs were written by Claude, through Claude Duet. Claude is listed as a contributor and authored most commits; the repository owner reviewed and merged them. Measuring what that costs was part of the point.

## Thanks

All of this rests on hexyl. Its output is the reference for every test here, and its code was read closely while writing the Rattle version. Thanks to David Peter and everyone who has contributed to hexyl. The compiler-build workflow is adapted from [CS21B043/rattle-bench](https://github.com/CS21B043/rattle-bench).

## Licence

The code written for this repository is licensed like hexyl, under either of [MIT](LICENSE-MIT) or [Apache-2.0](LICENSE-APACHE), at your option. Third-party licences are listed in [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).
