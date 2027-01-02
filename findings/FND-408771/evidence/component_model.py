"""Clean-room model of bip-wayscript.md lines 116-192 for key type 0x03 (secp256k1 + secp521r1).

No upstream code is used or executed. Toy deterministic component schemes stand in for BIP340 and
secp521r1 Schnorr: a component signature is SHAKE256(name || key || message) at the real size, and
verification recomputes it. They are not secure; they only make "valid on this message" and
"valid on that message" distinguishable. TapCombine and the key and signature splits follow the text.

Verifiers: text = every component; first = only the first; last = only the last.
"""
import hashlib

KEYLEN, SIGLEN = (32, 66), (64, 131)
NAMES = (b"secp256k1", b"secp521r1")


def th(tag, x):
    t = hashlib.sha256(tag.encode()).digest()
    return hashlib.sha256(t + t + x).digest()


def comp_sign(i, key, m):
    return hashlib.shake_256(NAMES[i] + key + m).digest(SIGLEN[i])


def message(pubkey, ctx):
    """Stands for the signature message: it commits to the whole public key (line 279) and to
    everything else through ctx (Merkle path, annexes, transaction)."""
    return th("TapSighash", b"\x01" + ctx + pubkey)


def sign(pubkey, ctx, bad=()):
    k1, k2 = pubkey[1:33], pubkey[33:]
    m1 = message(pubkey, ctx)
    s1 = comp_sign(0, k1, m1)
    if 0 in bad:
        s1 = bytes([s1[0] ^ 1]) + s1[1:]
    s2 = comp_sign(1, k2, th("TapCombine", m1 + s1))
    if 1 in bad:
        s2 = s2[:-1] + bytes([s2[-1] ^ 1])
    return s1 + s2 + b"\x01"


def verify(pubkey, sig, ctx, which):
    if pubkey[0] != 3 or len(pubkey) != 1 + sum(KEYLEN):
        return False
    body, hash_type = sig[:-1], sig[-1]
    if hash_type not in (1, 2, 3, 0x81, 0x82, 0x83) or len(body) != sum(SIGLEN):
        return False
    k1, k2, s1, s2 = pubkey[1:33], pubkey[33:], body[:64], body[64:]
    m1 = message(pubkey, ctx)
    ok = (s1 == comp_sign(0, k1, m1), s2 == comp_sign(1, k2, th("TapCombine", m1 + s1)))
    return {"text": all(ok), "first": ok[0], "last": ok[1]}[which]


a, b, c = b"\xa1" * 32, b"\x08" + b"\xb2" * 65, b"\x08" + b"\xc3" * 65
KA, KC = b"\x03" + a + b, b"\x03" + a + c      # same type, same first component key
good = sign(KA, b"ctx")
swapped_sig = good[64:195] + good[:64] + b"\x01"
swapped_key = b"\x03" + b + a

LISTED = [  # the bullets at lines 308-311 that use a defined key type with more than one check outcome
    ("308 signature made for KA, checked under KC", KC, good, b"ctx", False),
    ("309 component signatures in another order", KA, swapped_sig, b"ctx", False),
    ("309 component keys in another order", swapped_key, good, b"ctx", False),
    ("310 other Merkle path / 311 other annex", KA, good, b"other", False),
    ("    valid spend (control)", KA, good, b"ctx", True),
]
ADDED = [
    ("first component invalid, second valid on its message", KA, sign(KA, b"ctx", (0,)), b"ctx", False),
    ("first component valid, second invalid", KA, sign(KA, b"ctx", (1,)), b"ctx", False),
]

if __name__ == "__main__":
    for title, rows in (("required list", LISTED), ("not in the list", ADDED)):
        print(title)
        for name, key, sig, ctx, want in rows:
            r = {w: verify(key, sig, ctx, w) for w in ("text", "first", "last")}
            print(f"  {name:54} expected={want!s:5} " + " ".join(f"{w}={v!s:5}" for w, v in r.items())
                  + ("" if set(r.values()) == {want} else "  <- differs"))
            if r["text"] != want:
                raise SystemExit("model error")
