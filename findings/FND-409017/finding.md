---
id: "FND-409017"
type: "finding"
finding_type: "vector-gap"
title: "Wayscript required vectors never leave an extra element on the stack at the end of a script"
summary: "Wayscript inherits BIP 342's last step: exactly one element may be left and it must be true. No required test vector ends with more than one element, so a verifier that looks only at the top element passes the list, yet accepts spends with added witness elements that other nodes reject."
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
task: "TASK-190083"
lease: "LSE-465707"
targets: ["SPC-waystone-pr1-large-elements"]
claimed_severity: "informational"
severity_argument: >-
  The informational row of policy/severity.yaml covers a concrete, actionable test-coverage defect in a pinned
  upstream specification that leaves a specified requirement untested. Line 146 of bip-wayscript.md and line 66 of
  bip-0342.mediawiki state the rule clearly, and Reference Implementation and Test Vectors are marked TK, so no
  wrong behaviour in an implementation is claimed.
claim: >-
  At BitcoinWaystone/bips commit 411ae09456b249a0410ce0a06d2600cd4137f228, bip-wayscript.md line 146 applies BIP342
  from opcode decoding on, which includes its final step: bip-0342.mediawiki line 66 fails a script unless exactly
  one element is left and it is true. bip-wayscript.md lines 526-530 rely on that final check. None of the eight
  bullets in the required Test Vectors list (lines 304-313) asks for a spend that ends with more than one element.
  An implementation that only checks that the top element is true can therefore pass a suite covering all eight
  bullets, yet accept a valid signature with an unused witness element below it, which the text rejects.
assumptions:
  - "The list at lines 304-313 is a minimum ('Test vectors must include'); a published suite may contain more, but nothing in the text asks for this case."
  - "Each bullet can be satisfied by the plainest spend, a leaf of signature checks whose witness holds exactly the signatures it consumes."
  - "In the model, whether a non-empty signature verifies is an input. Budget and size limits are not modelled."
evidence: >-
  Read bip-wayscript.md (blob bbe36819e707c2c717e83e26086d982b05427224) lines 144-148, 200-223, 301-313 and
  517-531, and bip-0342.mediawiki (blob d073b701ce785ab497d5d409640a16727af3a25b) lines 55-67. Neither change in
  bip-wayscript.md touches the final step. Lines 306-313 were read bullet by bullet: they vary the key type, the
  signature, the Merkle path and annexes, and none mentions an unused element or the final stack.
  evidence/finalstack_model.py runs 12 plain spends for the eight bullets with the rule of the text and with a
  verifier that checks only the top element. All results agree. They differ on three spends outside the list, which
  the text rejects and the top-only verifier accepts: a valid signature with a non-empty or an empty unused element
  below it, and a leaf that pushes 0x01 after a successful check.
finder_confidence: 0.88
prior_art: >-
  GRV-216951 and GRV-231260 confirm that the final step applies unchanged in a Wayscript leaf, and neither looks at
  the required vectors. Other inherited BIP342 rules missing from the same list were accepted: FND-388334
  (non-minimal OP_IF argument), FND-388415 (disabled opcodes) and FND-378975 (more than 201 opcodes). FND-357848
  asks for the element size cap and the large-element opcode rules, which do not involve the final step. FND-067989
  reports that bitcoin-dev's P2MR vectors neither add nor drop a witness element for a single-key leaf; that is a
  different artifact with its own vectors. MCP duplicate_check and a search of upstream/main and open pull requests
  found no finding for this gap in the Wayscript list.
links:
  - type: "about"
    target: "SPC-waystone-pr1-large-elements"
  - type: "cites"
    target: "GRV-231260"
    note: "Confirms that an element left beside the result fails; this finding reports that no required vector exercises it."
  - type: "cites"
    target: "GRV-216951"
    note: "Confirms that the final step is unconditional in a Wayscript leaf."
  - type: "cites"
    target: "FND-388334"
    note: "Same list, a different inherited BIP342 rule."
  - type: "cites"
    target: "FND-357848"
    note: "Same list and target: size cap and large-element opcode rules, not the final step."
