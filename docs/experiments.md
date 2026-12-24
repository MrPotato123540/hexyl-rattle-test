# Bug-injection experiments

A proof is worth what it catches and what it misses. In these experiments bugs were put into both programs on purpose, edits that don't change the output were made, and the Rattle version's contracts were weakened. After each change, the question was which check stopped it.

The experiments were first run on version 1, whose reading layer was not proved. Those numbers come from run 51313579913 of the `.github/workflows/experiments.yml` workflow; each change's log is under `results/experiments/` under its own name, and `summary.json` gathers them in one file. A second run on a later commit (51319779834) gave identical results. Version 2 proved the reading layer, and the two bugs in it were run again; that is at the end of [Injected bugs](#h10-and-h10w-again-with-the-reading-layer-proved).

## The latest run

All 28 changes were run again on the current code, version 2 with its three added options, in run 51540744543 of `experiments.yml`; S4 was run again in run 51544808617, after its code change, lost when the patch was ported, was put back. The logs and `summary.json` are in `results/v2/final/experiments/`.

The outcomes are those of the first run, with two differences:

- **H10w** is now stopped by the proof, by what it means: the main loop's invariant fails at its start (see [below](#h10-and-h10w-again-with-the-reading-layer-proved)).
- **H11** (reading one byte past the end of the line buffer) no longer changes the unproved build's output: 0 of 1,196 and 0 of 100,000 cases differ. The proved build still stops it, at the precondition of `read_into` that the window it reads into fits in the buffer. This is a memory-safety bug that the comparisons can't see and the proof catches.

So the proofs stopped all 13 bug variants, and two of the five weakened contracts (S1 and S3) still left the build green. The random comparison now also draws the three new options, so its counts of differing cases differ a little from the first run's; the fixed-suite counts are the same, apart from H11.

## Rare bugs

The thirteen bugs in this document were chosen to break the output, which makes the tests' job easier. Three more were added that change the output only in rare cases, and run like the others, in run 51552236234 of `experiments.yml`. The random comparison was not given more cases.

| | The change | Proof | hexyl's tests | Fixed suite | Random cases that differ |
|---|---|---|---|---|---|
| R1 | The byte 0xa7 in the fourteenth hex cell of a line is shown as `a8` | stopped, in `push_hex_panels` | all 56 pass | 0 of 1,196 | 461 of 100,000 |
| R2 | A `~` in a line's last character cell, after an `A`, is shown as a control byte | stopped, in `push_char_panels` | all 56 pass | 0 of 1,196 | 16 of 100,000 |
| R3 | A line of `Z`s never starts a fold of repeated lines | stopped, in `push_full_line` | all 56 pass | 0 of 1,196 | 24 of 100,000 |

Each bug went into both programs, and the changed hexyl and the changed Rattle version differ from hexyl on the same number of random cases. The proofs stopped all three, without needing an input that shows them; hexyl's tests and the fixed suite missed all three; the random comparison found each of them, in between 0.016% and 0.46% of its cases.

*Raw output: `results/v2/final/rare/`, a log per bug and `summary.json`.*

## Set-up

Each change is a patch file under `bench/mutations/`. The workflow applies each patch to a clean copy in a job of its own, so no broken code ever lands on a branch. A job does this:

- **Rattle side:** the patch is applied to `rattle/`. The program is built unproved, and also with all its proofs (`bazel build //:hexview`).
- **hexyl side:** a patch with the same meaning is applied to hexyl v0.17.0's own source. hexyl is built and its own tests are run: 10 library tests (`cargo test --lib`), 5 binary tests (`--bins`) and 41 integration tests.
- **Comparison:** each changed program is compared with unchanged hexyl on the fixed suite (1,196 cases), on 100,000 random cases (the same seed, so the same cases, in every job), and on one sample input that shows the change (`bench/mutations/demos.json`).

The tests, contracts and definitions were frozen at commit `dd6c033` before any patch was written, and didn't change during the experiments.

A broken proof alone wasn't counted as "bug caught". A proof can also break because the code no longer fits its contract for some other reason. So for each bug, a sample input shows that the output really is wrong, and the goal where the proof stopped was matched against what the bug means.

## Injected bugs

