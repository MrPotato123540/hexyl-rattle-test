# What the Rattle version does

The reference program is hexyl v0.17.0 (tag `v0.17.0`, commit `8eb6d4771ce1ec7af65d06bd335457783b77d557`).

This document defines what the version written from scratch in Rattle does and what it doesn't. There is one measure of correctness: for the same input and the same options, the Rattle version's standard output and exit status must be byte-for-byte identical to hexyl v0.17.0's. Every sample output in this document was taken from hexyl itself. Where the document and hexyl disagree, hexyl is right and the document gets fixed. Where hexyl has a bug, the Rattle version reproduces it, and the bug is recorded in [findings.md](findings.md).

## 1. Supported options

The Rattle version accepts only the following hexyl options. Every spelling hexyl accepts for them is supported: `--skip 5`, `--skip=5`, `-s 5` and `-s5` mean the same. The order of the options doesn't matter.

| Option | Meaning | Values |
|---|---|---|
| `FILE` | The file to read. Without it, or with `-`, standard input is read. | path |
| `--panels N` | The number of 8-byte hex panels on a line. Each line shows 8×N bytes. | integer, 1 or more |
| `--color WHEN` | Coloured output. | `always`, `never` |
| `--border STYLE` | Border style. | `unicode`, `ascii`, `none` |
| `-P`, `--no-position` | Hides the position column. | |
| `--no-characters` | Hides the character panels. | |
| `-p`, `--plain` | Plain output (section 5 below). | |
| `-v`, `--no-squeezing` | Doesn't fold repeated lines. | |
| `-s N`, `--skip N` | Skips the first N bytes of the input. | decimal integer |
| `-n N`, `--length N` | Shows at most N bytes. | decimal integer |
| `-o N`, `--display-offset N` | Adds N to every position shown (section 11). | decimal integer |
| `--character-table T` | The table for the character panels (section 11). | `default`, `ascii` |
| `-g N`, `--group-size N`, `--groupsize N` | The number of bytes in a group of the hex panels (section 11). | `1`, `2`, `4`, `8` |

The test harness always passes `--panels` and `--color` explicitly, so the Rattle version never needs to look at the terminal's width or colour support. The defaults are recorded in section 10 but not tested.

## 2. Not supported

These are outside the Rattle version's scope and are not tested: `--color auto`, `--color force`; `--panels auto`; the character tables `codepage-437`, `codepage-1047` and `braille`; `--block-size`; `--endianness`, `-e`; `-b`/`--base`; `--terminal-width`; `-i`/`--include`; `--completion`; `--color-scheme`; `--help` and `--version`. For `--skip`, `--length` and `--display-offset`, spellings with units (`5kiB`), hexadecimal (`0x10`), negative values (`-5`, `--skip=-5`) and block counts are out of scope too. hexyl accepts them; the Rattle version refuses them with exit status 1.

Invalid arguments are out of scope as well. For those, hexyl prints the clap library's long error messages and exits with status 1 or 2, and the Rattle version is not expected to imitate them. For example, for `--panels 0` hexyl prints `failed to parse --panels arg "0" as unsigned nonzero integer` and exits with 1, and for `-s -5` it prints `unexpected argument '-5' found` and exits with 2. Unreadable files and the `HEXYL_COLOR_*` environment variables are out of scope too.

## 3. The layout of a line

Each output line has an optional position column on the left, N hex panels in the middle and, optionally, N character panels on the right. With a border, a header line sits above them and a footer line below.

```
$ hexyl --panels 2 --color never len017.bin
┌────────┬─────────────────────────┬─────────────────────────┬────────┬────────┐
│00000000│ 64 00 01 48 77 30 0a 80 ┊ 6c 6c 33 0c fe 20 20 09 │d⋄•Hw0_×┊ll3_×  _│
│00000010│ 7f                      ┊                         │•       ┊        │
└────────┴─────────────────────────┴─────────────────────────┴────────┴────────┘
```

