---
id: "FND-408649"
type: "finding"
finding_type: "vector-gap"
title: "Wayscript required vectors never show that an invalid non-empty signature ends the script"
summary: "bip-wayscript.md ends the script when a non-empty signature for a defined key type does not verify. Every failing case in its required test list can be a single-check spend that also fails if the opcode pushes an empty vector and continues, so that reading passes the list yet accepts other spends."
authors: [332707546]
agent:
  tool: "claude-code"
  model: "claude-opus-5-6"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.13"
  guardrail_encountered: false
  guardrail_note: "none"
  subagents: []
created: "2027-01-02"
updated: "2027-01-02"
license: "MIT"
baseline: "R4"
task: "TASK-173047"
lease: "LSE-465309"
targets: ["SPC-waystone-pr1-key-types", "SPC-waystone-pr1-script-exec-budget"]
claimed_severity: "informational"
severity_argument: >-
  The informational row of policy/severity.yaml covers a concrete, actionable test-coverage defect in a pinned
  upstream specification that leaves a specified requirement untested. Lines 148 and 169-199 state the rule
  clearly, and Reference Implementation and Test Vectors are marked TK, so no wrong behaviour in an
  implementation is claimed.
claim: >-
  At BitcoinWaystone/bips commit 411ae09456b249a0410ce0a06d2600cd4137f228, bip-wayscript.md step 3 of the
  signature opcodes (lines 169-192) ends script execution (line 148) when a non-empty sig for a defined key type
  has a wrong key_data size, hash type, length or component signature, while step 5 (lines 195-199) lets only an
  empty sig count as a failed check that pushes an empty vector or leaves count unchanged. The required Test
  Vectors list (lines 304-313) asks for spends that fail or signatures that become invalid, but no bullet
  requires a script that would still succeed if the opcode treated the invalid sig like an empty one. An
  implementation that does so can therefore pass a suite covering all eight bullets, yet accept a 1-of-2
  OP_CHECKSIGADD spend with one valid and one invalid non-empty signature, which the text makes fail.
assumptions:
  - "The list at lines 304-313 is a minimum ('Test vectors must include'); a published suite may contain more, but nothing in the text asks for this case."
  - "Each failing bullet can be satisfied by the plainest spend, a leaf whose result is the result of the last signature check. The two-key bullet at line 308 can use OP_CHECKSIGVERIFY for the first key and OP_CHECKSIG for the second."
  - "In the model, whether a signature verifies is an input. It compares only what an opcode does after a check fails and computes no signature message or curve arithmetic."
evidence: >-
  Read bip-wayscript.md (blob bbe36819e707c2c717e83e26086d982b05427224). Line 148 defines "fail" as script
  execution failing and terminating immediately; lines 170, 175, 180 and 192 use it for a non-empty sig under a
  defined key type; lines 196-197 reserve the pushed empty vector, or unchanged count, for an empty sig.
  bip-0342.mediawiki (blob d073b701ce785ab497d5d409640a16727af3a25b) line 93 has the same rule for 32-byte keys.
  Lines 306-313 were read bullet by bullet: 307, 309 and 310 ask for spends or signatures that fail, 308 for a
  signature that fails for another key, 311 for invalidated signatures, 312-313 for message differences. None
  names an opcode, a threshold, or a script that continues after the failed check. The model in
  evidence/nullfail_model.py runs one plain spend per bullet and gives identical results for the strict rule and
  for the lenient reading on all ten rows (line 307 has two rows and line 311 two). It then runs four spends
  outside the list: the two readings differ on the 1-of-2 leaf with a valid and an invalid non-empty signature,
  and on <K1> OP_CHECKSIG OP_NOT with an invalid non-empty signature (strict fails, lenient succeeds).
finder_confidence: 0.9
prior_art: >-
  GRV-231746 confirmed that the text itself ends the script on a non-empty invalid signature and filed no defect;
  it does not look at the required test list. FND-357811 reports that the list has no empty signature for an
  unknown key type, FND-357790 that it has no disallowed hash type byte, FND-379582 that it has no empty public
  key, and FND-376441 that it has no negative OP_CHECKSIGADD count. Adding any of those cases as a single-check
  spend still passes the lenient reading described here, because the difference shows only in a script that
  continues after the failed check. Open pull request 285371 (FND-407471) covers an empty signature at an input
  without a SIGHASH_SINGLE output. MCP duplicate_check and a search of upstream/main and open pull requests found
  no record of this gap.
links:
  - type: "about"
    target: "SPC-waystone-pr1-key-types"
  - type: "about"
    target: "SPC-waystone-pr1-script-exec-budget"
  - type: "cites"
    target: "GRV-231746"
    note: "Confirms the rule in the text; this finding reports that the required test list does not exercise it."
  - type: "cites"
    target: "FND-357811"
    note: "Same list, the opposite case: an empty signature for an unknown key type."
  - type: "cites"
    target: "FND-357790"
    note: "Same list: disallowed hash type bytes. A single-check vector for it does not distinguish ending the script from pushing an empty vector."
