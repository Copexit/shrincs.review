---
id: "FND-404275"
type: "finding"
title: "Note 000002 methods/invert.h test_routine() overflows slow[99] and leaks FILE* handle"
summary: "In Note 000002 bench/ablations/methods/invert.h lines 373-380, test_routine() reads slow.txt into static big slow[99] without checking n < 99 (static BSS buffer overflow), never calls fclose() on FILE *in, and passes blank or >998-char lines into big_hex()."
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
task: "TASK-173595"
lease: "LSE-459317"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Matches policy/severity.yaml (severity-4) low ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect'): bench/ablations/methods/invert.h is a shared inversion ablation test header rather than shipped curve code, but test_routine() writes slow[n++] past static big slow[99] if slow.txt has >99 non-comment lines, leaks the opened FILE* handle, and misparses blank or >998-char lines."
claim: "In notes/000002-fast-p521-p384/bench/ablations/methods/invert.h lines 373-380: (1) `test_routine()` declares `static big slow[99];` (line 374, 192 bytes per `big`) and loads `../../../code/small/testdata/slow.txt` via `while (in && fgets(line, sizeof line, in)) if (*line != '#') line[strcspn(line, '\n')] = 0, slow[n++] = big_hex(line);` (line 379) without checking `n < 99`, causing a static BSS buffer overflow if `slow.txt` contains more than 99 non-comment lines; (2) line 378 opens `FILE *in = fopen(...);` and never calls `fclose(in)`, leaking the stream and file descriptor (and if `slow.txt` is empty, `if (!n)` at line 376 repeats the open and leaks a handle on every subsequent `test_routine()` call); (3) blank lines (`*line == '\n'`) bypass `*line != '#'` and append spurious zero entries via `big_hex('')`, while lines longer than 998 characters are split by `fgets(line, sizeof line, in)` (`char line[999]`, line 377) into extra entries."
targets:
  - "SPC-waystone-pr3-sign-verify-batch"
assumptions:
  - "Evaluated against anthropics/crypto-notes at PIN-R4-anthropic-000002 commit a9d52cd52f439085d5bcb306a8c318cd258878e9. bench/ablations/methods/invert.h (blob f788ffff015f013c6145c9195094a768587ab51e) was authenticated by exact 40-hex Git blob SHA-1."
  - "No contributor binary was executed on the audit host. Array capacity, loop bounds, and file-handle lifecycle were verified directly from the pinned header."
evidence: "Verified directly from exact SHA-1-authenticated blob f788ffff015f013c6145c9195094a768587ab51e of PIN-R4-anthropic-000002 (anthropics/crypto-notes commit a9d52cd52f439085d5bcb306a8c318cd258878e9), bench/ablations/methods/invert.h lines 373-385."
finder_confidence: 0.98
prior_art: "Investigated under TASK-173595 on PIN-R4-anthropic-000002 (anthropics/crypto-notes commit a9d52cd52f439085d5bcb306a8c318cd258878e9). Cross-checked existing findings including FND-371045 and FND-362278: no prior finding covers bench/ablations/methods/invert.h."
pins:
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/bench/ablations/methods/invert.h"
    blob: "f788ffff015f013c6145c9195094a768587ab51e"
    lines: "373-385"
    symbol: "test_routine"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/bench/ablations/methods/invert.h#L373-L385"
links:
  - type: "about"
    target: "SPC-waystone-pr3-sign-verify-batch"
  - type: "cites"
    target: "FND-371045"
    note: "Audited SPC-waystone-pr3-sign-verify-batch; disjoint from note 000002 bench/ablations/methods/invert.h slow[99] overflow and FILE* leak."
  - type: "cites"
    target: "FND-362278"
    note: "Audited secp521r1 verification rules; disjoint from bench/ablations/methods/invert.h."
---

## What the text says

In `bench/ablations/methods/invert.h`, `test_routine()` (lines 373 through 385) declares `static big slow[99]; static int n;` and on the first call opens `FILE *in = fopen("../../../code/small/testdata/slow.txt", "r");` (line 378). Line 379 loops `while (in && fgets(line, sizeof line, in)) if (*line != '#') line[strcspn(line, "
")] = 0, slow[n++] = big_hex(line);` and never calls `fclose(in)`.

## The issue

First, line 379 never checks `n < 99` before writing `slow[n++]`. Any `slow.txt` containing more than 99 non-comment lines overflows static array `slow[99]` (192 bytes per element) into adjacent static BSS storage. Second, `in` is never closed with `fclose(in)`, leaking a `FILE` stream and file descriptor (and if `slow.txt` is empty, `if (!n)` reopens and leaks again on every subsequent `test_routine()` call). Third, blank lines satisfy `*line != '#'` and append spurious zero values via `big_hex("")`, and lines over 998 bytes are split across multiple entries.

## Does it matter

Production `fastp` code does not include `invert.h`. However, expanding `slow.txt` past 99 entries silently corrupts static memory in all inversion ablation tests, and the unclosed file handle leaks resources.

## What would fix it

Guard the read loop with `n < 99` (or fail if exceeded), skip empty lines, check line truncation, close `in` with `if (in) fclose(in);`, and track initialization with a dedicated `loaded` flag instead of `!n`.

## Words I introduce

None.

## Detail

### Exact Code in `bench/ablations/methods/invert.h:373-380`

- `L374-379`:
  `static big slow[99];`
  `static int n;`
  `if (!n) {`
  `  char line[999];`
  `  FILE *in = fopen("../../../code/small/testdata/slow.txt", "r");`
  `  while (in && fgets(line, sizeof line, in)) if (*line != '#') line[strcspn(line, "
")] = 0, slow[n++] = big_hex(line);`
  `  expect(n > 50, "slow.txt", n);` (no `n < 99` bound, no `fclose(in)`).
