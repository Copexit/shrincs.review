---
id: "FND-410219"
type: "finding"
finding_type: "vector-gap"
title: "No libsecp521r1 test scans more than two outputs with labels, so the second batch of eight is never checked"
summary: "The Silent Payments scanner checks label candidates eight at a time. The only test that passes a label lookup scans two outputs. One scanner that reports the wrong output from the ninth on and one that writes past its eight-entry buffer both pass all four documented test targets."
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
task: "TASK-1013834"
lease: "LSE-467148"
targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-shake256-hash-sizing"]
claimed_severity: "informational"
severity_argument: >-
  The informational row of policy/severity.yaml covers a concrete, actionable test-coverage defect in a pinned
  baseline implementation that can leave a specified requirement untested. The pinned scanner is correct: it finds
  the payment in all 210 cases tried here. That is why this is not low.
claim: >-
  At rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, main_impl.h lines 653-675 collect label
  candidates and check them when eight are waiting or the list ends. Only one shipped call passes a label lookup,
  test_verify.c line 530, and it scans two outputs, so the batch never holds more than one candidate. Two one-line
  changes therefore pass make check, make check-fuzz, make check-exhaustive-orders and make check-ctime. The first
  passes 0 instead of j + 1 - label_batch_idx as the start position at line 669; a payment to a labeled address at
  position 8 or later is then reported with another output of the transaction. The second removes the test for eight
  waiting candidates at line 666; a list of nine or more outputs then writes past the buffer on the stack.
assumptions:
  - "Positions are counted from 0, so position 8 is the ninth output."
  - "The changed scanners are examples made for this record. No released code is claimed to contain them."
  - "The separate libFuzzer target was not run. Its harness is the same file and always passes a NULL lookup (fuzz_p521.c line 253)."
evidence: >-
  evidence/label_batch.c uses only the public API. It makes one payment to a labeled address, hides it at each position
  of lists of 1 to 20 outputs (210 scans), and checks that the scan returns that output and a tweak that opens it. All
  programs were built with gcc 13.3.0 and run in a container without network access. Pinned library: 0 of 210 scans
  wrong, also under AddressSanitizer and UndefinedBehaviorSanitizer. First change: 78 of 210 wrong, exactly the cases
  with the payment at position 8 or later. Second change: the program is stopped for stack smashing, and
  AddressSanitizer reports a stack-buffer-overflow in p521_gej_impl_add_ge_var. Each changed library was then given the
  four documented targets, and all four passed for both. The git blobs of the sources used equal the pinned ones.
finder_confidence: 0.9
prior_art: >-
  GRV-077504 found by reading that no test covers batches of 7, 8 or 9 and recorded it as a null result, without
  building anything and without naming a wrong scanner that passes. This finding adds two such scanners, runs the full
  suite on them and supplies a test that fails on both. GRV-250155 and GRV-078524 show that the pinned code handles the
  batches correctly, which agrees with the 0 of 210 result here. FND-388594 covers scans that match nothing, and
  FND-165005 covers which found_outputs slot is written; a test for either with at most eight outputs would not reach
  the second batch. MCP duplicate_check and a search of all 292 records naming the batch code found no finding on this.
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-077504"
    note: "Maps the untested batch sizes by reading and files a null result; no wrong scanner was built or run."
  - type: "cites"
    target: "FND-388594"
    note: "Covers scans without a match; not the second batch or the reported position."
  - type: "cites"
    target: "FND-165005"
    note: "Covers the found_outputs slot index; not the index into the list of transaction outputs."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "638-676"
    symbol: "recipient_scan_outputs: collecting and checking label candidates"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L638-L676"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "458-491"
    symbol: "P521_SP_LABEL_BATCH_SIZE and p521_sp_check_label_batch"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L458-L491"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    blob: "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
    lines: "516-567"
    symbol: "test_silentpayments: the labeled scan of two outputs and the unlabeled scan of 2,324"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/test_verify.c#L516-L567"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/fuzz/fuzz_p521.c"
    blob: "6c75db8d26b8f794849b686633cebd1f22950f40"
    lines: "228-257"
    symbol: "Silent Payments fuzz case: NULL label lookup"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/fuzz/fuzz_p521.c#L228-L257"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/doc/silentpayments.md"
    blob: "28fca25dbfb66ed748d91e17e01faf407d6100d3"
    lines: "19-21"
    symbol: "Security notes: one candidate per output, batched 8 at a time"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/doc/silentpayments.md?plain=1#L19-L21"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "844-854"
    symbol: "p521_schnorr_challenge (for the task question)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L844-L854"
  - pin: "PIN-R4-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "433-450"
    symbol: "TaggedChallenge (for the task question)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L433-L450"
