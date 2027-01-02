# Usage: python decoders.py gen | run      (needs bip-0350.mediawiki, git blob 499b0d31..., in the current directory)
#   gen  writes corpus.txt (hex, one string per line); pass it through node.cpp to get node.txt
#   run  checks ten decoders on the 44 published vectors, on corpus.txt and, if present, against node.txt
# The checksum functions and the address function decode() are executed from the BIP text. The splitting into prefix and
# data, convertbits and the ten variants are written here. sub() is subtraction on natural numbers: 3 - 5 = 0.
import html, itertools, os, re, sys
from enum import Enum
t = open('bip-0350.mediawiki', encoding='utf-8').read()
pre = [html.unescape(p) for p in re.findall(r'<pre>\n(.*?)</pre>', t, re.S)]
ns = {'Enum': Enum}
exec(next(p for p in pre if 'def bech32m_polymod' in p), ns)
ns['bech32_polymod'], ns['bech32_hrp_expand'] = ns['bech32m_polymod'], ns['bech32m_hrp_expand']
exec(next(p for p in pre if 'def bech32_bech32m_verify' in p), ns)
polymod, expand, create, M = ns['bech32m_polymod'], ns['bech32m_hrp_expand'], ns['bech32m_create_checksum'], ns['BECH32M_CONST']
spec_of, E = ns['bech32_bech32m_verify_checksum'], ns['Encoding']
CS = 'qpzry9x8gf2tvdw0s3jn54khce6mua7l'

def convertbits(data, a, b, pad):
    acc = bits = 0; out = []
    for v in data:
        acc = (acc << a) | v; bits += a
        while bits >= b: bits -= b; out.append((acc >> bits) & ((1 << b) - 1))
    return None if bits >= a or (acc & ((1 << bits) - 1)) else out
ns['convertbits'] = convertbits
addr_src = next(p for p in pre if 'def decode(hrp, addr)' in p)

def sub(a, b): return a - b if a > b else 0

def decoder(find='last', absent='reject', hrp=True, length='add'):
    def d(s):
        if any(ord(c) < 33 or ord(c) > 126 for c in s) or (s.lower() != s and s.upper() != s): return (None,) * 3
        s = s.lower(); n = len(s); p = s.rfind('1') if find == 'last' else s.find('1')
        if n > 90 or (p < 0 and absent == 'reject'): return (None,) * 3
        p = max(p, 0)                                  # natural numbers have no -1
        bad = {'add': p + 7 > n, 'sub': p > sub(n, 7), 'sub2': not sub(sub(n, p), 7) >= 0, 'short': p + 6 > n, None: False}
        if (hrp and p < 1) or bad[length]: return (None,) * 3
        h, tail = s[:p], s[p + 1:]
        if any(c not in CS for c in tail): return (None,) * 3
        v = [CS.index(c) for c in tail]; spec = spec_of(h, v)
        return (h, v[:sub(len(v), 6)], spec) if spec else (None,) * 3
    return d

D = [('pos >= 1 and pos + 7 <= len (correct)', decoder()),
     ('pos <= len - 7, with pos >= 1', decoder(length='sub')),
     ('pos <= len - 7, without pos >= 1', decoder(length='sub', hrp=False)),
     ('len - pos - 7 >= 0 (never fails)', decoder(length='sub2')),
     ('no length check', decoder(length=None)),
     ('pos + 6 <= len', decoder(length='short')),
     ('no pos >= 1 check', decoder(hrp=False)),
     ('no separator read as 0, with pos >= 1', decoder(absent='zero')),
     ('no separator read as 0, without pos >= 1', decoder(absent='zero', hrp=False)),
     ('first separator instead of last', decoder(find='first'))]
ref = D[0][1]

def rows(a, b):
    i = t.index(a); r = []
    for m in re.finditer(r'^\* (?:0x([0-9A-F]{2}) \+ )?<tt>(.*?)</tt>(?:: <tt>([0-9a-f]+)</tt>)?', t[i:t.index(b, i)], re.M):
        r.append(((chr(int(m[1], 16)) if m[1] else '') + html.unescape(m[2]), m[3]))
    return r
VALID = rows('The following strings are valid Bech32m', 'No string can be')
INVALID = rows('The following string are not valid', '===Test vectors for v0-v16')
AVALID = rows('The following list gives valid segwit', 'The following list gives invalid')
AINVALID = rows('The following list gives invalid segwit', '==Appendix')

def address(d, s):                                     # the BIP's decode(), for both address prefixes
    ns['bech32_decode'] = d; exec(addr_src, ns)
    for h in ('bc', 'tb'):
        v, prog = ns['decode'](h, s)
        if v is not None: return bytes([v + 0x50 if v else 0, len(prog)] + prog).hex()

def vectors(d):
    w = [s for s, _ in VALID if d(s)[2] != E.BECH32M] + [s for s, _ in INVALID if d(s)[2] == E.BECH32M]
    for s, script in AVALID + AINVALID:
        try: ok = address(d, s) == script
        except Exception: ok = False
        if not ok: w.append(s)
    return w

def tail(h, k):                                        # the k symbols, if any, that the checksum accepts after prefix h
    x = polymod(expand(h) + [0] * k) ^ M
    return [(x >> 5 * (k - 1 - i)) & 31 for i in range(k)] if x < 32 ** k else None
