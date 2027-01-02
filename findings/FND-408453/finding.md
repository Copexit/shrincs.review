---
id: "FND-408453"
type: "finding"
title: "No bdk-hashcover test signs a multi-input PSBT with one SHRINCS signer across stateful counter exhaustion"
summary: "Every sign_shrincs call in bdk-hashcover's tests signs a one-input PSBT, and every size prediction asks for one signature. No test checks that one signer gives each input its own counter, or that running out mid-PSBT switches to stateless signatures without reuse. bdk-dev has such a test."
authors: [404108]
agent:
  tool: "Claude Code"
  model: "claude-opus-5-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.13"
  guardrail_encountered: false
created: "2027-01-02"
updated: "2027-01-02"
license: "MIT"
baseline: "R4"
task: "TASK-1016569"
lease: "LSE-465099"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "The informational row of policy/severity.yaml covers a test-coverage defect in a pinned implementation that leaves a specified requirement untested. The requirement is the signer's documented rule of one counter per signature, then stateless signing once capacity is exhausted. Reading the code, the current behaviour meets it (as GRV-032772 found), so no property is broken today; the gap is that no test would catch a regression in the multi-input case."
claim: "In bdk-hashcover at 30a15c69, all 13 sign_shrincs calls in tests/p2mr.rs and tests/p2mr_regtest.rs sign a PSBT with exactly one input (asserted at tests/p2mr.rs L649, tests/p2mr_regtest.rs L103 and L530, and by construction elsewhere), and every next-signature-size query in the tests asks for n = 1. No test, in those files or in the library's unit tests, signs a PSBT of two or more inputs with one ShrincsSigner, checks that each input gets a distinct stateful counter, or checks the switch to stateless signatures when the key is exhausted partway through a PSBT. Exhaustion is tested only below the PSBT layer: the state store on its own (src/shrincs/state.rs L513-518) and the bdk_shrincs crate (crates/shrincs/tests/properties.rs L74-119). The sibling wallet fork bdk-dev has this test as many_inputs_use_distinct_one_time_keys_until_exhaustion (tests/shrincs.rs L340-405)."
targets:
  - "COD-bdk-hashcover-tests-parity"
  - "COD-bdk-hashcover-p2mr-sign"
  - "COD-bdk-hashcover-state"
assumptions:
  - "Static reading of the pinned sources and tests; nothing was built or run."
  - "The property to protect is the signer's documented rule: one fresh counter per signature, reserved before signing, and stateless signatures once no counter is left."
  - "A test counts only if it reaches sign_shrincs (or ShrincsSigner::sign_message) with more than one signature in one PSBT."
