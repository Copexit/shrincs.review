"""Final stack check of a Wayscript leaf: BIP342 line 66, applied by bip-wayscript.md line 146.
Standard library only.  Two verifiers run the same spends:
  text      exactly one element must be left and CastToBool of it must be true
  top-only  CastToBool of the top element must be true; what lies below is ignored
The interpreter knows a few opcodes.  Whether a non-empty signature verifies is an input
(a signature starting with b"ok" verifies).  Budget and size limits are not modelled.
"""


def need(cond, msg):
    if not cond:                            # not assert: must also run under python -O
        raise SystemExit("FAILED: " + msg)


def cast_to_bool(e):                        # BIP342 / Bitcoin Core CastToBool
    for i, x in enumerate(e):
        if x:
            return not (i == len(e) - 1 and x == 0x80)
    return False


def run(script, stack):
    """script: list of bytes (push) or opcode names.  Returns the final stack, or None on failure."""
    st = list(stack)
    try:
        for op in script:
            if isinstance(op, bytes):
                st.append(op)
            elif op in ("CHECKSIG", "CHECKSIGVERIFY"):
                key, sig = st.pop(), st.pop()
                known = key[:1] in (b"\x01", b"\x03")
                if sig and known and not sig.startswith(b"ok"):
                    return None
                if op == "CHECKSIG":
                    st.append(b"\x01" if sig else b"")
                elif not sig:
                    return None
            elif op == "DROP":
                st.pop()
            elif op == "SIZE":
                n = len(st[-1])
                st.append(n.to_bytes((n.bit_length() + 8) // 8, "little") if n else b"")
            elif op == "EQUALVERIFY":
                if st.pop() != st.pop():
                    return None
            else:
                raise SystemExit("unknown opcode " + op)
    except IndexError:
        return None
    return st


def text(st):
    return st is not None and len(st) == 1 and cast_to_bool(st[0])


def top_only(st):
    return bool(st) and cast_to_bool(st[-1])


K1, K3a, K3b = b"\x01" + b"k" * 32, b"\x03" + b"a" * 98, b"\x03" + b"b" * 98
GOOD, BAD = b"ok" + b"s" * 63, b"no" + b"s" * 63


def show(name, script, stack, want, differs=False):
    st = run(script, stack)
    a, b = text(st), top_only(st)
    need(a is want, name + ": text")
    need((a != b) is differs, name + ": comparison")
    print(f"  {name:<60} text={a!s:<5} top-only={b!s:<5}{'  <- differs' if differs else ''}")


one = [K1, "CHECKSIG"]
print("one plain spend per required bullet, lines 306-313")
for t in (0x00, 0x04, 0x05):
    show(f"306 undefined key type 0x{t:02x}", [bytes([t]) + b"k" * 32, "CHECKSIG"], [BAD], True)
show("307 type 0x01, no hash type byte or BIP342 message", one, [BAD], False)
show("308 two hybrid keys, right signatures", [K3a, "CHECKSIGVERIFY", K3b, "CHECKSIG"], [GOOD, GOOD], True)
show("308 two hybrid keys, one signature for the other key", [K3a, "CHECKSIGVERIFY", K3b, "CHECKSIG"], [BAD, GOOD], False)
show("309 hybrid components in another order", [K3a, "CHECKSIG"], [BAD], False)
show("310 signature made with another Merkle path", one, [BAD], False)
show("311 annex changed on another input", one, [BAD], False)
show("311 same, SIGHASH_ANYONECANPAY", one, [GOOD], True)
show("312 annex is the single byte 0x50", one, [GOOD], True)
show("313 other output types among the inputs", one, [GOOD], True)
print("not in the list")
show("extra witness element below the signature", one, [b"junk", GOOD], False, True)
show("extra empty witness element below the signature", one, [b"", GOOD], False, True)
show("leaf leaves two true elements: <K> CHECKSIG <01>", one + [b"\x01"], [GOOD], False, True)
show("empty final stack: <K> CHECKSIGVERIFY", [K1, "CHECKSIGVERIFY"], [GOOD], False)
print("the task's own question: OP_SIZE <5974> OP_EQUALVERIFY with one 5,974-byte element")
L = (5974).to_bytes(2, "little")
show("lone element, not all zero", ["SIZE", L, "EQUALVERIFY"], [b"\x07" * 5974], True)
show("lone element, all zero", ["SIZE", L, "EQUALVERIFY"], [b"\x00" * 5974], False)
print("ok")