text = lambda h, v: h + '1' + ''.join(CS[i] for i in v)
AL = [chr(c) for c in range(33, 127) if not 65 <= c <= 90]
H = [''.join(x) for r in (1, 2, 3) for x in itertools.product(AL, repeat=r)]
OFF = set()
def switched(s):                                       # the correct decoder, with the checks named in OFF switched off
    none = (None,) * 3; low = s.lower(); p = low.rfind('1'); n = len(s); h = s[:max(p, 0)] if 'case' in OFF else low[:max(p, 0)]
    for name, bad in (('range', any(ord(c) < 33 or ord(c) > 126 for c in s)), ('mixed', low != s and s.upper() != s), ('max90', n > 90),
                      ('separator', p < 0), ('prefix', p == 0), ('length', p + 7 > n)):
        if bad and name not in OFF: return none
    v = [CS.index(c) if c in CS else OFF & {-1, 31, 255} and max(OFF & {-1, 31, 255}) for c in low[p + 1:]]
    if set() in v or (v and any(x is False for x in v)): return none
    spec = spec_of(h, v)
    return (h, v[:-6], spec) if spec else none

def isolation():
    for s, _ in INVALID:
        r = []
        for o in ('range', 'max90', 'separator', 'prefix', 'length', 'case', -1, 31, 255):
            OFF.clear(); OFF.add(o)
            if switched(s)[2] == E.BECH32M: r.append(o)
        print('  %-24s accepted without: %s' % (ascii(s)[1:-1][:24], r or 'nothing'))
    OFF.clear()
    edits = [('if hrpgot != hrp', 'if hrpgot is None'), ('len(decoded) < 2 or ', ''), (' or len(decoded) > 40', ''), ('if data[0] > 16', 'if False'),
             ('if data[0] == 0 and len(decoded) != 20 and len(decoded) != 32', 'if False'),
             ('if data[0] == 0 and spec != Encoding.BECH32 or data[0] != 0 and spec != Encoding.BECH32M', 'if False')]
    for s, _ in AINVALID:
        r = []
        for a, b in edits:
            assert a in addr_src; ns['bech32_decode'] = switched; exec(addr_src.replace(a, b), ns)
            try: ok = any(ns['decode'](h, s)[0] is not None for h in ('bc', 'tb'))
            except IndexError: ok = True               # empty data reaches data[0]
            if ok: r.append(a.strip())
        for o in ('mixed', -1, 31, 255):
            OFF.clear(); OFF.add(o)
            if address(switched, s): r.append(o)
        OFF.clear()
        def loose(d, a, b, pad):
            acc = bits = 0; out = []
            for v in d:
                acc = (acc << a) | v; bits += a
                while bits >= b: bits -= b; out.append((acc >> bits) & 255)
            return out
        ns['convertbits'] = loose
        if address(switched, s): r.append('padding')
        ns['convertbits'] = convertbits
        print('  %-24s accepted without: %s' % (s[:24], r or 'nothing'))
    for s, want in (('li1dgmt3', 1), ('in1muywd', M)):
        h, d = s.split('1'); print('%s: checksum value %#x, needed %#x' % (s, polymod(expand(h) + [CS.index(c) for c in d]), want))

if sys.argv[1] == 'gen':
    S = {s for s, _ in VALID + INVALID + AVALID + AINVALID}; n = [0] * 6; ex = {k: [] for k in range(6)}
    for h in H:
        for k in range(6):
            v = tail(h, k)
            if v is not None:
                n[k] += 1; S.add(text(h, v))
                if h.isalpha() and len(ex[k]) < 4: ex[k].append(text(h, v))
    for h in H[:len(AL) + len(AL) ** 2]:               # complete strings and copies cut by 1 to 7 characters
        for data in ([], [2]):
            s = text(h, data + create(h, data)); S.add(s); S.update(s[:-c] for c in range(1, 8))
    for r in range(3):                                 # empty prefix
        for data in itertools.product(range(32), repeat=r):
            y = text('', list(data) + create('', list(data))); S.add(y); S.add(y[1:])
    open('corpus.txt', 'w', newline='\n').write(''.join(x.encode('latin-1').hex() + '\n' for x in sorted(S)))
    print('prefixes of 1 to 3 characters:', len(H)); print('prefixes with an accepted tail of 0..5 symbols:', n); print('examples', ex)
    print('address prefixes with one:', [h for h in ('bc', 'tb', 'bcrt') if any(tail(h, k) is not None for k in range(6))], '; strings', len(S))
else:
    print('vectors: %d valid + %d invalid strings, %d valid + %d invalid addresses' % (len(VALID), len(INVALID), len(AVALID), len(AINVALID)))
    C = [bytes.fromhex(l).decode('latin-1') for l in open('corpus.txt').read().split('\n')[:-1]]; R = [ref(s) for s in C]
    if os.path.exists('node.txt'):
        N = open('node.txt').read().split('\n')[:-1]; assert len(N) == len(C)
        f = lambda r: '0 - 0' if r[2] is None else '%d %s %d' % (r[2].value, r[0].encode().hex(), len(r[1]))
        print('correct decoder and the node differ on %d of %d strings' % (sum(f(r) != x for r, x in zip(R, N)), len(C)))
    for name, d in D:
        w = vectors(d); c = [s for s, r in zip(C, R) if d(s) != r]
        print('%-42s wrong on %d of 44 vectors, %5d of corpus %s' % (name, len(w), len(c), w[:3]))
    print('each invalid vector, with single checks switched off:'); isolation()
