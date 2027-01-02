set -e
D=/src/p521
FL="-w -DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_SILENTPAYMENTS -I$D/include -I$D/src -I/src/src -I$D"
build() { name=$1; shift; gcc $* $FL probe2.c $D/src/precomputed_ecmult.c $D/src/precomputed_ecmult_gen.c -o p2_$name; }
build O3    -O3
build O3gr  -O3 -mgeneral-regs-only
build O2    -O2
for b in O3 O3gr O2; do echo "########## $b"; ./p2_$b v; done
