---
id: "FND-406271"
type: "finding"
title: "privkey_tweak_mul pin ends at 127, closing brace 128"
summary: "Merged finding FND-246678 lists as its sixth pins entry p521/src/eckey_impl.h blob ffa2d7c4 lines 124-127 for p521_eckey_privkey_tweak_mul. At 5576d1da the blob has 141 lines: L127 is return ret; and L128 is the closing brace."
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
task: "TASK-1012295"
lease: "LSE-462048"
finding_type: "discrepancy"
claim: "FND-246678 (merged finding on the e200z0 early-out multiply timing) lists as its sixth pins entry pin PIN-EXT-ext-libsecp521r1, path p521/src/eckey_impl.h, blob ffa2d7c46d333bc5c2ac4d9864092369fae28f3c, lines 124-127, symbol p521_eckey_privkey_tweak_mul: p521_scalar_mul(key, key, tweak), permalink ending #L124-L127. At rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 that blob has 141 lines and static int p521_eckey_privkey_tweak_mul(p521_scalar *key, const p521_scalar *tweak) runs L124-128: L124 is the definition line with the opening brace, L127 is return ret; and L128 is the closing brace, so the pin stops one line before the function it names ends."
targets:
- "IMP-ext-libsecp521r1"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: a merged finding pins lines 124-127 for p521_eckey_privkey_tweak_mul, a function whose closing brace is L128 at the blob it pins. The finding's claim and its evidence are undisturbed; the defect is the line range, the same class as merged informational discrepancies FND-401336 (schnorrsig main_impl.h 211-248, brace 249), FND-403007 (p521_fe_impl_inv 369-377, brace 378) and FND-401540 (fe_equal 25-34, brace 35) on the libsecp521r1 reference library."
assumptions:
- "Read at rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1); p521/src/eckey_impl.h fetched at that commit hashes with git hash-object to the pin blob ffa2d7c46d333bc5c2ac4d9864092369fae28f3c (141 lines) and the manifest lists that path at that blob."
- "The quoted pin entry is FND-246678's own (sixth of its eleven pins); the substance of that finding is not at issue, and its other ten pins are not audited here. Its first pin, p521/src/scalar_impl.h lines 288-333, is not part of this record."
- "No contributor code was compiled or run; every line number comes from numbering the pinned blob text."
evidence: "PIN-EXT-ext-libsecp521r1 p521/src/eckey_impl.h blob ffa2d7c46d333bc5c2ac4d9864092369fae28f3c (141 lines): L121 return 1;; L122 } closing the previous function; L123 blank; L124 static int p521_eckey_privkey_tweak_mul(p521_scalar *key, const p521_scalar *tweak) {; L125 int ret = !p521_scalar_is_zero(tweak);; L126 p521_scalar_mul(key, key, tweak);; L127 return ret;; L128 }; L129 blank; L130 static int p521_eckey_pubkey_tweak_mul(p521_ge *key, const p521_scalar *tweak) {. FND-246678's sixth pins entry reads path p521/src/eckey_impl.h, blob ffa2d7c46d333bc5c2ac4d9864092369fae28f3c, lines 124-127, symbol p521_eckey_privkey_tweak_mul: p521_scalar_mul(key, key, tweak), permalink ending #L124-L127."
finder_confidence: 0.96
prior_art: "Searched merged records and reviews for FND-246678, p521_eckey_privkey_tweak_mul and the range 124-127; no discrepancy record reports this range. FND-401336 (merged discrepancy, p521/src/modules/schnorrsig/main_impl.h 211-248, brace 249), FND-403007 (p521_fe_impl_inv 369-377, brace 378), FND-401540 (fe_equal 25-34, brace 35), FND-402473 (p521_scalar_add 266, brace 267), FND-401122 and FND-401342 are the same class on the libsecp521r1 reference library. FND-246678 is the merged finding that carries the short pin; its subject is the multiply timing, not this citation. This record checks that finding's own sixth pin range for the private-key tweak wrapper, a different function and range from those. On the task target IMP-ext-libsecp521r1 the prior records answer other libsecp521r1 questions; this finding checks the citation range of a merged record."
follow_ups: []
pins:
- pin: "PIN-EXT-ext-libsecp521r1"
  path: "p521/src/eckey_impl.h"
  blob: "ffa2d7c46d333bc5c2ac4d9864092369fae28f3c"
  lines: "124-128"
  symbol: "p521_eckey_privkey_tweak_mul whole function: L124 definition line, L127 return ret;, L128 closing brace"
  permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/eckey_impl.h#L124-L128"
links:
- type: "about"
  target: "IMP-ext-libsecp521r1"
- type: "cites"
  target: "FND-246678"
  note: "Merged finding whose sixth pin range is reported; its substance is not at issue."
- type: "cites"
  target: "FND-401336"
  note: "Merged discrepancy of the same closing-brace class on another libsecp521r1 record pin."
- type: "cites"
  target: "FND-403007"
  note: "Merged discrepancy of the same closing-brace class on the constant-time p521_fe_impl_inv pins."
- type: "cites"
  target: "FND-401540"
  note: "Merged discrepancy of the same closing-brace class on fe_equal."
- type: "cites"
  target: "FND-401122"
  note: "Merged discrepancy of the same closing-brace class on libsecp521r1."
- type: "cites"
  target: "FND-401342"
  note: "Merged discrepancy of the same closing-brace class on libsecp521r1."
---

# privkey_tweak_mul pin ends at 127, closing brace 128

## What the text says

A merged libsecp521r1 finding lists as its sixth `pins` entry `path: p521/src/eckey_impl.h`, blob `ffa2d7c4`, `lines: 124-127`, described as `p521_eckey_privkey_tweak_mul: p521_scalar_mul(key, key, tweak)`, with permalink ending `#L124-L127`.

## The issue

This finding is not about SHRINCS itself. At commit 5576d1da of rbitcoin-org/libsecp521r1, blob `ffa2d7c4` of `p521/src/eckey_impl.h` has 141 lines, and the function spans L124-128: L124 is the definition line with the opening brace, L126 calls the scalar multiply, L127 is `return ret;`, and L128 is the closing brace. The cited range stops one line before the function it names ends, and the next function starts at L130.

## Does it matter

The finding's claim and evidence are undisturbed; the multiply it discusses lies inside the range it gives. The record's own line range is what is wrong: a reader resolving 124-127 against the blob lands on the return and does not see the closing brace at L128.

## What would fix it

Cite lines 124-128 for this function at blob `ffa2d7c4`.

## Words I introduce

None. "Blob" is the record's own word.

## Detail

The pinned blob was fetched at the manifest commit and hashed; the line numbering above comes from that file. The record's own sixth pins entry is one of eleven. The other ten pins (scalar_impl.h 288-333, 129-149 and 73-102, schnorrsig main_impl.h 66 and 179, p521_impl.h 720, silentpayments main_impl.h 253 and 596, curves/secp521r1.h 62-64, p521/README.md 65-71) are not audited here.