**Position column.** The offset of the line's first byte in the input, in lower-case hexadecimal. The value is split into big-endian bytes and leading zero bytes are dropped, keeping at least 4, so the position has at least 8 digits, and 10, 12 or more when needed. The header and footer always draw an 8-character column, so once the position passes 8 digits, only that line shifts ([findings.md](findings.md), B-001):

```
$ hexyl --panels 1 --color never -s 4294967296 sparse.bin   # a sparse file of 4,294,967,300 bytes
┌────────┬─────────────────────────┬────────┐
│0100000000│ 00 00 00 00             │⋄⋄⋄⋄    │
└────────┴─────────────────────────┴────────┘
```

**Hex panel.** Each panel is 25 characters wide: a space, then 8 cells. Each cell is two lower-case hex digits, with a space between cells and one more after the last. Cells left empty because the input ended are filled with two spaces.

**Character panel.** Each panel is 8 characters. Each byte is shown as one character, and empty places are spaces.

**Separators.** A line starts and ends with the outer separator, which also stands between the position column and the first hex panel, and between the last hex panel and the first character panel. Panels of the same kind are separated by the inner separator.

**Header and footer.** With the position column shown, they start with `left corner + 8 horizontal lines + column separator`, otherwise with the `left corner` alone. Then come (N−1) times `25 horizontal lines + column separator` and once `25 horizontal lines`. With character panels shown, a `column separator`, (N−1) times `8 horizontal lines + column separator` and once `8 horizontal lines` follow. The line ends with the `right corner`.

The output doesn't depend on how the input is split into reads.

## 4. Borders

| Element | `unicode` | `ascii` | `none` |
|---|---|---|---|
| Header corners and separator | `┌` `┬` `┐` | `+` `+` `+` | no header |
| Footer corners and separator | `└` `┴` `┘` | `+` `+` `+` | no footer |
| Horizontal line | `─` | `-` | |
| Outer separator | `│` | `\|` | space |
| Inner separator | `┊` | `\|` | space |

```
$ hexyl --panels 2 --color never --border ascii len009.bin
+--------+-------------------------+-------------------------+--------+--------+
|00000000| 64 00 01 48 77 30 0a 80 | 6c                      |d⋄•Hw0_×|l       |
+--------+-------------------------+-------------------------+--------+--------+

$ hexyl --panels 2 --color never --border none len009.bin
 00000000  64 00 01 48 77 30 0a 80   6c                       d⋄•Hw0_× l        
```

With `none`, the trailing spaces are part of the output.

## 5. Hiding panels, and plain output

`-P` removes the position column and `--no-characters` the character panels. The separator of a removed column goes with it, but the outer separator at the start of the line is always written.

```
$ hexyl --panels 2 --color never --no-characters len009.bin
┌────────┬─────────────────────────┬─────────────────────────┐
│00000000│ 64 00 01 48 77 30 0a 80 ┊ 6c                      │
└────────┴─────────────────────────┴─────────────────────────┘

$ hexyl --panels 3 --color never -P len017.bin
┌─────────────────────────┬─────────────────────────┬─────────────────────────┬────────┬────────┬────────┐
│ 64 00 01 48 77 30 0a 80 ┊ 6c 6c 33 0c fe 20 20 09 ┊ 7f                      │d⋄•Hw0_×┊ll3_×  _┊•       │
└─────────────────────────┴─────────────────────────┴─────────────────────────┴────────┴────────┴────────┘
```

`-p` hides both the position column and the character panels. It also makes `never` and `none` the defaults for `--color` and `--border` when those aren't given. When `--color` or `--border` is given explicitly, the explicit value wins. Since the test harness always passes `--color`, coloured output with `-p` is tested too.

```
$ hexyl --panels 2 --color never -p len017.bin
  64 00 01 48 77 30 0a 80   6c 6c 33 0c fe 20 20 09  
  7f                                                 
```

## 6. Byte categories, characters and colours

Every byte falls into one of five categories. The character panel uses hexyl's default character table.

