---
id: "FND-408531"
type: "finding"
title: "No bdk-hashcover test sets both fee hints, or prices SHRINCS-only or mixed multi_mr outputs as ECC spends"
summary: "satisfaction_weight prefers the ECC-leaf estimate over the SHRINCS size hint and falls back to the maximum when no leaf is ECC-only. Every wallet test of ECC pricing uses the two-leaf default descriptor with only one hint set, and the helper's mixed-leaf test never uses the size 0 the wallet passes."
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
task: "TASK-1016589"
lease: "LSE-465191"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "The informational row of policy/severity.yaml covers a test-coverage defect in a pinned implementation that leaves a specified requirement untested. The requirement is the documented behaviour of TxBuilder::p2mr_ecc_spend and TxBuilder::shrincs_signature_size (src/wallet/tx_builder.rs L718-778): ECC pricing uses the cheapest ECC-only leaf, outputs without one are not affected, and the SHRINCS size applies otherwise. The behaviours themselves are already reported (FND-403128, FND-047646, GRV-195284); this record claims only the missing tests."
claim: "In bdk-hashcover at 30a15c69, Wallet::satisfaction_weight (src/wallet/mod.rs L1785-1812) returns the weight of the cheapest leaf satisfiable with secp256k1 keys whenever p2mr_ecc_spend is set, computed with a SHRINCS signature size of 0, and ignores shrincs_sig_size; only when no leaf qualifies, or derivation at index 0 fails, does it use the size hint or the maximum. Both TxBuilder setters recompute local UTXO weights from both fields, so the result does not depend on call order. No test covers this: the four p2mr_ecc_spend calls in the tests (tests/p2mr.rs L46 and L599, tests/p2mr_regtest.rs L97 and L486) all price the default two-leaf descriptor mr({pk_mr(ecc),pk_mr(shrincs(...))}) with no SHRINCS size hint, no test sets both hints on one TxBuilder, and no test applies p2mr_ecc_spend to a SHRINCS-only or mixed multi_mr descriptor. The patched miniscript's unit test of weight_to_satisfy_with_keys (src/descriptor/mr.rs L1486-1517 at 6db34cb1) covers a mixed 1-of-2 leaf, but only with the maximum SHRINCS size, not the size 0 the wallet passes."
targets:
  - "COD-bdk-hashcover-tests-parity"
  - "COD-bdk-hashcover-wallet-integration"
  - "COD-bdk-hashcover-miniscript-mr"
assumptions:
  - "Static reading of the pinned sources and tests; nothing was built or run."
  - "A test counts if it builds a PSBT or computes a satisfaction weight through TxBuilder with p2mr_ecc_spend, or calls weight_to_satisfy_with_keys with the arguments the wallet uses."
