"""Signature budget of bip-wayscript.md lines 122-199 (commit 411ae094), standard library only.

Two verifiers run the same spends:
  text     subtracts the cost of the key type only when sig is not empty (line 158)
  charging subtracts it for every executed check, before looking at sig
Whether a non-empty signature verifies is an input; no curve arithmetic is done.
A SHRINCS component of an empty sig has no size, so the charging verifier counts it as 0.
"""

FIXED = {0x01: (32, 64, 50), 0x02: (66, 131, 131), 0x40: (48, None, None)}
NAMES = {0x01: "secp256k1", 0x02: "secp521r1", 0x03: "secp256k1+secp521r1"}


def need(cond, msg):
    if not cond:                    # not assert: must also run under python -O
        raise SystemExit("FAILED: " + msg)


def cs(n):                          # CompactSize length
    return 1 if n < 253 else 3 if n < 65536 else 5


def parts(t):
    return [FIXED[b] for b in (1, 2, 0x40) if t & b]


def defined(t):
    return t != 0 and t & ~0x43 == 0


def key_len(t):
    return 1 + sum(p[0] for p in parts(t))


def cost(t, sig_len):
    if not defined(t):
        return 0
    fixed_sig = sum(p[1] or 0 for p in parts(t))
    c = sum(p[2] or 0 for p in parts(t))
    return c + (max(0, sig_len - 1 - fixed_sig) if t & 0x40 else 0)


def witness_size(items):
    return cs(len(items)) + sum(cs(n) + n for n in items)


def push(n):                        # minimal push of n bytes, 2 <= n <= 255
    return (1 if n <= 75 else 2) + n


def num_push(n):                    # OP_1..OP_16, else a CScriptNum push
    return 1 if n <= 16 else 2 if n <= 127 else 3


def run(checks, script_len, extra=(), depth=0, k=None, charging=False):
    """checks: (key type, sig length, valid) in execution order.  Returns (ok, budget left).
    k=None: every check must succeed.  k: OP_CHECKSIGADD leaf, exactly k must succeed."""
    budget = witness_size([c[1] for c in checks] + list(extra) + [script_len, 1 + 32 * depth])
    good = 0
    for t, n, valid in checks:
        if n or charging:
            budget -= cost(t, n)
            if budget < 0:
                return False, budget
        if n and defined(t) and not valid:
            return False, budget
        good += 1 if n else 0
    return (good == len(checks) if k is None else good == k), budget


def multi(t, n, k, depth=0, charging=False):
    """k-of-n: <K1> OP_CHECKSIG <K2> OP_CHECKSIGADD ... <k> OP_NUMEQUAL; the first k keys sign."""
    sig = 1 + sum(p[1] for p in parts(t))
    script = n * (push(key_len(t)) + 1) + num_push(k) + 1
    return run([(t, sig if i < k else 0, True) for i in range(n)], script, (), depth, k, charging)


def single(t, sig, valid=True):
    klen = key_len(t) if defined(t) else 33
    return [(t, sig, valid)], push(klen) + 1


def both(name, want, checks, script_len, extra=()):
    a = run(checks, script_len, extra)
    b = run(checks, script_len, extra, charging=True)
    need(a[0] == want, name + ": text result")
    need(a == b, name + ": verifiers differ")
    print(f"  {name:<58} text={a[0]!s:<5} charging={b[0]!s:<5}")


print("plain spends for the eight required bullets (lines 306-313): every signature is non-empty")
for t in (0x00, 0x04, 0x05):
    both(f"306 undefined key type 0x{t:02x}", True, *single(t, 65))
both("307 type 0x01, no hash type byte", False, *single(0x01, 64, False))
both("307 type 0x01, BIP342 message", False, *single(0x01, 65, False))
two = push(key_len(3)) * 2 + 2
both("308 two 0x03 keys, both signatures right", True, [(3, 196, True), (3, 196, True)], two)
both("308 two 0x03 keys, one signature made for the other key", False, [(3, 196, True), (3, 196, False)], two)
both("309 hybrid, components in another order", False, *single(0x03, 196, False))
both("310 signature made with another Merkle path", False, *single(0x01, 65, False))
both("311 other input's annex changed, no ANYONECANPAY", False, *single(0x01, 65, False))
both("311 other input's annex changed, ANYONECANPAY", True, *single(0x01, 65))
both("312 annex is the single byte 0x50", True, *single(0x01, 65), extra=(1,))
both("313 other outputs being spent", True, *single(0x01, 65))

print("the reuse pair proposed in FND-371108: four checks of one 0x02 signature")
for pad, want in ((308, True), (307, False)):
    res = []
    for charging in (False, True):
        b = witness_size([pad, 132, 67, 8, 1]) - 4 * cost(2, 132)
        res.append(b >= 0)          # no empty signature, so charging changes nothing
    need(res == [want, want], "reuse pair")
    print(f"  padding {pad} bytes: budget {b:>3}  text={res[0]!s:<5} charging={res[1]!s:<5}")

print("1-of-n OP_CHECKSIGADD leaves at depth 0, unused signatures empty")
for t in (0x01, 0x02, 0x03):
    first = None
    for n in range(1, 21):
        a, b = multi(t, n, 1), multi(t, n, 1, charging=True)
        need(a[0], "the text accepts every 1-of-n")
        if not b[0] and first is None:
            first = (n, a[1])
            prev = multi(t, n - 1, 1, charging=True)[1]
    print(f"  0x{t:02x} {NAMES[t]:<20} text accepts n=1..20; charging first fails at n={first[0]}"
          f" (text has {first[1]} left; charging had {prev} left at n={first[0]-1})")

print("2-of-3 and 1-of-3 leaves of type 0x02, by tree depth")
for k, n in ((2, 3), (1, 3)):
    row = []
    for d in (0, 1, 2, 3):
        a, b = multi(2, n, k, d), multi(2, n, k, d, charging=True)
        need(a[0], "text accepts")
        row.append(f"depth {d}: {'ok' if b[0] else 'FAILS'}")
    print(f"  {k}-of-{n}: text ok at every depth; charging " + ", ".join(row))
print("ok")
