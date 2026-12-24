# What is proved

The Rattle version's code is in `rattle/src/`, the readable definitions in `rattle/specs/Lib.antt` and the proofs in `rattle/proofs/`. `bazel build //:hexview` doesn't link the program until every proof checks, and `.github/workflows/prove.yml` runs it on every change.

The program has three files. `render.rt` turns lines of input into hexyl's text and does no reading or writing. `output.rt` collects the bytes to be written. `main.rt` reads the arguments, opens the file, reads the input into a buffer of whole lines (about 8 KiB), hands each full buffer to `render.rt` and writes the result.

This page describes version 2. Version 1, tagged at commit `9a3e154`, proved K0 to K3 but left the reading and writing layer unproved; K4 below closes that gap.

## In short

| | What it says | Where it holds |
|---|---|---|
| K0 | No out-of-bounds access, no overflow, no division by zero, type invariants kept | Every function in the program, `main.rt` included |
| K3 | Apart from hexyl's colour codes, no control byte but the newline is ever written | Everything the program writes |
| K1 | The text equals a readable definition of hexyl's format | `render_bytes`, and through K4 the whole program |
| K4 | What the program writes to standard output is that definition applied to the bytes that `--skip` and `--length` select from what it read | `run`, the function the program actually runs, under the system-call model described below |
| K2a, K2b | The input can be read back from that text | The definition, so whatever K1 and K4 cover |

K4 rests on Rattle's model of the `open`, `read` and `write` system calls, set out under [What K4 assumes](#what-k4-assumes-about-the-system). Parsing the command line is still not proved; it is covered by testing against hexyl (1,196 fixed and 100,000 random cases, no difference).

## The theorems

### K0: memory safety

Rattle doesn't compile a program until it is proved that every array access stays in bounds, no addition or multiplication overflows, no division is by zero and every type invariant is kept. These obligations were proved for the whole crate, `main.rt` included. The code was written for it: the `Options` type carries the invariant `1 ≤ panels < 2^32`, and the loop invariants in `rattle/proofs/Invariants.antt` carry what the loops need, such as the size of the read buffer.

### K3: a file can't send the terminal a command

Every byte the program writes goes through the `Output` type in `output.rt`. Its invariant is `Clean bytes`: the output is made of hexyl's five fixed colour codes and of pieces that hold no ASCII control byte (0–31 and 127) but the newline. Only `Output`'s own methods can touch its bytes, so the invariant is proved once, on the type, and each call from `render.rt` is proved to add a safe piece. So with the colour codes taken out, the output holds no control byte but the newline, and a file being displayed can't send the terminal a command. This holds for `run` too, because it writes nothing that didn't go through `Output`.

### K1: the output equals the definition

`render` in `specs/Lib.antt` is an unoptimized, line-by-line readable definition of what hexyl writes for a sequence of bytes: the top border, the full lines (with the state of line folding), the line of remaining bytes or "No content", and the bottom border. For the function `render_bytes` in `render.rt` it is proved that:

> `out.new ≡ out.old ++ specs.render options.color options.border options.group options.ascii_table options.position options.characters options.panels options.squeeze position input.now`

**What this covers.** `render_bytes` takes the whole input as one slice in memory and calls `push_header`, then `push_full_line` for each full line, then `push_end`. The program reads its input in pieces instead, and calls the same functions in its own loop; K4 proves that this loop, too, gives exactly `render`.

The examples in `rattle/proofs/Examples.antt` check that the definition really describes hexyl: 7 were worked out by hand, and for 6 the right-hand side is hexyl's actual output for the same options and bytes. The build checks them by computing both sides.

### K4: what the program writes

`run` in `main.rt` is the function `main` calls once the arguments are parsed. Its contract, in `rattle/src/main.rt`, is:

> `result ≡ 0 → specs.Shown request.file (specs.color_for request.color request.plain) … (specs.count_for request.skip) (specs.is_given request.length) (specs.count_for request.length) io.new`