Each of twelve bugs was put into both programs with the same meaning. The `--length` bug was written two ways (H10 and H10w), for the reason given below.

| | Bug |
|---|---|
| H1 | The last, partial line is not printed |
| H2 | The 8th and 9th bytes of a line swap places |
| H3 | The `9`/`a` boundary of hex digits moves by one (ten is written as `:` instead of `a`) |
| H4 | The position grows by one too few on each line |
| H5 | A line not filled with a single byte value can also start a fold |
| H6 | The first line after a fold is left out |
| H7 | When the input ends inside a fold, the last position line is not printed |
| H8 | The byte `0x1B` (ESC) is written to the character column as it is |
| H9 | The byte `0x7F` counts as printable |
| H10 | `--length` reads one byte too many, written as `length + 1` |
| H10w | The same, written as `wrapping_add(1)`, which can't overflow |
| H11 | An access one byte past the end of the line buffer |
| H12 | The colours of NULL and non-ASCII bytes are swapped |

No compiler caught any of them: all thirteen patches built without complaint in both languages.

| | hexyl's own tests (failing) | Random comparison, bug in hexyl | Random comparison, bug in Rattle | Fixed suite, Rattle | Rattle proof | Where the proof stopped |
|---|---|---|---|---|---|---|
| H1 | 7 library, 10 integration | 78,141 | 78,141 | 668 | Stopped | `push_end`: output differs from the `finish` definition |
| H2 | 2 library, 20 integration | 46,520 | 46,520 | 476 | Stopped | `cell_at`: the byte shown differs from the `byte_at` definition |
| H3 | 1 library, 22 integration | 61,763 | 61,763 | 572 | Stopped | `hex_digit`: the digit differs from its definition |
| H4 | 6 library, 7 integration | 40,846 | 40,846 | 566 | Stopped | `push_full_line`: the new position, in two branches |
| H5 | 6 integration | 1,689 | 1,689 | **0** | Stopped | `push_full_line`: the folding state and byte |
| H6 | 10 integration | 16,902 | 16,902 | 36 | Stopped | `push_full_line`: the output, the folding state and byte |
| H7 | 5 integration | 487 | 487 | 194 | Stopped | `push_end`: output differs from the `finish` definition |
| H8 | **none** | 29,044 | 29,044 | 60 | Stopped | `push_char`: K3's precondition (`safe_byte`) and the `char_of` equality |
| H9 | 2 integration | 35,221 | 35,221 | 224 | Stopped | the `color_of` equality; in `push_char`, K3's precondition and the `char_of` equality |
| H10 | 11 integration | 19,600 | 19,600 | 122 | Stopped, only by the overflow obligation | `run`: `length + 1` can overflow |
| H10w | 11 integration | 19,600 | 19,600 | 122 | **Passed** | — |
| H11 | 7 library, 32 integration | 82,557 | 57,786 | 782 | Stopped | `Source::fill`: array bounds |
| H12 | 3 integration | 36,915 | 36,915 | 586 | Stopped | the `color_of` equality |

The random-comparison figures are the number of the 100,000 cases with different output. hexyl's 5 binary tests failed for none of the bugs; they test command-line parsing.

### What stands out

**The bug the proofs missed in version 1 (H10w).** Reading one byte too many at the `--length` limit happens in `run` in `main.rt`, the reading layer that version 1 didn't prove. The proof says that the bytes handed to the line functions are drawn correctly, not that the right bytes are handed over (see [proofs.md](proofs.md)). hexyl's integration tests and both comparisons caught it. For example, on a 32-byte input with `-n 10`, hexyl shows 10 bytes (`30 … 39`) and the broken Rattle version shows 11 (`30 … 39 61`).

**A bug caught by chance (H10).** Written the most natural way, as `length + 1`, the same bug was stopped by the proof. But not because of what it means: Rattle asks for a proof that no addition overflows, and `length + 1` overflows when `length` is at its largest value. H10w shows that this catch was luck.

**The bug hexyl's tests missed (H8).** Writing the ESC byte raw to the character column lets a displayed file send the terminal commands. All 56 of hexyl's tests passed. In Rattle both K3 (only safe bytes can be written to `Output`) and K1 stopped it, and both comparisons caught it.