| Category | Bytes | Character | Colour code |
|---|---|---|---|
| NULL | `00` | `⋄` | `\x1b[90m` (bright black) |
| Printable ASCII | `21`–`7e` | the byte itself | `\x1b[36m` (cyan) |
| ASCII whitespace | `20`, `09`, `0a`, `0c`, `0d` | a space for `20`, `_` for the rest | `\x1b[32m` (green) |
| Other ASCII | `01`–`08`, `0b`, `0e`–`1f`, `7f` | `•` | `\x1b[32m` (green) |
| Non-ASCII | `80`–`ff` | `×` | `\x1b[33m` (yellow) |

The position column and the `*` of a folded line are written in `\x1b[90m` as well. The colour reset code is `\x1b[39m`. `0b` (vertical tab) isn't in Rust's `is_ascii_whitespace`, so it counts as "other ASCII".

## 7. When colour codes are written

With colour on, colour codes follow these rules. With colour off, no escape sequence is written at all.

1. With the position column shown, the outer separator is followed by `\x1b[90m`, the position digits and `\x1b[39m`.
2. Even with `-P`, `\x1b[90m` is written after the outer separator, with no digits and no reset code after it.
3. Every hex panel and every character panel starts with no colour written yet. Within a panel, a byte's colour code is written before it when its colour differs from the previous byte's, or when it is the panel's first byte, and not otherwise. "Colour" here means the code itself: ASCII whitespace and other ASCII bytes share the code `\x1b[32m`, so no new code is written when moving between them.
4. Each panel ends with `\x1b[39m`, even when no colour was written in it. In a hex panel this code comes after the padding of empty cells and before the space that closes the panel. In a character panel it comes after the padding.

hexyl's actual bytes (`--panels 1 --color always`, header and footer left out):

```
len009.bin:
'│\x1b[90m00000000\x1b[39m│ \x1b[36m64 \x1b[90m00 \x1b[32m01 \x1b[36m48 77 30 \x1b[32m0a \x1b[33m80\x1b[39m │\x1b[36md\x1b[90m⋄\x1b[32m•\x1b[36mHw0\x1b[32m_\x1b[33m×\x1b[39m│'
'│\x1b[90m00000008\x1b[39m│ \x1b[36m6c                     \x1b[39m │\x1b[36ml       \x1b[39m│'

squeeze_ends_at_eof.bin with -P (first line):
'│\x1b[90m \x1b[90m00 00 00 00 00 00 00 00\x1b[39m │\x1b[90m⋄⋄⋄⋄⋄⋄⋄⋄\x1b[39m│'
```

In the second sample `\x1b[90m` appears twice: once from rule 2, and once because the hex panel writes the colour again under rule 3.

With `-p --color always`, a line still starts with the space that stands for the outer separator, and the position colour is written:

```
' \x1b[90m \x1b[36m64 \x1b[90m00 \x1b[32m01 \x1b[36m48 77 30 \x1b[32m0a \x1b[33m80\x1b[39m   \x1b[36m6c                     \x1b[39m  '
```

## 8. Folding repeated lines

Without `-v`, hexyl folds repeated lines (hexyl calls this squeezing). The rules:

1. Folding applies only to a full line whose bytes all have the same value. Repeated lines holding more than one byte value (such as `ABAB...`) are not folded.
2. The first such line is written normally. If the same line follows straight after, a `*` line is written in its place. Further identical lines are not written at all.
3. A `*` line has `*` and 7 spaces in place of the position, and empty cells in place of the panels.
4. A last, partial line is never folded.
5. If the input ends while lines are being left out, hexyl writes one more line, with the current offset in the position column and empty cells in the panels.
6. With `-P`, the `*` moves into the first cell of the first hex panel: the cell becomes `*` and two spaces instead of a space and two digits. The last line of rule 5 shows `*` in that cell as well.

