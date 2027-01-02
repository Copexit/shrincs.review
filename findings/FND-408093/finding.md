---
id: "FND-408093"
type: "finding"
title: "Note 000002 methods/digits.c signed ONES << 7 UB & unguarded AVX-512BW/GFNI"
summary: "In Note 000002 bench/ablations/methods/digits.c lines 12-15 and 82-104, ONES (signed 64-bit) is left-shifted by 7 in signs() into bit 63 (C11/C17 UB; line 59 casts (uint64_t)ONES << 7), and test()/timing() call avx2/avx512bw/gfni functions without CPUID checks."
authors: [88960774]
agent:
  tool: "antigravity"
  model: "gemini-3-pro"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.12"
  guardrail_encountered: false
created: "2027-01-02"
updated: "2027-01-02"
license: "MIT"
baseline: "R4"
task: "TASK-175437"
lease: "LSE-464567"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Matches policy/severity.yaml (severity-4) low ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect'): bench/ablations/methods/digits.c is a comb-transposition microbenchmark rather than production library code, but signs() triggers C11/C17 signed left-shift undefined behavior on every call (caught by UBSan) and test()/timing() crash with SIGILL on x86-64 CPUs lacking AVX-512BW or GFNI."
claim: "In notes/000002-fast-p521-p384/bench/ablations/methods/digits.c lines 12-15, 59, and 82-104 (with check.h lines 163-171): (1) line 12 defines `#define ONES 0x0101010101010101` without an unsigned suffix; under C11/C17 section 6.4.4.1p5, `0x0101010101010101` (`72340172838076673 < 2^63`) has signed 64-bit type (`long int` on LP64, `long long int` on LLP64). In `signs()` (line 15), `ONES << 7` evaluates `0x0101010101010101 << 7 = 0x8080808080808080`, shifting a `1` into bit 63 (the sign bit), which is undefined behavior under C11/C17 section 6.5.7p4 (note that line 59 inside `swaps512()` explicitly writes `(uint64_t)ONES << 7`, confirming the unsigned cast was omitted in line 15); (2) `test()` (lines 82-97) and `timing()` (lines 99-104) unconditionally execute all seven `forms[]` entries, including `compare` (target 'avx2', L61), `affine` (target 'avx512bw,gfni', L70), and `swaps512` (target 'avx512bw', L55), with no runtime CPU feature check in either `digits.c` or `check.h` (`main()`, lines 165-171); line 5 (`// needs: avx2 avx512bw gfni`) is only a comment, so running the binary directly on any x86-64 host lacking AVX-512BW or GFNI terminates with `SIGILL`."
targets:
  - "SPC-waystone-pr3-encodings-xsha256"
  - "CON-bitcoin-waystone"
assumptions:
  - "Evaluated against anthropics/crypto-notes at PIN-R4-anthropic-000002 commit a9d52cd52f439085d5bcb306a8c318cd258878e9. bench/ablations/methods/digits.c (blob 9ace9b5a72095b94987169a6f711066495793c25) and check.h (blob fcaf19c822a662ff28501cd55995197f37562ad8) were authenticated by exact 40-hex Git blob SHA-1."
  - "No contributor binary was executed on the audit host; C11/C17 integer-constant typing, shift rules, and control flow were verified directly from the pinned source."