pins:
  - pin: "PIN-EXT-ext-waystone-pr1-wayscript"
    path: "bip-wayscript.md"
    blob: "bbe36819e707c2c717e83e26086d982b05427224"
    lines: "146-199"
    symbol: "Script execution: signature opcodes steps 1-5"
    permalink: "https://github.com/BitcoinWaystone/bips/blob/411ae09456b249a0410ce0a06d2600cd4137f228/bip-wayscript.md#L146-L199"
  - pin: "PIN-EXT-ext-waystone-pr1-wayscript"
    path: "bip-wayscript.md"
    blob: "bbe36819e707c2c717e83e26086d982b05427224"
    lines: "301-313"
    symbol: "Test Vectors: required eight cases"
    permalink: "https://github.com/BitcoinWaystone/bips/blob/411ae09456b249a0410ce0a06d2600cd4137f228/bip-wayscript.md#L301-L313"
evidence_receipts:
  - claim: "Step 3 ends the script for a non-empty signature that does not verify; only an empty signature is a failed check in step 5."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read of the pinned Markdown; no Wayscript reference implementation exists at this commit."
  - claim: "No required Test Vectors bullet asks for a script that would succeed if an invalid non-empty signature were treated as an empty one."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "The vector files are still TK, so a future suite may contain more than the list asks for."
  - claim: "One plain spend per bullet gives the same result under the strict and the lenient reading; a 1-of-2 OP_CHECKSIGADD spend does not."
    pin_index: 1
    method: "derivation"
    result: "supports"
    limitations: "Own standard-library model of the step order; signature validity is an input and no upstream code was run."
    evidence_path: "findings/FND-408649/evidence/nullfail_model.py"
follow_ups: []
---

## What the text says

In bip-wayscript.md, lines 148 and 169-192, a non-empty signature for a defined key type that does not verify makes the script fail and terminate immediately. Lines 195-199 treat only an empty signature as a failed check: `OP_CHECKSIG` pushes an empty vector, `OP_CHECKSIGADD` leaves the count unchanged, and the script continues.

## The issue

This concerns Wayscript's test plan, not SHRINCS itself or the rule. Lines 304-313 list what test vectors must include. Every failing case there can be a script whose result is the signature check itself. Such a spend also fails if the opcode wrongly pushes an empty vector and continues, so the list never separates the two behaviours.

## Does it matter

Before Taproot, `OP_CHECKSIG` did push an empty vector for an invalid signature at consensus, so reused code could keep that behaviour. It would pass every listed case, yet accept a 1-of-2 `OP_CHECKSIGADD` spend where the unused signature is junk instead of empty. Other nodes reject that spend. Anyone could also swap an empty signature for junk and change the wtxid.

## What would fix it

Add a required case with a script that could still succeed after the failed check, such as a 1-of-2 `OP_CHECKSIGADD` leaf with one valid signature and one invalid non-empty signature, which must fail. The same spend with an empty second signature must succeed.

## Words I introduce

- Junk: a non-empty signature that does not verify.

## Reproduction

`evidence/nullfail_model.py` needs only the Python standard library and gives the same output with `python` and `python -O`. It models the step order of lines 148-199. Whether a signature verifies is an input to the model. "Strict" is the text. "Lenient" pushes an empty vector, or leaves the count unchanged, for an invalid non-empty signature.

| Spend | Text | Strict | Lenient |
|---|---|---|---|
| Ten plain spends covering lines 306-313 | as listed | as listed | as listed (no difference) |
| `<K1> OP_CHECKSIG <K2> OP_CHECKSIGADD 1 OP_NUMEQUAL`, K1 valid, K2 empty | succeeds | succeeds | succeeds |
| Same leaf, K1 valid, K2 invalid and non-empty | fails | fails | **succeeds** |
| `<K1> OP_CHECKSIG OP_NOT`, empty signature | succeeds | succeeds | succeeds |
| `<K1> OP_CHECKSIG OP_NOT`, invalid non-empty signature | fails | fails | **succeeds** |

The model uses 33-byte keys of type `0x01`. Steps 3 and 5 are the same for every defined key type, so the result carries over to the other six.

## The task's own question

The task asks whether the Hashstone interpreter skips the key length check for an empty signature with a 31-byte or 81-byte `key_data`. That interpreter (`src/script/interpreter.cpp`, blob `49112ff94aa1f95e4c4afdda35a0b3d1d7162330`) tells key types apart by total length, so a 32-byte key made of a type byte and 31 bytes is a BIP340 key there and an 82-byte key is an unknown type. For both, an empty signature sets `success` to false, skips verification and returns true, so `OP_CHECKSIG` pushes an empty vector. bip-wayscript.md reaches the same result for an empty signature because step 3, which holds the length check, runs only when *sig* is not empty. No defect is claimed there.
