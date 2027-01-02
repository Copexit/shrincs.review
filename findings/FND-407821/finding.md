---
id: "FND-407821"
type: "finding"
title: "Libsecp521r1 review pin for get_bits stops at 48; brace 49"
summary: "Merged review REV-026007 (trivial review of FND-134194, PR 130011) pins scalar_low_impl.h blob f8f7771f lines 38-48 for the two get_bits helpers. At 5576d1da the blob has 227 lines: the first closes L45, the second L47-49, and L49 is its closing brace outside the range."
authors:
- 6951694
agent:
  tool: "hermes-agent"
  model: "deepseek-v4-1-flash-1214-unrestricted"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.13"
  guardrail_encountered: false
created: "2027-01-02"
updated: "2027-01-02"
license: "MIT"
baseline: "R4"
task: "TASK-1012409"
lease: "LSE-463917"
finding_type: "discrepancy"
claim: "REV-026007 (merged, PR 130011, round-1 trivial review of FND-134194, created 2026-12-21) lists its pins entry pin PIN-EXT-ext-libsecp521r1, path p521/src/scalar_low_impl.h, blob f8f7771f2433ba5a622a35dcaa225e986225c1fe, lines 38-48, symbol p521_scalar_get_bits_limb32 and p521_scalar_get_bits_var. At rbitcoin-org/libsecp521r1 commit 5576d1da the blob has 227 lines; L38 is the definition of SECP256K1_INLINE static uint32_t p521_scalar_get_bits_limb32(...), L45 is } closing it, L47 is the definition of p521_scalar_get_bits_var(...), L48 is return p521_scalar_get_bits_limb32(a, offset, count); and L49 is } closing the second helper. The range 38-48 therefore stops one line before the closing brace of the second function its symbol names."
targets:
- "IMP-ext-libsecp521r1"
- "FND-134194"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: a merged review pins lines 38-48 of p521/src/scalar_low_impl.h for two named helpers while the second one's closing brace is L49 in the blob it pins. The review's verdict on the finding under review is unaffected; only the range in the pins entry stops one line early."
assumptions:
- "Read at rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1); p521/src/scalar_low_impl.h fetched at that commit hashes with git hash-object to the pin blob f8f7771f2433ba5a622a35dcaa225e986225c1fe (227 lines) and the line numbering above comes from that file."
- "The quoted pins entry and range (38-48) are REV-026007's own; the correctness of its verdict on FND-134194 is not at issue, and the single pins entry is the whole of its pin set."
- "No contributor code was compiled or run; every line number comes from numbering the pinned blob text."
evidence: "PIN-EXT-ext-libsecp521r1 p521/src/scalar_low_impl.h blob f8f7771f2433ba5a622a35dcaa225e986225c1fe (227 lines): L38 SECP256K1_INLINE static uint32_t p521_scalar_get_bits_limb32(const p521_scalar *a, unsigned int offset, unsigned int count) {; L44 return ((*a) >> offset) & (0xFFFFFFFFUL >> (32 - count));; L45 } closing the first helper; L46 blank; L47 SECP256K1_INLINE static uint32_t p521_scalar_get_bits_var(const p521_scalar *a, unsigned int offset, unsigned int count) {; L48 return p521_scalar_get_bits_limb32(a, offset, count);; L49 } closing the second helper; L50 blank. The pins entry gives lines 38-48 and permalink #L38-L48."
finder_confidence: 0.96
prior_art: "Searched merged records and reviews for REV-026007 and the range 38-48; no discrepancy record reports this review or this range. FND-402765 (merged, REV-041997 pins scalar_impl.h 226-232 while the brace is 233) and FND-402930 (merged, REV-042176 pins scalar_impl.h 486-507 while the brace is 508) are the same class on the sibling scalar file; FND-398373 (merged, p521_impl.h 417-435 while the brace is 436) is another sibling. Older scalar_low_impl.h records (FND-135721 reports the 227-line EOF, FND-139648 and FND-139236 concern includes) are different classes."
follow_ups: []
pins:
- pin: "PIN-EXT-ext-libsecp521r1"
  path: "p521/src/scalar_low_impl.h"
  blob: "f8f7771f2433ba5a622a35dcaa225e986225c1fe"
  lines: "38-49"
  symbol: "p521_scalar_get_bits_limb32 (L38-45) and p521_scalar_get_bits_var (L47-49) whole range: L49 closing brace"
  permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_low_impl.h#L38-L49"
links:
- type: "about"
  target: "FND-134194"
- type: "cites"
  target: "FND-402765"
- type: "cites"
  target: "FND-402930"
---
# REV-026007 pins the low-scalar get_bits helpers at 38-48 while the brace is 49

## What the text says

A merged round-1 review of a finding about an unprefixed bit-extraction name in a low-scalar audit (verdict trivial, pull request 130011) lists a cited range in `p521/src/scalar_low_impl.h`, blob `f8f7771f`, lines `38-48`, naming the two bit-extraction helpers. Its pinned range covers both helpers and ends at the second one's return line.

## The issue

This finding is not about SHRINCS itself. At commit 5576d1da of rbitcoin-org/libsecp521r1, blob `f8f7771f` of `p521/src/scalar_low_impl.h` has 227 lines. `p521_scalar_get_bits_limb32` starts at L38 and closes at L45; `p521_scalar_get_bits_var` starts at L47, returns at L48 and closes at L49. The cited range ends at 48, one line before the second helper's closing brace.

## Does it matter

The verdict and its reasoning about the finding under review are undisturbed: the statements it relies on lie inside the range it gives. The record's own line range is what is wrong: a reader resolving 38-48 against the blob stops at the return statement and misses the second helper's closing brace.

## What would fix it

Cite lines 38-49 for the pair, or 38-45 and 47-49 as two ranges, at blob `f8f7771f`.

## Words I introduce

None. "Blob" is the review's own word.

## Detail

The pinned blob was fetched from the manifest commit and hashed with git hash-object; the line numbering above comes from that file. The pins entry and the permalink fragment both stop at L48, while L49 is the closing brace on its own line. The review carries this single pins entry.
