// Harness for ASK-045478 against the pinned bdk-hashcover miniscript crate
// (SatoshiPortal/bdk-hashcover @ 6db34cb14f8b, src/descriptor/mr.rs blob 26423bdf,
// src/psbt/finalizer.rs blob 03da40bd).
use bitcoin::hashes::Hash;
use bitcoin::absolute;
use bitcoin::opcodes::all as opcodes;
use bitcoin::script::{Builder, PushBytesBuf};
use bitcoin::secp256k1::Secp256k1;
use bitcoin::taproot::{LeafVersion, TapLeafHash};
use bitcoin::{transaction, Amount, OutPoint, Psbt, ScriptBuf, Transaction, TxIn, TxOut};
use miniscript::descriptor::mr::{self, MrKey, MrLeaf, ShrincsPk, OP_CHECKSHRINCS};
use miniscript::psbt::PsbtExt;

fn hex(bytes: &[u8]) -> String {
    bytes.iter().map(|b| format!("{b:02x}")).collect()
}

fn leaf_script(key: &[u8], opcode: bitcoin::opcodes::Opcode) -> ScriptBuf {
    Builder::new()
        .push_slice(PushBytesBuf::try_from(key.to_vec()).unwrap())
        .push_opcode(opcode)
        .into_script()
}

fn p2mr_script_pubkey(script: &ScriptBuf) -> (ScriptBuf, TapLeafHash) {
    let leaf_hash = TapLeafHash::from_script(script, LeafVersion::TapScript);
    let mut bytes = vec![0x52u8, 0x20];
    bytes.extend_from_slice(leaf_hash.as_byte_array());
    (ScriptBuf::from_bytes(bytes), leaf_hash)
}

fn psbt_for(spk: &ScriptBuf, script: &ScriptBuf, key: &MrKey, leaf_hash: &TapLeafHash) -> Psbt {
    let tx = Transaction {
        version: transaction::Version::TWO,
        lock_time: absolute::LockTime::ZERO,
        input: vec![TxIn { previous_output: OutPoint::null(), ..Default::default() }],
        output: vec![TxOut { value: Amount::from_sat(1000), script_pubkey: spk.clone() }],
    };
    let mut psbt = Psbt::from_unsigned_tx(tx).unwrap();
    psbt.inputs[0].witness_utxo =
        Some(TxOut { value: Amount::from_sat(2000), script_pubkey: spk.clone() });
    // The proprietary P2MR leaf-script entry a PSBT carries for a committed 0xc0 leaf
    // (single-leaf tree: control block is the byte 0xc1).
    psbt.inputs[0]
        .proprietary
        .insert(mr::psbt_leaf_script_key(&[0xc1]), script.to_bytes());
    // A signature by that key for that leaf, as the witness would carry it (548-byte stateful SHRINCS).
    psbt.inputs[0]
        .proprietary
        .insert(key.psbt_sig_key(leaf_hash), vec![0x11; 548]);
    psbt
}

fn main() {
    let key_bytes = [0x07u8; 48];
    let pk = ShrincsPk::from_slice(&key_bytes).expect("48-byte SHRINCS key");
    let key = MrKey::Shrincs(pk);

    let d2 = leaf_script(&key_bytes, OP_CHECKSHRINCS); // <48-byte key> OP_CHECKSHRINCS (0xd2)
    let d3 = leaf_script(&key_bytes, opcodes::OP_RETURN_211); // <...> OP_CHECKSHRINCSVERIFY (0xd3)
    println!("leaf d2 = {}", hex(d2.as_bytes()));
    println!("leaf d3 = {}", hex(d3.as_bytes()));
    println!(
        "exported constant == 0xd3: {}",
        opcodes::OP_RETURN_211 == mr::OP_CHECKSHRINCSVERIFY
    );

    // 1. Both scripts are parse_script inputs of the SAME shape; only the opcode byte differs.
    println!("parse_script(d2) = {:?}", MrLeaf::parse_script(&d2).map(|l| l.to_string()));
    println!("parse_script(d3) = {:?}", MrLeaf::parse_script(&d3).map(|l| l.to_string()));

    // 2. Both scripts are genuinely Merkle-committed leaves of their P2MR output.
    let (spk2, lh2) = p2mr_script_pubkey(&d2);
    let (spk3, lh3) = p2mr_script_pubkey(&d3);
    println!(
        "verify_p2mr_commitment(d2 spk, d2 script, [0xc1]) = {:?}",
        mr::verify_p2mr_commitment(&spk2, &d2, &[0xc1]).map(|h| hex(&h.to_byte_array()))
    );
    println!(
        "verify_p2mr_commitment(d3 spk, d3 script, [0xc1]) = {:?}",
        mr::verify_p2mr_commitment(&spk3, &d3, &[0xc1]).map(|h| hex(&h.to_byte_array()))
    );

    let secp = Secp256k1::verification_only();

    // 3. CONTROL: the committed 0xd2 leaf with a signature finalizes.
    let mut psbt2 = psbt_for(&spk2, &d2, &key, &lh2);
    match psbt2.finalize_mut(&secp) {
        Ok(()) => println!(
            "finalize(<key> 0xd2) = Ok, witness item lengths = {:?}",
            psbt2.inputs[0]
                .final_script_witness
                .as_ref()
                .map(|w| w.iter().map(|i| i.len()).collect::<Vec<_>>())
        ),
        Err(es) => println!("finalize(<key> 0xd2) = Err({es:?})"),
    }

    // 4. TREATMENT: the committed 0xd3 leaf, same key, same signature -> rejected.
    let mut psbt3 = psbt_for(&spk3, &d3, &key, &lh3);
    match psbt3.finalize_mut(&secp) {
        Ok(()) => println!("finalize(<key> 0xd3) = Ok(!)"),
        Err(es) => println!("finalize(<key> 0xd3) = Err({es:?})\n  display: {:?}", es.iter().map(|e| e.to_string()).collect::<Vec<_>>()),
    }

    // 5. Is the 0xd3 entry the only committed leaf? Show that dropping it errors identically,
    //    i.e. the skip is silent: no distinct error names the unrecognised leaf.
    let mut psbt3b = psbt3.clone();
    psbt3b.inputs[0].proprietary.retain(|k, _| {
        !(k.prefix == mr::PSBT_P2MR_PREFIX && k.subtype == mr::PSBT_P2MR_LEAF_SCRIPT_SUBTYPE)
    });
    match psbt3b.finalize_mut(&secp) {
        Ok(()) => println!("finalize(no leaf entry) = Ok(!)"),
        Err(es) => println!("finalize(no leaf entry) = Err({es:?})\n  display: {:?}", es.iter().map(|e| e.to_string()).collect::<Vec<_>>()),
    }
}
