# Raw results

Every number in the documents under `docs/` comes from a file here. The number in a file name is the GitHub Actions run it came from.

| Folder or file | What's in it | Used by |
|---|---|---|
| `compare/` | The fixed-suite and random comparison of hexyl and the Rattle version (`compare.yml`); `run-51377374048.log` is version 2 | comparison.md |
| `proofs/` | The proved build with an empty cache (`prove.yml`), and the axiom check; `prove-run51376667212.log` is the first build that proves version 2 | comparison.md, proofs.md |
| `measurements/` | Build times, one-line edits, speed, size and memory (`measurements.yml`) | comparison.md |
| `experiments/` | One log per bug or edit, all summed up in `summary.json` (`experiments.yml`) | experiments.md, findings.md |
| `compiler/` | Building the Rattle compiler from source (`build-rattle.yml`) | building-rattle.md |
| `proof-builds.csv` | The number of proved builds for each theorem and option | proofs.md |
| `line-counts.txt` | Output of `bench/count_lines.py` | comparison.md, proofs.md |
| `v2/` | Version 2: line counts after each part, the H10 and H10w runs, the speed runs, and `options.csv`, the records of the three options added in part C | proofs.md, experiments.md, comparison.md |
| `v2/final/` | The current code, measured again: comparison with the example output, speed, size, memory, build and edit times, the proved build, and every experiment with its `summary.json` | README, comparison.md, experiments.md |
| `v2/final/rare/` | The three rare bugs, R1 to R3: a log per bug and `summary.json` | README, experiments.md |
| `quickstart/` | The two runs of `quickstart.yml` that the README's Quick start times come from | README |