`io.new` is the list of system calls the program made, each with what it sent and what it got back. `Shown`, in `rattle/specs/Lib.antt`, says that if the program exits with status 0, then:

1. **Where the bytes come from.** It read standard input (no file, or `-`), or its very first system call was an `open` of the named path, and the descriptor that call returned is the one it read.
2. **Which calls it made.** At most that one `open`, then only `read` calls on that descriptor and `write` calls to standard output. This part is also proved whatever the exit status: it is the `always` clause of `main`, which the proof has to establish after every system call the program makes, including the calls inside the standard library.
3. **What it wrote.** The bytes written to standard output, in order, equal `render` (K1's definition), starting at the position `--skip` plus `--display-offset`, of `selected skip limited count input`, where `input` is everything the `read` calls returned, in order, and `selected` drops the first `skip` bytes and, with `--length`, keeps at most `count` of the rest. The options are the ones the command line asked for: `OptionsOf` in `rattle/specs/Lib.antt` says how `-p`, the colour, border and column options, the character table and the group size turn into `render`'s arguments.
4. **Why it stopped reading.** Either the last `read` gave no bytes (end of input, or a failed read) and none came after it, or `--length` was given and at least `skip + count` bytes had been read.

The proof follows the program's two loops. While skipping, the loop invariant says how many bytes are left to drop. In the main loop, the invariant `Showing` says that the bytes read so far after the skipped ones are `done ++ waiting`, where `waiting` is the start of the buffer and `done` has gone to `push_lines`, and that what has been written, then what waits in `Output`, then the lines that the rest of the input will make, equals `render` of the whole input (`Rendered` in `rattle/specs/Lib.antt`). Each `read` and each `write` keeps that true. The lemmas are in `rattle/proofs/Io.antt` and the answers to the compiler's goals at the end of `rattle/proofs/Lib.antt`.

### What K4 assumes about the system

K4 is a statement about the log of system calls, as Rattle's standard library describes them. It holds if these descriptions are right:

- **`read(fd, buffer)`** (`io::read` in Rattle's standard library) makes one `read` system call. If it returns `n ≥ 0`, then `n` is at most the buffer's length and the first `n` bytes of the buffer are the bytes of that call. A negative answer is an error number, and K4 counts the call as giving no bytes. The program treats such a call like the end of the input: it stops reading, shows what it has and exits with status 0. hexyl ignores a failed read and reads again (`if let Ok(n) = buf.read(…)` in `print_all` in its `src/lib.rs`), so the two programs can differ there. Version 1 already behaved this way; K4 makes it visible, because a failed read satisfies "the last read gave no bytes". No test reaches this case.
- **`write_all(1, bytes)`** makes `write` calls until all the bytes are accepted. Each call's answer says how many of the bytes it took, and the bytes that standard output receives are those, in order. If a call fails or takes nothing, `write_all` gives up and the program exits with status 1, and K4 claims nothing.
- **`open(path, flags, mode)`** (`os::linux::open`) makes one `open` system call with the path followed by a zero byte. The program opens with `O_RDONLY | O_NOCTTY | O_CLOEXEC`, the flags that Rattle's own `File::open` uses; the library's table of allowed calls (`may_pass`) refuses `open` with no flags.
- **The meaning of the log.** K4 says that the program wrote `render` of what the `read` calls returned. That those bytes are the file's contents, and that what the `write` calls accepted reaches the terminal unchanged, is up to the operating system. Rattle's standard library records each call's request and answer; it doesn't model the file system.
- **The trusted parts.** The Rattle compiler, the contracts of the standard library's system-call wrappers, and the Linux kernel. K4 doesn't make these more trustworthy; it moves the trust from the program's reading loop to them.

### Comparing eight bytes at a time

Version 2, part B, rewrote `is_filled_with`, the check for a line that repeats one byte, to compare eight bytes at a time as one 64-bit word, as hexyl does. Its contract didn't change: `result ≡ specs.filled_with bytes.now value`. So nothing that uses it had to be proved again, and K0 to K4 still hold. The new proof (`rattle/proofs/Words.antt`, 52 lines, and two answers in `Lib.antt`) rests on the standard library's contract for `u64::from_ne_bytes`: the word's eight little-endian bytes are the eight bytes it was made from. So two words are equal exactly when their bytes are. It took 3 proved builds.

### Three more options

Version 2, part C, added `--display-offset`, `--character-table ascii` and `--group-size`, one at a time, each with the same checks: the proofs, and the comparison with hexyl on the 1,196 fixed cases and 100,000 random ones, with no difference. None of the theorems was weakened. Each option became one more argument of `render` and of the definitions under it, so every lemma that mentions them had to carry it; a script added those arguments, and the proofs that needed more were changed by hand.

- **`--display-offset`** only moves the starting position, which `render` already took. `Shown`, `ShownOn` and the loop invariant `Showing` got the position as a separate argument from the number of bytes skipped, and `run`'s proof shows that the position is the sum of the two. 3 proved builds.
- **`--character-table ascii`** changes one definition, `char_of`, which now takes the table. 44 lemmas carry the new argument; none of them looks at the characters, so none needed more than that. 2 proved builds.
- **`--group-size`** changes the hex cells, which K2 reads back: only the first cell of a group has a space before it. `hex_cell` takes whether the cell starts a group (`leads group index`), and the reader `decode` uses the same test to know where each cell starts. Three lemmas about reading one cell back are now proved for both kinds of cell. The panel width, which the borders and the "No content" line use, became `panel_width group`. 3 proved builds.

`results/v2/options.csv` has each option's line counts, the lines of proof it changed and its proof and comparison runs.

### K2: no byte is lost

`specs/Lib.antt` defines two readers, `decode` and `decode_squeezed`. They exist only for the proofs; the program has no such command. Both read the text of the output from the left and recover the bytes: they skip borders and the position column by their lengths, read the hex cells and recognise the colour codes.

**K2a**, with folding off (`-v`), for every colour, border, group size, character table, position-column, character-panel, panel-count and starting-position setting:

> `decode color border group ascii_table shown characters panels position (render color border group ascii_table shown characters panels false position input) ≡ input`

**K2b**, with folding on and the position column shown, for positions and input lengths below 2^64:

> `decode_squeezed color border group ascii_table characters panels position (render color border group ascii_table true characters panels true position input) ≡ input`

`decode_squeezed` works out how many bytes a `*` line stands for from the position on the next line. Positions wrap at 2^64, so the difference is taken modulo 2^64. With the position column hidden and folding on, the output doesn't carry this information: hexyl gives the same output for 16 and for 24 zero bytes. That case is therefore outside the theorem; experiment S5 in [experiments.md](experiments.md) shows it.

`Examples.antt` also holds 7 round-trip examples for `decode` and 7 for `decode_squeezed`, including empty input, a position past 2^32, control bytes, a fold that ends inside a line, and a position that wraps at 2^64.

These theorems are about `render`, so through K4 they apply to what the program writes.

## Not proved

- **The system calls themselves.** K4 rests on the standard library's description of `open`, `read` and `write`; see [What K4 assumes](#what-k4-assumes-about-the-system).
- **Read errors.** A failed read ends the input silently, as in version 1; hexyl ignores it and reads again.
- **Parsing the command line, and error messages.**
- **The Rattle compiler itself.** The proofs are about the intermediate form that the compiler's front end produces; the front end and the rest of the compiler are trusted.

## No axioms

No proof uses an axiom. Rattle's `axioms` attribute lists the axioms a crate's specs and proofs may use, and a check that meets any other axiom fails. `rattle/BUILD.bazel` has no such attribute. To show that this is really enforced, `prove.yml` adds, after a successful build, a proof that uses `Prim.Axiom.lem` (excluded middle) and requires the build to refuse it. Rattle refused it with the message ``error: this rests on the axiom `Prim.Axiom.lem` ``; the record of that check is `results/proofs/axiom-check-run51344376383.log` for version 1, and the end of `results/proofs/prove-run51376667212.log` for version 2.

## What the proofs cost

All the proofs were written by Claude, through Claude Duet, with no help from the repository's owner. The cost is the difference between the Claude Duet usage figures read at the start and end of each theorem. For version 1 those figures are rounded to the dollar, and other Claude Duet work may have run at the same hours, so the numbers are approximate. The readings are in `results/proof-cost.csv`. K4's figure covers all of version 2's part A: the contract, the proofs, the comparison with hexyl, H10 and H10w, and the write-up; its end reading was taken a while after the work ended. Parts B and C had no reading between them, so they share one figure of 27.10 USD (173.30 to 200.40 USD), which also covers their comparisons, speed runs and write-up; that end reading was taken the morning after the work ended.

| Theorem | Approximate cost | Proved builds | What took the most work |
|---|---|---|---|
| K0 | 2 USD | 4 | Loops don't carry the type invariant of the structure they change on their own |
| K3 | 3 USD | 3 | The name and form of the invariant type Rattle generates aren't documented |
| K1 | 11 USD | 13 | A definition by fuel doesn't unfold by itself at a loop step; nested branches |
| K2a | 5 USD | 3 | Nothing in particular; long chains of equalities were generated by a script |
| K2b | 8 USD | 5 | Only the language's rules: name visibility and unfolding definitions |
| **Total, version 1** | **about 29 USD** | **28** | |
| Word compare (version 2, part B) | 27 USD for parts B and C together | 3 | Only `unfolding replicate`, which the compiler named itself |
| `--display-offset` (version 2, part C) | (in the 27 USD above) | 3 | `run`'s proof needs the position as the sum of `--skip` and `--display-offset` |
| `--character-table ascii` (part C) | (in the 27 USD above) | 2 | Only carrying the new argument through 44 lemmas, which a script did |
| `--group-size` (part C) | (in the 27 USD above) | 3 | Reading back a cell that doesn't start a group; the first cell had to start one without a division |
| K4 (version 2) | 25 USD | 11 | Learning the names the compiler gives each fact in a goal, and three facts the first contract lacked: that the log only grows, the exact name of the `open` call, and flags `open` accepts |

Setting up the proved build (the Bazel workflow and its cache) took about 4 USD more. The whole project, from building the compiler to the bug-injection experiments, came to about 86 USD; [results/project-cost.csv](../results/project-cost.csv) breaks that down.

To make sure the proof files are really checked, mistakes were added on purpose twice, and the build stopped exactly there both times: a wrong example in K1 (`hex 171 ≡ [97, 99]`), and a false lemma each in K2a and K2b. Both were reverted.

## Line counts

Blank lines and comments are not counted. The counts come from `bench/count_lines.py`, whose output is in `results/line-counts.txt` (version 1), `results/v2/line-counts.txt` (version 2, part A), `results/v2/line-counts-b.txt` (part B) and `results/v2/line-counts-c1.txt` to `-c3.txt` (part C, after each option).

| | Version 1 | Version 2, part A | Part B | Part C |
|---|---|---|---|---|
| Code (`rattle/src/`, without contracts) | 997 | 988 | 1,005 | 1,083 |
| Contracts (`requires`, `ensures`, type invariants) | 107 | 143 | 143 | 148 |
| Definitions (`rattle/specs/Lib.antt`) | 289 | 416 | 416 | 424 |
| Proofs and examples (`rattle/proofs/`) | 1,220 | 2,065 | 2,225 | 2,236 |

The largest proof is K2b's `Squeezed.antt` (641 lines). K4 added `Io.antt` (483 lines of lemmas) and 344 lines of answers in `Lib.antt`. In version 1 most of the long chains of equalities were generated by small Python scripts; K4's proofs were written by hand, with the compiler's goal listings as the guide.
