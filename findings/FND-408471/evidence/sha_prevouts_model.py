import hashlib, struct

def th(tag: str, msg: bytes) -> bytes:
    t = hashlib.sha256(tag.encode("ascii")).digest()
    return hashlib.sha256(t + t + msg).digest()

def cs(n: int) -> bytes:
    if n < 0xfd: return bytes([n])
    if n <= 0xffff: return b"\xfd" + struct.pack("<H", n)
    if n <= 0xffffffff: return b"\xfe" + struct.pack("<I", n)
    return b"\xff" + struct.pack("<Q", n)

def ser_outpoint(txid: bytes, vout: int, mode: str) -> bytes:
    if mode == "correct":
        return txid + struct.pack("<I", vout)
    if mode == "zero_vout":
        return txid + b"\x00\x00\x00\x00"
    if mode == "be_vout":
        return txid + struct.pack(">I", vout)
    raise ValueError(mode)

def wayscript_sighash(inputs, outputs, in_idx, hash_type, leaf_script, pubkey, mode="correct"):
    # inputs: list of (txid32, vout, amount, spk, seq, annex_or_none, is_p2mr)
    msg = bytearray()
    msg += bytes([hash_type])
    msg += struct.pack("<I", 2)  # nVersion
    msg += struct.pack("<I", 0)  # nLockTime
    acp = (hash_type & 0x80) == 0x80
    base = hash_type & 0x03
    if not acp:
        sha_prevouts = hashlib.sha256(b"".join(ser_outpoint(t, v, mode) for t, v, *_ in inputs)).digest()
        sha_amounts = hashlib.sha256(b"".join(struct.pack("<Q", a) for _, _, a, *_ in inputs)).digest()
        sha_spks = hashlib.sha256(b"".join(cs(len(s)) + s for _, _, _, s, *_ in inputs)).digest()
        sha_seqs = hashlib.sha256(b"".join(struct.pack("<I", sq) for _, _, _, _, sq, *_ in inputs)).digest()
        annex_bytes = b"".join((cs(len(ax)) + ax) if (p2mr and ax is not None) else b"\x00" for *_, ax, p2mr in inputs)
        sha_annexes = hashlib.sha256(annex_bytes).digest()
        msg += sha_prevouts + sha_amounts + sha_spks + sha_seqs + sha_annexes
    if base not in (2, 3):
        sha_outputs = hashlib.sha256(b"".join(struct.pack("<Q", v) + cs(len(s)) + s for v, s in outputs)).digest()
        msg += sha_outputs
    t, v, a, s, sq, ax, _ = inputs[in_idx]
    annex_present = 1 if ax is not None else 0
    msg += bytes([2 + annex_present])
    if acp:
        msg += ser_outpoint(t, v, mode)
        msg += struct.pack("<Q", a)
        msg += cs(len(s)) + s
        msg += struct.pack("<I", sq)
        if annex_present:
            msg += hashlib.sha256(cs(len(ax)) + ax).digest()
    else:
        msg += struct.pack("<I", in_idx)
    if base == 3:
        ov, os_ = outputs[in_idx]
        msg += hashlib.sha256(struct.pack("<Q", ov) + cs(len(os_)) + os_).digest()
    tapleaf = th("TapLeaf", b"\xc2" + cs(len(leaf_script)) + leaf_script)
    leaf_path_hash = th("TapLeafPath", tapleaf)
    msg += leaf_path_hash
    msg += pubkey
    msg += struct.pack("<I", 0xffffffff)
    digest = th("TapSighash", b"\x01" + bytes(msg))
    sp = hashlib.sha256(b"".join(ser_outpoint(tt, vv, mode) for tt, vv, *_ in inputs)).digest()
    return sp.hex(), digest.hex()

spk = b"\x52\x20" + b"\xaa"*32
pk = b"\x01" + b"\x11"*32
outputs = [(90000, spk)]
for label, vouts, ht in [
    ("0x01 vouts=(0,0)", (0, 0), 0x01),
    ("0x01 vouts=(0,1)", (0, 1), 0x01),
    ("0x01 vouts=(1,2)", (1, 2), 0x01),
    ("0x81 vout=0", (0, 0), 0x81),
    ("0x81 vout=1", (1, 0), 0x81),
]:
    ins = [
        (b"\x10"*32, vouts[0], 100000, spk, 0xffffffff, None, True),
        (b"\x20"*32, vouts[1], 200000, spk, 0xffffffff, None, True),
    ]
    c = wayscript_sighash(ins, outputs, 0, ht, b"\x51", pk, "correct")
    z = wayscript_sighash(ins, outputs, 0, ht, b"\x51", pk, "zero_vout")
    b = wayscript_sighash(ins, outputs, 0, ht, b"\x51", pk, "be_vout")
    print(f"{label}:")
    print(f"  correct  : prevouts={c[0]} sighash={c[1]}")
    print(f"  zero_vout: prevouts={z[0]} sighash={z[1]} match={z[1]==c[1]}")
    print(f"  be_vout  : prevouts={b[0]} sighash={b[1]} match={b[1]==c[1]}")