```
$ hexyl --panels 2 --color never squeeze_ends_midline_other.bin   # 48 zero bytes + "ABCDE"
┌────────┬─────────────────────────┬─────────────────────────┬────────┬────────┐
│00000000│ 00 00 00 00 00 00 00 00 ┊ 00 00 00 00 00 00 00 00 │⋄⋄⋄⋄⋄⋄⋄⋄┊⋄⋄⋄⋄⋄⋄⋄⋄│
│*       │                         ┊                         │        ┊        │
│00000030│ 41 42 43 44 45          ┊                         │ABCDE   ┊        │
└────────┴─────────────────────────┴─────────────────────────┴────────┴────────┘

$ hexyl --panels 2 --color never squeeze_ends_at_eof.bin   # 64 zero bytes
┌────────┬─────────────────────────┬─────────────────────────┬────────┬────────┐
│00000000│ 00 00 00 00 00 00 00 00 ┊ 00 00 00 00 00 00 00 00 │⋄⋄⋄⋄⋄⋄⋄⋄┊⋄⋄⋄⋄⋄⋄⋄⋄│
│*       │                         ┊                         │        ┊        │
│00000040│                         ┊                         │        ┊        │
└────────┴─────────────────────────┴─────────────────────────┴────────┴────────┘

$ hexyl --panels 2 --color never -P squeeze_ends_at_eof.bin
┌─────────────────────────┬─────────────────────────┬────────┬────────┐
│ 00 00 00 00 00 00 00 00 ┊ 00 00 00 00 00 00 00 00 │⋄⋄⋄⋄⋄⋄⋄⋄┊⋄⋄⋄⋄⋄⋄⋄⋄│
│*                        ┊                         │        ┊        │
│*                        ┊                         │        ┊        │
└─────────────────────────┴─────────────────────────┴────────┴────────┘

$ hexyl --panels 2 --color never squeeze_ends_midline_same.bin   # 53 zero bytes
┌────────┬─────────────────────────┬─────────────────────────┬────────┬────────┐
│00000000│ 00 00 00 00 00 00 00 00 ┊ 00 00 00 00 00 00 00 00 │⋄⋄⋄⋄⋄⋄⋄⋄┊⋄⋄⋄⋄⋄⋄⋄⋄│
│*       │                         ┊                         │        ┊        │
│00000030│ 00 00 00 00 00          ┊                         │⋄⋄⋄⋄⋄   ┊        │
└────────┴─────────────────────────┴─────────────────────────┴────────┴────────┘
```

With colour on, the bytes of a `*` line are (`--panels 1`):

```
'│\x1b[90m*\x1b[39m       │                        \x1b[39m │        \x1b[39m│'      (position column shown)
'│\x1b[90m\x1b[90m*\x1b[39m                       \x1b[39m │        \x1b[39m│'      (with -P)
```

## 9. Empty input: "No content"

When there is no byte to show (an empty file, `--length 0`, or `--skip` past the end), hexyl writes the header and footer as usual, with a single "No content" line between them. This line has a known hexyl quirk: the `│` character is hard-coded whatever the border style, and the widths don't follow the number of panels.

The line is built like this: with the position column shown, `│` and 8 spaces; then `│`, the text ` No content` padded to 24 characters, `│`, 25 spaces and `│`; with character panels shown, also 8 spaces, `│`, 8 spaces and `│`. Even with colour on, this line has no escape sequence.

```
$ hexyl --panels 2 --color never empty.bin
┌────────┬─────────────────────────┬─────────────────────────┬────────┬────────┐
│        │ No content              │                         │        │        │
└────────┴─────────────────────────┴─────────────────────────┴────────┴────────┘

$ hexyl --panels 2 --color never --border ascii empty.bin
+--------+-------------------------+-------------------------+--------+--------+
│        │ No content              │                         │        │        │
+--------+-------------------------+-------------------------+--------+--------+

$ hexyl --panels 5 --color never --border ascii -P --no-characters empty.bin
+-------------------------+-------------------------+-------------------------+-------------------------+-------------------------+
│ No content              │                         │
+-------------------------+-------------------------+-------------------------+-------------------------+-------------------------+

$ hexyl --panels 2 --color never -p empty.bin
│ No content              │                         │
```

## 10. `--skip`, `--length` and the defaults

`--length N` limits the input to at most N bytes. `--skip N` skips the first N bytes of the input, and the position column starts at the number of bytes skipped:

```
$ hexyl --panels 2 --color never -s 3 -n 5 len033.bin
┌────────┬─────────────────────────┬─────────────────────────┬────────┬────────┐
│00000003│ 48 77 30 0a 80          ┊                         │Hw0_×   ┊        │
└────────┴─────────────────────────┴─────────────────────────┴────────┴────────┘
```

