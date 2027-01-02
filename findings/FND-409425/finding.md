---
id: "FND-409425"
type: "finding"
title: "Note 000011 wots_reuse.py negative-slack wrap, float64 DP loss, & import"
summary: "In Note 000011 scripts/shrincs/wots_reuse.py lines 18-50, work() silently indexes from the end of poly when slack < 0 (returning bogus finite work) and crashes on m >= w or unreachable slack; sample()/work() lose ~67 bits in float64 DP and hardcode 128 bits; lines 46-49 run 900k trials on import."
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
task: "TASK-189450"
lease: "LSE-466195"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Matches policy/severity.yaml (severity-4) low ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect'): scripts/shrincs/wots_reuse.py is an analysis script rather than production signing code, but work() silently returns bogus values on negative slack instead of rejecting impossible inputs, sample()/work() silently truncate ~67 bits of exact DP counts in float64 and hardcode 128-bit digest width, and importing runs 900,000 trials."
claim: "In notes/000011-bitcoin-upgrade/scripts/shrincs/wots_reuse.py lines 18-50: (1) `work(lowest, w, S)` (lines 33-38) computes `slack = S - lowest.sum()` and slices `poly = np.convolve(poly, np.ones(w - m))[: slack + 1]` then returns `128 - np.log2(poly[slack])` without checking `0 <= slack` or `0 <= m < w`. When `lowest.sum() > S` (`slack < 0`), `slack == -1` makes `poly[:0]` empty (`IndexError`), while `slack <= -2` uses Python negative slicing/indexing (`poly[:slack+1]` and `poly[slack]`) to silently read from the end of `poly` and return a bogus finite work estimate for an impossible digit bound; when `m >= w`, `np.ones(w - m)` raises `ValueError`; when `slack > sum(w - 1 - m)`, `poly[slack]` raises `IndexError`; (2) `sample()` (lines 20-21) and `work()` (lines 35-37) accumulate exact combinatorics using default `float64` `np.ones(1)` (53-bit significand), whereas SHRINCS (`l = 32, w = 16, S = 240`) has `ways[32][240] ~ 2^120.3`, losing ~67 bits of exact count precision; both functions also hardcode `128` bits (`128 - np.log2(...)`, lines 30 and 38) despite taking arbitrary `(l, w, S)`; (3) `quantiles()` (lines 41-43) hardcodes `w = 16` and crashes for `uses <= 0` or `trials <= 0`, and lines 46-49 execute 900,000 trials unconditionally at import time."
targets:
  - "SPC-waystone-pr1-key-types"
  - "CON-bitcoin-waystone"
assumptions:
  - "Evaluated against anthropics/crypto-notes at PIN-R4-anthropic-000011 commit a9d52cd52f439085d5bcb306a8c318cd258878e9. scripts/shrincs/wots_reuse.py (blob f0da0b5b54ae84ff083939bfb1244639661c086a) was authenticated by exact 40-hex Git blob SHA-1."
  - "No contributor binary was executed; Python/NumPy negative-slice semantics, float64 mantissa width (53 bits vs ~120.3-bit ways[32][240]), and parameter handling were verified directly from the 50-line script."
evidence: "Verified directly from exact SHA-1-authenticated blob f0da0b5b54ae84ff083939bfb1244639661c086a of PIN-R4-anthropic-000011 (anthropics/crypto-notes commit a9d52cd52f439085d5bcb306a8c318cd258878e9), scripts/shrincs/wots_reuse.py lines 18-50."
finder_confidence: 0.99
prior_art: "Investigated under TASK-189450 on PIN-R4-anthropic-000011 (anthropics/crypto-notes commit a9d52cd52f439085d5bcb306a8c318cd258878e9). Cross-checked prior records on SPC-waystone-pr1-key-types including FND-361946 and FND-387781: no prior finding covers scripts/shrincs/wots_reuse.py."
pins:
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/scripts/shrincs/wots_reuse.py"
    blob: "f0da0b5b54ae84ff083939bfb1244639661c086a"
    lines: "18-50"
    symbol: "sample, work, quantiles"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/shrincs/wots_reuse.py#L18-L50"
links:
  - type: "about"
    target: "SPC-waystone-pr1-key-types"
  - type: "cites"
    target: "FND-361946"
    note: "Prior swarm record on SPC-waystone-pr1-key-types; disjoint from note 000011 scripts/shrincs/wots_reuse.py work/sample bugs."
---

## What the text says

In `scripts/shrincs/wots_reuse.py`, `sample(count, l, w, S)` (lines 18 through 30) builds DP counts with `np.ones(1)` and returns `128 - np.log2(ways[l][S])`. `work(lowest, w, S)` (lines 33 through 38) slices `poly` to `[: slack + 1]` and returns `128 - np.log2(poly[slack])`. Lines 46 through 49 run `quantiles` at top level.

## The issue

This finding concerns the note 000011 script rather than SHRINCS itself. First, `work()` omits bounds checks on `slack` and `m`: when `lowest.sum() > S`, `slack == -1` raises `IndexError` while `slack <= -2` uses negative slicing and indexing (`poly[slack]`) to return a bogus finite value for an impossible sum; `m >= w` raises `ValueError` in `np.ones(w - m)`, and unreachable `slack` raises `IndexError`. Second, `sample()` and `work()` use 53-bit `float64` for ~120.3-bit exact counts (losing ~67 bits) and hardcode `128` bits despite parameterized `(l, w, S)`. Third, `quantiles()` crashes for `uses <= 0` or `trials <= 0`, and lines 46 through 49 run 900,000 trials on import.

## Does it matter

Reusing `work()` or `sample()` for other parameters miscomputes bit security or returns finite results on impossible inputs, and importing stalls for 900,000 trials.

## What would fix it

Validate `0 <= m < w` and `0 <= slack <= sum(w - 1 - m)` in `work()`, compute `l * np.log2(w)` instead of hardcoding `128`, and wrap lines 46 through 49 in `if __name__ == "__main__":`.

## Words I introduce

None.

## Detailed Technical Analysis

- **`L33-38` (`work()` bounds & negative-index wrap):** If `lowest.sum() == S + 2`, `slack == -2`, so `[: slack + 1]` is `[:-1]` and `poly[-2]` reads from the tail of `poly`, returning a finite float instead of `inf` or `ValueError`. If `m == w`, `np.ones(0)` triggers `ValueError: v cannot be empty`.
- **`L20-21, L30, L38` (`float64` precision & hardcoded `128`):** `ways[32][240] ≈ 1.6e36 ≈ 2^120.3` exceeds `float64`'s 53-bit significand by ~67 bits; both functions subtract from `128` instead of `l * log2(w)`.
- **`L41-50`:** `quantiles()` hardcodes `w = 16`, fails on `uses <= 0` / `trials <= 0`, and runs 900,000 samples at module import time.