evidence: "Read at SatoshiPortal/bdk-hashcover 30a15c6995f0318682f0fbda78baf60ad2d5305c (wallet) and 6db34cb14f8b40e9a9603f52b5036f554a472d39 (the miniscript branch that Cargo.toml L103-104 patches in); every blob below hashes to the value in PIN-EXT-ext-bdk-hashcover or PIN-EXT-ext-bdk-hashcover-miniscript. (1) src/wallet/mod.rs (blob 4f5bac55) L1798-1806: if p2mr_ecc_spend and the descriptor at index 0 is an Mr, return mr.weight_to_satisfy_with_keys(0, secp256k1 keys) when it is Some; L1807-1811 otherwise use max_weight_to_satisfy_with_shrincs_sig_size(size) or max_weight_to_satisfy(). (2) src/wallet/tx_builder.rs (blob 0441f352) L735-751 and L766-778: each setter stores its field and recomputes every local UTXO's weight with both fields. (3) src/descriptor/mr.rs (blob 26423bdf) L1082-1102: weight_to_satisfy_with_keys keeps leaves with at least k signable keys and takes the minimum leaf_witness_size; L253-258: a SHRINCS key's signature size is the size argument, so 0 here. (4) Tests: tests/p2mr.rs (blob da2663c1) build_payment (L34-53) sets p2mr_ecc_spend without a size hint for wallets from setup_wallet, whose descriptor is p2mr::wallet_descriptor (src/p2mr/mod.rs L89-91, the two-leaf form); L599 is in multi_address_wallet_rotates_addresses_and_signs_with_xpriv, whose descriptors come from p2mr::wallet_descriptors (same two-leaf form per keychain). tests/p2mr_regtest.rs (blob 8b867d59) build_spend_psbt (L85-105) sets either p2mr_ecc_spend or a size; every caller passes ecc_spend = true only with None (L250) and a size only with false (L272, L293, L391); L486 is the multi-address ECC spend on wallet_descriptors. shrincs_signature_size appears only in spends without p2mr_ecc_spend (tests/p2mr.rs L336, L646; tests/p2mr_regtest.rs L100, L527). The one multi_mr wallet test (tests/p2mr.rs L668-678) only creates a wallet from a 2-of-2 ECC multi_mr. No unit test in src/wallet calls satisfaction_weight. (5) src/descriptor/mr.rs test descriptor (L1386-1517) uses mr({pk_mr(shrincs),{pk_mr(ecc),multi_mr(1,ecc,shrincs)}}); its mixed-leaf assertion (L1511-1516) passes SHRINCS_MAX_SIGNATURE_SIZE and expects the SHRINCS size to be counted, so the size-0 path the wallet takes for a mixed leaf is untested."
finder_confidence: 0.9
prior_art: "FND-403128 (in review) reports that p2mr_ecc_spend takes precedence over shrincs_signature_size and that neither setter clears the other. FND-047646 reports that ECC pricing counts a mixed leaf's SHRINCS slot as an empty item, which underprices a spend where the SHRINCS key signs. GRV-195284 computes the weights the wallet gives with ECC pricing on SHRINCS-only and mixed 2-of-2 internal descriptors and confirms the fallback. None examines test coverage. This record adds that no test exercises any of these paths, and that the helper's own unit test uses a different SHRINCS size from the one the wallet passes."
pins:
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/wallet/mod.rs"
    blob: "4f5bac55ad034d712456f06d1a67939639d6fc8d"
    lines: "1785-1812"
    symbol: "Wallet::satisfaction_weight"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/wallet/mod.rs#L1785-L1812"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/wallet/tx_builder.rs"
    blob: "0441f3529ca2f8b6c01bc56676cd74a7c09ab854"
    lines: "718-778"
    symbol: "TxBuilder::shrincs_signature_size and TxBuilder::p2mr_ecc_spend"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/wallet/tx_builder.rs#L718-L778"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "tests/p2mr.rs"
    blob: "da2663c1c8abcc929ddecd4b4017f2428228d4e5"
    lines: "34-53"
    symbol: "build_payment: p2mr_ecc_spend without a size hint"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/tests/p2mr.rs#L34-L53"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "tests/p2mr_regtest.rs"
    blob: "8b867d59259bff992f9adb7775e9d4fd678a0ffb"
    lines: "85-105"
    symbol: "build_spend_psbt: ECC pricing or a SHRINCS size, never both"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/tests/p2mr_regtest.rs#L85-L105"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/p2mr/mod.rs"
    blob: "c96086275f1d1e0e6af53d17aea50c12005951c6"
    lines: "89-91"
    symbol: "wallet_descriptor: the two-leaf default descriptor"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/p2mr/mod.rs#L89-L91"
  - pin: "PIN-EXT-ext-bdk-hashcover-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "26423bdf503998c78cc81c722f538729c380d0ab"
    lines: "1082-1102"
    symbol: "Mr::weight_to_satisfy_with_keys"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/6db34cb14f8b40e9a9603f52b5036f554a472d39/src/descriptor/mr.rs#L1082-L1102"
  - pin: "PIN-EXT-ext-bdk-hashcover-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "26423bdf503998c78cc81c722f538729c380d0ab"
    lines: "1486-1517"
    symbol: "descriptor test: mixed-leaf weight only at the maximum SHRINCS size"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/6db34cb14f8b40e9a9603f52b5036f554a472d39/src/descriptor/mr.rs#L1486-L1517"
evidence_receipts:
  - claim: "satisfaction_weight returns the ECC-only leaf weight, computed with SHRINCS size 0, whenever p2mr_ecc_spend is set and such a leaf exists, ignoring shrincs_sig_size."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read; the numeric weights were not recomputed here (GRV-195284 gives them)."
  - claim: "The tests price only the two-leaf default descriptor with ECC pricing, and never set both hints on one builder."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Covers every p2mr_ecc_spend and shrincs_signature_size call in tests/ and the unit tests in src/wallet; tests/p2mr_regtest.rs checked through build_spend_psbt's callers."
  - claim: "The miniscript unit test checks the mixed-leaf weight only with the maximum SHRINCS size, not with 0."
    pin_index: 6
    method: "source"
    result: "supports"
    limitations: "Read of src/descriptor/mr.rs at the miniscript pin; other files on that branch were not searched for further tests."
links:
  - type: "about"
    target: "COD-bdk-hashcover-tests-parity"
  - type: "about"
    target: "COD-bdk-hashcover-wallet-integration"
  - type: "about"
    target: "COD-bdk-hashcover-miniscript-mr"
  - type: "cites"
    target: "FND-403128"
  - type: "cites"
    target: "FND-047646"
  - type: "cites"
    target: "GRV-195284"
follow_ups: []
---

## What the text says