pins:
  - pin: "PIN-EXT-ext-waystone-pr1-wayscript"
    path: "bip-wayscript.md"
    blob: "bbe36819e707c2c717e83e26086d982b05427224"
    lines: "144-148"
    symbol: "Script execution: apply BIP342 from opcode decoding on"
    permalink: "https://github.com/BitcoinWaystone/bips/blob/411ae09456b249a0410ce0a06d2600cd4137f228/bip-wayscript.md#L144-L148"
  - pin: "PIN-EXT-ext-waystone-pr1-wayscript"
    path: "bip-wayscript.md"
    blob: "bbe36819e707c2c717e83e26086d982b05427224"
    lines: "301-313"
    symbol: "Test Vectors: required eight cases"
    permalink: "https://github.com/BitcoinWaystone/bips/blob/411ae09456b249a0410ce0a06d2600cd4137f228/bip-wayscript.md#L301-L313"
  - pin: "PIN-EXT-ext-waystone-pr1-wayscript"
    path: "bip-0342.mediawiki"
    blob: "d073b701ce785ab497d5d409640a16727af3a25b"
    lines: "55-67"
    symbol: "Validation steps, including the exactly-one-true-element rule"
    permalink: "https://github.com/BitcoinWaystone/bips/blob/411ae09456b249a0410ce0a06d2600cd4137f228/bip-0342.mediawiki#L55-L67"
evidence_receipts:
  - claim: "Wayscript applies BIP342 from opcode decoding on and changes only the signature opcodes and large elements."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read of the pinned Markdown; no Wayscript reference implementation exists at this commit."
  - claim: "No required Test Vectors bullet asks for a spend that ends with more than one element on the stack."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "The vector files are still TK, so a future suite may contain more than the list asks for."
  - claim: "A script that ends with anything but exactly one true element fails."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Read of the BIP 342 copy in the same repository."
  - claim: "A verifier that checks only the top element matches the text on plain spends for all eight bullets and accepts a valid signature with an unused element below it."
    pin_index: 2
    method: "derivation"
    result: "supports"
    limitations: "Own standard-library model with six opcodes; signature validity is an input and no upstream code was run."
    evidence_path: "findings/FND-409017/evidence/finalstack_model.py"
follow_ups: []
---

## What the text says

In bip-wayscript.md, line 146 keeps the script rules of BIP 342 apart from two listed changes. One of the kept rules, line 66 of bip-0342.mediawiki, fails a script unless it ends with exactly one element and that element is true. Lines 304-313 of bip-wayscript.md list what test vectors must include.

## The issue

This concerns Wayscript's test plan, not SHRINCS itself or the rule. No listed case ends with more than one element on the stack. A verifier that only checks that the top element is true gives the right answer for every listed case.

## Does it matter

Consensus has never required a single final element for scripts older than SegWit, so reused code may leave it out. Such a verifier accepts a valid spend to which anyone has added an unused witness element. Other nodes reject it, so a block containing it splits the chain. The added bytes also change the wtxid.

## What would fix it

Add a required case: a leaf with one signature check, a valid signature, and one more witness element below the signature. It must fail, and the same spend without the extra element must succeed.

## Words I introduce

- Top-only verifier: one that checks the top element and ignores what is below it.

## Reproduction

`evidence/finalstack_model.py` needs only the Python standard library and gives the same output with `python` and `python -O`.

| Spend | Text | Top-only verifier |
|---|---|---|
| 12 plain spends covering lines 306-313 | as listed | as listed |
| `<K> OP_CHECKSIG`, valid signature, one unused element below it | fails | **succeeds** |
| Same, and the unused element is empty | fails | **succeeds** |
| `<K> OP_CHECKSIG <0x01>`, valid signature | fails | **succeeds** |
| `<K> OP_CHECKSIGVERIFY`, valid signature, nothing left | fails | fails |

An unused element is not covered by the signature message, which commits to the leaf, its Merkle path and the annexes but not to the initial stack. That is why the signature stays valid in the second and third rows.

## The task's own question

The task asks whether a script that measures a 5,974-byte element with `OP_SIZE` and then ends with that element alone passes the final check. It does if the element is not all zero (or negative zero), because the final check is not an opcode and bip-wayscript.md lines 526-530 allow it to read a large result. Such a leaf has no signature check by its author's choice, so nothing is bypassed. Merged null results already say this, and no defect is claimed there.
