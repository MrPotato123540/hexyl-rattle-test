# hexyl-rattle-test

This is an independent experiment; it is not affiliated with or endorsed by hexyl or Anthropic.

This repository measures what it costs to rewrite a selected part of [hexyl](https://github.com/sharkdp/hexyl), the popular hex viewer, in [Rattle](https://github.com/anthropics/rattle), Anthropic's research-preview language for verified programs, and to prove it correct. The question we want to answer is this: how many dollars does it take to turn a popular, real-world tool into a verified one, and what do you get in return?

## Thanks to hexyl

Everything in this project rests on hexyl. Our measure of correctness is that the Rattle version's output is byte-for-byte identical to the output of hexyl `v0.17.0`, and every comparison uses the original, unmodified hexyl as its reference. We thank David Peter, who wrote hexyl, and everyone who has contributed to it, for sharing such a carefully built and well-documented tool as open source. Because the Rattle version will be written by reading hexyl's code, hexyl's license texts are kept in `THIRD_PARTY_LICENSES.md`.

## Use of AI

The code, contracts and proofs in this repository are written with Claude Duet. Claude is a contributor to this project: from December 22, 2026 its commits are authored as Claude, and the project owner reviews and merges them. Measuring what that costs is part of the subject of this project.

## Status

All five phases are complete; the results are in [REPORT.md](REPORT.md) (in Turkish). The Rattle version in [`rattle/src`](rattle/src) gives byte-for-byte the same output as hexyl `v0.17.0` on 1,196 fixed and 100,000 random cases. Five theorems are proved with no axioms: memory safety (K0), no terminal control byte from the file reaches the output (K3), the core's output equals a readable specification (K1), and no byte is lost, without squeezing (K2a) and with squeezing while the position column is shown (K2b). The I/O layer is not proved; it is tested. The proofs took about 29 dollars of Claude Duet credit and 28 proved builds, with no help from the project owner. In the experiments of phase 5, the proofs stopped 12 of 13 deliberately broken versions; the one that got through changed the unproved I/O layer, and two weakened contracts still built green. See [PROOF_LOG.md](PROOF_LOG.md), [COST.csv](COST.csv) and [FINDINGS.md](FINDINGS.md).

## License

The new code in this repository is licensed, like hexyl, under `MIT OR Apache-2.0`: see [LICENSE-MIT](LICENSE-MIT) and [LICENSE-APACHE](LICENSE-APACHE). The copyright line is the generic "hexyl-rattle-test contributors" and covers only the code newly written in this repository. The license texts of hexyl and of the other projects used here are kept separately in `THIRD_PARTY_LICENSES.md`.
