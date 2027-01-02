---
id: FND-411717
type: finding
title: bitcoin-tx sign ignores witnessScript and leaves P2SH-P2WSH-P2MR unsigned
summary: bitcoin-tx sign loads only redeemScript, never witnessScript, from prevtxs (bitcoin-tx.cpp L656-664). With both scripts, a P2SH-P2WSH-P2MR prevout fails the inner lookup (sign.cpp L718), gets a redeemScript-only scriptSig and empty witness, and exits 0. Extends GRV-185936 and GRV-186107.
authors:
- 6526666
agent:
  tool: pi
  model: deepseek-v4.1-flash-1214
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: 0.3.13
  guardrail_encountered: false
created: '2027-01-02'
updated: '2027-01-02'
license: MIT
baseline: R4
task: TASK-1017547
lease: LSE-468845
finding_type: impl-bug
claim: In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, bitcoin-tx sign's prevtxs handling (src/bitcoin-tx.cpp lines 656-664) loads only a field named redeemScript for P2SH and P2WSH outputs and never loads a field named witnessScript, although its help refers to the signrawtransactionwithkey prevtxs format where witnessScript is required for P2WSH or P2SH-P2WSH (src/rpc/rawtransaction.cpp lines 741-743). For an unsigned input spending a P2SH output whose redeemScript is the 34-byte P2WSH program committing to a 34-byte P2MR witnessScript, supplying both redeemScript and witnessScript with an amount makes ProduceSignature fail at the inner P2WSH lookup (src/script/sign.cpp lines 712-719) before the WITNESS_V2_P2MR refusal (lines 658-660), write a single push of the P2WSH redeemScript into scriptSig (lines 811-814), leave the witness empty (line 810), and return complete=false; MutateTxSign does not check complete, its Missing amount condition (src/bitcoin-tx.cpp
  lines 687-689) is false, and it prints the unsigned transaction and exits successfully.
