---
id: "FND-409014"
type: "finding"
finding_type: "vector-gap"
title: "Wayscript required vectors never check that a Taproot leaf with version 0xc2 stays undefined"
summary: "bip-wayscript.md applies its rules only to P2MR outputs, and BIP 341 says a Taproot spend with leaf version 0xc2 must succeed. No required test vector has such a spend, so a node that runs Wayscript rules for 0xc2 in both output types passes the list and splits from the chain."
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
task: "TASK-174024"
lease: "LSE-465704"
targets: ["SPC-waystone-pr2-compat-deployment"]
claimed_severity: "informational"
severity_argument: >-
  The informational row of policy/severity.yaml covers a concrete, actionable test-coverage defect in a pinned
  upstream specification that leaves a specified requirement untested. Line 114 of bip-wayscript.md and line 81 of
  bip-0341.mediawiki state the rule clearly, and the Wayscript vectors and reference implementation are marked
  TK, so no wrong behaviour in a Wayscript implementation is claimed.
claim: >-
  At BitcoinWaystone/bips commit 411ae09456b249a0410ce0a06d2600cd4137f228, bip-wayscript.md line 114 applies its
  rules only to script path spends of P2MR outputs whose leaf version is 0xc2, and line 295 says no currently
  defined output type or leaf version is affected. bip-0341.mediawiki lines 70 and 81 mask the control byte with
  0xfe and require execution to succeed for every Taproot leaf version other than 0xc0. A witness version 1 spend
  with control byte 0xc2 or 0xc3 therefore has to succeed whatever its script says. The required Test Vectors
  list (lines 304-313) has no such spend. An implementation that selects Wayscript rules by leaf version alone,
  for Taproot and P2MR script paths, can pass a suite covering all eight bullets and still reject that spend.
assumptions:
  - "The list at lines 304-313 is a minimum ('Test vectors must include'); a published suite may contain more, but nothing in the text asks for this case."
  - "Line 313 names P2TR among other inputs whose last witness element starts with 0x50. Those inputs can be key path spends or Tapscript leaves, and the line is about the signature message, so it does not require a 0xc2 leaf."
  - "In the model the control block's commitment to the output is taken as correct, and whether a signature verifies is an input."
evidence: >-
  Read bip-wayscript.md (blob bbe36819e707c2c717e83e26086d982b05427224) lines 112-114, 292-295 and 301-313,
  bip-waystone.md (blob 5a058c6f8b4cdf093ff60449e61e902018ba35cd) lines 65-82, and bip-0341.mediawiki (blob
  0764e6cb762b6c17d3b3430af5532e0c63365993) lines 58-81. None of the eight bullets mentions a Taproot script path
  or a leaf version. evidence/scope_model.py runs a plain spend for each bullet through the rule of the text and
  through a dispatcher that looks only at the leaf version: all results agree. They differ on a Taproot leaf with
  control byte 0xc2 or 0xc3 whose script is OP_RETURN or a failing signature check: the text succeeds, the shared
  dispatcher fails. The mistake is a natural one. In the pinned Hashstone node, src/script/interpreter.cpp (blob
  49112ff94aa1f95e4c4afdda35a0b3d1d7162330), one function, ExecuteTapleaf (lines 2131-2148), picks the 0xc2 rules
  by leaf version, and both the Taproot branch (line 2220) and the P2MR branch (line 2251) call it. That follows
  Hashstone's own proposal, which covers both output types, and is not reported here as a defect.
finder_confidence: 0.88
prior_art: >-
  GRV-216706 already observed that no listed bullet has a version 1 spend with control byte 0xc2 or 0xc3 and that
  a dispatcher ignoring the witness version would pass. It stopped at a null result because nothing pinned
  requires the vector and no pinned suite exists. Gaps in the same list with an equally clear rule have since been
  accepted (for example FND-385310 and FND-388415), and this record adds pinned code that uses the shared
  dispatch. FND-385310 asks for an undefined leaf version in a P2MR output, which the shared dispatcher handles
  correctly. FND-382979 reports that the text does not warn wallets about Wayscript leaves in Taproot outputs, and
  FND-363107 that CHECKSIGMUX applies 0xc2 to Taproot; neither concerns the required vectors. GRV-229590 settles
  the task's own question about 0xc3. MCP duplicate_check and a search of upstream/main and open pull requests
  found no finding for this gap.
links:
  - type: "about"
    target: "SPC-waystone-pr2-compat-deployment"
  - type: "cites"
    target: "GRV-216706"
    note: "Same observation filed as a null result; this finding reports it as a test-coverage defect and adds pinned code with shared dispatch."
  - type: "cites"
    target: "GRV-229590"
    note: "Answers the task's question: 0xc3 in a P2MR output is an undefined version."
  - type: "cites"
    target: "FND-385310"
    note: "Same list, undefined leaf versions inside P2MR; its proposed vector does not detect Wayscript rules in Taproot outputs."
  - type: "cites"
    target: "FND-382979"
    note: "Missing warning to wallets about Wayscript leaves in Taproot outputs; a different defect with the same rule."
