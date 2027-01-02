"""Clean-room model of bip-wayscript.md lines 148-199 (step order and stack effect only).

No upstream code is used or executed. Signature verification is an input: a signature is the
tuple-free byte string b"ok:" + key + hash_type when it is valid for that key, and anything
else is invalid. That is enough here, because the rule under test is what an opcode does
AFTER a check fails, not how a check is computed.

strict  : a failed step 3 check ends the script (lines 148, 170, 175, 180, 192).
lenient : a failed step 3 check pushes an empty vector / leaves count unchanged, which is what
          OP_CHECKSIG does at consensus for pre-Taproot scripts.
"""

HT = {0x01, 0x02, 0x03, 0x81, 0x82, 0x83}
K1, K2 = b"\x01" + b"\x11" * 32, b"\x01" + b"\x22" * 32
UNK = b"\x04" + b"\x33" * 32


def sign(key, hash_type=1):
    return b"ok:" + key + bytes([hash_type])


class Fail(Exception):
    pass


def check(sig, key, lenient):
    """Return True (successful check) or False (failed check); raise Fail to end the script."""
    if not key:
        raise Fail
    if not sig:
        return False
    if key[0] == 0 or key[0] & ~0x43:
        return True  # unknown key type
    good = len(key) == 33 and sig[-1] in HT and sig[:-1] == b"ok:" + key
    if good:
        return True
    if lenient:
        return False
    raise Fail


def run(script, stack, lenient):
    st = list(stack)
    try:
        for op in script:
            if isinstance(op, bytes):
                st.append(op)
            elif op == "CHECKSIG":
                key, sig = st.pop(), st.pop()
                st.append(b"\x01" if check(sig, key, lenient) else b"")
            elif op == "CHECKSIGVERIFY":
                key, sig = st.pop(), st.pop()
                if not check(sig, key, lenient):
                    raise Fail
            elif op == "CHECKSIGADD":
                key, n, sig = st.pop(), st.pop(), st.pop()
                v = (n[0] if n else 0) + (1 if check(sig, key, lenient) else 0)
                st.append(bytes([v]) if v else b"")
            elif op == "NOT":
                st.append(b"\x01" if st.pop() == b"" else b"")
            elif op == "NUMEQUAL":
                st.append(b"\x01" if st.pop() == st.pop() else b"")
    except Fail:
        return False
    return len(st) == 1 and any(st[0])


bad = bytes([7]) * 64 + b"\x01"
single, two = [K1, "CHECKSIG"], [K1, "CHECKSIGVERIFY", K2, "CHECKSIG"]
REQUIRED = [  # the eight bullets at lines 306-313, each as the plainest spend that satisfies it
    ("306 undefined key type, non-empty sig", [UNK, "CHECKSIG"], [b"\x07"], True),
    ("307 no hash type byte", single, [sign(K1)[:-1]], False),
    ("307 made for the BIP342 message", single, [bad], False),
    ("308 signature for one key under the other", two, [sign(K1), sign(K1)], False),
    ("309 components in another order", single, [bad], False),
    ("310 signature made with the other path", single, [bad], False),
    ("311 other input's annex changed, no ANYONECANPAY", single, [bad], False),
    ("311 other input's annex changed, ANYONECANPAY", single, [sign(K1, 0x81)], True),
    ("312 single-byte annex: old message", single, [bad], False),
    ("313 other output types: message unchanged", single, [sign(K1)], True),
]
one_of_two = [K1, "CHECKSIG", K2, "CHECKSIGADD", b"\x01", "NUMEQUAL"]
ADDED = [
    ("1-of-2, valid K1, empty K2", one_of_two, [b"", sign(K1)], True),
    ("1-of-2, valid K1, invalid non-empty K2", one_of_two, [bad, sign(K1)], False),
    ("<K1> CHECKSIG NOT, empty sig", [K1, "CHECKSIG", "NOT"], [b""], True),
    ("<K1> CHECKSIG NOT, invalid non-empty sig", [K1, "CHECKSIG", "NOT"], [bad], False),
]

if __name__ == "__main__":
    for title, rows in (("required list", REQUIRED), ("not in the list", ADDED)):
        print(title)
        for name, script, stack, want in rows:
            s, l = run(script, stack, False), run(script, stack, True)
            print(f"  {name:52} expected={want!s:5} strict={s!s:5} lenient={l!s:5}"
                  f"{'' if l == want else '  <- lenient differs'}")
            if s != want:
                raise SystemExit("model error")
