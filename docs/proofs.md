# What is proved

The Rattle version's code is in `rattle/src/`, the readable definitions in `rattle/specs/Lib.antt` and the proofs in `rattle/proofs/`. `bazel build //:hexview` doesn't link the program until every proof checks, and `.github/workflows/prove.yml` runs it on every change.

The program has three files. `render.rt` turns lines of input into hexyl's text and does no reading or writing. `output.rt` collects the bytes to be written. `main.rt` reads the arguments, reads the input through an 8 KiB buffer, cuts it into full lines, calls the functions of `render.rt` on each line and writes the result.

## In short

| | What it says | Where it holds |
|---|---|---|
| K0 | No out-of-bounds access, no overflow, no division by zero, type invariants kept | Every function in the program, `main.rt` included |
| K3 | Apart from hexyl's colour codes, no control byte but the newline is ever written | Everything the program writes |
| K1 | The text equals a readable definition of hexyl's format | `render_bytes`, a function that the program itself doesn't call (see below) |
| K2a, K2b | The input can be read back from that text | The definition, so whatever K1 covers |

Not proved: that `run` in `main.rt`, the loop the program actually runs, puts the proved pieces together the same way `render_bytes` does; which bytes `--skip` and `--length` select; and that what the program writes to standard output is what it collected. These are covered by testing against hexyl instead (1,196 fixed and 100,000 random cases, no difference).

## The theorems

### K0: memory safety

Rattle doesn't compile a program until it is proved that every array access stays in bounds, no addition or multiplication overflows, no division is by zero and every type invariant is kept. These obligations were proved for the whole crate, `main.rt` included. The code was written for it: the `Options` type carries the invariant `1 ≤ panels < 2^32`, the `Source` type `start ≤ end ≤ 8192`, and four loop invariants (`rattle/proofs/Invariants.antt`) carry that knowledge through the loops.

### K3: a file can't send the terminal a command

Every byte the program writes goes through the `Output` type in `output.rt`. Its invariant is `Clean bytes`: the output is made of hexyl's five fixed colour codes and of pieces that hold no ASCII control byte (0–31 and 127) but the newline. Only `Output`'s own methods can touch its bytes, so the invariant is proved once, on the type, and each call from `render.rt` is proved to add a safe piece. So with the colour codes taken out, the output holds no control byte but the newline, and a file being displayed can't send the terminal a command. This holds for `run` too, because it writes nothing that didn't go through `Output`.

### K1: the output equals the definition

`render` in `specs/Lib.antt` is an unoptimized, line-by-line readable definition of what hexyl writes for a sequence of bytes: the top border, the full lines (with the state of line folding), the line of remaining bytes or "No content", and the bottom border. For the function `render_bytes` in `render.rt` it is proved that:

> `out.new ≡ out.old ++ specs.render options.color options.border options.position options.characters options.panels options.squeeze position input.now`

**What this covers, and what it doesn't.** `render_bytes` takes the whole input as one slice in memory and calls `push_header`, then `push_full_line` for each full line, then `push_end`. The program doesn't call `render_bytes`. Its `run` function reads the input in 8 KiB pieces and calls the same three functions in its own loop, so that it never holds more than one line. Each of those functions has its own proved contract, and K1 proves that putting them together the way `render_bytes` does gives exactly `render`. That `run`'s loop puts them together the same way is not proved: it is checked only by testing against hexyl. Rattle can state such a claim about a program's reads and writes (its own `cat` example proves that what it writes is what it read), and proving it for `run` is the next piece of work in this repository.

The examples in `rattle/proofs/Examples.antt` check that the definition really describes hexyl: 7 were worked out by hand, and for 6 the right-hand side is hexyl's actual output for the same options and bytes. The build checks them by computing both sides.

### K2: no byte is lost

`specs/Lib.antt` defines two readers, `decode` and `decode_squeezed`. They exist only for the proofs; the program has no such command. Both read the text of the output from the left and recover the bytes: they skip borders and the position column by their lengths, read the hex cells and recognise the colour codes.

**K2a**, with folding off (`-v`), for every colour, border, position-column, character-panel, panel-count and starting-position setting:

