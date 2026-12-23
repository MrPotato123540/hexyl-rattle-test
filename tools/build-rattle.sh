#!/usr/bin/env bash
# Adapted from CS21B043/rattle-bench (https://github.com/CS21B043/rattle-bench), commit
# 54d74d4a19c02ba7ba883cd7fc4675bee33080e6, which is under the Apache License 2.0.
# Modified for hexyl-rattle-test: see THIRD_PARTY_LICENSES.md.
# Changes: compares the result with the SHA-256 that the community published, writes it to BUILD-INFO.txt.
# Builds Anthropic's Rattle compiler from source, at a pinned commit, on x86-64 Linux,
# and packages the result with a record of how it was built.
#
#   tools/build-rattle.sh            # clone, bootstrap, package into dist/
#
# Running it again with the same SRC goes on from the last finished stage (see bootstrap-resumable.sh).
#
# Upstream's requirements: x86-64 Linux with AVX2, 32 GiB of memory, rustup, gcc, Bash 4.4+,
# GNU coreutils 8.31+. The bootstrap takes four to six hours on 12 cores.

set -euo pipefail

RATTLE_REPO=${RATTLE_REPO:-https://github.com/anthropics/rattle.git}
RATTLE_COMMIT=${RATTLE_COMMIT:-3237c1496bb7566637d2bacf51c67d8c984d4e56}
SRC=${SRC:-$HOME/rattle-src}
OUT=${OUT:-$(cd "$(dirname "$0")/.." && pwd)/dist}

stamp() { date -u +%Y-%m-%dT%H:%M:%SZ; }
say() { echo "[$(stamp)] $*"; }

grep -qw avx2 /proc/cpuinfo || { echo "This machine has no AVX2, which Rattle needs." >&2; exit 1; }
mem_gib=$(awk '/^MemTotal/ { print int($2 / 1048576) }' /proc/meminfo)
[ "$mem_gib" -ge 30 ] || echo "Warning: ${mem_gib} GiB of memory; upstream asks for 32 GiB." >&2

say "Installing system packages"
sudo apt-get update -qq
sudo apt-get install -y -qq build-essential musl-tools zstd curl git >/dev/null

if ! command -v rustup >/dev/null; then
  say "Installing rustup"
  curl -sSf https://sh.rustup.rs | sh -s -- -y --profile minimal --default-toolchain none
fi
# shellcheck disable=SC1091
source "$HOME/.cargo/env"

say "Fetching rattle at $RATTLE_COMMIT"
if [ ! -d "$SRC/.git" ]; then
  git init -q "$SRC"
  git -C "$SRC" remote add origin "$RATTLE_REPO"
fi
git -C "$SRC" fetch -q --depth 1 origin "$RATTLE_COMMIT"
git -C "$SRC" checkout -q --detach FETCH_HEAD

(cd "$SRC/antt" && rustup target add x86_64-unknown-linux-musl)

say "Bootstrapping (this is the long part)"
here=$(cd "$(dirname "$0")" && pwd)
minutes_file=$SRC/rattle/build/.minutes
start=$(date +%s)
status=0
# TIME_LIMIT (for example 320m) stops the bootstrap in time for a CI job to save its progress.
if [ -n "${TIME_LIMIT:-}" ]; then
  timeout --kill-after=2m "$TIME_LIMIT" "$here/bootstrap-resumable.sh" "$SRC/rattle" || status=$?
else
  "$here/bootstrap-resumable.sh" "$SRC/rattle" || status=$?
fi
mkdir -p "$SRC/rattle/build"
echo $(( $(cat "$minutes_file" 2>/dev/null || echo 0) + ($(date +%s) - start) / 60 )) > "$minutes_file"
[ "$status" = 0 ] || { say "Bootstrap stopped (status $status) after $(cat "$minutes_file") minutes in all; run again to go on"; exit "$status"; }
say "Bootstrap finished after $(cat "$minutes_file") minutes in all"

say "Packaging"
short=${RATTLE_COMMIT:0:9}
name=rattle-$short-x86_64-linux
mkdir -p "$OUT/$name"
install -m 755 "$SRC/rattle/build/rattle" "$OUT/$name/rattle"
cp "$SRC/LICENSE" "$SRC/NOTICE" "$OUT/$name/"
# Every license and notice file upstream, at its path there: NOTICE names several (musl, Intel XED, ...).
(cd "$SRC" && git ls-files | grep -E '(^|/)(NOTICE[^/]*|LICENSE[^/]*|COPYING[^/]*)$' | tar -cf - -T -) \
  | (mkdir -p "$OUT/$name/notices" && tar -xf - -C "$OUT/$name/notices")
{
  echo "rattle commit:   $RATTLE_COMMIT"
  echo "built:           $(stamp)"
  echo "bootstrap time:  $(cat "$minutes_file") minutes${RUNS:+, over $RUNS runs}"
  echo "cpu:             $(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2- | xargs)"
  echo "cores:           $(nproc)"
  echo "memory:          ${mem_gib} GiB"
  echo "kernel:          $(uname -sr)"
  echo "rustc (antt):    $(cd "$SRC/antt" && rustc --version)"
  echo "stage 4 = stage 5: yes (bootstrap.sh fails otherwise)"
} > "$OUT/$name/BUILD-INFO.txt"
(cd "$OUT/$name" && sha256sum rattle > SHA256SUMS)
# The hash that CS21B043/rattle-bench and others published for commit 3237c1496. Nothing is
# downloaded: this only says whether our own build came out the same, byte for byte.
community=f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0
ours=$(cut -d' ' -f1 "$OUT/$name/SHA256SUMS")
if [ "$ours" = "$community" ]; then same=yes; else same=no; fi
echo "same as community hash: $same ($community)" >> "$OUT/$name/BUILD-INFO.txt"
echo "RESULT sha256=$ours community_match=$same"
tar -C "$OUT" -cf - "$name" | zstd -19 -T0 -q -o "$OUT/$name.tar.zst"
(cd "$OUT" && sha256sum "$name.tar.zst" > "$name.tar.zst.sha256")
say "Done: $OUT/$name.tar.zst"
cat "$OUT/$name/BUILD-INFO.txt" "$OUT/$name/SHA256SUMS"