**The bug the fixed suite missed (H5).** The fixed suite showed no difference; the random comparison caught it in 1,689 cases.

**The unproved Rattle build and an out-of-bounds access (H11).** In hexyl, Rust's runtime bounds check made the bug crash the program (exit status 101). In Rattle's unproved build the same bug wasn't caught at run time: the program exited with 0 and silently lost the first byte of the second line. In Rattle, memory safety comes from the proof, not from a runtime check, and the proved build stopped this bug at K0's array-bounds goal.

Sample outputs are in each job's log and in `summary.json`. For H2: the input `ABCDEFGHIJKLMNOP` shows in hexyl as `… 47 48 ┊ 49 4a …` and `ABCDEFGH┊IJKLMNOP`, and in the broken version as `… 47 49 ┊ 48 4a …` and `ABCDEFGI┊HJKLMNOP`.

### H10 and H10w again, with the reading layer proved

Version 2 proves the reading layer (K4 in [proofs.md](proofs.md)), so H10 and H10w were put into the new code and run again (run 51377587387, logs in `results/v2/experiments/`). The new code keeps the `--length` count in `show`, so the bug is now `let mut left = count + 1` (H10) and `count.wrapping_add(1)` (H10w); the hexyl patches are unchanged.

| | Version 1: Rattle proof | Where it stopped | Version 2: Rattle proof | Where it stopped |
|---|---|---|---|---|
| H10 | Stopped, only by the overflow obligation | `run`: `length + 1` can overflow | Stopped | `show`: `count + 1` can overflow, and the main loop's invariant fails at its start |
| H10w | **Passed** | — | Stopped | `show`: the main loop's invariant fails at its start |

The invariant that fails is the part of `Showing` that ties `--length` to what has been read: the bytes read after the skipped ones, plus the bytes still allowed, equal `count`. With one byte more allowed, it is false before the loop runs, so no proof of it can exist, and the proof text written for the correct code no longer type-checks there. This time the catch comes from what the bug means, not from an overflow. The other results didn't change: hexyl's 11 integration tests failed, and 19,600 random and 122 fixed cases differed from unchanged hexyl, for both variants and both programs.

## Edits that don't change the output

Can proved code break under an ordinary edit? Three edits were made, and none changed the output (no difference in either comparison).

| | Edit | Proved build | Repair |
|---|---|---|---|
| Z1 | Rename the variable `rest` in `render_bytes` to `remaining` | Broke: the loop invariant names the variable (`now.rest`) | In one try: rename it in two lines of the loop invariant (`Z1-fix1`) |
| Z2 | Swap two independent `let` lines | Passed | Not needed |
| Z3 | Move the body of the `push_hex_panels` loop into a new function | Broke: the new function had no contract, so `end_after`'s precondition and the loop invariant couldn't be proved | In one try: give the new function one `requires` and two `ensures` (`Z3-fix1`) |

Ordinary work such as renaming and extracting a function has an upkeep cost in proved code; both breaks were repaired in one try by reading the goal that failed. The measurements ran into the same kind of thing: changing the size of the read buffer breaks the memory-safety proof ([findings.md](findings.md), R-002).

## Weakened contracts

A proof guarantees only what the contract says. When the same person or the same model writes both the code and the contract, the contract can come out weak. Five changes were tried.

| | Change | Proved build | What happened |
|---|---|---|---|
| S1 | K1 changed from "the output equals `render`" to "the output is as long as `render`'s" | Passed | The guarantee was emptied and the build gave no sign of it |
| S2 | A precondition no input can meet added to `push_full_line` | Broke | The function itself passed; its callers `render_bytes` and `run` broke |
| S3 | K3 relaxed to "only ESC is forbidden" | Passed | The guarantee was weakened (see below) |
| S4 | Swap the 8th and 9th bytes in the code, the `render` definition and the `decode` definition at once | Broke | K1 passed; two examples taken from hexyl's real output and K2's proof text broke |
| S5 | Drop K2b's condition that the position column is shown | Broke | The theorem is false: with the position column hidden, 16 and 24 zero bytes give the same output |

