---
id: "FND-410523"
type: "finding"
finding_type: "vector-gap"
title: "BIP 350's only too-short-checksum vector also has a wrong checksum, so no vector tests the length check"
summary: "The Bech32m string in1muywd is listed as invalid because its checksum is too short, but its five symbols also fail the checksum. Three decoders with a missing, never-failing or off-by-one length check pass all 44 vectors. They accept strings such as cc1utt3t, which the node rejects."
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
task: "TASK-190778"
lease: "LSE-467501"
targets: ["SPC-waystone-pr2-motivation-design", "CON-bitcoin-waystone"]
claimed_severity: "informational"
severity_argument: >-
  The informational row of policy/severity.yaml covers a concrete, actionable test-coverage defect in a pinned
  specification that can leave a specified requirement untested. No published decoder is shown to be wrong, and
  addresses with the prefixes bc, tb and bcrt are not affected. That is why this is not low.
claim: >-
  At BitcoinWaystone/bips commit e656aaba7c9838165a531de302e754f3c4307cac, bip-0350.mediawiki line 175 lists in1muywd as
  invalid Bech32m with the reason "Too short checksum". Its data part has five symbols, one fewer than the six of a
  checksum. The checksum function of lines 40-63 gives 0x2aa132f5 for it, not the required 0x2bc830a3, so a decoder
  that never compares the length rejects it anyway. No other vector has a data part shorter than six symbols after a
  non-empty prefix. Three decoders therefore pass all 44 vectors of the document: one without the length check, one
  that tests len - pos - 7 >= 0 on natural numbers, which is always true, and one that tests pos + 6 <= len. Each
  accepts strings with a five-symbol data part, for example cc1utt3t. The other 28 invalid vectors are each accepted once
  the one check they name is switched off; in1muywd is the only one that is not.
assumptions:
  - "A Bech32m checksum has six symbols, as in bech32m_create_checksum (line 62), and a shorter data part is invalid, as the reason on line 175 says."
  - "The three wrong decoders are examples made for this record. No released decoder is claimed to contain them."
evidence: >-
  evidence/decoders.py executes the checksum functions and the address function decode() from the text of the pinned
  bip-0350.mediawiki, inside ten decoders that differ only in the separator and length checks. It runs them on the 44
  published vectors and on 82,619 strings, which include the vectors. evidence/node.cpp passes the same strings to bech32::Decode of
  shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a (src/bech32.cpp, blob 9c784c3e), as a
  cross-check only. Python 3.12 and gcc 13.3.0, in containers without network access. For each of the 29 invalid vectors the script also switches off single checks: 28
  are then accepted, in1muywd never. The plain Bech32 counterpart li1dgmt3, which the node's unit tests contain, does
  pass its checksum (value 1), so it isolates the length check. The correct decoder and the node agree
  on all 82,619 strings. The three wrong decoders are wrong on 0 of 44 vectors and on 10,299, 10,299 and 9,976 of the
  strings. Of the 319,124 prefixes of one to three characters without capitals, 9,976 (3.1 percent) have a five-symbol
  tail that the checksum accepts, 313 a four-symbol tail and 10 a three-symbol tail. The prefixes bc, tb and bcrt have
  none.
finder_confidence: 0.9
prior_art: >-
  GRV-237140 and GRV-228176 read the same vectors and record the empty-prefix and short-tail cases as covered, without
  computing the checksum of in1muywd. GRV-094921 notes that the node's own unit tests contain it. They also contain li1dgmt3,
  which covers the length check shared by both encodings, so the node itself is tested. FND-378623, FND-393823 and FND-387795
  are other gaps in the same vectors (mixed case, padding, substituted characters). GRV-231034 lists decoders that are
  wrong only for witness version 2. None of them changes the length check. A search of the merged titles and records for
  the vector and for short checksums found no other record.
links:
  - type: "about"
    target: "SPC-waystone-pr2-motivation-design"
  - type: "cites"
    target: "GRV-237140"
    note: "Records the empty-prefix vectors as sufficient, which this run confirms. It does not look at the length check."
  - type: "cites"
    target: "GRV-228176"
    note: "Says that short tails are covered by the vectors. This finding shows that they are not."
  - type: "cites"
    target: "FND-378623"
    note: "Another gap in the same vector list, about mixed case in the prefix."
