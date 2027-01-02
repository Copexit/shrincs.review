"""Own model of FileStateStore persistence. `disk` is what survives power loss; `view` is what a running process sees.
A directory entry reaches `disk` only at a directory sync. Mirrors state.rs write/reserve/resume control flow."""
class Dir:
    def __init__(s, n): s.view = s.disk = n; s.lock = False
    def sync(s): s.disk = s.view
    def power_loss(s): s.view = s.disk; s.lock = False
class Fault(Exception): pass
def write(d, n, fault=None):
    if fault == "before-rename": raise Fault
    d.view = n
    if fault in ("dir-open/sync fails", "killed after rename"): raise Fault
    d.sync()
def resume(d, nxt, fault=None, fixed=False):
    if d.lock: return "Locked"
    d.lock = True
    st = max(d.view, nxt)
    if st != d.view: write(d, st, fault)      # a Fault leaves the lock in place, as forget(lock) / a killed process do
    elif fixed: d.sync()
    d.lock = False
    return st
def reserve(d):
    if d.lock: return "Locked"
    d.lock = True; c = d.view; write(d, c + 1); d.lock = False
    return c
used = set(range(5))                            # counters the other signer of this key has already used
for fixed in (False, True):
  for fault in ("before-rename", "dir-open/sync fails", "killed after rename"):
    for when in ("loss before reserve", "loss after reserve"):
        d = Dir(0)
        try: resume(d, 5, fault)
        except Fault: pass
        blocked = reserve(d)                    # must be Locked
        d.lock = False                          # operator removes the lock file, retries
        r = resume(d, 5, fixed=fixed); durable = d.disk
        pre = reserve(d) if when == "loss after reserve" else None
        d.power_loss(); c = reserve(d)
        print(f"fixed={fixed!s:5} first fault={fault:20} {when:20} blocked={blocked} retry=Ok(Next({r})) on-disk={durable} reserved-before-loss={pre} after-loss={c} REUSE={c in used}")
