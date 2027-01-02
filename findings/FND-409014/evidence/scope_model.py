"""Which outputs run Wayscript rules for control byte 0xc2?  Standard library only.

Follows bip-wayscript.md line 114 (commit 411ae094), bip-waystone.md lines 65-82 and
bip-0341.mediawiki lines 70 and 81 (commit e656aaba).  Two dispatchers see the same spends:
  text    Wayscript rules only for witness version 2 (P2MR) and leaf version 0xc2
  shared  Wayscript rules for leaf version 0xc2 in a Taproot or a P2MR script path
The commitment of the control block to the output is taken as correct for every spend.
The leaf scripts are tiny: OP_1, OP_RETURN, or one OP_CHECKSIG whose signature validity is an input.
"""

OP_1, OP_RETURN = b"\x51", b"\x6a"
CHECKSIG = "checksig"                       # stands for <33-byte key of type 0x01> OP_CHECKSIG


def need(cond, msg):
    if not cond:                            # not assert: must also run under python -O
        raise SystemExit("FAILED: " + msg)


def leaf_version(witver, c0):
    return c0 & 0xFE if witver == 1 else c0  # BIP341 line 70 / bip-waystone.md line 71


def execute(rules, script, sig_ok):
    """Result of the tiny leaf scripts; rules is 'tapscript' or 'wayscript'."""
    if script == OP_1:
        return True
    if script == OP_RETURN:
        return False
    return bool(sig_ok)


def spend(witver, c0, script, sig_ok=None, shared=False, key_path=False):
    if witver not in (1, 2):
        return True                          # undefined witness version
    if witver == 1 and key_path:
        return bool(sig_ok)
    need(c0 is not None, "script path needs a control byte")
    v = leaf_version(witver, c0)
    if v == 0xC2 and (witver == 2 or shared):
        return execute("wayscript", script, sig_ok)
    if v == 0xC0 and witver == 1:
        return execute("tapscript", script, sig_ok)
    return True                              # undefined leaf version: succeed, no execution


listed = [
    ("306 undefined key types in a P2MR 0xc2 leaf", True, (2, 0xC2, CHECKSIG, True)),
    ("307 bad signature for key type 0x01", False, (2, 0xC2, CHECKSIG, False)),
    ("308 signature made for the other hybrid key", False, (2, 0xC2, CHECKSIG, False)),
    ("309 hybrid components in another order", False, (2, 0xC2, CHECKSIG, False)),
    ("310 signature made with another Merkle path", False, (2, 0xC2, CHECKSIG, False)),
    ("311 annex changed on another P2MR input", False, (2, 0xC2, CHECKSIG, False)),
    ("311 same, SIGHASH_ANYONECANPAY", True, (2, 0xC2, CHECKSIG, True)),
    ("312 annex is the single byte 0x50", True, (2, 0xC2, CHECKSIG, True)),
]
print("required bullets, lines 306-313")
for name, want, (w, c, s, ok) in listed:
    a, b = spend(w, c, s, ok), spend(w, c, s, ok, shared=True)
    need(a == b == want, name)
    print(f"  {name:<48} text={a!s:<5} shared={b!s:<5}")
for name, kw in (("313 P2TR input, key path", dict(witver=1, c0=None, script=None, sig_ok=True, key_path=True)),
                 ("313 P2TR input, script path, leaf 0xc0", dict(witver=1, c0=0xC0, script=CHECKSIG, sig_ok=True))):
    a, b = spend(**kw), spend(shared=True, **kw)
    need(a is b is True, name)
    print(f"  {name:<48} text={a!s:<5} shared={b!s:<5}")

print("not in the list: Taproot script path, leaf version 0xc2")
diff = 0
for c0 in (0xC2, 0xC3):
    for label, s, ok in (("OP_1", OP_1, None), ("OP_RETURN", OP_RETURN, None), ("OP_CHECKSIG, bad signature", CHECKSIG, False)):
        a, b = spend(1, c0, s, ok), spend(1, c0, s, ok, shared=True)
        need(a is True, "BIP341 line 81: must succeed")
        diff += a != b
        print(f"  control byte 0x{c0:02x}, {label:<31} text={a!s:<5} shared={b!s:<5}{'   <- differs' if a != b else ''}")
need(diff == 4, "expected differences")
print("the task's own question: P2MR control byte 0xc3 is its own, undefined leaf version")
need(spend(2, 0xC3, OP_RETURN) is True and spend(2, 0xC2, OP_RETURN) is False, "0xc3 in P2MR")
print("  P2MR 0xc3 OP_RETURN -> True, P2MR 0xc2 OP_RETURN -> False")
print("ok")
