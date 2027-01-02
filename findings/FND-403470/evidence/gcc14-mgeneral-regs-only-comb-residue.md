# Evidence: gcc -O3 -mgeneral-regs-only and the p521_ecmult_gen comb-entry residue

Pinned source: rbitcoin-org/libsecp521r1 @ 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1).
Toolchain: Debian trixie container, `gcc --version` printed below (gcc 14.2.0). No upstream binary executed; the
library is compiled into a probe translation unit as the project's own tests do (`#include "secp521r1.c"`).

## 1. Toolchain and build commands

Toolchain as printed inside the container: `gcc (Debian 14.2.0-19) 14.2.0`, `GNU ld (GNU Binutils for Debian) 2.44`,
x86-64. The pinned checkout was mounted read-only; only the probe translation unit was compiled on the host side of
the mount, and nothing from the pinned tree was modified.

```
docker run --rm -v <pinned checkout>:/src:ro -v $PWD:/w -w /w debian:trixie-slim bash -c \
  'apt-get install -y gcc libc6-dev && bash /w/build.sh'
FL="-w -DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD -DENABLE_MODULE_SCHNORRSIG \
    -DENABLE_MODULE_SILENTPAYMENTS -I$D/include -I$D/src -I../src -I$D"
gcc -O3 $FL probe.c $D/src/precomputed_ecmult.c $D/src/precomputed_ecmult_gen.c -o probe_O3
gcc -O3 -mgeneral-regs-only $FL probe.c ... -o probe_O3gr
gcc -O3 [-mgeneral-regs-only] $FL -c $D/src/secp521r1.c -o o_O3[gr].o && objdump -dr o_O3[gr].o
```

The second probe (`comb_residue_probe.c`, in this directory) is the one whose transcript follows. For every call it
paints 192 KiB of stack below `main` with 0xA5, makes the call, copies the same region, and then counts how many of
the 18 stored 64-bit words of the entry that the last comb step selects (`x[n0..n8]`, `y[n0..n8]` of
`p521_ecmult_gen_prec_table[10][index]`) appear in the copy. Only words whose value is unique among all 352 entries
are tested, so a hit cannot come from a zero or a repeated low-entropy word. Three control entries of the same block
(`index+1`, `index+13`, `index+27`) are counted the same way, and a paint-copy pass with no call at all gives the
background rate.

