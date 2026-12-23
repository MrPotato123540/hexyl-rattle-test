# How the Rattle compiler was built

Anthropic doesn't publish a built version of Rattle. Every build and proof in this repository used a copy of the compiler built from source in this repository.

- **Source:** `anthropics/rattle`, commit `3237c1496bb7566637d2bacf51c67d8c984d4e56` ("Initial release", 17 December 2026).
- **Where:** `.github/workflows/build-rattle.yml`, on GitHub Actions' free `ubuntu-24.04` runners. Rattle's own bootstrap script takes 4–6 hours on 12 cores; these runners have 4 cores, and a job may run for at most 6 hours. So the workflow splits the bootstrap into stages and lets a run pick up where an earlier one stopped (`tools/bootstrap-resumable.sh`). The workflow and scripts were adapted, under Apache-2.0, from [CS21B043/rattle-bench](https://github.com/CS21B043/rattle-bench); details are in `THIRD_PARTY_LICENSES.md`.
- **Result:** run 51065885581 finished in a single job, in about 5 hours. Rattle's bootstrap builds the compiler with itself twice and requires the two results to be byte-for-byte identical; that held. The SHA-256 of the resulting `rattle` binary is `f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0`, the same value the community published after building the same commit independently. No prebuilt compiler was downloaded.
- **Record:** the build log is `results/compiler/build-run51065885581.log`.

The other workflows take the compiler from that run's output and check its SHA-256 before using it. Actions keeps a run's outputs for at most 90 days; after that, `build-rattle.yml` has to be started again by hand and `COMPILER_RUN` in the other workflows changed to the new run's number.

Rattle's proved build needs Bazel 9.3.1; the workflows use Bazelisk with the version in Rattle's `.bazelversion`.

## Building locally

Rattle needs x86-64 Linux with AVX2, 32 GiB of memory to build, `rustup`, `gcc` and Bash 4.4 or later. With those:

```bash
tools/build-rattle.sh   # fetches Rattle at the pinned commit, builds it from source and packs it under dist/
```

`rattle/MODULE.bazel` expects Rattle's source in a `rattle-src/` folder at the root of this repository. With Rattle checked out there at the pinned commit and the built `rattle` binary placed in `rattle-src/rattle/build/`, run this in this repository's `rattle/` folder:

```bash
bazel build //:hexview   # checks every proof and builds the proved program as bazel-bin/hexview
```

The workflows do exactly this; the steps are in `.github/workflows/prove.yml`.