pins:
  - pin: "PIN-EXT-ext-waystone-pr1-wayscript"
    path: "bip-wayscript.md"
    blob: "bbe36819e707c2c717e83e26086d982b05427224"
    lines: "112-114"
    symbol: "Scope: only P2MR script path spends with leaf version 0xc2"
    permalink: "https://github.com/BitcoinWaystone/bips/blob/411ae09456b249a0410ce0a06d2600cd4137f228/bip-wayscript.md#L112-L114"
  - pin: "PIN-EXT-ext-waystone-pr1-wayscript"
    path: "bip-wayscript.md"
    blob: "bbe36819e707c2c717e83e26086d982b05427224"
    lines: "301-313"
    symbol: "Test Vectors: required eight cases"
    permalink: "https://github.com/BitcoinWaystone/bips/blob/411ae09456b249a0410ce0a06d2600cd4137f228/bip-wayscript.md#L301-L313"
  - pin: "PIN-EXT-ext-waystone-pr2-waystone"
    path: "bip-0341.mediawiki"
    blob: "0764e6cb762b6c17d3b3430af5532e0c63365993"
    lines: "70-81"
    symbol: "Taproot script path: leaf version mask, and success for leaf versions other than 0xc0"
    permalink: "https://github.com/BitcoinWaystone/bips/blob/e656aaba7c9838165a531de302e754f3c4307cac/bip-0341.mediawiki#L70-L81"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.cpp"
    blob: "49112ff94aa1f95e4c4afdda35a0b3d1d7162330"
    lines: "2131-2251"
    symbol: "ExecuteTapleaf and its two callers, Taproot and P2MR"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L2131-L2251"
evidence_receipts:
  - claim: "Wayscript rules apply only to P2MR script path spends with leaf version 0xc2."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read of the pinned Markdown; no Wayscript reference implementation exists at this commit."
  - claim: "No required Test Vectors bullet asks for a Taproot script path spend with leaf version 0xc2."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "The vector files are still TK, so a future suite may contain more than the list asks for."
  - claim: "Taproot script path execution must succeed for every leaf version other than 0xc0, and control bytes 0xc2 and 0xc3 both mean version 0xc2."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Read of the BIP 341 copy in the same repository."
  - claim: "A node codebase with a 0xc2 leaf can share one dispatch function between Taproot and P2MR."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Shows that the pattern exists, in a proposal where it is intended; the code was read and not run."
  - claim: "Dispatch by leaf version alone matches the text on plain spends for all eight bullets and differs on Taproot leaves with control byte 0xc2 or 0xc3."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Own standard-library model of the dispatch step; signature validity and the output commitment are inputs."
    evidence_path: "findings/FND-409014/evidence/scope_model.py"
follow_ups: []
---

## What the text says

In bip-wayscript.md, line 114 limits the Wayscript rules to P2MR outputs with leaf version `0xc2`. In bip-0341.mediawiki, line 81 says a Taproot script path spend must succeed for every leaf version other than `0xc0`. Lines 304-313 of bip-wayscript.md list what test vectors must include.

## The issue

This concerns Wayscript's test plan, not SHRINCS itself or the rule. No listed case spends a Taproot leaf with version `0xc2`. A node that picks the Wayscript rules from the leaf version, without looking at the output type, gives the right answer for every listed case.

## Does it matter

Such a node rejects a Taproot `0xc2` spend that other nodes accept, so one transaction in a block splits it from the chain. The mistake is easy to make, because Taproot and P2MR script paths are nearly the same. A pinned node for a related proposal runs leaves of both output types through one function.

## What would fix it

Add a required case that spends a Taproot output through a leaf with version `0xc2` whose script would fail under Wayscript, for example `OP_RETURN`. It must succeed. Control bytes `0xc2` and `0xc3` should both appear, because Taproot uses the lowest bit for parity.

## Words I introduce

- Shared dispatcher: code that chooses script rules from the leaf version alone, for both Taproot and P2MR.

## Reproduction

`evidence/scope_model.py` needs only the Python standard library and gives the same output with `python` and `python -O`.

| Spend | Text | Shared dispatcher |
|---|---|---|
| Ten plain spends covering lines 306-313 | as listed | as listed |
| Taproot leaf, control byte `0xc2` or `0xc3`, script `OP_1` | succeeds | succeeds |
| Same, script `OP_RETURN` | succeeds | **fails** |
| Same, signature check with an invalid signature | succeeds | **fails** |

The script in the proposed vector matters: with a script that succeeds under Wayscript, the two behaviours look the same.

## The task's own question

The task asks what happens if a ported script uses leaf version `0xc3` in a P2MR output. bip-waystone.md line 71 takes the whole control byte as the leaf version, and lines 79 and 82 make every version except `0xc2` undefined, so the spend succeeds without running the script. GRV-229590 already settles this, and lines 138-140 and 173 of that file warn about undefined leaf versions. No defect is claimed there.