```
########## O3
PROBE2 comb 11x6x8 P521_FE_WORDS=9 sizeof(ge_storage)=144 region=192KiB
no-call control: cached_base poison=0x7ffe87322e50 capture=0x7ffe87322e50 delta=0
key 0 no-call-background: expected-entry words=0
  key 0 direct_ecmult_gen    EXPECTED idx=21 words=18/18 [x[0]@rsp-1320 x[1]@rsp-1312 x[2]@rsp-1336 x[3]@rsp-1328 x[4]@rsp-1352 x[5]@rsp-1344 x[6]@rsp-1368 x[7]@rsp-1360 x[8]@rsp-1488 y[0]@rsp-1288 y[1]@rsp-1280 y[2]@rsp-1272 y[3]@rsp-1264 y[4]@rsp-1304 y[5]@rsp-1296 y[6]@rsp-1504 y[7]@rsp-1384 y[8]@rsp-2993]  ctl22=0 ctl2=0 ctl16=0
  key 0 ec_pubkey_create     EXPECTED idx=21 words=18/18 [x[0]@region+0x2f730 x[1]@region+0x2f738 x[2]@region+0x2f720 x[3]@region+0x2f728 x[4]@region+0x2f710 x[5]@region+0x2f718 x[6]@region+0x2f700 x[7]@region+0x2f708 x[8]@region+0x2f688 y[0]@region+0x2f750 y[1]@region+0x2f758 y[2]@region+0x2f760 y[3]@region+0x2f768 y[4]@region+0x2f740 y[5]@region+0x2f748 y[6]@region+0x2f678 y[7]@region+0x2f6f0 y[8]@region+0x2f0a7]  ctl22=0 ctl2=0 ctl16=0
  key 0 keypair_create       EXPECTED idx=21 words=18/18 [x[0]@region+0x2f6a0 x[1]@region+0x2f6a8 x[2]@region+0x2f690 x[3]@region+0x2f698 x[4]@region+0x2f680 x[5]@region+0x2f688 x[6]@region+0x2f670 x[7]@region+0x2f678 x[8]@region+0x2f5f8 y[0]@region+0x2f6c0 y[1]@region+0x2f6c8 y[2]@region+0x2f6d0 y[3]@region+0x2f6d8 y[4]@region+0x2f6b0 y[5]@region+0x2f6b8 y[6]@region+0x2f5e8 y[7]@region+0x2f660 y[8]@region+0x2f017]  ctl22=0 ctl2=0 ctl16=0
key 1 no-call-background: expected-entry words=0
  key 1 direct_ecmult_gen    EXPECTED idx=31 words=17/18 [x[0]@rsp-1320 x[1]@rsp-1312 x[2]@rsp-1336 x[3]@rsp-1328 x[4]@rsp-1352 x[5]@rsp-1344 x[6]@rsp-1368 x[7]@rsp-1360 y[0]@rsp-1288 y[1]@rsp-1280 y[2]@rsp-1272 y[3]@rsp-1264 y[4]@rsp-1304 y[5]@rsp-1296 y[6]@rsp-1504 y[7]@rsp-1384 y[8]@rsp-1376]  ctl0=0 ctl12=0 ctl26=0
  key 1 ec_pubkey_create     EXPECTED idx=31 words=17/18 [x[0]@region+0x2f730 x[1]@region+0x2f738 x[2]@region+0x2f720 x[3]@region+0x2f728 x[4]@region+0x2f710 x[5]@region+0x2f718 x[6]@region+0x2f700 x[7]@region+0x2f708 y[0]@region+0x2f750 y[1]@region+0x2f758 y[2]@region+0x2f760 y[3]@region+0x2f768 y[4]@region+0x2f740 y[5]@region+0x2f748 y[6]@region+0x2f678 y[7]@region+0x2f6f0 y[8]@region+0x2f6f8]  ctl0=0 ctl12=0 ctl26=0
  key 1 keypair_create       EXPECTED idx=31 words=17/18 [x[0]@region+0x2f6a0 x[1]@region+0x2f6a8 x[2]@region+0x2f690 x[3]@region+0x2f698 x[4]@region+0x2f680 x[5]@region+0x2f688 x[6]@region+0x2f670 x[7]@region+0x2f678 y[0]@region+0x2f6c0 y[1]@region+0x2f6c8 y[2]@region+0x2f6d0 y[3]@region+0x2f6d8 y[4]@region+0x2f6b0 y[5]@region+0x2f6b8 y[6]@region+0x2f5e8 y[7]@region+0x2f660 y[8]@region+0x2f668]  ctl0=0 ctl12=0 ctl26=0
key 2 no-call-background: expected-entry words=0
  key 2 direct_ecmult_gen    EXPECTED idx=21 words=18/18 [x[0]@rsp-1320 x[1]@rsp-1312 x[2]@rsp-1336 x[3]@rsp-1328 x[4]@rsp-1352 x[5]@rsp-1344 x[6]@rsp-1368 x[7]@rsp-1360 x[8]@rsp-1488 y[0]@rsp-1288 y[1]@rsp-1280 y[2]@rsp-1272 y[3]@rsp-1264 y[4]@rsp-1304 y[5]@rsp-1296 y[6]@rsp-1504 y[7]@rsp-1384 y[8]@rsp-1376]  ctl22=0 ctl2=0 ctl16=0
  key 2 ec_pubkey_create     EXPECTED idx=21 words=18/18 [x[0]@region+0x2f730 x[1]@region+0x2f738 x[2]@region+0x2f720 x[3]@region+0x2f728 x[4]@region+0x2f710 x[5]@region+0x2f718 x[6]@region+0x2f700 x[7]@region+0x2f708 x[8]@region+0x2f688 y[0]@region+0x2f750 y[1]@region+0x2f758 y[2]@region+0x2f760 y[3]@region+0x2f768 y[4]@region+0x2f740 y[5]@region+0x2f748 y[6]@region+0x2f678 y[7]@region+0x2f6f0 y[8]@region+0x2f6f8]  ctl22=0 ctl2=0 ctl16=0
  key 2 keypair_create       EXPECTED idx=21 words=18/18 [x[0]@region+0x2f6a0 x[1]@region+0x2f6a8 x[2]@region+0x2f690 x[3]@region+0x2f698 x[4]@region+0x2f680 x[5]@region+0x2f688 x[6]@region+0x2f670 x[7]@region+0x2f678 x[8]@region+0x2f5f8 y[0]@region+0x2f6c0 y[1]@region+0x2f6c8 y[2]@region+0x2f6d0 y[3]@region+0x2f6d8 y[4]@region+0x2f6b0 y[5]@region+0x2f6b8 y[6]@region+0x2f5e8 y[7]@region+0x2f660 y[8]@region+0x2f668]  ctl22=0 ctl2=0 ctl16=0
########## O3gr
PROBE2 comb 11x6x8 P521_FE_WORDS=9 sizeof(ge_storage)=144 region=192KiB
no-call control: cached_base poison=0x7ffc9d91f7a8 capture=0x7ffc9d91f7a0 delta=0x8
key 0 no-call-background: expected-entry words=0
  key 0 direct_ecmult_gen    EXPECTED idx=21 words=18/18 [x[0]@rsp-1456 x[1]@rsp-1464 x[2]@rsp-1472 x[3]@rsp-1480 x[4]@rsp-1272 x[5]@rsp-1440 x[6]@rsp-1432 x[7]@rsp-1424 x[8]@rsp-1064 y[0]@rsp-1448 y[1]@rsp-1504 y[2]@rsp-1264 y[3]@rsp-1416 y[4]@rsp-1408 y[5]@rsp-1512 y[6]@rsp-1520 y[7]@rsp-1528 y[8]@rsp-3153]  ctl22=0 ctl2=0 ctl16=0
  key 0 ec_pubkey_create     EXPECTED idx=21 words=18/18 [x[0]@region+0x2f6d8 x[1]@region+0x2f6d0 x[2]@region+0x2f6c8 x[3]@region+0x2f6c0 x[4]@region+0x2f790 x[5]@region+0x2f6e8 x[6]@region+0x2f6f0 x[7]@region+0x2f6f8 x[8]@region+0x2f860 y[0]@region+0x2f6e0 y[1]@region+0x2f6a8 y[2]@region+0x2f798 y[3]@region+0x2f700 y[4]@region+0x2f708 y[5]@region+0x2f6a0 y[6]@region+0x2f698 y[7]@region+0x2f690 y[8]@region+0x2f037]  ctl22=0 ctl2=0 ctl16=0
  key 0 keypair_create       EXPECTED idx=21 words=18/18 [x[0]@region+0x2f638 x[1]@region+0x2f630 x[2]@region+0x2f628 x[3]@region+0x2f620 x[4]@region+0x2f6f0 x[5]@region+0x2f648 x[6]@region+0x2f650 x[7]@region+0x2f658 x[8]@region+0x2f7c0 y[0]@region+0x2f640 y[1]@region+0x2f608 y[2]@region+0x2f6f8 y[3]@region+0x2f660 y[4]@region+0x2f668 y[5]@region+0x2f600 y[6]@region+0x2f5f8 y[7]@region+0x2f5f0 y[8]@region+0x2ef97]  ctl22=0 ctl2=0 ctl16=0
key 1 no-call-background: expected-entry words=0
  key 1 direct_ecmult_gen    EXPECTED idx=31 words=17/18 [x[0]@rsp-1456 x[1]@rsp-1464 x[2]@rsp-1472 x[3]@rsp-1480 x[4]@rsp-1272 x[5]@rsp-1440 x[6]@rsp-1432 x[7]@rsp-1424 y[0]@rsp-1448 y[1]@rsp-1504 y[2]@rsp-1264 y[3]@rsp-1416 y[4]@rsp-1408 y[5]@rsp-1512 y[6]@rsp-1520 y[7]@rsp-1528 y[8]@rsp-1536]  ctl0=0 ctl12=0 ctl26=0
  key 1 ec_pubkey_create     EXPECTED idx=31 words=17/18 [x[0]@region+0x2f6d8 x[1]@region+0x2f6d0 x[2]@region+0x2f6c8 x[3]@region+0x2f6c0 x[4]@region+0x2f790 x[5]@region+0x2f6e8 x[6]@region+0x2f6f0 x[7]@region+0x2f6f8 y[0]@region+0x2f6e0 y[1]@region+0x2f6a8 y[2]@region+0x2f798 y[3]@region+0x2f700 y[4]@region+0x2f708 y[5]@region+0x2f6a0 y[6]@region+0x2f698 y[7]@region+0x2f690 y[8]@region+0x2f688]  ctl0=0 ctl12=0 ctl26=0
  key 1 keypair_create       EXPECTED idx=31 words=17/18 [x[0]@region+0x2f638 x[1]@region+0x2f630 x[2]@region+0x2f628 x[3]@region+0x2f620 x[4]@region+0x2f6f0 x[5]@region+0x2f648 x[6]@region+0x2f650 x[7]@region+0x2f658 y[0]@region+0x2f640 y[1]@region+0x2f608 y[2]@region+0x2f6f8 y[3]@region+0x2f660 y[4]@region+0x2f668 y[5]@region+0x2f600 y[6]@region+0x2f5f8 y[7]@region+0x2f5f0 y[8]@region+0x2f5e8]  ctl0=0 ctl12=0 ctl26=0
key 2 no-call-background: expected-entry words=0
  key 2 direct_ecmult_gen    EXPECTED idx=21 words=18/18 [x[0]@rsp-1456 x[1]@rsp-1464 x[2]@rsp-1472 x[3]@rsp-1480 x[4]@rsp-1272 x[5]@rsp-1440 x[6]@rsp-1432 x[7]@rsp-1424 x[8]@rsp-1064 y[0]@rsp-1448 y[1]@rsp-1504 y[2]@rsp-1264 y[3]@rsp-1416 y[4]@rsp-1408 y[5]@rsp-1512 y[6]@rsp-1520 y[7]@rsp-1528 y[8]@rsp-1536]  ctl22=0 ctl2=0 ctl16=0
  key 2 ec_pubkey_create     EXPECTED idx=21 words=18/18 [x[0]@region+0x2f6d8 x[1]@region+0x2f6d0 x[2]@region+0x2f6c8 x[3]@region+0x2f6c0 x[4]@region+0x2f790 x[5]@region+0x2f6e8 x[6]@region+0x2f6f0 x[7]@region+0x2f6f8 x[8]@region+0x2f860 y[0]@region+0x2f6e0 y[1]@region+0x2f6a8 y[2]@region+0x2f798 y[3]@region+0x2f700 y[4]@region+0x2f708 y[5]@region+0x2f6a0 y[6]@region+0x2f698 y[7]@region+0x2f690 y[8]@region+0x2f688]  ctl22=0 ctl2=0 ctl16=0
  key 2 keypair_create       EXPECTED idx=21 words=18/18 [x[0]@region+0x2f638 x[1]@region+0x2f630 x[2]@region+0x2f628 x[3]@region+0x2f620 x[4]@region+0x2f6f0 x[5]@region+0x2f648 x[6]@region+0x2f650 x[7]@region+0x2f658 x[8]@region+0x2f7c0 y[0]@region+0x2f640 y[1]@region+0x2f608 y[2]@region+0x2f6f8 y[3]@region+0x2f660 y[4]@region+0x2f668 y[5]@region+0x2f600 y[6]@region+0x2f5f8 y[7]@region+0x2f5f0 y[8]@region+0x2f5e8]  ctl22=0 ctl2=0 ctl16=0
########## O2
PROBE2 comb 11x6x8 P521_FE_WORDS=9 sizeof(ge_storage)=144 region=192KiB
no-call control: cached_base poison=0x7fff389eccf0 capture=0x7fff389eccf0 delta=0
key 0 no-call-background: expected-entry words=0
  key 0 direct_ecmult_gen    EXPECTED idx=21 words= 1/18 [y[8]@rsp-2241]  ctl22=0 ctl2=0 ctl16=0
  key 0 ec_pubkey_create     EXPECTED idx=21 words= 1/18 [y[8]@region+0x2f397]  ctl22=0 ctl2=0 ctl16=0
  key 0 keypair_create       EXPECTED idx=21 words= 1/18 [y[8]@region+0x2f307]  ctl22=0 ctl2=0 ctl16=0
key 1 no-call-background: expected-entry words=0
  key 1 direct_ecmult_gen    EXPECTED idx=31 words= 0/18  ctl0=0 ctl12=0 ctl26=0
  key 1 ec_pubkey_create     EXPECTED idx=31 words= 0/18  ctl0=0 ctl12=0 ctl26=0
  key 1 keypair_create       EXPECTED idx=31 words= 0/18  ctl0=0 ctl12=0 ctl26=0
key 2 no-call-background: expected-entry words=0
  key 2 direct_ecmult_gen    EXPECTED idx=21 words= 0/18  ctl22=0 ctl2=0 ctl16=0
  key 2 ec_pubkey_create     EXPECTED idx=21 words= 0/18  ctl22=0 ctl2=0 ctl16=0
  key 2 keypair_create       EXPECTED idx=21 words= 0/18  ctl22=0 ctl2=0 ctl16=0
```