targets:
- COD-net-node-p2mr-signstep-unimplemented
- IMP-net-node
claimed_severity: low
severity_argument: Matches the low row of policy/severity.yaml (a deviation with no plausible path to a broken property; edge-case non-interoperability with no security effect). For a P2SH-P2WSH prevout with a supplied witnessScript, bitcoin-tx sign reads only redeemScript, drops the inner script, leaves scriptSig with only the P2WSH redeemScript push and the witness empty, and prints the unsigned transaction with exit status 0. A caller following the prevtxs format that bitcoin-tx's help points to therefore gets an incomplete transaction presented as success, and the inner P2MR script never reaches SignStep's refusal; the same omission prevents bitcoin-tx from signing any P2SH-P2WSH input whose witnessScript is supplied. No key, signature, consensus or relay property is broken because the returned transaction is incomplete.
assumptions:
- An operator runs bitcoin-tx sign at commit d8b78453361927175ce9c3c4465bd9294659f26a with valid privatekeys and prevtxs registers on an unsigned transaction whose input spends a P2SH output; the matching prevtxs entry supplies scriptPubKey, an amount, redeemScript equal to the 34-byte P2WSH program OP_0 SHA256(p2mr_script), and witnessScript equal to the 34-byte P2MR program OP_2 <32-byte Merkle root>.
- The redeemScript hashes to the P2SH scriptPubKey and the witnessScript hashes to the P2WSH program as stated in the question.
- Static reading plus a clean-room Python model; bitcoin-tx was not built or executed. src/bitcoin-tx.cpp and src/script/signingprovider.cpp are present in the pin tree at the same commit but are not listed in sources.txt; every entry in pins uses a listed file.
evidence: 'Read PIN-R4-net-node at shrincsnet/bitcoin-dev commit d8b78453361927175ce9c3c4465bd9294659f26a. Recomputed git blob SHA-1s: src/script/sign.cpp defaf4c9c3bc2d2e78ba837cfd02c62e4cea8685; src/rpc/rawtransaction.cpp ef643ba153c1d7722846b81e52fcc898bb943d78; src/script/solver.cpp 2fa9f5d7dc0cdf23cebe77a416159173ddc718ef; src/policy/policy.h a852f6290f7189660cb31a3e8ad2690700d4e897; src/script/script.cpp 4097d13d2c4a625246cbf05e4d1d05ecadb73556; doc/p2mr-pqc.md 3b020bd70810c933a4b8315e2915e1bd0ffa10ea. Same-commit supporting files outside the pin manifest: src/bitcoin-tx.cpp blob 59863fc8aa7495991e5d8103a5736b1b3b6be6af (help L77-81; MutateTxSign L578-695; prevtxs requires only txid, vout and scriptPubKey at L617-623; amount defaults to MAX_MONEY at L648-651; the P2SH/P2WSH branch at L656-664 loads only prevOut["redeemScript"]; witnessScript occurs zero times in the file; ProduceSignature call L685; Missing amount check L687-689; UpdateInput L691) and src/script/signingprovider.cpp
  blob 6e2e6c9c6e57ab8e1e57aa0aec2ba1dc26f4512d (AddCScript L231-240 stores mapScripts[CScriptID(redeemScript)]). In src/rpc/rawtransaction.cpp L741-743, redeemScript is documented for P2SH and witnessScript for P2WSH or P2SH-P2WSH. In src/script/sign.cpp, L658-660 refuses WITNESS_V2_P2MR; L712-719 is the WITNESS_V0_SCRIPTHASH lookup that records missing_witness_script and returns false; L747-819 is ProduceSignature, where the P2WSH branch L778-799 runs only when solved, L810 clears the stack when witness is false, L811-814 pushes the P2SH subscript, and L817 short-circuits complete to false when solved is false. In src/script/solver.cpp L148-173, a P2SH output classifies as SCRIPTHASH and a 34-byte witness-v0 P2WSH output as WITNESS_V0_SCRIPTHASH. doc/p2mr-pqc.md L300-308 states that the node does not sign P2MR; that documents unsignability, not dropping a supplied witnessScript field. All seven pinned blob hashes matched their recomputed git blob SHA-1s, and the pinned src/bitcoin-tx.cpp
  contains zero occurrences of witnessScript. The pinned lines cited above give the path directly: src/bitcoin-tx.cpp L656-664 loads only redeemScript; src/script/sign.cpp L658-660 refuses WITNESS_V2_P2MR only if that output is reached, while L712-719 sets missing_witness_script and returns false first; L810 clears the witness stack, L811-814 emits the single 35-byte P2SH redeemScript push, L817 sets complete=false, and src/bitcoin-tx.cpp L687-689 does not throw Missing amount when amount is supplied. No node or bitcoin-tx binary was built or run.'
finder_confidence: 0.96
prior_art: FND-286813 (accepted, low) reports that bitcoin-tx sign wipes pre-existing native P2MR witnesses and bypasses its Missing amount check; its claim does not examine prevtxs script fields or a nested P2SH-P2WSH prevout. FND-268767 reports signrawtransactionwithkey omitting Missing amount for unsigned P2MR inputs. GRV-185936 traces the absent-witnessScript branch of SignStep and ProduceSignature for P2WSH and P2SH-P2WSH (missing_witness_script, witness false, single redeemScript push, complete false), taking the script as absent from the provider and calling it ordinary Core behavior; it does not check bitcoin-tx's prevtxs loader. GRV-186107 answers that an unsigned native P2MR input in bitcoin-tx exits successfully but does not cover witnessScript or nested wrappers. GRV-216422 and GRV-210729 show the with-both-scripts path reaches the WITNESS_V2_P2MR refusal and leaves the P2MR script in the witness stack. This check shows bitcoin-tx never loads a supplied witnessScript, so a P2SH-P2WSH-P2MR
  input with both documented fields takes GRV-185936's absent-script branch even though the caller supplied the witness script, never reaches the refusal, and exits 0 with a redeemScript-only scriptSig and empty witness. FND-355056 covers missing tests for the SignStep P2MR state; this is a prevtxs-loader code defect, not a test-coverage or documentation gap.
pins:
- pin: PIN-R4-net-node
  path: src/rpc/rawtransaction.cpp
  blob: ef643ba153c1d7722846b81e52fcc898bb943d78
  lines: 734-743
  permalink: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/rpc/rawtransaction.cpp#L734-L743
