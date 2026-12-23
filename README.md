# hexyl-rattle-test

A rewrite of part of [hexyl](https://github.com/sharkdp/hexyl), the hex viewer, in [Rattle](https://github.com/anthropics/rattle), with proofs that the rewrite is correct and a side-by-side comparison with the original.

This is an independent experiment. It is not affiliated with or endorsed by the hexyl project or by Anthropic.

## Why

Rattle is Anthropic's research-preview language for programs that come with machine-checked proofs. Most published Rattle examples are small programs written for the purpose. This project tries it on a real, widely used tool and asks three things: how much it costs to get a version that is proved correct, what the proofs actually guarantee, and how the result compares with the original in speed, size and build times.

## What it does

The Rattle version prints exactly what hexyl v0.17.0 prints, byte for byte, for this subset of options:

```
--panels N   --color always|never   --border unicode|ascii|none
-p/--plain   -P/--no-position   --no-characters   -v/--no-squeezing
-s/--skip N   -n/--length N   FILE or standard input
```

Other character tables, bases, grouping, endianness, `--display-offset` and the C include output are out of scope. The details are in [docs/spec.md](docs/spec.md).

## Results

**Same output.** On 1,196 fixed cases and 100,000 random ones, the Rattle version and hexyl give the same standard output and exit status.

**Proved,** with no axioms:

- memory safety for the whole program;
- a file can't send the terminal a command: apart from hexyl's own colour codes, the output holds no control byte but the newline;
- the core's output equals a short, readable definition of hexyl's format;
- no byte is lost: the input can be read back from the output, with squeezing off, and with squeezing on while the position column is shown.

The thin layer that reads files and writes to standard output is not proved. It is covered by the comparison above.

**Cost.** The proofs took about 29 USD of Claude Duet credit and 28 proved builds. Nobody helped with them by hand.

**Speed and size,** on GitHub's 4-core runners:

| | hexyl | Rattle (proved) |
|---|---|---|
| 100 MB of random bytes | 4.00 s | 2.07 s |
| 100 MB of text | 2.54 s | 1.33 s |
| 100 MB of zeros | 0.04 s | 0.19 s |
| Binary size | 1,307,608 bytes | 147,432 bytes |
| Peak memory | about 2,900 KiB | 264 KiB |
| Rebuild after a one-line edit | 0.79 s | 0.02 s without proofs, 13.7 s with them |

The two programs are written differently, so the speed gap says as much about the code as about the compilers. hexyl also carries features and a command-line parser that the Rattle version doesn't.

**Bug injection.** Twelve kinds of bug were put into both programs, one at a time, and the proofs stopped twelve of the thirteen changed builds. The one that got through reads one byte too many with `--length`, written with `wrapping_add`, in the I/O layer the proofs don't cover; hexyl's tests and the comparison caught it. Written as `length + 1`, the same bug was stopped, but only because Rattle asks for a proof that every addition can't overflow. hexyl's own 56 tests missed one bug completely: a raw escape byte written to the character column. Weakening a contract let builds pass while the guarantee quietly shrank. Details are in [docs/experiments.md](docs/experiments.md).

## Where things are

| Path | What's there |
|---|---|
| [`rattle/src/`](rattle/src) | The Rattle program: `render.rt` turns bytes into hexyl's text, `output.rt` collects the output, `main.rt` reads arguments and files |
| [`rattle/specs/`](rattle/specs) | The readable definitions the proofs refer to (`render`, `decode`) |
| [`rattle/proofs/`](rattle/proofs) | Proofs, loop invariants and worked examples |
| [`bench/`](bench) | Comparison harness, test input generator, timing script, bug patches |
| [`tests/inputs/`](tests/inputs) | The fixed test inputs |
| [`tools/`](tools) | Scripts that build the Rattle compiler from source |
| [`results/`](results) | Raw output of the runs the documents quote |
| [`docs/`](docs) | Write-ups, listed below (in Turkish) |

The write-ups:

- [docs/spec.md](docs/spec.md): exactly what the Rattle version does
- [docs/comparison.md](docs/comparison.md): output, speed, size, memory and build times against hexyl
- [docs/proofs.md](docs/proofs.md): what is proved and what it cost
- [docs/experiments.md](docs/experiments.md): injected bugs, harmless edits and weakened contracts
- [docs/findings.md](docs/findings.md): things noticed in hexyl, in Rattle and in this code
- [docs/building-rattle.md](docs/building-rattle.md): how the compiler was built

## Running it

Everything runs in GitHub Actions, on every pull request that touches the relevant files:

| Workflow | What it does |
|---|---|
| `compare.yml` | Builds hexyl and the Rattle version, runs the fixed and random comparisons |
| `prove.yml` | Checks every proof and builds the optimized program |
| `measurements.yml` | Build times, edit-to-binary times, speed, size and memory |
| `experiments.yml` | Applies each bug patch in its own job and records what caught it |
| `build-rattle.yml` | Builds the Rattle compiler from source (manual, about five hours) |

Running locally needs the Rattle compiler, built as described in [docs/building-rattle.md](docs/building-rattle.md), and Bazel.

## How it was made

The Rattle code, contracts and proofs were written with Claude, through Claude Duet. Claude is listed as a contributor and authored most commits; the repository owner reviewed and merged them. Measuring what that costs was part of the point.

## Thanks

All of this rests on hexyl. Its output is the reference for every test here, and its code was read closely while writing the Rattle version. Thanks to David Peter and everyone who has contributed to hexyl. hexyl's licence texts are in [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).

## License

The code written for this repository is licensed like hexyl, under either of [MIT](LICENSE-MIT) or [Apache-2.0](LICENSE-APACHE), at your option. Third-party licences are listed in [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).
