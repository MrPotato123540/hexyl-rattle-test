#!/usr/bin/env bash
# Side measurements Ö5-Ö9 (task section 8), run by .github/workflows/measurements.yml.
#   bench/measure.sh builds   Ö5 clean debug builds and Ö6 one-line changes, hexyl (A) and Rattle (C)
#   bench/measure.sh proofs   Ö7 one-line changes until the proofs are checked (D)
#   bench/measure.sh speed    Ö8 speed on 100 MB files and Ö9 file size and peak memory (A and D)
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

rattle_c() {
  "$ROOT/rattle-src/rattle/build/rattle" build --unproved --crate-name hexview --output "$ROOT/bin/C" \
    --library-crates core,os,access,heap,global,alloc,std \
    $(for c in core os access heap global alloc std; do echo $c=$LIB/$c/$c.rti; done) \
    hexview="$ROOT/rattle/src/main.rt",core,std
}
export -f rattle_c; export ROOT LIB

case "$1" in
builds)
  # Ö5. hexyl: the whole clean build, with and without debug info, then hexyl's own crates alone.
  cd "$HEX"
  fine o5_A_debuginfo_on --prepare 'cargo clean' 'cargo build --locked --offline'
  fine o5_A_debuginfo_off --prepare 'cargo clean' 'CARGO_PROFILE_DEV_DEBUG=0 cargo build --locked --offline'
  cargo build --locked --offline -q
  fine o5_A_own_crate_debuginfo_on --prepare 'cargo clean -p hexyl' 'cargo build --locked --offline'
  CARGO_PROFILE_DEV_DEBUG=0 cargo build --locked --offline -q
  fine o5_A_own_crate_debuginfo_off --prepare 'cargo clean -p hexyl' 'CARGO_PROFILE_DEV_DEBUG=0 cargo build --locked --offline'
  # Ö5. Rattle: the library's code (proofs are not part of an unproved build), then the crate.
  cd "$ROOT/rattle-src/rattle"
  fine o5_C_library --prepare 'bazel clean' 'bazel build --output_groups=code //library/{core,os,access,heap,global,alloc,std}'
  cd "$ROOT"
  fine o5_C_own_crate 'rattle_c'
  # Ö6. The same three one-line changes in both, each followed by an unproved build.
  cd "$HEX"; cargo build --locked --offline -q
  for k in const body signature; do
    fine "o6_A_$k" --prepare "python3 -I $ROOT/bench/edit.py rust-$k $HEX" 'cargo build --locked --offline'
  done
  cd "$ROOT"
  for k in const body signature; do
    fine "o6_C_$k" --prepare "python3 -I $ROOT/bench/edit.py rattle-$k $ROOT" 'rattle_c'
    # The last build of each kind really holds the change and still prints what hexyl prints.
    sha256sum bin/C
    for f in tests/inputs/*; do
      cmp -s <("$HEX/target/debug/hexyl" --panels 2 --color always "$f") <(./bin/C --panels 2 --color always "$f") || echo "C differs from hexyl on $f"
    done
    echo "checked bin/C after the $k changes on $(ls tests/inputs | wc -l) inputs"
  done
  git -C "$ROOT" diff --stat
  ;;
proofs)
  # Ö7. Each change, then `bazel build //:hexview`, which checks every proof before it links.
  cd "$ROOT/rattle"
  bazel build //:hexview
  for k in const body signature; do
    # One build with its output shown first, so that a change that breaks a proof is seen.
    python3 -I "$ROOT/bench/edit.py" "rattle-$k" "$ROOT"
    if ! { set -o pipefail; bazel build //:hexview 2>&1 | tail -n 60; }; then echo "o7: the $k change does not prove"; continue; fi
    fine "o7_D_$k" --prepare "python3 -I $ROOT/bench/edit.py rattle-$k $ROOT" 'bazel build //:hexview'
  done
  git -C "$ROOT" diff --stat
  ;;
speed)
  # The binaries: hexyl's release profile as it is (lto, one codegen unit), the same with overflow
  # checks, and the proved Rattle build.
  cd "$HEX"
  cargo build --release --locked --offline -q && install -m 755 target/release/hexyl "$ROOT/bin/A"
  CARGO_PROFILE_RELEASE_OVERFLOW_CHECKS=true cargo build --release --locked --offline -q --target-dir target-ovf
  install -m 755 target-ovf/release/hexyl "$ROOT/bin/A_overflow_checks"
  cd "$ROOT/rattle" && bazel build //:hexview && install -m 755 bazel-bin/hexview "$ROOT/bin/D"
  cd "$ROOT"
  mkdir -p data
  head -c 100000000 /dev/zero > data/zero.bin
  python3 -I -c "import random,sys; r=random.Random(20261222); sys.stdout.buffer.write(r.randbytes(100000000))" > data/random.bin
  # Text: this repository's own sources and hexyl's, repeated up to 100 MB.
  cat rattle/src/*.rt rattle/specs/*.antt rattle/proofs/*.antt "$HEX"/src/*.rs README.md SPEC.md > data/seed.txt
  python3 -I -c "import sys; s=open('data/seed.txt','rb').read(); n=100000000; sys.stdout.buffer.write((s*(n//len(s)+1))[:n])" > data/text.bin
  ls -l data bin
  for b in A A_overflow_checks D; do
    for f in zero random text; do
      cmp <(./bin/A --panels 2 --color always data/$f.bin | head -c 5000000) <(./bin/$b --panels 2 --color always data/$f.bin | head -c 5000000) \
        && echo "$b on $f: same first 5 MB of output as A" || echo "$b on $f: OUTPUT DIFFERS from A"
    done
  done
  for f in zero random text; do
    fine "o8_$f" \
      "./bin/A --panels 2 --color always data/$f.bin > /dev/null" \
      "./bin/A_overflow_checks --panels 2 --color always data/$f.bin > /dev/null" \
      "./bin/D --panels 2 --color always data/$f.bin > /dev/null"
  done
  # Ö9. File sizes, as built and stripped, and the peak resident memory (KiB, GNU time's %M) of
  # 10 runs on each file. A first try measured through Python, whose own memory hid the programs'
  # (run 51190412098). `true` shows what GNU time itself adds.
  [ -x /usr/bin/time ] || sudo apt-get install -y -q time
  echo "GNU time on true: $( { /usr/bin/time -f '%M' true; } 2>&1 | tail -n1 ) KiB"
  {
    echo '{"sizes": {'
    first=1
    for b in A A_overflow_checks D; do
      cp "bin/$b" "bin/$b.stripped" && strip "bin/$b.stripped"
      [ $first = 1 ] || echo ','; first=0
      echo "\"$b\": {\"bytes\": $(stat -c %s bin/$b), \"stripped_bytes\": $(stat -c %s bin/$b.stripped)}"
    done
    echo '}, "peak_kib": {'
    first=1
    for b in A A_overflow_checks D; do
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
  } > "$OUT/o9.json"
  show o9
  ;;
esac
