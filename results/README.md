# Raw results

Every number in the documents under `docs/` comes from a file here. The number in a file name is the GitHub Actions run it came from.

| Folder or file | What's in it | Used by |
|---|---|---|
| `compare/` | The fixed-suite and random comparison of hexyl and the Rattle version (`compare.yml`); `run-51377374048.log` is version 2 | comparison.md |
| `proofs/` | The proved build with an empty cache (`prove.yml`), and the axiom check; `prove-run51376667212.log` is the first build that proves version 2 | comparison.md, proofs.md |
| `measurements/` | Build times, one-line edits, speed, size and memory (`measurements.yml`) | comparison.md |
| `experiments/` | One log per bug or edit, all summed up in `summary.json` (`experiments.yml`) | experiments.md, findings.md |
| `compiler/` | Building the Rattle compiler from source (`build-rattle.yml`) | building-rattle.md |
| `proof-cost.csv` | Claude Duet credit and proved builds for each theorem | proofs.md |
| `project-cost.csv` | Claude Duet credit for each part of the project, and the total | proofs.md, README |
| `line-counts.txt` | Output of `bench/count_lines.py` | comparison.md, proofs.md |
| `v2/` | Version 2: line counts after each part, the H10 and H10w runs, the speed runs, and `options.csv`, the records of the three options added in part C | proofs.md, experiments.md, comparison.md |

The cost figures are differences between Claude Duet usage readings, which are rounded to the dollar, taken at the start and end of each part. Other Claude Duet work may have run at the same hours, so they are approximate.