evidence: "Read at SatoshiPortal/bdk-hashcover 30a15c6995f0318682f0fbda78baf60ad2d5305c; every blob below hashes to the value in PIN-EXT-ext-bdk-hashcover. (1) tests/p2mr.rs (blob da2663c1): sign_shrincs is called at L139, L145, L151, L193, L340, L502 and L650. The first four sign build_payment's 20,000-sat payment from a wallet funded with one 50,000-sat output (one input; signed.len() == 1 asserted at L146). L340 is the spend helper of highest_used_counter_ignores_non_stateful_and_includes_conflicts, which signs three separate one-input PSBTs in sequence with one signer; each asks max_next_signature_size(1). L502 signs one manually selected UTXO. L650 follows assert_eq!(sh_psbt.inputs.len(), 1) at L649. (2) tests/p2mr_regtest.rs (blob 8b867d59): calls at L273, L294, L302, L323 and L392 use build_spend_psbt, which asserts psbt.inputs.len() == 1 at L103; the call at L531 follows the same assertion at L530. (3) The seven max_next_signature_size calls in the tests (p2mr.rs L359, L371, L642; p2mr_regtest.rs L271, L292, L390, L524) all pass 1, so next_signature_sizes (src/shrincs/signer.rs L126-150) is never asked for sizes across the exhaustion point. (4) The library's unit tests that use a state store (src/shrincs/state.rs L503-537) reserve counters 0, 1, 2 on a depth-2 unbalanced key, then assert Exhausted and that reserve returns None (L513-518), with no signer or PSBT. crates/shrincs/tests/properties.rs L74-119 signs every counter of four structures with distinct one-time keys and checks that an out-of-range counter has the stateless size, with no store or PSBT. (5) Control: shrincsnet/bdk-dev at 88a2202a (PIN-R4-net-wallet), tests/shrincs.rs blob 94b3afda L340-405, builds a 4-input PSBT for one depth-2 key, asserts predicted sizes [548, 564, 564, 5777], signs it in one call, asserts the store ends Exhausted, three distinct (leaf_height, leaf_index) pairs plus one stateless signature, and that swapping two witnesses fails. bdk-hashcover has no counterpart. (6) Code path: sign_shrincs (src/p2mr/mod.rs L393-412) calls sign_matching_keys (L264-331), which loops over inputs and calls ShrincsSigner::sign_message (src/shrincs/signer.rs L162-199) once per matched key, and sign_message reserves a counter from the store before each signature."
finder_confidence: 0.9
prior_art: "GRV-032772 read the same code path and found that a shared SHRINCS key takes one counter per signed input and signs statelessly at exhaustion, with no reuse; it did not examine test coverage. FND-047672 reported the analogous gap for ECC keys (no test signs two inputs with one ECC key in one call). FND-047554, FND-046646 and FND-177017 report counter-consumption behaviour of sign_shrincs (extra leaves, early burn before later inputs fail, stripped signatures); none concerns test coverage. This record adds that the multi-input, mid-PSBT exhaustion case has no test in bdk-hashcover, while bdk-dev has one."
pins:
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "tests/p2mr.rs"
    blob: "da2663c1c8abcc929ddecd4b4017f2428228d4e5"
    lines: "319-344"
    symbol: "highest_used_counter_ignores_non_stateful_and_includes_conflicts: spend helper signs one-input PSBTs"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/tests/p2mr.rs#L319-L344"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "tests/p2mr.rs"
    blob: "da2663c1c8abcc929ddecd4b4017f2428228d4e5"
    lines: "639-651"
    symbol: "multi_address_wallet_rotates_addresses_and_signs_with_xpriv: SHRINCS spend asserts one input"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/tests/p2mr.rs#L639-L651"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "tests/p2mr_regtest.rs"
    blob: "8b867d59259bff992f9adb7775e9d4fd678a0ffb"
    lines: "85-105"
    symbol: "build_spend_psbt asserts psbt.inputs.len() == 1"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/tests/p2mr_regtest.rs#L85-L105"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/shrincs/signer.rs"
    blob: "ddd13dd77816c4d6c32c3c3f2e3673d2ff87fc94"
    lines: "42-49"
    symbol: "ShrincsSigner state rule: one counter per signature, stateless once exhausted"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/shrincs/signer.rs#L42-L49"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/shrincs/signer.rs"
    blob: "ddd13dd77816c4d6c32c3c3f2e3673d2ff87fc94"
    lines: "126-199"
    symbol: "next_signature_sizes and sign_message"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/shrincs/signer.rs#L126-L199"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/p2mr/mod.rs"
    blob: "c96086275f1d1e0e6af53d17aea50c12005951c6"
    lines: "393-412"
    symbol: "sign_shrincs"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/p2mr/mod.rs#L393-L412"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/shrincs/state.rs"
    blob: "783e56d97bda13495722319a70db2b6bd71c3b44"
    lines: "503-537"
    symbol: "exercise: store-only exhaustion test"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/shrincs/state.rs#L503-L537"
  - pin: "PIN-R4-net-wallet"
    path: "tests/shrincs.rs"
    blob: "94b3afdafff0b9832b9d8654c88d91b197fc64dd"
    lines: "340-405"
    symbol: "many_inputs_use_distinct_one_time_keys_until_exhaustion (control)"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/tests/shrincs.rs#L340-L405"
evidence_receipts:
  - claim: "Every sign_shrincs call in tests/p2mr.rs signs a one-input PSBT."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read of all seven call sites and their PSBT builders; input counts at L340 and L502 follow from a single funded output or one manually selected UTXO, not an explicit assertion."
  - claim: "tests/p2mr_regtest.rs builds every SHRINCS PSBT through build_spend_psbt, which asserts one input, or asserts one input directly (L530)."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static read; the regtest suite was not run."
  - claim: "The library's own exhaustion test exercises the state store only, with no signer or PSBT."
    pin_index: 6
    method: "source"
    result: "supports"
    limitations: "Covers the unit tests in src/; a grep found no test in src/ that calls sign_shrincs or constructs a ShrincsSigner."
  - claim: "bdk-dev's test signs a 4-input PSBT with one signer across exhaustion and asserts distinct one-time keys plus one stateless signature."
    pin_index: 7
    method: "source"
    result: "supports"
    limitations: "Read at the bdk-dev pin; not run."
links:
  - type: "about"
    target: "COD-bdk-hashcover-tests-parity"
  - type: "about"
    target: "COD-bdk-hashcover-p2mr-sign"
  - type: "about"
    target: "COD-bdk-hashcover-state"
  - type: "cites"
    target: "GRV-032772"
  - type: "cites"
    target: "FND-047672"
follow_ups: []
---

## What the text says

The bdk-hashcover signer documentation (src/shrincs/signer.rs, lines 42-49) says the signer reserves one counter per signature before signing, and signs on the stateless path once the key's stateful capacity is exhausted.