> `decode color border shown characters panels position (render color border shown characters panels false position input) ≡ input`

**K2b**, with folding on and the position column shown, for positions and input lengths below 2^64:

> `decode_squeezed color border characters panels position (render color border true characters panels true position input) ≡ input`

`decode_squeezed` works out how many bytes a `*` line stands for from the position on the next line. Positions wrap at 2^64, so the difference is taken modulo 2^64. With the position column hidden and folding on, the output doesn't carry this information: hexyl gives the same output for 16 and for 24 zero bytes. That case is therefore outside the theorem; experiment S5 in [experiments.md](experiments.md) shows it.

`Examples.antt` also holds 7 round-trip examples for `decode` and 7 for `decode_squeezed`, including empty input, a position past 2^32, control bytes, a fold that ends inside a line, and a position that wraps at 2^64.

These theorems are about `render`, so they apply to the program's output exactly as far as K1 does.

## Not proved

- **The reading and writing layer.** That `run` reads the file or standard input, that `--skip` and `--length` select the right bytes, that its loop puts the proved functions together like `render_bytes`, and that what reaches standard output equals `render` of the selected bytes. The `File` that `run` opens is allowed to do anything (`rattle/proofs/Invariants.antt`, `run`), so the proofs say nothing about the reads and writes. This layer is tested instead: 101,196 cases, byte for byte the same as hexyl, in [comparison.md](comparison.md).
- **Parsing the command line, and error messages.**
- **The Rattle compiler itself.** The proofs are about the intermediate form that the compiler's front end produces; the front end and the rest of the compiler are trusted.

## No axioms

No proof uses an axiom. Rattle's `axioms` attribute lists the axioms a crate's specs and proofs may use, and a check that meets any other axiom fails. `rattle/BUILD.bazel` has no such attribute. To show that this is really enforced, `prove.yml` adds, after a successful build, a proof that uses `Prim.Axiom.lem` (excluded middle) and requires the build to refuse it. Rattle refused it with the message ``error: this rests on the axiom `Prim.Axiom.lem` ``; the record of that check is `results/proofs/axiom-check-run51344376383.log`.

## What the proofs cost

All the proofs were written by Claude, through Claude Duet, with no help from the repository's owner. The cost is the difference between the Claude Duet usage figures read at the start and end of each theorem. Those figures are rounded to the dollar, and other Claude Duet work may have run at the same hours, so the numbers are approximate. The readings are in `results/proof-cost.csv`.

| Theorem | Approximate cost | Proved builds | What took the most work |
|---|---|---|---|
| K0 | 2 USD | 4 | Loops don't carry the type invariant of the structure they change on their own |
| K3 | 3 USD | 3 | The name and form of the invariant type Rattle generates aren't documented |
| K1 | 11 USD | 13 | A definition by fuel doesn't unfold by itself at a loop step; nested branches |
| K2a | 5 USD | 3 | Nothing in particular; long chains of equalities were generated by a script |
| K2b | 8 USD | 5 | Only the language's rules: name visibility and unfolding definitions |
| **Total** | **about 29 USD** | **28** | |

Setting up the proved build (the Bazel workflow and its cache) took about 4 USD more. The whole project, from building the compiler to the bug-injection experiments, came to about 86 USD; [results/project-cost.csv](../results/project-cost.csv) breaks that down.

To make sure the proof files are really checked, mistakes were added on purpose twice, and the build stopped exactly there both times: a wrong example in K1 (`hex 171 ≡ [97, 99]`), and a false lemma each in K2a and K2b. Both were reverted.

## Line counts

Blank lines and comments are not counted. The counts come from `bench/count_lines.py`, whose output is in `results/line-counts.txt`.

| | Lines |
|---|---|
| Code (`rattle/src/`, without contracts) | 997 |
| Contracts (`requires`, `ensures`, type invariants) | 107 |
| Definitions (`rattle/specs/Lib.antt`) | 289 |
| Proofs and examples (`rattle/proofs/`) | 1,220 |

The largest proof is K2b's `Squeezed.antt` (641 lines), then K2a's `Decode.antt` (308 lines). Most of the long chains of equalities were generated by small Python scripts.
