"""Which trees does the depth test of the BIP 360 Python reference cover?

Usage: python -I depth_sides.py p2mr.py p2mr_construction.json p2mr_pqc_construction.json bip-waystone.md
All four files come from the pinned commits. The script needs no network and writes nothing.
"""
import contextlib, hashlib, io, json, random, re, sys

P2MR, CONS, PQC, WAY = sys.argv[1:5]
blob = lambda p: (lambda b: hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest())(open(p, "rb").read())
for p in (P2MR, CONS, PQC, WAY):
    print("blob", blob(p), p)

src = open(P2MR, encoding="utf-8").read()
LEFT = "left = compute_merkle_root(tree[0], depth + 1)"
RIGHT = "right = compute_merkle_root(tree[1], depth + 1)"
assert src.count(LEFT) == src.count(RIGHT) == 1
VERSIONS = {
    "pinned file": src,
    "right child keeps its parent's depth": src.replace(RIGHT, "right = compute_merkle_root(tree[1], depth)"),
    "right child restarts at depth 1": src.replace(RIGHT, "right = compute_merkle_root(tree[1], 1)"),
    "left child keeps its parent's depth": src.replace(LEFT, "left = compute_merkle_root(tree[0], depth)"),
    "left child restarts at depth 1": src.replace(LEFT, "left = compute_merkle_root(tree[0], 1)"),
}

def load(text):
    ns = {"__name__": "reference"}
    exec(compile(text, "p2mr.py", "exec"), ns)
    return ns

def shipped_tests(ns):
    """The two vector files and negative_structure_tests(), as BIP360_tests() runs them."""
    passed = total = 0
    with contextlib.redirect_stdout(io.StringIO()):
        for f in (CONS, PQC):
            for i, v in enumerate(json.load(open(f, encoding="utf-8"))["test_vectors"]):
                passed += ns["run_single_test"](v, i + 1); total += 1
        try:
            ns["negative_structure_tests"](); neg = "pass"
        except SystemExit as e:
            neg = str(e)
    return passed, total, neg

A, B = {"leafVersion": 0xC0, "script": "51"}, {"leafVersion": 0xC0, "script": "52"}
def chain(sides):
    """sides[0] is the step at the root; 'L' puts the long branch on the left."""
    t = A
    for s in reversed(sides):
        t = [t, B] if s == "L" else [B, t]
    return t

def accepts(f, *a):
    try:
        f(*a); return True
    except ValueError:
        return False

rnd = random.Random(1)
def shapes(n):
    yield "all left", "L" * n
    yield "all right", "R" * n
    yield "alternating", ("LR" * n)[:n]
    yield "right at the root, then left", "R" + "L" * (n - 1)
    yield "left, then right at the last branch", "L" * (n - 1) + "R"
    for i in range(1000):
        yield "random", "".join(rnd.choice("LR") for _ in range(n))

print("\nShipped tests and which depths are accepted")
for name, text in VERSIONS.items():
    ns = load(text); root = ns["compute_merkle_root"]
    p, t, neg = shipped_tests(ns)
    print(f"- {name}: vectors {p}/{t}, negative tests: {neg}")
    for n in (128, 129, 140):
        got = {}
        for label, s in shapes(n):
            a, b = got.get(label, (0, 0)); got[label] = (a + accepts(root, chain(s)), b + 1)
        print(f"    depth {n}:", ", ".join(f"{k} {a}/{b}" for k, (a, b) in got.items()))

def added_test(ns):
    """The missing case: the same two checks with the long branch on the right."""
    root, cb = ns["compute_merkle_root"], ns["compute_control_block"]
    return accepts(root, chain("R" * 128)) and not accepts(root, chain("R" * 129)) \
        and len(cb((1 << 128) - 1, chain("R" * 128))) == 4097 and not accepts(cb, (1 << 129) - 1, chain("R" * 129))

print("\nAdded right-hand test")
for name, text in VERSIONS.items():
    print(f"- {name}:", "pass" if added_test(load(text)) else "FAIL")

print("\nResult of a wrong version for a 129-deep right-hand chain")
ns = load(VERSIONS["right child keeps its parent's depth"]); t = chain("R" * 129)
r = ns["compute_merkle_root"](t); addr = ns["encode"]("bc", 2, list(r))
print("  root", r.hex()); print("  address", addr)
print("  control block of the shallow leaf:", len(ns["compute_control_block"](0, t)), "bytes")
try:
    ns["compute_control_block"]((1 << 129) - 1, t)
except ValueError as e:
    print("  control block of the deepest leaf:", e)

print("\nWaystone helpers, code blocks as printed in bip-waystone.md")
way = {"hashlib": hashlib}
def ser_script(s):  # not defined in the text; BIP 341: compact size, then the script
    assert len(s) < 253
    return bytes([len(s)]) + s
way["ser_script"] = ser_script
for block in re.findall(r"```python\n(.*?)```", open(WAY, encoding="utf-8").read(), re.S):
    exec(block, way)
def wchain(sides):
    t = (0xC2, b"\x51")
    for s in reversed(sides):
        t = [t, (0xC2, b"\x52")] if s == "L" else [(0xC2, b"\x52"), t]
    return t
for n in (128, 129):
    for side in "LR":
        t = wchain(side * n); deepest = 0 if side == "L" else n
        print(f"  depth {n} side {side}: p2mr_output_script", "accepts" if accepts(way["p2mr_output_script"], t) else "rejects",
              "| p2mr_sign_script control block", len(way["p2mr_sign_script"](t, deepest, [])[-1]), "bytes")