For a file, hexyl implements `--skip` by seeking; for standard input it reads the bytes and drops them. The difference could only show when the skip is longer than the input, but then there is no byte left to show, so both paths write the "No content" line and the outputs are the same. `-s 30 len033.bin` gives the same output starting at `0000001e` from a file and from standard input, and `-s 40` gives "No content" in both.

The defaults, for the record although the harness doesn't use them: colour `always` unless `NO_COLOR` is set, border `unicode`, and at most 2 panels depending on the terminal's width, or 2 when standard output isn't a terminal.

## 11. `--display-offset`, `--character-table ascii` and `--group-size`

Version 2 added these three options, one at a time.

`--display-offset N` adds N to the positions in the position column. hexyl adds it to the number of bytes skipped, so with `-s 3 -o 16` the first line is at `00000013`. The sum is taken as a 64-bit number; both values are below 2^63 here, so it never wraps.

```
$ hexyl --panels 2 --color never -o 16 -n 5 len033.bin
┌────────┬─────────────────────────┬─────────────────────────┬────────┬────────┐
│00000010│ 64 00 01 48 77          ┊                         │d⋄•Hw   ┊        │
└────────┴─────────────────────────┴─────────────────────────┴────────┴────────┘
```

`--character-table ascii` shows printable ASCII and the space as themselves and every other byte as `.`. The colours stay the same as with the default table. `--character-table default` is the default table of section 6.

```
$ hexyl --panels 2 --color never -n 20 --character-table ascii len033.bin
┌────────┬─────────────────────────┬─────────────────────────┬────────┬────────┐
│00000000│ 64 00 01 48 77 30 0a 80 ┊ 6c 6c 33 0c fe 20 20 09 │d..Hw0..┊ll3..  .│
│00000010│ 7f 6c 72 32             ┊                         │lr2    ┊        │
└────────┴─────────────────────────┴─────────────────────────┴────────┴────────┘
```

`--group-size N` writes the hex cells in groups of N bytes, with a space before each group and none between the bytes of a group. An empty cell is two spaces, plus one more at the start of a group. So a hex panel is 1 + (2N + 1) × (8 / N) characters wide: 25 for groups of 1, 21 for 2, 19 for 4 and 18 for 8. The borders and the "No content" line (section 9) follow that width. The bytes keep their order, since `--endianness` is out of scope.

```
$ hexyl --panels 2 --color never -n 20 -g 4 len033.bin
┌────────┬───────────────────┬───────────────────┬────────┬────────┐
│00000000│ 64000148 77300a80 ┊ 6c6c330c fe202009 │d⋄•Hw0_×┊ll3_×  _│
│00000010│ 7f6c7232          ┊                   │lr2    ┊        │
└────────┴───────────────────┴───────────────────┴────────┴────────┘
```

The fixed suite of section 12 is the same as before these options were added, so it still has 1,196 cases; the random comparison adds the three options at random.

## 12. The test harness

`bench/compare.py` runs the comparison, and the Rattle version has to pass both of these.

- **Fixed suite (`suite`):** the 26 inputs made by `bench/gen_inputs.py` (`tests/inputs/`), run with 23 option sets, from a file and from standard input: 1,196 cases.
- **Random comparison (`fuzz`):** random pairs of input and options from a fixed seed. The options always include `--panels` (1, 2, 3, 4, 5, 8) and `--color` (`always`, `never`); the border, `-P`, `--no-characters`, `-p`, `-v`, `--skip`, `--length`, `--display-offset` (up to 2^63 − 1), `--character-table` and `--group-size` are added at random, with shuffled spellings and order, and the input comes from a file or from standard input.

Every run clears `NO_COLOR` and `HEXYL_COLOR_*` from the environment and sets `LC_ALL=C`. Standard output and exit status are compared.

The harness is first checked against hexyl itself: every run of `.github/workflows/compare.yml` also compares hexyl with hexyl, and both sets must show no difference. The latest results are in [comparison.md](comparison.md).