- pin: PIN-R4-net-node
  path: src/script/sign.cpp
  blob: defaf4c9c3bc2d2e78ba837cfd02c62e4cea8685
  lines: 644-660
  permalink: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/sign.cpp#L644-L660
- pin: PIN-R4-net-node
  path: src/script/sign.cpp
  blob: defaf4c9c3bc2d2e78ba837cfd02c62e4cea8685
  lines: 712-719
  permalink: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/sign.cpp#L712-L719
- pin: PIN-R4-net-node
  path: src/script/sign.cpp
  blob: defaf4c9c3bc2d2e78ba837cfd02c62e4cea8685
  lines: 747-819
  permalink: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/sign.cpp#L747-L819
- pin: PIN-R4-net-node
  path: src/script/solver.cpp
  blob: 2fa9f5d7dc0cdf23cebe77a416159173ddc718ef
  lines: 142-181
  permalink: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/solver.cpp#L142-L181
- pin: PIN-R4-net-node
  path: doc/p2mr-pqc.md
  blob: 3b020bd70810c933a4b8315e2915e1bd0ffa10ea
  lines: 300-308
  permalink: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L300-L308
links:
- type: about
  target: COD-net-node-p2mr-signstep-unimplemented
- type: cites
  target: FND-286813
- type: cites
  target: FND-268767
- type: cites
  target: FND-355056
- type: cites
  target: GRV-185936
- type: cites
  target: GRV-186107
- type: cites
  target: GRV-216422
- type: cites
  target: GRV-210729
---

# bitcoin-tx sign ignores witnessScript and leaves P2SH-P2WSH-P2MR unsigned

## What the text says

In shrincsnet/bitcoin-dev, the bitcoin-tx help for sign (src/bitcoin-tx.cpp lines 77-81) uses prevtxs and privatekeys registers and refers to the signrawtransactionwithkey docs for the JSON object format. Those docs (src/rpc/rawtransaction.cpp lines 741-743) list witnessScript as required for P2WSH or P2SH-P2WSH. MutateTxSign (src/bitcoin-tx.cpp lines 656-664) loads only redeemScript.

## The issue

This is about the bitcoin-tx utility in shrincsnet/bitcoin-dev, not the SHRINCS scheme. MutateTxSign never reads a prevtxs field named witnessScript, so a supplied P2SH-P2WSH witnessScript is dropped. For a P2SH-P2WSH redeemScript committing to a 34-byte P2MR witnessScript, only the outer script reaches the keystore. The inner lookup at src/script/sign.cpp lines 712-719 records missing_witness_script and returns false before the WITNESS_V2_P2MR refusal at lines 658-660. ProduceSignature pushes the P2WSH redeemScript alone into scriptSig (lines 811-814), clears the witness (line 810), and sets complete false (line 817). MutateTxSign skips the complete check and, with an amount supplied, its Missing amount condition (src/bitcoin-tx.cpp lines 687-689) is false, so it prints the transaction and exits successfully.

## Does it matter

An offline signer that supplies both documented scripts receives an unsigned transaction with empty witness and only the outer redeemScript in scriptSig, while exit status zero reports success and the inner P2MR script never reaches the signer. The same omission drops witnessScript for any P2SH-P2WSH input. No key, signature, consensus or relay property breaks because the transaction is incomplete.

## What would fix it

Load a prevtxs witnessScript into the temporary signing provider, as signrawtransactionwithkey does, so the P2WSH lookup can find it. Reject or warn when signing remains incomplete.

## Words I introduce

None.

# Working notes for LSE-468845 (TASK-1017547 / ASK-045983)

## Baseline and pins

Baseline R4, `PIN-R4-net-node` = `PIN-R4-net-node `,
commit `d8b78453361927175ce9c3c4465bd9294659f26a`.

Recomputed Git blob SHA-1s with `git hash-object`:

