#!/usr/bin/env python3
"""Independent re-derivation for TASK-1016041 / MIS-008063.

Question: is bip-wayscript.md L62-67 ("if a signature in the transaction does not
use SIGHASH_ANYONECANPAY, the annex of every input that spends a P2MR output"
cannot be changed by third parties) false for a mixed P2TR + P2MR transaction?

Model: BIP340 Schnorr over secp256k1, BIP341 key-path SigMsg, BIP341 P2TR output,
Waystone P2MR validation (bip-waystone.md L65-80) with a 0xc2 hash-lock leaf.
Python standard library only; no network, no node. Purely a model of the pinned
texts, written from them.
"""
import hashlib, struct

# ---------- secp256k1 ----------
P = 2**256 - 2**32 - 977
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
     0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)

def add(a, b):
    if a is None: return b
    if b is None: return a
    if a[0] == b[0] and (a[1] + b[1]) % P == 0: return None
    if a == b:
        lam = (3 * a[0] * a[0]) * pow(2 * a[1], -1, P) % P
    else:
        lam = (b[1] - a[1]) * pow(b[0] - a[0], -1, P) % P
    x = (lam * lam - a[0] - b[0]) % P
    return (x, (lam * (a[0] - x) - a[1]) % P)

def mul(k, pt):
    r, q = None, pt
    while k:
        if k & 1: r = add(r, q)
        q = add(q, q)
        k >>= 1
    return r

