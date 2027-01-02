# Blanks one cell of the pinned test-vectors.csv per copy and runs the pinned reference.py and test-vectors-to-rocq.py on it.
# usage: python3 blank.py <dir with the pinned files>
import csv, hashlib, io, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
D = os.path.abspath(sys.argv[1]); R = D + '/reference.py'; G = D + '/spec/rocq/test-vectors-to-rocq.py'
blob = lambda p: hashlib.sha1(b'blob %d\0' % os.path.getsize(p) + open(p, 'rb').read()).hexdigest()
print('blobs', blob(R), blob(G), blob(D + '/test-vectors.csv'), blob(D + '/point-test-vectors.csv'))
rows = list(csv.reader(open(D + '/test-vectors.csv', newline='')))
def run(label, new, want=()):
    t = tempfile.mkdtemp()
    for f in (R, D + '/point-test-vectors.csv'): shutil.copy(f, t)
    with open(t + '/test-vectors.csv', 'w', newline='') as f: csv.writer(f).writerows(new)
    a = subprocess.run([sys.executable, t + '/reference.py'], capture_output=True, text=True)
    g = subprocess.run([sys.executable, G, t + '/test-vectors.csv', t + '/point-test-vectors.csv'], capture_output=True, text=True)
    c = lambda s: a.stdout.count(s)
    msg = '%-58s reference.py exit %d, rows %d, verification tests passed %d, invalid-key tests passed %d, failed %d | generator exit %d, lemmas %d, Verify lemmas %d' % (
        label, a.returncode, len(re.findall(r'^(?!Point).* test vector +#', a.stdout, re.M)), c('* Passed verification test'), c('* Passed invalid secret key test'), c('* Failed'),
        g.returncode, g.stdout.count('\nLemma '), len(re.findall(r'^Lemma vector_\d+_Verify ', g.stdout, re.M)))
    ex = ''
    for i in want: ex += '\n'.join(l for l in g.stdout.split('\n') if re.match(r'(Definition (sk|pk|sig)_%d |Lemma vector_%d_)' % (i, i), l))
    return msg + ('\n' + ex if ex else '')
def blank(idx, col): return [r[:col] + [''] + r[col + 1:] if n and int(r[0]) in idx else r for n, r in enumerate(rows)]
ver = [int(r[0]) for r in rows[1:] if r[1] == '' and r[2] != '']; neg = [int(r[0]) for r in rows[1:] if r[7] == 'FALSE' and r[2]]
print('rows', len(rows) - 1, 'without a secret key', ver[0], 'to', ver[-1], len(ver), 'expected FALSE', len(neg), 'all of them without a secret key', set(neg) <= set(ver))
jobs = [('pinned file', rows, ()), ('public key blank in row 67', blank({67}, 2), (67,)), ('public key blank in all %d rows without a secret key' % len(ver), blank(set(ver), 2), ()),
        ('public key blank in row 0, which has a secret key', blank({0}, 2), ()), ('signature blank in row 67', blank({67}, 6), ()), ('last row cut out', rows[:-1], ())]
with ThreadPoolExecutor(6) as ex:
    for m in ex.map(lambda j: run(*j), jobs): print(m)