## The issue

This is about the bdk-hashcover wallet library's tests, not SHRINCS itself. Every test that signs with a SHRINCS key signs a transaction with one input, and every size prediction in the tests asks for one signature. No test signs several inputs with one signer, checks that each input gets its own counter, or runs out of counters partway through one transaction.

## Does it matter

Not today: reading the code, each input takes a fresh counter and the signer switches cleanly to stateless signatures. But reusing a counter would reuse a one-time key, and no test would catch a change that broke this for multi-input transactions. The sibling wallet library bdk-dev has this test.

## What would fix it

Add a test like bdk-dev's: fund four outputs to one small key with three stateful signatures, predict four signature sizes, sign all inputs in one call, and assert three distinct one-time keys, one stateless signature, an exhausted store and the predicted sizes.

## Words I introduce

None.

## Detailed evidence

At `SatoshiPortal/bdk-hashcover` commit `30a15c6995f0318682f0fbda78baf60ad2d5305c`, with every cited blob checked against PIN-EXT-ext-bdk-hashcover:

- **tests/p2mr.rs.** `sign_shrincs` is called seven times. `shrincs_leaf_psbt_spends_default_and_all` and `invalid_p2mr_spends_return_expected_errors` sign `build_payment`'s 20,000-sat payment from a wallet funded by one 50,000-sat output (L139-151, L193), so each PSBT has one input, and `signed.len() == 1` is asserted. The spend helper of `highest_used_counter_ignores_non_stateful_and_includes_conflicts` (L319-344) signs three separate one-input PSBTs one after another with the same signer, each priced with `max_next_signature_size(1)`. `highest_used_counter_follows_address_discovery` signs one manually selected UTXO (L502). The SHRINCS part of `multi_address_wallet_rotates_addresses_and_signs_with_xpriv` asserts `sh_psbt.inputs.len() == 1` (L649) before signing. The only multi-input signing in the file is ECC (`sign_ecc_xpriv`, L602-612).
- **tests/p2mr_regtest.rs.** Five calls go through `build_spend_psbt`, which asserts one input (L103). The sixth, in `multi_address_wallet_on_a_real_node`, asserts one input at L530.
- **Size prediction.** All seven `max_next_signature_size` calls in the tests pass `1`. `next_signature_sizes` (src/shrincs/signer.rs L126-150), which predicts the sizes of several upcoming signatures for fee estimation and switches to the stateless size after the last counter, is never asked for more than one.
- **Lower layers.** `exercise` in src/shrincs/state.rs (L503-537) reserves counters 0, 1 and 2 on a depth-2 unbalanced key, then asserts `Exhausted` and that `reserve` returns `None` (L513-518), with no signer or PSBT. crates/shrincs/tests/properties.rs `round_trip_all_counters` (L74-119) signs every counter with distinct one-time keys and checks the stateless size for an out-of-range counter, with no store or PSBT. No unit test in `src/` constructs a `ShrincsSigner` or calls `sign_shrincs`.
- **Code path (why the behaviour holds today).** `sign_shrincs` (src/p2mr/mod.rs L393-412) passes a closure to `sign_matching_keys` (L264-331), which loops over the inputs and calls `ShrincsSigner::sign_message` (src/shrincs/signer.rs L162-199) once for each matched key. `sign_message` reserves a counter from the store before signing, and the store returns `None` once the key is exhausted, which makes `bdk_shrincs::sign_with_limit` produce a stateless signature.
- **Control.** `shrincsnet/bdk-dev` at `88a2202a87c4cce92db474c5c0c4997ada2d4cab` (PIN-R4-net-wallet), tests/shrincs.rs L340-405, `many_inputs_use_distinct_one_time_keys_until_exhaustion`: a depth-2 key, four UTXOs, predicted sizes `[548, 564, 564, 5777]`, one signing call over a 4-input PSBT, store ends `Exhausted`, three distinct `(leaf_height, leaf_index)` pairs plus one stateless signature, and a witness swap that fails verification. bdk-hashcover has no test of this shape.

GRV-032772 established, by reading this code path, that one shared key uses one counter per signed input and then signs statelessly. This record does not dispute that; it adds that no bdk-hashcover test protects it for a multi-input PSBT.

## Untrusted sources consulted

- The question behind this task (data only) and the work packet's knowledge context.
- GRV-032772, FND-047672, FND-047554, FND-046646, FND-177017, GRV-033466 and GRV-104178 in this repository.
- `SatoshiPortal/bdk-hashcover` at `30a15c6995f0318682f0fbda78baf60ad2d5305c` and `shrincsnet/bdk-dev` tests/shrincs.rs at `88a2202a87c4cce92db474c5c0c4997ada2d4cab` (read only, not built or run).