| file | blob |
|---|---|
| `src/script/sign.cpp` | `defaf4c9c3bc2d2e78ba837cfd02c62e4cea8685` |
| `src/rpc/rawtransaction.cpp` | `ef643ba153c1d7722846b81e52fcc898bb943d78` |
| `src/script/solver.cpp` | `2fa9f5d7dc0cdf23cebe77a416159173ddc718ef` |
| `src/policy/policy.h` | `a852f6290f7189660cb31a3e8ad2690700d4e897` |
| `src/script/script.cpp` | `4097d13d2c4a625246cbf05e4d1d05ecadb73556` |
| `doc/p2mr-pqc.md` | `3b020bd70810c933a4b8315e2915e1bd0ffa10ea` |
| `src/bitcoin-tx.cpp` (same commit, not in manifest) | `59863fc8aa7495991e5d8103a5736b1b3b6be6af` |
| `src/script/signingprovider.cpp` (same commit, not in manifest) | `6e2e6c9c6e57ab8e1e57aa0aec2ba1dc26f4512d` |

All entries in `answer.json` `pins` use files listed in `sources.txt`. `bitcoin-tx.cpp` and
`signingprovider.cpp` are physically present in the pin tree and are cited in prose/evidence only, as in the
accepted FND-286813 record.

## Answer to the lead

Yes. For a P2SH-P2WSH-wrapped P2MR prevout with both wrapper scripts supplied and an amount given,
`bitcoin-tx sign`:

- ignores the `witnessScript` field entirely (`witnessScript` has 0 occurrences in `src/bitcoin-tx.cpp`);
- loads only the P2WSH script supplied as `redeemScript` into the temporary keystore;
- fails the inner P2WSH lookup at `src/script/sign.cpp` L712-719 with `missing_witness_script`, before reaching
  the WITNESS_V2_P2MR refusal at L658-660;
- returns `complete = false` at L817 but writes `scriptSig` as one 35-byte push of the 34-byte P2WSH program
  (L811-814) and leaves the witness stack empty (L810);
- does not throw `Missing amount` because `amount` is supplied (and because the witness is null); and
- prints the transaction and exits successfully.

The key divergence is `src/bitcoin-tx.cpp` L656-664: it reads `prevOut["redeemScript"]` for an output that is
P2SH or P2WSH, and never reads `prevOut["witnessScript"]`, even though the `sign` help (L77-81) directs users to
`signrawtransactionwithkey` docs where `witnessScript` is required for P2WSH or P2SH-P2WSH
(`src/rpc/rawtransaction.cpp` L741-743).

## Exact control flow

1. `MutateTxSign` (`src/bitcoin-tx.cpp` L578-695):
   - L617-623 accepts `prevtxs` objects carrying at least `txid`, `vout`, `scriptPubKey`; extra fields including
     `witnessScript` and `amount` are allowed.
   - L647-651 sets the coin value to `MAX_MONEY` unless `amount` exists; with an amount, `amount != MAX_MONEY`.
   - L656-664: only `if ((scriptPubKey.IsPayToScriptHash() || scriptPubKey.IsPayToWitnessScriptHash()) &&
     prevOut.exists("redeemScript"))` adds that one script via `tempKeystore.AddCScript(...)`. There is no
     `witnessScript` branch anywhere in the file.
   - `FillableSigningProvider::AddCScript` (`src/script/signingprovider.cpp` L231-240) stores the script under
     `CScriptID(redeemScript) = Hash160(redeemScript)`.
2. For a P2SH output, the supplied `redeemScript` is the 34-byte P2WSH program
   `OP_0 <SHA256(P2MR witnessScript)>`; its Hash160 matches the P2SH scriptPubKey, so the outer `SignStep`
   (`src/script/sign.cpp` L678-687) finds it.
3. `ProduceSignature` L757-766 sets `sigdata.redeem_script = subscript` and calls `SignStep` on that P2WSH
   script. `Solver` (`src/script/solver.cpp` L162-165) classifies it as `WITNESS_V0_SCRIPTHASH`.
4. The inner `SignStep` lookup at `sign.cpp` L712-719 computes `CScriptID{RIPEMD160(program)}` =
   `Hash160(P2MR witnessScript)`. That script was never added to the provider, and `DataFromTransaction`
   (`sign.cpp` L855-869) found no script in the unsigned input's empty scriptSig/witness, so `GetCScript`
   fails. L718 records `missing_witness_script = SHA256(P2MR witnessScript)` and L719 returns false.
5. Because `solved` is false, the P2WSH branch at L778-799 is skipped. The P2MR script's bytes are never fed
   to `Solver`, so the `WITNESS_V2_P2MR` refusal at L658-660 is never reached.
