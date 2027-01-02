"""Which wrong xSHA256 length fields do the published secp521r1 vectors catch?

Usage (offline container): python -I length_field.py reference.py test-vectors.csv
"""
import csv, hashlib, sys
from multiprocessing import Pool

REF, VEC = sys.argv[1:3]
SRC = open(REF, encoding='utf-8').read().split('# The following code is only used to verify')[0].rstrip('#\n ')
ROWS = list(csv.reader(open(VEC, newline='')))[1:]
FIELD = 'prefix = int_to_bytes(len(msg), 4) + msg'
LIMIT = 'if len(msg) >= 2**32:'
OLD = {'pinned file': None, 'length left out': (FIELD, 'prefix = msg'),
       'length after the input': (FIELD, 'prefix = msg + int_to_bytes(len(msg), 4)')}
OLD.update({'length modulo 2^%d' % b: (FIELD, FIELD.replace('len(msg)', 'len(msg) %% 2**%d' % b)) for b in (8, 10, 11, 16, 24)})
OLD['inputs of 2^16 bytes or more refused'] = (LIMIT, LIMIT.replace('32', '16'))

def load(name):
    s = SRC
    if OLD[name]:
        assert s.count(OLD[name][0]) == 1
        s = s.replace(*OLD[name])
    ns = {'__name__': 'ref'}
    exec(compile(s, 'reference.py', 'exec'), ns)
    return ns

def sign(ns, r, msg):
    try:
        return ns['schnorr_sign'](msg, bytes.fromhex(r[1]), bytes.fromhex(r[4]))
    except ValueError:
        return None

def run(name):
    ns = load(name)
    missed = [r[0] for r in ROWS if r[3] == 'xSHA256' and sign(ns, r, bytes.fromhex(r[5])) != bytes.fromhex(r[6])]
    first = next(r for r in ROWS if r[3] == 'xSHA256')
    out = []
    for n in (65403, 65404):
        s = sign(ns, first, bytes(n))
        out.append('refused' if s is None else (hashlib.sha256(s).hexdigest()[:16], ns['schnorr_verify'](bytes(n), bytes.fromhex(first[2]), s)))
    return name, missed, out

if __name__ == '__main__':
    for f in (REF, VEC):
        d = open(f, 'rb').read()
        print(f.split('/')[-1], 'blob', hashlib.sha1(b'blob %d\0' % len(d) + d).hexdigest())
    x = [r for r in ROWS if r[3] == 'xSHA256']
    print('xSHA256 signing rows', len(x), '| longest input', 132 + max(len(r[5]) // 2 for r in x), 'bytes')
    with Pool() as p:
        res = p.map(run, OLD, chunksize=1)
    good = res[0][2]
    for name, missed, out in res:
        print('%-37s rows that fail: %2d of %d %s' % (name, len(missed), len(x), missed if 0 < len(missed) < len(x) else ''))
        for n, o, g in zip((65403, 65404), out, good):
            print('      %d zero bytes:' % n, o if o == 'refused' else 'signature hash %s, %s, verifies: %s' % (o[0], 'as specified' if o == g else 'DIFFERENT', o[1]))