## 2. -O2 controls (Makefile default level)

```
PROBE2 comb 11x6x8 P521_FE_WORDS=9 sizeof(ge_storage)=144 region=192KiB
no-call control: cached_base poison=0x7fff13683708 capture=0x7fff13683700 delta=0x8
key 0 no-call-background: expected-entry words=0
  key 0 direct_ecmult_gen    EXPECTED idx=21 words= 1/18 [y[8]@rsp-2145]  ctl22=0 ctl2=0 ctl16=0
  key 0 ec_pubkey_create     EXPECTED idx=21 words= 1/18 [y[8]@region+0x2f427]  ctl22=0 ctl2=0 ctl16=0
  key 0 keypair_create       EXPECTED idx=21 words= 1/18 [y[8]@region+0x2f387]  ctl22=0 ctl2=0 ctl16=0
key 1 no-call-background: expected-entry words=0
  key 1 direct_ecmult_gen    EXPECTED idx=31 words= 0/18  ctl0=0 ctl12=0 ctl26=0
  key 1 ec_pubkey_create     EXPECTED idx=31 words= 0/18  ctl0=0 ctl12=0 ctl26=0
  key 1 keypair_create       EXPECTED idx=31 words= 0/18  ctl0=0 ctl12=0 ctl26=0
key 2 no-call-background: expected-entry words=0
  key 2 direct_ecmult_gen    EXPECTED idx=21 words= 0/18  ctl22=0 ctl2=0 ctl16=0
  key 2 ec_pubkey_create     EXPECTED idx=21 words= 0/18  ctl22=0 ctl2=0 ctl16=0
  key 2 keypair_create       EXPECTED idx=21 words= 0/18  ctl22=0 ctl2=0 ctl16=0
```