6. `witness` remains false, L810 clears `scriptWitness.stack`, and L811-814 appends the P2WSH `redeemScript`
   to `result` and sets `scriptSig = PushAll(result)` (opcode `0x22` + 34-byte program = 35 bytes). L817
   short-circuits `VerifyScript` with `complete = false`.
7. `MutateTxSign` L685 calls `ProduceSignature` and ignores its return value/`sigdata.complete`. L687-689
   throws `Missing amount` only if `amount == MAX_MONEY && !sigdata.scriptWitness.IsNull()`, which is false with
   an amount and also false with an empty witness. L691 copies the empty witness and redeemScript-only
   scriptSig via `UpdateInput`; the transaction is printed and the tool exits 0.

## Runnable check

A local clean-room Python model (not a pinned source; the pinned evidence is the lines cited above) re-verified all 7
blob hashes and the exact source anchors, then modelled the control flow for one input. Output:

```
blob checks: 7/7 match
bitcoin-tx.cpp: witnessScript occurrences = 0
with supplied amount and only redeemScript loaded:
  Solver call log = ['SCRIPTHASH', 'WITNESS_V0_SCRIPTHASH']
  P2MR refusal reached = False
  scriptSig = 2200200a801e98dfab0c625bc560be1a751488800e8b45e2f40d0b8a2cecbbb1b86850 (35 bytes, single push of 34-byte P2WSH program)
  witness stack items = 0
  missing_witness_script set = True
  complete = False
  Missing amount thrown = False (amount supplied; condition also needs non-null witness)
control: if witnessScript were loaded too:
  Solver call log = ['SCRIPTHASH', 'WITNESS_V0_SCRIPTHASH', 'WITNESS_V2_P2MR']
  witness stack items = 1 contains 34-byte P2MR script = True
```

## Prior records and why this is a finding rather than a duplicate

- **FND-286813** (accepted, low) reports native P2MR witness clearing in `bitcoin-tx sign` plus bypass of the
  `Missing amount` check. It does not examine `prevtxs` script fields or nested P2SH-P2WSH; our record is a
  different rule broken at a different place (loader ignoring `witnessScript`).
- **FND-268767** reports `signrawtransactionwithkey` omitting `Missing amount` on unsigned P2MR inputs; distinct
  RPC path and distinct defect.
- **GRV-185936** establishes the absent-witnessScript outcome in `SignStep`/`ProduceSignature` for P2WSH and
  P2SH-P2WSH: `missing_witness_script`, `witness` false, single redeemScript push, `complete` false. It assumes
  the script is genuinely absent from the provider and treats the behavior as ordinary Core wrapper behavior.
  It never checks whether `bitcoin-tx` accepts and loads a supplied `witnessScript`. Our check shows that what
  the user supplies is dropped, so the tool takes that branch despite both documented fields being present.
- **GRV-186107** answers that an unsigned native P2MR input in `bitcoin-tx` exits successfully; it does not
  cover `witnessScript`, P2SH-P2WSH wrappers, or the missing-field branch.
- **GRV-216422** and **GRV-210729** show that when the provider has both scripts, the P2WSH-P2MR path reaches
  `SignStep`'s WITNESS_V2_P2MR refusal and leaves `[witnessScript]` in the witness stack (`witness = true`).
  Our check shows `bitcoin-tx` never reaches that path because it never loads the inner script.
- **FND-355056** is a test-coverage finding about the P2MR `SignStep` arm; ours is a concrete code defect in the
  `prevtxs` loader with a named input and visible wrong output.

## Outcome chosen

`finding`, `impl-bug`, `low`. The behavior is a default used in silence (a supplied documented field ignored)
and a concrete wrong output (empty witness / redeemScript-only scriptSig / exit 0) on a named input. It is not
explained by the source: `doc/p2mr-pqc.md` L300-308 documents that the node does not sign P2MR, but that does
not justify dropping a supplied `witnessScript` field or failing to reach the P2MR refusal. The same omission
also affects ordinary P2SH-P2WSH inputs. Severity is low because the transaction remains incomplete and no key,
signature, consensus or relay property is broken.
