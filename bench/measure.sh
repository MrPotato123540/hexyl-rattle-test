#!/usr/bin/env bash
# Timings, sizes and memory for hexyl v0.17.0 and the Rattle rewrite. Run by
# .github/workflows/measurements.yml, one part per runner:
#
#   bench/measure.sh builds   clean debug builds, and one-line edits rebuilt without proofs
#   bench/measure.sh proofs   one-line edits rebuilt with every proof checked
#   bench/measure.sh speed    speed on 100 MB files, file size and peak memory
#
# Every timing is hyperfine with one warm-up run and 10 measured runs. Each JSON result is printed
# between "MEASUREMENT <name>" and "END <name>" lines.
set -euo pipefail
ROOT=$(pwd)
OUT="$ROOT/out"; mkdir -p "$OUT" "$ROOT/bin"
HEX="$ROOT/hexyl-src"
LIB="$ROOT/rattle-src/rattle/bazel-bin/library"
RUNS=10

show() { echo "MEASUREMENT $1"; cat "$OUT/$1.json"; echo; echo "END $1"; }
fine() { local name=$1; shift; hyperfine --shell bash --warmup 1 --runs "$RUNS" --export-json "$OUT/$name.json" "$@" >&2; show "$name"; }

# The Rattle rewrite without proofs.
rattle_unproved() {
  "$ROOT/rattle-src/rattle/build/rattle" build --unproved --crate-name hexview --output "$ROOT/bin/rattle-unproved" \
    --library-crates core,os,access,heap,global,alloc,std \
    $(for c in core os access heap global alloc std; do echo $c=$LIB/$c/$c.rti; done) \
    hexview="$ROOT/rattle/src/main.rt",core,std
}
export -f rattle_unproved; export ROOT LIB

