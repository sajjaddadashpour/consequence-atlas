"""Real Habsburg loader (read-only): builds an Arch from archive-depth v2's Data2 (hash-checked) and Historian's frozen
files. Densities: headline (v2 N14 records), nosupp (v2 row: supplement + ranges unused), recdecay (v2 row: each sourced
birth survives with p = 2^-((2026-b)/521), RNG as v2)."""
import sys, hashlib, csv
V2 = '/workspace/physics/archive-depth-v2/'
V2_HASH = {'births.py': 'e7877d67ff12e88efbbc523f067b401bc30856abe2d4be3c659440c1b3bc6a48',
           'armhb2.py': '38962444080939d4dfe9df6a71ff629af4d14f9b811d947decc640bb8e79c76b'}
for _fn, _h in V2_HASH.items():
    assert hashlib.sha256(open(V2 + _fn, 'rb').read()).hexdigest() == _h, _fn
sys.path.insert(0, V2)
import armhb2 as A            # also hash-checks v1 armhb/armk/decay and imports them
import births as B
from archive import Arch

H = A.H
HD = B.HD
HIST_HASH = dict(B.FROZEN_V2); HIST_HASH['marriages.csv'] = None   # marriages.csv: v1 prefix hash below
MARR_PREFIX = '371bb268947b1914'
assert H.sha('marriages.csv').startswith(MARR_PREFIX)
DENS = {'headline': dict(), 'nosupp': dict(supp=False, ranges=False), 'recdecay': dict()}
_DATA = {}


def data(density):
    if density not in _DATA: _DATA[density] = A.Data2(**DENS[density])
    return _DATA[density]


def build_arch(D, lost=frozenset()):
    a = Arch()
    a.sex = {p: D.people[p]['sex'] for p in D.ids}
    a.binv = {p: (None if p in lost else D.binv.get(p)) for p in D.ids}
    a.dwin = {p: D.ywin(p, 'death_year') for p in D.ids}
    a.dayb = {p: (None if p in lost else D.dayinfo(p, 'birth')) for p in D.ids}
    a.dayd = {p: D.dayinfo(p, 'death') for p in D.ids}
    a.links = sorted((c, role, p) for c, d in D.par.items() for role, p in d.items())
    a.marr = [dict(id=r['marriage_id'], h=r['husband_id'], w=r['wife_id'], s=H.yri(r['marriage_year']), e=H.yri(r['end_year']))
              for r in D.marr]
    a.alive = set(D.ids)
    return a


def lost_for(density, D, seed):
    return A.lost_births(D, seed) if density == 'recdecay' else frozenset()