## 3. 16-byte contiguous-pair scan across builds (first probe)

```
--- run_O3.txt
comb 11x6x8; P521_FE_WORDS=9; sizeof(ge_storage)=144; region=192 KiB
  key 0 direct_ecmult_gen    16B-hits=1  entry block=10 index=21 expected=21 MATCH  distinct-table-words=30
  key 0 ec_pubkey_create     16B-hits=1  entry block=10 index=21 expected=21 MATCH  distinct-table-words=38
  key 0 keypair_create       16B-hits=1  entry block=10 index=21 expected=21 MATCH  distinct-table-words=38
  key 0 keypair_tweak_add    16B-hits=1  entry block=10 index=31 expected=21  distinct-table-words=40
  key 1 direct_ecmult_gen    16B-hits=1  entry block=10 index=31 expected=31 MATCH  distinct-table-words=31
  key 1 ec_pubkey_create     16B-hits=1  entry block=10 index=31 expected=31 MATCH  distinct-table-words=42
  key 1 keypair_create       16B-hits=1  entry block=10 index=31 expected=31 MATCH  distinct-table-words=42
  key 1 keypair_tweak_add    16B-hits=1  entry block=10 index=26 expected=31  distinct-table-words=37
  key 2 direct_ecmult_gen    16B-hits=1  entry block=10 index=21 expected=21 MATCH  distinct-table-words=29
  key 2 ec_pubkey_create     16B-hits=1  entry block=10 index=21 expected=21 MATCH  distinct-table-words=39
  key 2 keypair_create       16B-hits=1  entry block=10 index=21 expected=21 MATCH  distinct-table-words=39
  key 2 keypair_tweak_add    16B-hits=1  entry block=10 index=14 expected=21  distinct-table-words=40
  key 3 direct_ecmult_gen    16B-hits=1  entry block=10 index=31 expected=31 MATCH  distinct-table-words=28
  key 3 ec_pubkey_create     16B-hits=1  entry block=10 index=31 expected=31 MATCH  distinct-table-words=36
  key 3 keypair_create       16B-hits=1  entry block=10 index=31 expected=31 MATCH  distinct-table-words=36
  key 3 keypair_tweak_add    16B-hits=1  entry block=10 index=14 expected=31  distinct-table-words=38
totals: 16B hits=16 (expected-digit matches=12); distinct table words found=583
--- run_O3gr.txt
comb 11x6x8; P521_FE_WORDS=9; sizeof(ge_storage)=144; region=192 KiB
  key 0 direct_ecmult_gen    16B-hits=0  distinct-table-words=29
  key 0 ec_pubkey_create     16B-hits=0  distinct-table-words=35
  key 0 keypair_create       16B-hits=0  distinct-table-words=35
  key 0 keypair_tweak_add    16B-hits=0  distinct-table-words=43
  key 1 direct_ecmult_gen    16B-hits=0  distinct-table-words=33
  key 1 ec_pubkey_create     16B-hits=0  distinct-table-words=44
  key 1 keypair_create       16B-hits=0  distinct-table-words=44
  key 1 keypair_tweak_add    16B-hits=0  distinct-table-words=41
  key 2 direct_ecmult_gen    16B-hits=0  distinct-table-words=29
  key 2 ec_pubkey_create     16B-hits=0  distinct-table-words=39
  key 2 keypair_create       16B-hits=0  distinct-table-words=39
  key 2 keypair_tweak_add    16B-hits=0  distinct-table-words=42
  key 3 direct_ecmult_gen    16B-hits=0  distinct-table-words=29
  key 3 ec_pubkey_create     16B-hits=0  distinct-table-words=36
  key 3 keypair_create       16B-hits=0  distinct-table-words=37
  key 3 keypair_tweak_add    16B-hits=0  distinct-table-words=37
totals: 16B hits=0 (expected-digit matches=0); distinct table words found=592
--- run_O2.txt
comb 11x6x8; P521_FE_WORDS=9; sizeof(ge_storage)=144; region=192 KiB
  key 0 direct_ecmult_gen    16B-hits=0  distinct-table-words=14
  key 0 ec_pubkey_create     16B-hits=0  distinct-table-words=18
  key 0 keypair_create       16B-hits=0  distinct-table-words=17
  key 0 keypair_tweak_add    16B-hits=0  distinct-table-words=21
  key 1 direct_ecmult_gen    16B-hits=0  distinct-table-words=14
  key 1 ec_pubkey_create     16B-hits=0  distinct-table-words=23
  key 1 keypair_create       16B-hits=0  distinct-table-words=22
  key 1 keypair_tweak_add    16B-hits=0  distinct-table-words=20
  key 2 direct_ecmult_gen    16B-hits=0  distinct-table-words=12
  key 2 ec_pubkey_create     16B-hits=0  distinct-table-words=19
  key 2 keypair_create       16B-hits=0  distinct-table-words=20
  key 2 keypair_tweak_add    16B-hits=0  distinct-table-words=20
  key 3 direct_ecmult_gen    16B-hits=0  distinct-table-words=11
  key 3 ec_pubkey_create     16B-hits=0  distinct-table-words=17
  key 3 keypair_create       16B-hits=0  distinct-table-words=17
  key 3 keypair_tweak_add    16B-hits=0  distinct-table-words=19
totals: 16B hits=0 (expected-digit matches=0); distinct table words found=284
--- run_O2gr.txt
comb 11x6x8; P521_FE_WORDS=9; sizeof(ge_storage)=144; region=192 KiB
  key 0 direct_ecmult_gen    16B-hits=0  distinct-table-words=11
  key 0 ec_pubkey_create     16B-hits=0  distinct-table-words=17
  key 0 keypair_create       16B-hits=0  distinct-table-words=17
  key 0 keypair_tweak_add    16B-hits=0  distinct-table-words=20
  key 1 direct_ecmult_gen    16B-hits=0  distinct-table-words=10
  key 1 ec_pubkey_create     16B-hits=0  distinct-table-words=22
  key 1 keypair_create       16B-hits=0  distinct-table-words=21
  key 1 keypair_tweak_add    16B-hits=0  distinct-table-words=18
  key 2 direct_ecmult_gen    16B-hits=0  distinct-table-words=9
  key 2 ec_pubkey_create     16B-hits=0  distinct-table-words=19
  key 2 keypair_create       16B-hits=0  distinct-table-words=18
  key 2 keypair_tweak_add    16B-hits=0  distinct-table-words=19
  key 3 direct_ecmult_gen    16B-hits=0  distinct-table-words=7
  key 3 ec_pubkey_create     16B-hits=0  distinct-table-words=15
  key 3 keypair_create       16B-hits=0  distinct-table-words=14
  key 3 keypair_tweak_add    16B-hits=0  distinct-table-words=17
totals: 16B hits=0 (expected-digit matches=0); distinct table words found=254
```

