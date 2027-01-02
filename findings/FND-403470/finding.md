---
id: "FND-403470"
type: "finding"
title: "gcc -O3 -mgeneral-regs-only leaves the p521_ecmult_gen comb entry in general-register spills"
summary: "At gcc 14.2 -O3 the -mgeneral-regs-only flag that p521/README.md documents removes every vector instruction from p521_ecmult_gen, and with them the 16-byte pair copy of FND-108611; a stack probe still finds all 18 stored words of the last comb entry, as 8-byte GPR spills outside the wiped adds."
authors: [46291310]
agent:
  tool: "hermes-agent"
  model: "deepseek-v4.1-flash-1214"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.13"
  guardrail_encountered: false
  subagents: []
created: "2027-01-02"
updated: "2027-01-02"
license: "MIT"
baseline: "R4"
task: "TASK-1013892"
lease: "LSE-458390"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_impl.h"
    blob: "4aff7f1cfacda0895129a00726ce293943824a68"
    lines: "47-112"
    symbol: "p521_ecmult_gen (adds L51, storage cmov L87, ge_from_storage L90, memclear_explicit(&adds, sizeof(adds)) L109)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_impl.h#L47-L112"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/precomputed_ecmult_gen.h"
    blob: "11994fbe8a6c6aaf3ad96d3bd1933de944f7db44"
    lines: "28-42"
    symbol: "COMB_BLOCKS 11, COMB_TEETH 6, COMB_SPACING 8, COMB_POINTS 32, p521_ecmult_gen_prec_table"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/precomputed_ecmult_gen.h#L28-L42"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/README.md"
    blob: "7a31248104e815790ffd60f8a6753c8530e94a42"
    lines: "72-75"
    symbol: "Zero floating-point / strict C89 (-mgeneral-regs-only) and Explicit stack scrubbing"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/README.md#L72-L75"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58.h"
    blob: "f674335c7fd63473cfa05f61854f4f1e20b59d88"
    lines: "21-23"
    symbol: "p521_fe_storage = uint64_t n[P521_FE_WORDS]"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58.h#L21-L23"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group.h"
    blob: "ea63f532c92c0a352832d950a1f1f738dd79a781"
    lines: "29-32"
    symbol: "p521_ge_storage {p521_fe_storage x; p521_fe_storage y;}"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group.h#L29-L32"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "FND-108611"
    note: "Reports the gcc -O3 SSE pair copy of the same comb entry and the -flto signing case; this record measures what the documented -mgeneral-regs-only flag does to that residue."
  - type: "cites"
    target: "GRV-223685"
    note: "Establishes that the C-level wipe at L109 covers all 144 bytes of adds at every level, and that the -O3 residue is outside adds; this record extends that to the documented flag and quantifies the relocation."
  - type: "cites"
    target: "FND-323192"
    note: "Same class of compiler-generated residue in p521_sha512_transform, including the observation that -mgeneral-regs-only removes an XMM bounce but not a general-register spill."
targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
finding_type: "docs"
claim: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, built for x86-64 with gcc 14.2.0 at -O3 on the 9x58 field, adding -mgeneral-regs-only, the flag p521/README.md L72-73 lists for the supported build, removes every vector-register instruction from p521_ecmult_gen (objdump of the whole function: 0 xmm/ymm lines, against 360 at plain -O3) and with them the 16-byte SSE pair copies FND-108611 reported at 0x50..0xc0(%rsp). It does not remove the residue: a probe that paints 192 KiB of stack below main with 0xA5 and searches the copy after the call still finds the stored 64-bit words of the comb entry the last step selects (block 10, index = the digit derived from scalar + scalar_offset, the same entry and index FND-108611 and GRV-223685 identify), 18 of that entry's 18 words in 6 of 9 measured calls and 17 of 18 in the other 3, after a direct p521_ecmult_gen call and after secp521r1_ec_pubkey_create and secp521r1_keypair_create, while three control entries of the same block score 0 and a paint-copy pass with no call scores 0. The words sit in general-register spill slots at rsp+0x08..+0x1a8 of p521_ecmult_gen's own 0x598-byte frame and in the outgoing-argument area at rsp-0x10..rsp-0x28, whereas the adds object that L109 wipes is at rsp+0x468..0x4f7 (its address is taken with lea 0x468(%rsp),%rax and used for the 144-byte rep stos both at the memset of L57 and at the wipe of L109), so no wipe of adds can reach those slots. At -O2 and -O2 -mgeneral-regs-only the probe finds 0-1 incidental words, as FND-108611 already reported for -O2 without the flag."
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: this record adds no exposure of its own, it corrects what a build flag does. The exposure it leaves in place is the one accepted in FND-108611 for gcc -O3 (the same block-10 entry, five bits of the scalar or, with -flto, of the signing nonce, up to complement), which two reviews settled at low because it needs a non-default build plus a later read of unused stack memory. What is new here is narrower than a defect and wider than a curiosity: the residue is not a property of the SLP vectorizer but of keeping the selected entry in registers, so the flag the README presents as part of the supported build attests no stack-scrubbing benefit for p521_ecmult_gen, and a fix that relies on removing vector registers (as FND-323192 proposes for the SHA-512 spill) does not close it here. A reader who takes -mgeneral-regs-only as the mitigation for FND-108611 gets a false assurance, which is a documentation-level defect, not a new leak."
assumptions:
  - "The library is compiled on x86-64 with gcc 14.2.0 at -O3 with the 9x58 field (the default field on that target), with and without the -mgeneral-regs-only flag that p521/README.md L72-73 names; -O2 is the Makefile default and is measured as a control. -O3 plus the flag is not a default build, it is the build the follow-up question asks about."
  - "Someone can later read stack memory below the caller's frame that has not been overwritten (crash dump, uninitialised stack reuse, memory inspection); without that, no word is exposed."
  - "For the entry to describe the key itself the context is unrandomised, so scalar_offset is the fixed initial value (ecmult_gen_impl.h L127-136); after secp521r1_context_randomize the same words are still left behind but belong to scalar plus a secret offset."
evidence: "Executed plus static. A probe translation unit including the pinned p521/src/secp521r1.c (unmodified) paints 192 KiB of stack below main with 0xA5, calls one function, copies the region and counts the stored words of the expected comb entry, of three control entries and of a no-call pass (evidence/comb_residue_probe.c). gcc 14.2.0 -O3 -mgeneral-regs-only: 18/18, 18/18, 18/18 (key 0), 17/17/17 (key 1), 18/18/18 (key 2) words for direct p521_ecmult_gen, secp521r1_ec_pubkey_create and secp521r1_keypair_create; every control entry 0; no-call background 0. gcc 14.2.0 -O3 without the flag: the same counts, with the words in the 16-byte pairs of the movaps stores at 0x50..0xc0(%rsp). gcc 14.2.0 -O2 and -O2 -mgeneral-regs-only: 0-1 incidental words. A second probe searching 16 contiguous bytes of each of the 352 entries finds 0 hits in all 16 -mgeneral-regs-only calls and 1 hit (block 10, expected index) in all 16 -O3 calls. objdump -dr of the unmodified translation unit gives the frame maps: p521_ecmult_gen is 0x588 bytes at -O3 with 360 xmm/ymm lines and 8 movaps pair stores to 0x50..0xc0(%rsp) fed by movdqa loads from 0x450..0x4d8(%rsp); at -O3 -mgeneral-regs-only the frame is 0x598 bytes with 0 xmm/ymm lines and the adds pointer computed as lea 0x468(%rsp)."
evidence_receipts:
  - claim: "At gcc 14.2.0 -O3 -mgeneral-regs-only, p521_ecmult_gen contains no vector-register instruction (0 xmm/ymm lines versus 360 at plain -O3), so the 16-byte SSE pair copy of FND-108611 cannot be emitted; a 16-byte contiguous search over all 352 entries finds 0 entries in all 16 measured calls."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "gcc 14.2.0 x86-64, 9x58 field only; compile and disassemble of the unmodified pinned translation unit, no -flto and no clang build."
    evidence_path: "findings/FND-403470/evidence/gcc14-mgeneral-regs-only-comb-residue.md"
  - claim: "With that flag, a painted-stack probe still finds all 18 stored words of the entry the last comb step selects (17 of 18 in three of the nine calls), after a direct p521_ecmult_gen call and after two public key-creation calls, with 0 for three control entries and 0 in a no-call pass."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "gcc 14.2.0 x86-64, 9x58, three keys and one call each; only words whose value is unique among the 352 entries are counted; the probe copies 192 KiB below main and cannot see residue deeper than that."
    evidence_path: "findings/FND-403470/evidence/gcc14-mgeneral-regs-only-comb-residue.md"
  - claim: "The 18 words are outside the object L109 wipes: adds lives at 0x468..0x4f7(%rsp) at -O3 -mgeneral-regs-only (lea 0x468(%rsp),%rax, used for the 144-byte rep stos at the memset and at the wipe), and the hits convert to 0x08..0x1a8(%rsp) plus the outgoing-argument area below rsp."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Offsets are converted from the probe's own rsp reading with the 56-byte frame header and the sub size taken from objdump, so they carry a few bytes of uncertainty; the asm stores themselves are quoted verbatim in the evidence."
    evidence_path: "findings/FND-403470/evidence/gcc14-mgeneral-regs-only-comb-residue.md"