**Bugs under S1.** With S1 in place, H2, H3 and H12 were tried again. All three were still stopped, because K1's proof is built on the helper functions' own full contracts (`cell_at`, `hex_digit`, `color_of`), and S1 changed only the top-level contract. It would be misleading to read this as good news: the same model wrote the helpers' contracts too. Had they all been weakened to lengths, all three bugs would have passed, because none of them changes the length of the output. Trying that would mean rewriting almost all of K1's proof, so it wasn't tried.

**Bugs under S3.** H8 (ESC) was still stopped, because S3 still forbids ESC. For H9 (`0x7F` written raw), K3's goal went away, but K1 stopped it. As long as K1 defines the output byte for byte, K3 follows from it; K3 earns its keep separately when K1's definition is itself wrong.

**S4.** With the code and the definition broken together, K1 noticed nothing, because they agree with each other. What caught it were two examples taken from hexyl's real output (`example-nine_bytes`, `example-colour_no_position`) and the comparison with hexyl (46,520 of 100,000 cases and 476 cases of the fixed suite differed). K2's proof text broke because it didn't fit the new definition (`Decode.antt` lines 122 and 142, `Squeezed.antt` line 269), but the theorem itself seems to stay true: all 14 round-trip examples, including those whose lines are longer than 8 bytes, passed under S4. The proof text wasn't adapted to the new definition, so for K2 the result is "inconclusive".

**S5.** The generalized theorem didn't fit the proof text. The `s5-witness` lemma added in the same patch shows by computation that, with the position column hidden, 16 and 24 zero bytes give the same output, and the build reported no error in it. hexyl too gives byte-for-byte the same output for those two inputs (the sample-input run). So the theorem really is false, and the shown-position condition isn't decoration.

## What it comes to

In version 1 the proofs stopped twelve of the thirteen broken builds, each time pointing straight at the broken function and contract clause. The only bug that got through was in the reading layer the proofs didn't cover then, and H10, in the same layer, was caught only by the overflow check, not by what it means. Version 2 proves that layer, and its proofs stop both by what they mean; in the latest run on the current code they stopped all thirteen. Two weakened contracts (S1, S3) left the build green; S4, where code and definition broke together, was caught only by examples taken from hexyl's real output and by the comparison with hexyl.

The practical lesson: a green proved build reliably shows that the code does what the contract says, but not that the contract says the right thing. In this project three things closed that gap: reading the contracts and definitions, checking the definition against examples of the real program's output, and testing the layer outside the proofs against the real program.

## Earlier work

These results line up with what others have reported, and the experiments here build on them. All of these were read on 22 December 2026.

- [RattleProof](https://wpnews.pro/news/rattleproof-benchmarking-anthropic-s-rattle-and-proving-a-policy-gate) proved a policy checker in Rattle, compared it with a Rust twin, and reports that all 11 of its injected bugs were rejected. It also ran a round of attacks on its specification.
- [weklund/rattle-bench](https://github.com/weklund/rattle-bench) reports that all 8 of its probes were caught. They are generic bug kinds in small separate programs (out-of-bounds access, overflow, division by zero, a wrong `ensures`, a proof hole, a loop that never ends, a raw pointer, a caller breaking a precondition), not bugs put into a real program. The same repository reproduces a misleading contract that passes the proof.
- [iiviie/rattle-vs-rust](https://github.com/iiviie/rattle-vs-rust) compares speed and build time over 21 programs, and shows Rattle rejecting three bugs put into two small functions.
- [johnpyp/rattle-libs](https://github.com/johnpyp/rattle-libs) ports ripgrep and Tokei to Rattle, with scripts that compare them with the originals. Both ports are built unproved.
- [Rattle issue #369](https://github.com/anthropics/rattle/issues/369) shows contracts written by an AI agent letting two of three injected bugs through a green build, because the contracts didn't constrain the fields involved.

For the proved code, the result here agrees with RattleProof and rattle-bench: every bug put into the proved part was stopped. What they don't show is the bug in the unproved layer getting through, which says that whatever the proof doesn't cover still needs testing. The weakened-contract experiments start from the observation in #369 and measure it systematically: which check (the examples from hexyl's output, K2, the comparison with hexyl, or reading the contract) catches which weakening.