## 4. objdump: p521_ecmult_gen at gcc 14.2 -O3 (9x58) - prologue, the adds object, the vector pair copies

```
0000000000016010 <p521_ecmult_gen>:
   16010:	push   %r15
   16012:	xor    %eax,%eax
   16014:	mov    %rdi,%r15
   16017:	mov    $0x12,%ecx
   1601c:	push   %r14
   1601e:	pxor   %xmm1,%xmm1
   16022:	mov    %rsi,%r14
   16025:	mov    %r15,%rsi
   16028:	push   %r13
   1602a:	push   %r12
   1602c:	push   %rbp
   1602d:	push   %rbx
   1602e:	sub    $0x588,%rsp
   16035:	lea    0x450(%rsp),%rdi
   1603d:	lea    0x220(%rsp),%rbx
   16045:	movl   $0x0,0x1c0(%rsp)
   16050:	mov    %rdi,0xd8(%rsp)
   16058:	rep stos %rax,%es:(%rdi)
   1605b:	mov    %rbx,%rdi
...
21:   1605e:	movaps %xmm1,0x180(%rsp)
22:   16066:	movaps %xmm1,0x190(%rsp)
23:   1606e:	movaps %xmm1,0x1a0(%rsp)
24:   16076:	movaps %xmm1,0x1b0(%rsp)
32:   160ae:	movaps %xmm1,0x220(%rsp)
40:   160d7:	movaps %xmm0,0x180(%rsp)
45:   160fe:	movaps %xmm1,0x230(%rsp)
53:   16127:	movaps %xmm0,0x190(%rsp)
58:   1614e:	movaps %xmm1,0x240(%rsp)
66:   16177:	movaps %xmm0,0x1a0(%rsp)
71:   1619e:	movaps %xmm1,0x250(%rsp)
80:   161d6:	movaps %xmm0,0x1b0(%rsp)
83:   161ee:	movdqa 0x450(%rsp),%xmm5
87:   1620f:	movdqa 0x460(%rsp),%xmm4
91:   1622b:	movdqa 0x470(%rsp),%xmm3
92:   16234:	movdqa 0x480(%rsp),%xmm15
97:   1625d:	movaps %xmm3,0x70(%rsp)
100:   16274:	movaps %xmm15,0x60(%rsp)
101:   1627a:	movdqa 0x4d0(%rsp),%xmm13
104:   1628f:	movaps %xmm13,0x50(%rsp)
105:   16295:	movaps %xmm4,0x80(%rsp)
106:   1629d:	movaps %xmm5,0x90(%rsp)
107:   162a5:	movaps %xmm0,0xa0(%rsp)
108:   162ad:	movaps %xmm2,0xb0(%rsp)
```