evidence_receipts:
  - claim: "The pinned scanner returns the labeled payment in 210 of 210 scans. With the start position set to 0 it is wrong in 78, and without the test for eight candidates it writes past the buffer."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "One recipient, one label, one payment per list, lists of 1 to 20 outputs, x86-64, gcc 13.3.0."
    evidence_path: "findings/FND-410219/evidence/label_batch.c"
  - claim: "make check, make check-fuzz, make check-exhaustive-orders and make check-ctime all exit 0 for each of the two changed libraries."
    pin_index: 2
    method: "runner"
    result: "supports"
    limitations: "Run from the pinned tree with one changed line each. The libFuzzer target and other compilers were not run."
  - claim: "The fuzz case passes a NULL label lookup, so it never collects a label candidate."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Reading of the one Silent Payments case in the fuzz harness."
follow_ups: []
---

## What the text says

The P-521 library can scan a transaction for payments to its owner, including payments to labeled addresses. Its notes say that each output gives one label candidate and that these are checked eight at a time. The result must name the output that was paid and the value needed to spend it.

## The issue

This concerns the library's tests, not SHRINCS or the scanner itself. Only one test scans with labels, and its transaction has two outputs. The batch is therefore never full, and no second batch is started. Two scanners with one wrong line each pass every documented test target. One reports the wrong output when the payment is ninth or later. The other writes past its buffer when there are nine outputs or more.

## Does it matter

The pinned scanner gave the right answer in all 210 scans tried. A later change to this loop could break transactions with nine or more outputs, which are common in batched payments, without any test failing. The owner would then be pointed to the wrong output, or the program could crash.

## What would fix it

Add a labeled scan of at least 17 outputs with the payment at positions 7, 8 and 16, and check the reported output and its tweak. The attached program does this.

## Words I introduce

- Label candidate: an output minus the recipient's expected unlabeled output. If it equals a known label, the output was paid to that labeled address.

## Results

| Library | Scans wrong, of 210 | `make check` | `check-fuzz` | `check-exhaustive-orders` | `check-ctime` |
|---|---|---|---|---|---|
| Pinned | 0 | passes | passes | passes | passes |
| Line 669: start position `0` in place of `j + 1 - label_batch_idx` | **78** | passes | passes | passes | passes |
| Line 666: condition reduced to `j == (n_tx_outputs - 1)` | **stopped: stack buffer overflow** | passes | passes | passes | passes |

The 78 wrong scans are the cases with the payment at position 8 or later: one for 9 outputs, two for 10, up to twelve for 20. With the first change the scanner still reports one match and the right tweak, but names an output from the first batch, so a wallet would try to spend the wrong output.

The large scan in the same test has 2,324 outputs but passes a NULL lookup (line 563), so it collects no candidates. The constant-time test (lines 402 and 529) and the fuzz harness (line 253) also pass NULL.

## The task's own question

The task asks whether this library and the node derive the same challenge integer. They do not. The library hashes length-framed input with SHAKE256 under `schnorr/challenge` and reduces 66 bytes modulo the group order (`p521_impl.h` lines 844-854). The node uses SHA-512 with the tag `P521Schnorr/challenge` and takes the 64-byte digest as it is (`p521.cpp` lines 433-450). They implement different signature schemes, so this is not a defect.