The bdk-hashcover transaction builder documentation (src/wallet/tx_builder.rs, lines 718-778) says that ECC pricing assumes the cheapest leaf satisfiable with ECC keys, that outputs without such a leaf are not affected, and that otherwise SHRINCS signatures are priced at the size the caller sets.

## The issue

This is about the bdk-hashcover wallet library's tests, not SHRINCS itself. When both hints are set, the ECC estimate wins and the SHRINCS size is ignored. No test sets both hints, or uses ECC pricing on a descriptor with only SHRINCS keys or with a leaf mixing both key types. Every test uses the two-leaf default descriptor.

## Does it matter

The fee estimate decides whether a transaction pays the requested rate. The underpricing cases are already reported separately; without tests, a change to this precedence or fallback would pass unnoticed and could underpay or overpay silently.

## What would fix it

Add wallet tests that price one input with both hints set, in both call orders, and with ECC pricing on a SHRINCS-only descriptor and on 1-of-2 and 2-of-2 mixed leaves, comparing each weight with the expected value.

## Words I introduce

- **hint**: either of the two fee-estimation settings on the transaction builder: ECC pricing, or the assumed SHRINCS signature size.

## Detailed evidence

At `SatoshiPortal/bdk-hashcover` commit `30a15c6995f0318682f0fbda78baf60ad2d5305c` (wallet) and `6db34cb14f8b40e9a9603f52b5036f554a472d39` (the patched miniscript branch that `Cargo.toml` L103-104 pins), with every cited blob checked against PIN-EXT-ext-bdk-hashcover and PIN-EXT-ext-bdk-hashcover-miniscript:

- **Behaviour.** `Wallet::satisfaction_weight` (src/wallet/mod.rs L1785-1812) checks `p2mr_ecc_spend` first. If the descriptor at derivation index 0 is an `Mr`, it returns `weight_to_satisfy_with_keys(0, |key| key.secp256k1().is_some())` when that is `Some` (L1798-1806). Only otherwise does it use `max_weight_to_satisfy_with_shrincs_sig_size(size)` or `max_weight_to_satisfy()` (L1807-1811). `weight_to_satisfy_with_keys` (src/descriptor/mr.rs L1082-1102) keeps leaves with at least `k` keys passing the predicate and takes the cheapest; a SHRINCS key's signature size is the size argument (L253-258), so the wallet counts it as 0 bytes plus its length byte. `shrincs_signature_size` and `p2mr_ecc_spend` (src/wallet/tx_builder.rs L735-751, L766-778) each recompute every local UTXO's weight from both fields, so call order does not change the result.
- **Wallet tests.** `p2mr_ecc_spend` is called four times. tests/p2mr.rs `build_payment` (L34-53, used by the ECC spend tests) and L599 (`multi_address_wallet_rotates_addresses_and_signs_with_xpriv`) price wallets whose descriptors come from `p2mr::wallet_descriptor` or `p2mr::wallet_descriptors`, the two-leaf form `mr({pk_mr(ecc),pk_mr(shrincs(...))})` (src/p2mr/mod.rs L89-100). tests/p2mr_regtest.rs `build_spend_psbt` (L85-105) takes an ECC flag and an optional size; its callers pass the flag only with `None` (L250) and a size only without the flag (L272, L293, L391). L486 is the multi-address ECC spend on the same two-leaf descriptors. `shrincs_signature_size` is only called without ECC pricing (tests/p2mr.rs L336, L646; tests/p2mr_regtest.rs L100, L527). The only `multi_mr` wallet test (tests/p2mr.rs L668-678) creates a wallet from a 2-of-2 ECC descriptor and builds nothing. No unit test under `src/wallet` calls `satisfaction_weight`.
- **Helper test.** The `descriptor` unit test in src/descriptor/mr.rs builds `mr({pk_mr(shrincs(...)),{pk_mr(ecc),multi_mr(1,ecc,shrincs(...))}})` and checks `weight_to_satisfy_with_keys` for the ECC-only leaf and for the mixed leaf (L1486-1517). Both calls pass `SHRINCS_MAX_SIGNATURE_SIZE`, and the mixed-leaf expectation counts the full SHRINCS signature. The wallet always passes 0, so the mixed-leaf weight it actually uses is never asserted.

FND-403128 and FND-047646 report consequences of the precedence and of the size-0 pricing of mixed leaves, and GRV-195284 computes the fallback weights. This record does not repeat those claims; it adds that none of these paths has a test.

## Untrusted sources consulted

- The question behind this task (data only) and the work packet's knowledge context.
- FND-403128, FND-047646, GRV-195284, GRV-032790, GRV-036352 and GRV-041664 in this repository.
- `SatoshiPortal/bdk-hashcover` at `30a15c6995f0318682f0fbda78baf60ad2d5305c` and its file `src/descriptor/mr.rs` at `6db34cb14f8b40e9a9603f52b5036f554a472d39` (read only, not built or run).