## 5. objdump: p521_ecmult_gen at gcc 14.2 -O3 -mgeneral-regs-only - zero vector instructions

```
xmm/ymm instruction lines inside p521_ecmult_gen: 0
000000000001a500 <p521_ecmult_gen>:
   1a500:	push   %r15
   1a502:	mov    $0x12,%ecx
   1a507:	push   %r14
   1a509:	mov    %rdi,%r14
   1a50c:	push   %r13
   1a50e:	push   %r12
   1a510:	push   %rbp
   1a511:	xor    %ebp,%ebp
   1a513:	push   %rbx
   1a514:	sub    $0x598,%rsp
   1a51b:	lea    0x468(%rsp),%rax
   1a523:	mov    %rdi,0x1a8(%rsp)
   1a52b:	lea    0x270(%rsp),%rbx
   1a533:	mov    %rax,0xe0(%rsp)
   1a53b:	mov    %rax,%rdi
   1a53e:	mov    %rbp,%rax
   1a541:	rep stos %rax,%es:(%rdi)
   1a544:	lea    0x1e0(%rsp),%rax
   1a54c:	mov    $0x8,%ecx
   1a551:	mov    %rsi,0x1b0(%rsp)
   1a559:	mov    %rax,0x1b8(%rsp)
   1a561:	mov    %rax,%rdi
   1a564:	mov    %rbp,%rax
   1a567:	mov    %r14,%rsi
   1a56a:	rep stos %rax,%es:(%rdi)
...
   1c739:	mov    %rdx,%rdi
   1c73c:	rep stos %rax,%es:(%rdi)
   1c73f:	add    $0x598,%rsp
   1c746:	pop    %rbx
   1c747:	pop    %rbp
   1c748:	pop    %r12
   1c74a:	pop    %r13
   1c74c:	pop    %r14
   1c74e:	pop    %r15
   1c750:	ret
   1c751:	data16 cs nopw 0x0(%rax,%rax,1)
   1c75c:	nopl   0x0(%rax)
```

