#!/bin/bash
# Build + run the comb-entry residue probe for gcc 14 at -O3 with and without -mgeneral-regs-only.
set -e
D=/src/p521
FL="-w -DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_SILENTPAYMENTS -I$D/include -I$D/src -I/src/src -I$D"
gcc --version | head -1

build() { # name, extra flags for the probe TU
  name=$1; shift
  gcc $* $FL probe.c $D/src/precomputed_ecmult.c $D/src/precomputed_ecmult_gen.c -o probe_$name
}

# -O3 baseline and with the documented flag
build O3            -O3
build O3gr          -O3 -mgeneral-regs-only
build O2            -O2
build O2gr          -O2 -mgeneral-regs-only

# object files for disassembly: secp521r1.c is the single translation unit holding p521_ecmult_gen
gcc -O3 $FL -c $D/src/secp521r1.c -o o_O3.o
gcc -O3 -mgeneral-regs-only $FL -c $D/src/secp521r1.c -o o_O3gr.o
gcc -O2 $FL -c $D/src/secp521r1.c -o o_O2.o
gcc -O2 -mgeneral-regs-only $FL -c $D/src/secp521r1.c -o o_O2gr.o
for f in o_O3 o_O3gr o_O2 o_O2gr; do objdump -dr --no-show-raw-insn $f.o > $f.asm; done

echo "=== vector/multimedia instructions inside p521_ecmult_gen (SSE2 xmm ops) per build ==="
for f in o_O3 o_O3gr o_O2 o_O2gr; do
  n=$(awk '/<p521_ecmult_gen>:/{f=1} f&&/^$/{exit} f' $f.asm | grep -cE "%xmm|%ymm" || true)
  echo "$f: xmm/ymm instruction lines inside p521_ecmult_gen = $n"
done

echo "=== probe runs ==="
for b in O3 O3gr O2 O2gr; do
  echo "--- gcc -O3 $([ $b = O3gr ] && echo '-mgeneral-regs-only' || ([ $b = O2gr ] && echo '-mgeneral-regs-only') ) [build $b] ---"
  ./probe_$b || echo "probe_$b exit $?"
done