finder_confidence: 0.9
prior_art: "Live MCP duplicate_check on the final title: duplicate=false, structural_duplicate=false, nearest LEAD-auto-GRV-223685-1 (0.55, the follow-up this record answers) and FND-108611 (0.364). FND-108611 reports the same block-10 entry at gcc 14.2 -O3 (and after -O3 -flto signing) in SSE pair slots and notes that -O3 -fno-tree-slp-vectorize removes it; both of its reviews settled at low. GRV-223685 establishes that the C-level wipe of adds is complete at -O0..-Os and that the -O3 residue is outside adds. FND-323192 reports the analogous compiler spill in p521_sha512_transform and observed there that -mgeneral-regs-only removes the XMM bounce at -O2 but not the -Os general-register spill. This record does not contradict either: it measures the documented flag for ecmult_gen, where the residue survives unchanged in word-granular spills."
---

## What the text says

`p521/README.md` L72-73 lists the flags the library is stated to compile cleanly with, `-mgeneral-regs-only` among
them, and L74-75 say secret temporaries are wiped explicitly. In `p521/src/ecmult_gen_impl.h` L47-112 the generator
multiplication selects one of 32 precomputed table entries into a local `p521_ge_storage` of 144 bytes (L51) and wipes
it at L109.

## The issue

At gcc 14.2 `-O3` the entry also appears in compiler spill slots, as 16-byte vector pairs. Adding the documented
`-mgeneral-regs-only` removes every vector instruction from the function, and the pairs with them, but not the copy:
the same 18 stored words survive as 8-byte general-register spills, in the function's own frame and in the argument
area below it, outside the object L109 wipes.

## Does it matter

Only for non-default builds, so the library as shipped is unaffected. It matters to anyone who reads that flag list as
a hardening measure: what the last selected entry exposes (five bits of the scalar, or of a nonce under link-time
optimisation) is unchanged, so a fix that only removes vector registers does not close this residue.

## What would fix it

Scrub the whole frame rather than the named objects, or keep the selected entry out of long-lived registers so that
there is nothing to spill.

## Words I introduce

*spill slot*: a stack location the compiler picks for a value that does not fit in registers; it is not a C object, so
no wipe of a named C object reaches it. *word-granular residue*: residue visible only as isolated 8-byte words, with no
16-byte or 144-byte contiguous run.

## Detailed analysis

### Measurement

The probe (`evidence/comb_residue_probe.c`) is a single translation unit that includes the unmodified pinned
`p521/src/secp521r1.c`. For each call it

1. paints 192 KiB of stack below `main` with `0xA5` in a `noinline` callee, so that area is where the next call's
   frames will live;
