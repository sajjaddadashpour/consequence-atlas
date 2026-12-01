"""archive-depth v2: sourced birth intervals for the Habsburg arm (LOCK v2 §2).
Sources of birth data, in order: life_windows.csv (frozen v1 file; uncertain years widened +-2 y, the v1 R4
convention), then births_supplement.csv (Historian, 2026-11-28), then the two scholarly RANGES below, which are
NOT in births_supplement.csv (blank cells there) and are hard-coded here from births_supplement_notes.md
(sha256 abfca742...1433), with their sources. Nothing here is read from the pedigree's parent columns."""
import csv, hashlib

HD = '/workspace/historian/habsburg-pedigree/'
FROZEN_V2 = {
    'births_supplement.csv': '1d0bddecc0a84af9af238539a7d0aba33b1dd527292b0cdbff247c545ae7f96c',
    'births_supplement_notes.md': 'abfca742638183551ff367e0b99fe637cb0b8aca4b72175f1f3f1542938d1433',
    'life_windows.csv': '90cb12b9d11cf9b8bbf8a6804b2712707341155c8e53ccd3d9f2c7cba1d3dbd1',
    'life_days.csv': '88509b91122e91a366f76dfe409b6544986f570c44c75fdc9f4ea68f85e9ad32',
    'check_constraints.py': 'f8126b2c8d8cd3bf69738cf02d80173de5afbf1a01fe97ff22220e4c1686ad37',
    'pedigree.csv': 'ce7d794b4cfe42e7d6dc3f6e65e8a158e7aba2a640e73e15c0ca0c4f0b5e66b3',
    'parent_links.csv': 'e587ba5ede678531c502cbac22ad37e786cc2f82eedfff088e519f698b8df86c',
}
# IMPORTED (Historian, births_supplement_notes.md): scholarly ranges, entered as closed year intervals.
RANGES = {
    'elisabeth_habsburg': (1436, 1437, 'Polski slownik biograficzny vol. 6 (Krakow 1948), IPSB heading '
                           '"Elzbieta Rakuszanka (Habsburska), 1436/1437-1505-08-30"; signed article not read'),
    'cymburgis_masovia': (1394, 1397, 'K. Piotrowicz, "Cymbarka", Polski slownik biograficzny vol. 4 (Krakow 1938): '
                          '"ur. sie w czasie miedzy r. 1394 a 1397"'),
}
# IMPORTED: contested years (primary = value entered in births_supplement.csv; alt = the other source)
CONTESTED = {'john_ii_aragon': (1398, 1397),   # RAH 29 June 1398 vs Britannica 1911 29 June 1397
             'charles_i_baden': (1425, 1427)}  # NDB "* 1425 (?)" vs Deutsche Biographie index "1427 or 1425"
EXPECTED_UNCERTAIN_DATED = {'anne_of_foix', 'juana_enriquez', 'eleanor_aragon_portugal', 'john_constable_portugal',
                            'isabella_barcelos', 'katharina_austria_baden', 'ernst_austria'}
EXPECTED_BLANK = {'afonso_barcelos'}


def sha(fn):
    return hashlib.sha256(open(HD + fn, 'rb').read()).hexdigest()


def check():
    bad = {f: sha(f) for f, h in FROZEN_V2.items() if sha(f) != h}
    assert not bad, bad
    return True


def yri(v):
    v = (v or '').strip()
    try: return int(v)
    except ValueError: return None


class Births:
    """mode keys: supp (bool), ranges (bool), contested ('primary'|'alt'), unc ('asis'|'blank'|'widen')."""
    DEFAULT = dict(supp=True, ranges=True, contested='primary', unc='asis')

    def __init__(self, **mode):
        check()
        self.mode = dict(self.DEFAULT, **mode)
        self.lw = {r['person_id']: r for r in csv.DictReader(open(HD + 'life_windows.csv', encoding='utf-8'))}
        self.supp = {r['person_id']: r for r in csv.DictReader(open(HD + 'births_supplement.csv', encoding='utf-8'))}
        unc = {p for p, r in self.supp.items() if r['birth_date'].strip() and r['flag'].strip().startswith('uncertain')}
        assert unc == EXPECTED_UNCERTAIN_DATED, unc
        blank = {p for p, r in self.supp.items() if not r['birth_date'].strip()}
        assert blank == EXPECTED_BLANK | set(RANGES), blank
        for p, (a, b) in CONTESTED.items():
            assert int(self.supp[p]['birth_date'][:4]) == a and self.supp[p]['flag'].startswith('contested')
        notes = open(HD + 'births_supplement_notes.md', encoding='utf-8').read()
        assert '1436/1437' in notes and 'r. 1394 a 1397' in notes

    def interval(self, pid):
        m = self.mode; r = self.lw.get(pid, {})
        y = yri(r.get('birth_year'))
        if y is not None:
            return (y - 2, y + 2) if (r.get('birth_uncertain') or '').strip().lower() == 'yes' else (y, y)
        if not m['supp']: return None
        s = self.supp.get(pid)
        if s is not None and s['birth_date'].strip():
            y = int(s['birth_date'][:4])
            if pid in CONTESTED and m['contested'] == 'alt': y = CONTESTED[pid][1]
            if s['flag'].strip().startswith('uncertain'):
                if m['unc'] == 'blank': return None
                if m['unc'] == 'widen': return (y - 2, y + 2)
            return (y, y)
        if pid in RANGES and m['ranges']: return RANGES[pid][:2]
        return None


def gap_excluded(child_iv, cand_iv, N):
    """DERIVED conservative time-order rule: exclude iff for EVERY birth year consistent with both intervals the
    year difference child - candidate is < N (year difference >= true age, so this never cuts a parent whose true
    age at the birth was >= N). Blank (None) on either side never excludes (R1)."""
    if child_iv is None or cand_iv is None: return False
    return child_iv[1] - cand_iv[0] < N