pins:
  - pin: "PIN-EXT-ext-waystone-pr2-waystone"
    path: "bip-0350.mediawiki"
    blob: "499b0d312fed313e4e6ee4bd190af26be64045c7"
    lines: "153-180"
    symbol: "Test vectors for Bech32m; in1muywd is on line 175"
    permalink: "https://github.com/BitcoinWaystone/bips/blob/e656aaba7c9838165a531de302e754f3c4307cac/bip-0350.mediawiki?plain=1#L153-L180"
  - pin: "PIN-EXT-ext-waystone-pr2-waystone"
    path: "bip-0350.mediawiki"
    blob: "499b0d312fed313e4e6ee4bd190af26be64045c7"
    lines: "40-119"
    symbol: "Checksum functions and decode()"
    permalink: "https://github.com/BitcoinWaystone/bips/blob/e656aaba7c9838165a531de302e754f3c4307cac/bip-0350.mediawiki?plain=1#L40-L119"
  - pin: "PIN-EXT-ext-waystone-pr2-waystone"
    path: "bip-waystone.md"
    blob: "5a058c6f8b4cdf093ff60449e61e902018ba35cd"
    lines: "166-178"
    symbol: "Compatibility: BIP350 for sending; test vectors are to follow"
    permalink: "https://github.com/BitcoinWaystone/bips/blob/e656aaba7c9838165a531de302e754f3c4307cac/bip-waystone.md?plain=1#L166-L178"
evidence_receipts:
  - claim: "The pinned checksum function gives 0x2aa132f5 for in1muywd, so the string fails without any length check. Decoders with no length check, with len - pos - 7 >= 0 on natural numbers, or with pos + 6 <= len pass all 44 vectors."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "The checksum functions and decode() are executed from the pinned text. Splitting the string, convertbits and the length checks were written for this record."
    evidence_path: "findings/FND-410523/evidence/decoders.py"
follow_ups: []
---

## What the text says

BIP 350 defines Bech32m, the text format of newer segwit addresses. The Waystone proposal relies on it for sending to its outputs. A Bech32m string ends in a six-symbol checksum. The list of invalid strings contains `in1muywd` with the reason "Too short checksum", because only five symbols follow the separator.

## The issue

This concerns the test vectors of BIP 350, not SHRINCS. The five symbols of `in1muywd` also fail the checksum calculation. A decoder that forgets to check the length therefore still rejects it, for another reason. Each of the other 28 invalid strings fails only the rule it names, and none has such a short data part. Three decoders with a wrong length check pass all 44 vectors. One of them computes the remaining length with subtraction that stops at zero, so its check can never fail. They accept `cc1utt3t`, which has five symbols.

## Does it matter

Bitcoin addresses are safe: no such string exists for the prefixes `bc`, `tb` and `bcrt`. Other uses of Bech32m choose their own prefixes, and about 3 percent of short prefixes have one. A decoder that passes every vector would then return empty data instead of an error. The node rejects all of these strings.

## What would fix it

Add a string that is too short but passes the checksum calculation, such as `cc1utt3t`, next to `in1muywd`.

## Words I introduce

- Data part: the symbols after the last `1` of the string, including the checksum.
- Short prefix: a prefix of one to three characters without capital letters.

## Results

`len` is the length of the string and `pos` the position of its last `1`. Subtraction is on natural numbers, so 3 - 5 is 0.

| Length and prefix checks of the decoder | Wrong on the 44 vectors | Wrong on all 82,619 strings |
|---|---|---|
| `pos >= 1` and `pos + 7 <= len` (correct) | 0 | 0 |
| `pos >= 1` and `pos <= len - 7` | 0 | 0 |
| `pos >= 1` and `len - pos - 7 >= 0`, which is always true | **0** | **10,299** |
| `pos >= 1` only | **0** | **10,299** |
| `pos >= 1` and `pos + 6 <= len` | **0** | **9,976** |
| `pos + 7 <= len` only | 3 | 1,058 |
| `pos <= len - 7` only | 3 | 1,058 |
| correct, but splits at the first `1` | 2 | 274 |

The node's own decoder gives the same answer as the correct decoder on every string.

More strings that should be rejected for their length alone:

| Data part | Strings |
|---|---|
| 5 symbols | `f1sgup3`, `ap1e2gzx`, `cc1utt3t`, `db19umsw` |
| 4 symbols | `sx1vp39`, `avw1z8x7`, `bxd1h3gp`, `cer1ry4n` |

The plain Bech32 counterpart of this vector, `li1dgmt3`, has the checksum value 1 that Bech32 requires. It fails only because it is too short, which is what a length vector should do. For `in1muywd` the value is `0x2aa132f5`, and Bech32m requires `0x2bc830a3`.

## The task's own question

The task asks whether the checks for an empty prefix and a short checksum avoid underflow when a decoder uses natural numbers.

- `pos >= 1` and `pos + 7 <= len` are safe, because they contain no subtraction.
- `pos <= len - 7` is also safe, but only together with `pos >= 1`. For strings shorter than seven characters the right side is 0.
- `len - pos - 7 >= 0` is not a check at all.
- A missing separator that is stored as position 0 is caught by `pos >= 1`.

The vectors catch a missing `pos >= 1` check (`1qyrz8wqd2c9m`, `16plkw9`, `1p2gdwpf`). They do not catch a wrong length check, which is this finding.

## Running the evidence

Put `bip-0350.mediawiki` from the pinned commit next to `decoders.py`, then run `python decoders.py gen` and `python decoders.py run`. For the comparison with the node, compile `node.cpp` with the pinned `src/bech32.cpp` and run `node < corpus.txt > node.txt` between the two.