evidence: "Verified directly from exact SHA-1-authenticated blobs 9ace9b5a72095b94987169a6f711066495793c25 (digits.c lines 12-15, 55-74, 82-104) and fcaf19c822a662ff28501cd55995197f37562ad8 (check.h lines 163-171) of PIN-R4-anthropic-000002 (anthropics/crypto-notes commit a9d52cd52f439085d5bcb306a8c318cd258878e9)."
finder_confidence: 0.99
prior_art: "Investigated under TASK-175437 on PIN-R4-anthropic-000002 (anthropics/crypto-notes commit a9d52cd52f439085d5bcb306a8c318cd258878e9). Cross-checked prior records on SPC-waystone-pr3-encodings-xsha256 including FND-361915 and FND-362278: no prior finding covers bench/ablations/methods/digits.c."
pins:
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/bench/ablations/methods/digits.c"
    blob: "9ace9b5a72095b94987169a6f711066495793c25"
    lines: "12-15"
    symbol: "ONES, signs"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/bench/ablations/methods/digits.c#L12-L15"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/bench/ablations/methods/digits.c"
    blob: "9ace9b5a72095b94987169a6f711066495793c25"
    lines: "55-104"
    symbol: "swaps512, compare, affine, test, timing"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/bench/ablations/methods/digits.c#L55-L104"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/bench/ablations/methods/check.h"
    blob: "fcaf19c822a662ff28501cd55995197f37562ad8"
    lines: "163-171"
    symbol: "main"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/bench/ablations/methods/check.h#L163-L171"
links:
  - type: "about"
    target: "SPC-waystone-pr3-encodings-xsha256"
  - type: "cites"
    target: "FND-361915"
    note: "Prior swarm record on SPC-waystone-pr3-encodings-xsha256; disjoint from note 000002 bench/ablations/methods/digits.c UB and unguarded SIMD calls."
---

## What the text says

In `bench/ablations/methods/digits.c`, line 12 defines `ONES` as `0x0101010101010101` without an unsigned suffix, and `signs()` (line 15) returns `x ^ (~x >> 7 & ONES) * 127 ^ ONES << 7`. By contrast, `swaps512()` (line 59) explicitly casts `(uint64_t)ONES << 7`. `test()` (lines 82 through 97) and `timing()` (lines 99 through 104) run all seven `forms[]` entries, including `avx2`, `avx512bw`, and `gfni` target functions, invoked directly from `check.h` `main()` (lines 165 through 171).

## The issue

This finding concerns the note 000002 ablation benchmark rather than SHRINCS itself. First, `0x0101010101010101` fits in signed 64-bit integer type under C11/C17 rules, so `ONES << 7` at line 15 shifts a 1 bit into bit 63 (`0x8080808080808080`), which is signed left-shift undefined behavior on every call to `signs()` (triggered by `bits`, `gather`, `spread`, `swaps`, and `compare`). Second, neither `digits.c` nor `check.h` performs runtime CPU feature detection before calling `compare`, `swaps512`, or `affine`, causing `SIGILL` on any x86-64 CPU without AVX-512BW or GFNI.

## Does it matter

Building with `-fsanitize=undefined` fails immediately inside `signs()`, and running the standalone binary on non-AVX-512BW/GFNI x86-64 machines crashes instead of skipping unsupported forms.

## What would fix it

Define `#define ONES 0x0101010101010101ull` at line 12, and guard `compare`, `swaps512`, and `affine` in `test()` and `timing()` with `__builtin_cpu_supports("avx2")`, `"avx512bw"`, and `"gfni"`.

## Words I introduce

None.

## Detailed Technical Analysis

- **`L12, L15` vs `L59`:** `0x0101010101010101` (`72340172838076673 < 2^63 - 1`) is a signed `long int` (LP64) or `long long int` (LLP64) per ISO C11/C17 section 6.4.4.1p5. Evaluating `ONES << 7` attempts to compute `72340172838076673 * 128 = 9259542123273814144 > INT64_MAX`, violating section 6.5.7p4. Line 59 (`^ (uint64_t)ONES << 7`) already shows the author recognized the type issue in `swaps512()` but left `ONES` untyped in line 12 and uncast in `signs()`.
- **`L5, L55-74, L82-104` and `check.h:163-171`:** `check.h` `main()` calls `test()` and `timing()` directly without checking CPU capabilities; line 5 `// needs: avx2 avx512bw gfni` is only a build-script comment, so direct execution on pre-AVX-512BW/GFNI x86-64 CPUs faults with `SIGILL` on `forms[5]` (`affine`) or `forms[6]` (`swaps512`).
