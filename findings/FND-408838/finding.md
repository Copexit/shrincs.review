---
id: "FND-408838"
type: "finding"
title: "Note 000002 karatsuba.py circuit() lane overflow, mutable cache, & bounds"
summary: "In Note 000002 writeup/arguments/field-counts/karatsuba.py lines 14-79, circuit() packs coefficients in 6-bit lanes without checking c < 32 (circuit([{0: 32}]) returns 7 instead of 5), run() uses mutable default matrix_cost={}, crashes on levels < 0, and skips width checks for levels > 3."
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
task: "TASK-185435"
lease: "LSE-465529"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Matches policy/severity.yaml (severity-4) low ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect'): writeup/arguments/field-counts/karatsuba.py is an operation-counting script rather than production library code, but circuit() silently corrupts its bit-packed within() test when coefficients reach 32, run() leaks a mutable default cache and crashes on levels < 0, and levels > 3 bypasses the 52-bit IFMA width assertion."
claim: "In notes/000002-fast-p521-p384/writeup/arguments/field-counts/karatsuba.py lines 14-79: (1) `circuit(wanted, rng, tries=10)` (lines 14-31) encodes each linear combination as a base-64 integer with a 5-bit lane guard `top = sum(32 * 64**i for i in range(11))` (line 17) and tests componentwise domination via `within = lambda h, k: (k + top - h) & top == top` (line 18) without validating `0 <= c < 32`. When any coefficient reaches 32 (e.g. `wanted = [{0: 32}]`), `k + top` carries out of bit 5 into bit 6, breaking `within()` so `circuit([{0: 32}], random.Random(1))` returns `7` additions instead of the true 5-step doubling chain (`1->2->4->8->16->32`); negative coefficients likewise borrow across lanes; (2) `def run(levels, rng, matrix_cost={}):` (lines 34, 78-79) uses a mutable default dict shared across calls; (3) `levels < 0` raises `KeyError` on `HEIGHT[min(levels, 2)]` (line 36) and leaves `c` unbound (`UnboundLocalError` at line 75), while `levels > 3` falls into the `levels >= 2` 9-block branch (line 69) yet skips the 52-bit IFMA operand check (`assert levels > 2 or ...`, line 52) and skips `circuit()` (`if levels < 3 else ...`, line 79)."
targets:
  - "SPC-waystone-pr3-python-ref"
  - "CON-bitcoin-waystone"
assumptions:
  - "Evaluated against anthropics/crypto-notes at PIN-R4-anthropic-000002 commit a9d52cd52f439085d5bcb306a8c318cd258878e9. writeup/arguments/field-counts/karatsuba.py (blob dddf858a25563b46d690b1f9db16aa7c6da5909c) was authenticated by exact 40-hex Git blob SHA-1."
  - "Verified directly by evaluating circuit([{0: 32}], random.Random(1)) (returns 7 instead of 5) and inspecting run() branches for levels < 0 and levels > 3."
evidence: "Verified directly from exact SHA-1-authenticated blob dddf858a25563b46d690b1f9db16aa7c6da5909c of PIN-R4-anthropic-000002 (anthropics/crypto-notes commit a9d52cd52f439085d5bcb306a8c318cd258878e9), writeup/arguments/field-counts/karatsuba.py lines 14-79."
finder_confidence: 0.99
prior_art: "Investigated under TASK-185435 on PIN-R4-anthropic-000002 (anthropics/crypto-notes commit a9d52cd52f439085d5bcb306a8c318cd258878e9). Cross-checked prior records on SPC-waystone-pr3-python-ref including FND-373219 and FND-372214: no prior finding covers writeup/arguments/field-counts/karatsuba.py."
pins:
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/writeup/arguments/field-counts/karatsuba.py"
    blob: "dddf858a25563b46d690b1f9db16aa7c6da5909c"
    lines: "14-79"
    symbol: "circuit, run"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/arguments/field-counts/karatsuba.py#L14-L79"
links:
  - type: "about"
    target: "SPC-waystone-pr3-python-ref"
  - type: "cites"
    target: "FND-373219"
    note: "Prior swarm record on SPC-waystone-pr3-python-ref; disjoint from note 000002 field-counts/karatsuba.py circuit and levels bugs."
---

## What the text says

In `writeup/arguments/field-counts/karatsuba.py`, `circuit(wanted, rng, tries=10)` (lines 14 through 31) packs 11 limb coefficients in base 64 with guard `top = sum(32 * 64**i for i in range(11))` and checks `within = lambda h, k: (k + top - h) & top == top`. `run(levels, rng, matrix_cost={})` (lines 34 through 81) indexes `HEIGHT[min(levels, 2)]`, asserts `levels > 2 or 0 <= x < 2**52 and 0 <= y < 2**52`, and caches `matrix_cost[levels]`.

## The issue

This finding concerns the note 000002 script rather than SHRINCS itself. First, `circuit()` never checks `0 <= c < 32`: when a coefficient reaches 32 (`[{0: 32}]`), `k + top` overflows bit 5 into lane 1, corrupting `within()` so `circuit([{0: 32}])` returns `7` instead of the true 5-addition doubling chain (`1, 2, 4, 8, 16, 32`), and negative coefficients borrow across lanes. Second, `matrix_cost={}` is a mutable default dict shared across calls. Third, `levels < 0` raises `KeyError` on `HEIGHT` and leaves `c` unbound, while `levels > 3` executes the level-2 branch while bypassing both the 52-bit width check and `circuit()`.

## Does it matter

Reusing `circuit()` on wider linear combinations silently returns inflated counts, and calling `run()` outside `0..3` either crashes or misreports operation counts.

## What would fix it

Validate `0 <= c < 32` in `circuit()` (or use tuple-based domination), replace `matrix_cost={}` with `None`, and assert `levels in (0, 1, 2, 3)` at the entry of `run()`.

## Words I introduce

None.

## Detailed Technical Analysis

- **`L17-18` (`circuit()` lane overflow):** Each 6-bit lane reserves bit 5 (`32`) as a borrow guard for `(k + top - h) & top == top`. For `wanted = [{0: 32}]`, `k = 32` already has bit 5 set, so `k + top` clears bit 5 (`64`), corrupting `within(h, k)` and causing `circuit([{0: 32}], random.Random(1))` to return `7` instead of `5`.
- **`L34, L36, L52, L69, L78-79` (`run()`):** Mutable default dict `matrix_cost={}` persists globally; `levels < 0` fails `HEIGHT[min(levels, 2)]` (`KeyError`); `levels > 3` runs the `levels >= 2` path (`L69`) without checking 52-bit IFMA bounds (`L52`) and without calling `circuit()` (`L79`).