case "$1" in
builds)
  # hexyl: the whole clean build, with and without debug info, then hexyl's own crate alone.
  cd "$HEX"
  fine clean-hexyl-debuginfo-on --prepare 'cargo clean' 'cargo build --locked --offline'
  fine clean-hexyl-debuginfo-off --prepare 'cargo clean' 'CARGO_PROFILE_DEV_DEBUG=0 cargo build --locked --offline'
  cargo build --locked --offline -q
  fine clean-hexyl-crate-debuginfo-on --prepare 'cargo clean -p hexyl' 'cargo build --locked --offline'
  CARGO_PROFILE_DEV_DEBUG=0 cargo build --locked --offline -q
  fine clean-hexyl-crate-debuginfo-off --prepare 'cargo clean -p hexyl' 'CARGO_PROFILE_DEV_DEBUG=0 cargo build --locked --offline'
  # Rattle: the standard library's code (an unproved build checks no proof), then the crate.
  cd "$ROOT/rattle-src/rattle"
  fine clean-rattle-library --prepare 'bazel clean' 'bazel build --output_groups=code //library/{core,os,access,heap,global,alloc,std}'
  cd "$ROOT"
  fine clean-rattle-crate 'rattle_unproved'
  # The same three one-line edits in both, each followed by a build without proofs.
  cd "$HEX"; cargo build --locked --offline -q
  for k in const body signature; do
    fine "edit-hexyl-$k" --prepare "python3 -I $ROOT/bench/edit.py rust-$k $HEX" 'cargo build --locked --offline'
  done
  cd "$ROOT"
  for k in const body signature; do
    fine "edit-rattle-unproved-$k" --prepare "python3 -I $ROOT/bench/edit.py rattle-$k $ROOT" 'rattle_unproved'
    # The last build of each kind really holds the edit and still prints what hexyl prints.
    sha256sum bin/rattle-unproved
    for f in tests/inputs/*; do
      cmp -s <("$HEX/target/debug/hexyl" --panels 2 --color always "$f") <(./bin/rattle-unproved --panels 2 --color always "$f") \
        || echo "differs from hexyl on $f"
    done
    echo "checked bin/rattle-unproved after the $k edits on $(ls tests/inputs | wc -l) inputs"
  done
  git -C "$ROOT" diff --stat
  ;;
proofs)
  # Each edit, then `bazel build //:hexview`, which checks every proof before it links.
  cd "$ROOT/rattle"
  bazel build //:hexview
  for k in const body signature; do
    # One build with its output shown first, so that an edit that breaks a proof is seen.
    python3 -I "$ROOT/bench/edit.py" "rattle-$k" "$ROOT"
    if ! { set -o pipefail; bazel build //:hexview 2>&1 | tail -n 60; }; then echo "the $k edit does not prove"; continue; fi
    fine "edit-rattle-proved-$k" --prepare "python3 -I $ROOT/bench/edit.py rattle-$k $ROOT" 'bazel build //:hexview'
  done
  git -C "$ROOT" diff --stat
  ;;
speed)
  # hexyl's release profile as it ships (lto, one codegen unit), the same with overflow checks, and
  # the proved Rattle build.
  cd "$HEX"
  cargo build --release --locked --offline -q && install -m 755 target/release/hexyl "$ROOT/bin/hexyl"
  CARGO_PROFILE_RELEASE_OVERFLOW_CHECKS=true cargo build --release --locked --offline -q --target-dir target-ovf
  install -m 755 target-ovf/release/hexyl "$ROOT/bin/hexyl-overflow-checks"
  cd "$ROOT/rattle" && bazel build //:hexview && install -m 755 bazel-bin/hexview "$ROOT/bin/rattle"
  cd "$ROOT"
  mkdir -p data
  head -c 100000000 /dev/zero > data/zero.bin
  python3 -I -c "import random,sys; r=random.Random(20261222); sys.stdout.buffer.write(r.randbytes(100000000))" > data/random.bin
  # Text: this repository's own sources and hexyl's, repeated up to 100 MB.
  cat rattle/src/*.rt rattle/specs/*.antt rattle/proofs/*.antt "$HEX"/src/*.rs README.md docs/spec.md > data/seed.txt
  python3 -I -c "import sys; s=open('data/seed.txt','rb').read(); n=100000000; sys.stdout.buffer.write((s*(n//len(s)+1))[:n])" > data/text.bin
  ls -l data bin
  for b in hexyl-overflow-checks rattle; do
    for f in zero random text; do
      cmp <(./bin/hexyl --panels 2 --color always data/$f.bin) <(./bin/$b --panels 2 --color always data/$f.bin) \
        && echo "$b on $f: same output as hexyl" || echo "$b on $f: OUTPUT DIFFERS from hexyl"
    done
  done
  for f in zero random text; do
    fine "speed-$f" \
      "./bin/hexyl --panels 2 --color always data/$f.bin > /dev/null" \
      "./bin/hexyl-overflow-checks --panels 2 --color always data/$f.bin > /dev/null" \
      "./bin/rattle --panels 2 --color always data/$f.bin > /dev/null"
  done
  # File sizes, as built and stripped, and the peak resident memory (KiB, GNU time's %M) of 10 runs
  # on each file. `true` shows what GNU time itself reports for a tiny program.
  [ -x /usr/bin/time ] || sudo apt-get install -y -q time
  echo "GNU time on true: $( { /usr/bin/time -f '%M' true; } 2>&1 | tail -n1 ) KiB"
  {
    echo '{"sizes": {'
    first=1
    for b in hexyl hexyl-overflow-checks rattle; do
      cp "bin/$b" "bin/$b.stripped" && strip "bin/$b.stripped"
      [ $first = 1 ] || echo ','; first=0
      echo "\"$b\": {\"bytes\": $(stat -c %s bin/$b), \"stripped_bytes\": $(stat -c %s bin/$b.stripped)}"
    done
    echo '}, "peak_kib": {'
    first=1
    for b in hexyl hexyl-overflow-checks rattle; do
      for f in zero random text; do
        values=""
        for i in $(seq $RUNS); do
          kib=$( { /usr/bin/time -f '%M' ./bin/$b --panels 2 --color always data/$f.bin > /dev/null; } 2>&1 | tail -n1 )
          values="$values${values:+, }$kib"
        done
        [ $first = 1 ] || echo ','; first=0
        echo "\"${b}_$f\": [$values]"
      done
    done
    echo '}}'
  } > "$OUT/size-and-memory.json"
  show size-and-memory
  ;;
esac