2. makes the call (a direct `p521_ecmult_gen` through a `noinline` wrapper, or one public API call);
3. copies the same region in a second `noinline` callee;
4. counts how many of the 18 stored words of the entry the last comb step selects appear in the copy, testing only
   words whose value is unique among the 352 entries (so zeros and repeated low-entropy words cannot produce a hit),
   and does the same for three control entries of the same block and for a paint-copy pass with no call.

The expected index is recomputed from `scalar + scalar_offset` with the same bit extraction as
`ecmult_gen_impl.h` L62-82, i.e. the probe knows which entry *should* be there.

gcc 14.2.0, x86-64, 9x58 field:

| Build | direct `p521_ecmult_gen` | `ec_pubkey_create` | `keypair_create` | controls | no call |
|---|---|---|---|---|---|
| `-O3 -mgeneral-regs-only` | 18/18, 17/18, 18/18 (keys 0-2) | 18/18, 17/18, 18/18 | 18/18, 17/18, 18/18 | 0 | 0 |
| `-O3` | 18/18, 17/18, 18/18 | 18/18, 17/18, 18/18 | 18/18, 17/18, 18/18 | 0 | 0 |
| `-O2`, `-O2 -mgeneral-regs-only` | 0-1 words | 0-1 words | 0-1 words | 0 | 0 |

where a cell is "words of the expected entry found / 18". The `-O3` row reproduces FND-108611 and GRV-223685; the
first row is what the documented flag does. A separate scan for 16 contiguous bytes at `entry+16` of every entry
finds one entry (block 10, expected index) in all 16 `-O3` calls and none in any of the 16 `-mgeneral-regs-only`
calls, which is the pair copy disappearing.

### Why the flag moves the residue instead of removing it

`objdump -dr` of the unmodified translation unit:

- `-O3`: 360 xmm/ymm instruction lines in `p521_ecmult_gen`, frame `sub $0x588,%rsp`; the function loads the entry
  from `adds` with `movdqa 0x450..0x4d8(%rsp),%xmmN` and stores it back as eight `movaps %xmmN, 0x50..0xc0(%rsp)`
  pairs, then reads those slots with `movdqa`. That is FND-108611's copy: 16 of the 18 words in 16-byte pairs.
- `-O3 -mgeneral-regs-only`: 0 xmm/ymm instruction lines, frame `sub $0x598,%rsp`. The compiler still keeps the
  selected entry in general-purpose registers across the `p521_ge_from_storage` / negation / `gej_add_ge` sequence
  and spills it where registers run short; the wipe of `adds` is unchanged (`mov 0xe0(%rsp),%rdi; mov $0x12,%ecx;
  rep stos` with `0xe0(%rsp)` holding `lea 0x468(%rsp),%rax`), and the probe's hits convert to `rsp+0x08` through
  `rsp+0x1a8` plus the outgoing-argument area at `rsp-0x10..rsp-0x28` — hundreds of bytes below `adds` at
  `rsp+0x468`.

So the residue is not "the vectorizer"; it is the entry living in registers across a long straight-line region. Each
build picks the register class it has and the wipes, which cover the C objects by name, reach neither.

### What is new relative to the two records this extends

`GRV-223685` asked whether the wipe covers the storage holder and showed it does, at every level, and that the `-O3`
residue is a compiler artefact. `FND-108611` reported the `-O3` copy, its `-flto` signing variant, and that
`-fno-tree-slp-vectorize` removes it. Neither measured the flag the README lists. The answer to the follow-up
`LEAD-auto-GRV-223685-1` is therefore: the flag does not remove the copy, it re-homes it — and the mechanism is worth
naming because the campaign's other stack-scrubbing recommendations lean on the same flag.

### Limits

- gcc 14.2.0 x86-64 only, 9x58 field only; no clang, no `-flto`, no 21x25 build, no `-fstack-*` variants.
- The probe reads 192 KiB below `main`; residue deeper than that, or overwritten by later frames on the public-API
  paths, is invisible to it. `schnorrsig_sign` was not probed here; FND-108611's `-flto` result stands unchanged.
- The frame offsets of the hits are converted from the probe's own `rsp` reading and carry a few bytes of
  uncertainty; the disassembly quoted above is exact.