## 6. Frame arithmetic used to place each hit

```
6 callee-saved pushes (r15,r14,r13,r12,rbp,rbx) + return address = 56 bytes of frame header in both builds.
-O3:    sub $0x588,%rsp; adds object built and memset at lea 0x450(%rsp) (rep stos 0x12 qwords = 144 B);
        vector pair copies stored to 0x50..0xc0(%rsp); the same slots are read back with movdqa 0x50..0xc0(%rsp).
-O3gr:  sub $0x598,%rsp; adds address computed as lea 0x468(%rsp), kept in a spill at 0xe0(%rsp) and used for
        both the initial rep stos (memset at L57) and the 144-byte wipe at the end (0x12 qwords).
        The wiped adds object therefore spans 0x468..0x4f7(%rsp) at -O3gr.
Converting the probe's rsp-relative hit addresses with that header and sub:
  -O3   (frame 0x588, header 56 B): 16 of the 18 words land at +0x58..+0xd0, i.e. inside the movaps pair slots
        0x50..0xc0, plus two below rsp (-0x10, -0x20); one more at -0x5f1 in a callee frame.
  -O3gr (frame 0x598, header 56 B): the 18 words land at +0x08, +0x10, +0x18, +0x20, +0x28, +0x30, +0x38,
        +0x40, +0x48, +0x50, +0xd8, +0xe0, +0x1a8, at -0x10, -0x18, -0x20, -0x28 (below rsp, the outgoing
        argument area of the calls the function makes), and one at -0x681 in a callee frame.
Both lists are hundreds of bytes away from the adds object (0x450..0x4df at -O3, 0x468..0x4f7 at -O3gr), so the
words the probe finds are compiler spill slots, not the C object that L109 wipes.
```