def lift_x(x):
    if x >= P: return None
    c = (pow(x, 3, P) + 7) % P
    y = pow(c, (P + 1) // 4, P)
    if pow(y, 2, P) != c: return None
    return (x, y if y % 2 == 0 else P - y)

def b32(b): return int.from_bytes(b, 'big')
def ser32(i): return i.to_bytes(32, 'big')

def tagged(tag, msg):
    t = hashlib.sha256(tag.encode()).digest()
    return hashlib.sha256(t + t + msg).digest()

def tagged_int(tag, msg): return b32(tagged(tag, msg))

# ---------- BIP340 ----------
def schnorr_sign(msg32, seckey, aux=b'\x00' * 32):
    d0 = b32(seckey)
    Pt = mul(d0, G)
    d = d0 if Pt[1] % 2 == 0 else N - d0
    t = (d ^ tagged_int("BIP0340/aux", aux)) % N
    k0 = tagged_int("BIP0340/nonce", ser32(t) + ser32(Pt[0]) + msg32) % N
    if k0 == 0: raise ValueError("k0=0")
    R = mul(k0, G)
    k = k0 if R[1] % 2 == 0 else N - k0
    e = tagged_int("BIP0340/challenge", ser32(R[0]) + ser32(Pt[0]) + msg32) % N
    return ser32(R[0]) + ser32((k + e * d) % N)

def schnorr_verify(msg32, pubkey32, sig64):
    Pt = lift_x(b32(pubkey32))
    if Pt is None: return False
    r, s = b32(sig64[:32]), b32(sig64[32:])
    if r >= P or s >= N: return False
    e = tagged_int("BIP0340/challenge", sig64[:32] + pubkey32 + msg32) % N
    R = add(mul(s, G), mul(N - e, Pt))
    return R is not None and R[1] % 2 == 0 and R[0] == r

# ---------- serialization helpers ----------
def cs(n):
    if n < 253: return bytes([n])
    if n <= 0xffff: return b'\xfd' + struct.pack('<H', n)
    return b'\xfe' + struct.pack('<I', n)

def sha(b): return hashlib.sha256(b).digest()

class TxIn:
    def __init__(self, txid, vout, sequence=0xfffffffd, witness=None):
        self.txid, self.vout, self.sequence = txid, vout, sequence
        self.witness = witness or []
    def outpoint(self): return self.txid + struct.pack('<I', self.vout)
    def base(self): return self.outpoint() + b'\x00' + struct.pack('<I', self.sequence)

class TxOut:
    def __init__(self, value, spk):
        self.value, self.spk = value, spk
    def base(self): return struct.pack('<q', self.value) + cs(len(self.spk)) + self.spk

class Tx:
    def __init__(self, version, ins, outs, locktime=0):
        self.version, self.ins, self.outs, self.locktime = version, ins, outs, locktime
    def base(self):
        b = struct.pack('<i', self.version) + cs(len(self.ins))
        b += b''.join(i.base() for i in self.ins)
        b += cs(len(self.outs)) + b''.join(o.base() for o in self.outs)
        return b + struct.pack('<I', self.locktime)
    def full(self):
        b = struct.pack('<i', self.version) + cs(len(self.ins))
        for i in self.ins:
            b += i.base() + cs(len(i.witness))
            for w in i.witness: b += cs(len(w)) + w
        b += cs(len(self.outs)) + b''.join(o.base() for o in self.outs)
        return b + struct.pack('<I', self.locktime)
    def txid(self): return sha(sha(self.base()))
    def wtxid(self): return sha(sha(self.full()))
    def weight(self): return len(self.base()) * 3 + len(self.full())

# ---------- BIP341 key-path message (bip-0341.mediawiki L99-127) ----------
def bip341_sigmsg(tx, idx, prevouts, hash_type):
    """prevouts: list of (value, scriptPubKey). Annex is the signing input's own."""
    inp = tx.ins[idx]
    annex = inp.witness[-1] if (len(inp.witness) >= 2 and inp.witness[-1][:1] == b'\x50') else None
    m = bytes([hash_type]) + struct.pack('<i', tx.version) + struct.pack('<I', tx.locktime)
    if not (hash_type & 0x80):
        m += sha(b''.join(i.outpoint() for i in tx.ins))
        m += sha(b''.join(struct.pack('<q', v) for v, _ in prevouts))
        m += sha(b''.join(cs(len(s)) + s for _, s in prevouts))
        m += sha(b''.join(struct.pack('<I', i.sequence) for i in tx.ins))
    if (hash_type & 3) not in (2, 3):
        m += sha(b''.join(o.base() for o in tx.outs))
    spend_type = 0 + (1 if annex else 0)          # ext_flag=0 for key path
    m += bytes([spend_type])
    if hash_type & 0x80:
        v, s = prevouts[idx]
        m += inp.outpoint() + struct.pack('<q', v) + cs(len(s)) + s + struct.pack('<I', inp.sequence)
    else:
        m += struct.pack('<I', idx)
    if annex is not None:
        m += sha(cs(len(annex)) + annex)
    return m

def p2tr_output(xonly):
    return b'\x51\x20' + xonly

def tweak(seckey):
    Pt = mul(b32(seckey), G)
    d = b32(seckey) if Pt[1] % 2 == 0 else N - b32(seckey)
    t = tagged_int("TapTweak", ser32(Pt[0]))
    Q = add(Pt, mul(t, G))
    return (d + t) % N, ser32(Q[0])

# ---------- Waystone P2MR validation (bip-waystone.md L65-80) + 0xc2 hashlock ----------
OP_SHA256, OP_EQUAL = 0xa8, 0x87

def p2mr_validate(witness, program):
    w = list(witness)                                   # L67: annex removal
    annex = None
    if len(w) >= 2 and w[-1][:1] == b'\x50':
        annex = w.pop()
    if len(w) < 2: return False, "stack-too-short", None        # L68
    c, s = w[-1], w[-2]                                  # L69-70
    if not (len(c) >= 1 and (len(c) - 1) % 32 == 0 and 0 <= (len(c) - 1) // 32 <= 128):
        return False, "control-length", annex
    v = c[0]                                             # L71
    k = tagged("TapLeaf", bytes([v]) + cs(len(s)) + s)   # L72
    for j in range((len(c) - 1) // 32):                  # L73-77
        e = c[1 + 32 * j:33 + 32 * j]
        k = tagged("TapBranch", k + e) if k < e else tagged("TapBranch", e + k)
    if k != program: return False, "merkle-mismatch", annex   # L78
    if v != 0xc2: return True, "undefined-version", annex     # L79
    stack = w[:-2]                                       # L80 initial stack
    ok = False
    for el in stack:                                     # tiny 0xc2 hash-lock model
        if sha(el) == HASH_PREIMAGE_SHA:
            ok = True
    return ok, "0xc2-hashlock", annex

HASH_PREIMAGE = b'annex-test-preimage-32-bytes-long!'
HASH_PREIMAGE_SHA = sha(HASH_PREIMAGE)

def main():
    # --- fixed material ---
    p2tr_sk = bytes(range(1, 33))
    d_tweaked, p2tr_xonly = tweak(p2tr_sk)
    p2tr_spk = p2tr_output(p2tr_xonly)

    leaf_version, leaf_script = 0xc2, bytes([OP_SHA256]) + cs(32) + HASH_PREIMAGE_SHA + bytes([OP_EQUAL])
    root = tagged("TapLeaf", bytes([leaf_version]) + cs(len(leaf_script)) + leaf_script)
    p2mr_spk = b'\x52\x20' + root
    print("P2MR scriptPubKey length:", len(p2mr_spk), "bytes; TapLeaf(0xc2) root:", root.hex()[:16], "...")

    # --- outputs being spent (prevouts), same for every variant ---
    prev0 = (100000, p2tr_spk)
    prev1 = (50000, p2mr_spk)

    txid0 = sha(b'prevout-0')
    txid1 = sha(b'prevout-1')
    outs = [TxOut(40000, b'\x00\x14' + sha(b'a')[:20]), TxOut(60000, b'\x00\x14' + sha(b'b')[:20])]

    def build(hash_type, p2mr_annex=None, p2tr_annex=None, out_amount_delta=0):
        ins = [TxIn(txid0, 0), TxIn(txid1, 1)]
        ins[1].witness = [HASH_PREIMAGE, leaf_script, bytes([leaf_version])]
        if p2mr_annex is not None:
            ins[1].witness.append(p2mr_annex)
        ins[0].witness = [b'']  # placeholder for the 64-byte sig
        tx = Tx(2, ins, [TxOut(outs[0].value + out_amount_delta, outs[0].spk), outs[1]], 0)
        return tx

    def sign_p2tr(tx, hash_type, own_annex=None):
        if own_annex is not None:
            tx.ins[0].witness.append(own_annex)
        msg = bip341_sigmsg(tx, 0, [prev0, prev1], hash_type)
        tx.ins[0].witness[0] = schnorr_sign(msg, d_tweaked.to_bytes(32, 'big'))
        return msg

    def check(tag, hash_type, p2mr_annex=None, p2tr_annex=None, out_delta=0):
        tx = build(hash_type, p2mr_annex, p2tr_annex, out_delta)
        msg = sign_p2tr(tx, hash_type, p2tr_annex)
        sig = tx.ins[0].witness[0]
        sig_ok = schnorr_verify(msg, p2tr_xonly, sig)
        p2mr_ok, why, seen_annex = p2mr_validate(tx.ins[1].witness, root)
        print(f"{tag:52s} p2tr_sig={sig_ok!s:5s} p2mr={p2mr_ok!s:5s} ({why:16s} annex_seen={seen_annex is not None!s:5s})"
              f" txid={tx.txid().hex()[:12]} wtxid={tx.wtxid().hex()[:12]} weight={tx.weight()}")
        return dict(txid=tx.txid().hex(), wtxid=tx.wtxid().hex(), weight=tx.weight(), sig=sig_ok, p2mr=p2mr_ok)

    print("\n-- design goal under test: bip-wayscript.md L65-67 --")
    big_annex = b'\x50' + bytes(9999)
    for ht in (0x00, 0x01):
        print(f"\nhash_type 0x{ht:02x}:")
        a = check("  before: no P2MR annex", ht)
        b = check("  after : 10,000-byte annex on the P2MR input", ht, p2mr_annex=big_annex)
        assert a['sig'] and b['sig'], "P2TR signature must stay valid"
        assert a['p2mr'] and b['p2mr'], "P2MR input must stay valid"
        assert a['txid'] == b['txid'], "txid must be unchanged"
        assert a['wtxid'] != b['wtxid'], "wtxid must change"
        assert b['weight'] > a['weight']
        print(f"  => claim's condition holds (P2TR sig, no ANYONECANPAY) and its conclusion fails:"
              f" weight {a['weight']} -> {b['weight']}")

    print("\n-- controls: sign first, then mutate, then verify against the mutated message --")
    def ctrl(tag, mutate):
        tx = build(0x01)
        sign_p2tr(tx, 0x01)
        sig = tx.ins[0].witness[0]
        ok_before = schnorr_verify(bip341_sigmsg(tx, 0, [prev0, prev1], 0x01), p2tr_xonly, sig)
        mutate(tx)
        ok_after = schnorr_verify(bip341_sigmsg(tx, 0, [prev0, prev1], 0x01), p2tr_xonly, sig)
        print(f"{tag:52s} sig_before={ok_before!s:5s} sig_after={ok_after!s:5s}")
        return ok_before, ok_after
    ctrl("  control: change an output amount", lambda tx: setattr(tx.outs[0], 'value', tx.outs[0].value + 1))
    ctrl("  control: annex on the P2TR input itself",
         lambda tx: tx.ins[0].witness.append(b'\x50' + bytes(99)))
    ctrl("  subject: annex on the UNSIGNED P2MR input",
         lambda tx: tx.ins[1].witness.append(b'\x50' + bytes(9999)))

    tx = build(0x01, p2mr_annex=big_annex)
    sign_p2tr(tx, 0x01)
    msg_no = bip341_sigmsg(tx, 0, [prev0, prev1], 0x01)
    tx.ins[1].witness[-1] = b'\x50' + bytes(500)
    msg_yes = bip341_sigmsg(tx, 0, [prev0, prev1], 0x01)
    print("  control: BIP341 message for input 0 is byte-identical across the P2MR annex change:",
          msg_no == msg_yes, f"({len(msg_no)} bytes, no other-input witness field)")
    print("  control: Wayscript SigMsg (bip-wayscript.md L253-258) would differ, since sha_annexes")
    print("           hashes compact_size||annex over every input; that field exists only in the 0x01 epoch message.")

if __name__ == '__main__':
    main()
