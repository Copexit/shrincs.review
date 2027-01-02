---
id: "FND-408836"
type: "finding"
title: "Note 000002 table-plans/execute.py stale-scale N bug, k=0 crash, & import"
summary: "In Note 000002 writeup/arguments/table-plans/execute.py lines 45-98, line 77 mixes stale scale r-1 N[v] with scale r Xw when neither u nor v is in keep_n, empty round k=0 crashes den[0] with IndexError, doubling v=1 raises KeyError, and lines 90-98 run on import with 2^|asked| cost."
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
task: "TASK-184073"
lease: "LSE-465528"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Matches policy/severity.yaml (severity-4) low ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect'): writeup/arguments/table-plans/execute.py is an offline plan verifier rather than production C code, but line 77 silently mixes mismatched Jacobian scales when neither operand is in keep_n, empty rounds and v=1 doublings crash with IndexError/KeyError, and importing the module opens 'out/tables.txt' unconditionally."
claim: "In notes/000002-fast-p521-p384/writeup/arguments/table-plans/execute.py lines 45-98: (1) inside `run()`, line 71 lifts `N[v]` from scale `r - 1` to scale `r` only for `v in keep_n`, and line 77 computes `Nw = 2 * m(s, X[u][0] - Xw) - N[u][0] if u in keep_n else 2 * m(s, X[v][0] - Xw) - sg * N[v][0]` without checking `u in keep_n or v in keep_n`. When neither `u` nor `v` is in `keep_n` (e.g. `rounds = [([(3, '+', 2, 1)], set())]`), `N[v][0]` remains at stale scale `r - 1` while `X[v][0] - Xw` is at scale `r`, silently corrupting `Nw` (`X[3]` matches `3G` while `N[3]` fails the affine check at line 86, whereas `keep_n = {1}` or `{2}` both pass); (2) when a round has no pairs and no doublings (`k = len(den) == 0`, line 64), line 65 (`pre, suf = [1, den[0]], [1, den[-1]]`) raises `IndexError`; (3) `line` is initialized only with `{2: ...}` (line 22), so doubling `v = 1` in round 1 raises `KeyError: 1` inside `slope()` (line 46); (4) lines 90-98 execute at import time without an `if __name__ == '__main__':` guard, leave the file handle unclosed (`open(...).read()`, crashing with `FileNotFoundError` if `out/tables.txt` is absent), and enumerate all `2**len(asked)` combinations at line 97 with no cap."
targets:
  - "SPC-waystone-pr3-test-vectors"
assumptions:
  - "Evaluated against anthropics/crypto-notes at PIN-R4-anthropic-000002 commit a9d52cd52f439085d5bcb306a8c318cd258878e9. writeup/arguments/table-plans/execute.py (blob 583f94c883b33f75364c69043c69dfdde6ab6279) was authenticated by exact 40-hex Git blob SHA-1."
  - "Verified directly by calling run() on synthetic rounds: ([(3, '+', 2, 1)], set()) vs keep_n={1}/{2}, empty round ([], set()), and doubling v=1."
evidence: "Verified directly from exact SHA-1-authenticated blob 583f94c883b33f75364c69043c69dfdde6ab6279 of PIN-R4-anthropic-000002 (anthropics/crypto-notes commit a9d52cd52f439085d5bcb306a8c318cd258878e9), writeup/arguments/table-plans/execute.py lines 22, 45-98."
finder_confidence: 0.99
prior_art: "Investigated under TASK-184073 on PIN-R4-anthropic-000002 (anthropics/crypto-notes commit a9d52cd52f439085d5bcb306a8c318cd258878e9). Cross-checked prior records on SPC-waystone-pr3-test-vectors including FND-358231 and FND-358593: no prior finding covers writeup/arguments/table-plans/execute.py."
pins:
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/writeup/arguments/table-plans/execute.py"
    blob: "583f94c883b33f75364c69043c69dfdde6ab6279"
    lines: "45-98"
    symbol: "slope, run"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/arguments/table-plans/execute.py#L45-L98"
links:
  - type: "about"
    target: "SPC-waystone-pr3-test-vectors"
  - type: "cites"
    target: "FND-358231"
    note: "Prior swarm record on SPC-waystone-pr3-test-vectors; disjoint from note 000002 table-plans/execute.py stale-scale N and crash bugs."
---

## What the text says

In `writeup/arguments/table-plans/execute.py`, `run()` lifts `N[v]` to round `r` only for `v in keep_n` (line 71) and computes `Nw = 2 * m(s, X[u][0] - Xw) - N[u][0] if u in keep_n else 2 * m(s, X[v][0] - Xw) - sg * N[v][0]` (line 77). Line 65 indexes `den[0]`, `slope()` reads `line[v]` (line 46, initialized only for `2` at line 22), and lines 90 through 98 open `out/tables.txt` at module scope and iterate all subsets of `asked`.

## The issue

This finding concerns the note 000002 verifier script rather than SHRINCS itself. First, line 77 never asserts `u in keep_n or v in keep_n`: when neither operand is in `keep_n` (e.g., `3 = 2 + 1` with `keep_n = set()`), `N[v][0]` stays at scale `r - 1` while `X[v][0] - Xw` is at scale `r`, corrupting `Nw` (`X[3]` passes while `N[3]` fails). Second, an empty round (`k == 0`) crashes `den[0]` with `IndexError`, and doubling `v = 1` raises `KeyError: 1`. Third, lines 90 through 98 execute on import with an unclosed file and unbounded `2^len(asked)` enumeration.

## Does it matter

Malformed or hand-edited plans trigger silent scale mixing or unhandled exceptions instead of clear validation errors, and `execute` cannot be imported cleanly.

## What would fix it

Assert `u in keep_n or v in keep_n` before line 77, skip empty rounds (`k == 0`), guard `v in line`, and wrap lines 90 through 98 in `if __name__ == "__main__":` using `with open(...)`.

## Words I introduce

None.

## Detailed Technical Analysis

- **Stale-scale `Nw` mixing (`L71, L77`):** Verified directly on `rounds = [([(3, '+', 2, 1)], keep)]`, `top = 3`:
  - `keep = {1}` -> `X[3]` matches `3G`, `N[3]` matches `3G` (`True, True`).
  - `keep = {2}` -> `X[3]` matches `3G`, `N[3]` matches `3G` (`True, True`).
  - `keep = set()` -> `X[3]` matches `3G`, `N[3]` is corrupted (`True, False`, `AssertionError: 3` at `L86`) because `N[1][0]` was never multiplied by `cubed(0, 1)`.
- **Edge-case crashes (`L46, L65`) & import-time side effects (`L90-98`):** `rounds = [([], set())]` raises `IndexError` at `L65`; `rounds = [([(2, '*', 1, 1)], set())]` raises `KeyError: 1` at `L46`; importing executes `open('out/tables.txt').read()` and loops `2**len(asked)` times at `L97`.
