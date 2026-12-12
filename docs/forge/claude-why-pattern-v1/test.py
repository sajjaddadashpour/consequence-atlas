"""claude-why-pattern-v1: definitions are in LOCK.md (locked before this file was written)."""
import itertools
from collections import Counter
from pathlib import Path

import numpy as np
import yaml

REPO = Path(__file__).resolve().parents[3]
N_PERM = 20000


def load(folder):
    out = []
    for f in sorted((REPO / folder).glob("*.yaml")):
        d = yaml.safe_load(f.read_text(encoding="utf-8"))
        if isinstance(d, dict):
            out.append(d)
    return out


def refs_of(card):
    ids = []
    for side in ("a", "b"):
        part = card.get(side) or {}
        ids += [r for r in part.get("refs") or [] if isinstance(r, str)]
    ids += [r for r in card.get("depends_on") or [] if isinstance(r, str)]
    ids += [i.get("ref") for i in card.get("illustrates") or [] if isinstance(i, dict) and i.get("ref")]
    return ids


def main():
    questions = load("atlas/questions")
    crosslinks = load("atlas/crosslinks")
    by_set = {}
    for c in crosslinks:
        if isinstance(c.get("rival_set"), str):
            by_set.setdefault(c["rival_set"], []).append(c)
    qids = [q["id"] for q in questions]
    asks = [q["asks"] for q in questions]
    R = {}
    for q in qids:
        members = by_set.get(q, [])
        internal = {m["id"] for m in members}
        R[q] = {r for m in members for r in refs_of(m)} - internal
    n = len(qids)
    S = np.zeros((n, n), dtype=int)
    for i, j in itertools.combinations(range(n), 2):
        S[i, j] = S[j, i] = len(R[qids[i]] & R[qids[j]])
    pairs = list(itertools.combinations(range(n), 2))

    def stat(labels, kind):
        inside = [S[i, j] for i, j in pairs if labels[i] == kind and labels[j] == kind]
        other = [S[i, j] for i, j in pairs if not (labels[i] == kind and labels[j] == kind)]
        if not inside or not other:
            return float("nan")
        return float(np.mean(inside) - np.mean(other))

    rng = np.random.default_rng(seed=20261211)
    out = []
    p = out.append
    p(f"questions: {n}; asks counts: {dict(Counter(asks))}")
    p(f"reference-set sizes: min {min(len(v) for v in R.values())}, max {max(len(v) for v in R.values())}, "
      f"total pairs {len(pairs)}, pairs sharing anything {sum(1 for i, j in pairs if S[i, j] > 0)}")

    def perm_test(kind):
        t_obs = stat(asks, kind)
        lab = list(asks)
        ge = 0
        for _ in range(N_PERM):
            rng.shuffle(lab)
            if stat(lab, kind) >= t_obs:
                ge += 1
        return t_obs, (1 + ge) / (1 + N_PERM)

    t, pval = perm_test("why")
    p(f"\nLOCKED TEST asks=why: T = {t:.4f} (mean shared within why-pairs minus other pairs); one-sided p = {pval:.4f}")
    verdict = "why-questions share more evidence than chance (CONJECTURE: pattern, no mechanism)" if pval < 0.05 \
        else "no pattern beyond chance in this data"
    p(f"P1 verdict: {verdict}")

    p("\nEXPLORATORY (not used for any verdict): the same statistic for other kinds")
    for kind in sorted(set(asks) - {"why"}):
        if asks.count(kind) < 2:
            p(f"  {kind}: fewer than 2 questions, skipped")
            continue
        tk, pk = perm_test(kind)
        p(f"  {kind}: T = {tk:.4f}, p = {pk:.4f}")

    p("\nEXPLORATORY: ids shared by three or more questions (candidate cross-question links)")
    count = Counter(r for q in qids for r in R[q])
    shared = sorted(((c, r) for r, c in count.items() if c >= 3), reverse=True)
    for c, r in shared:
        holders = [q for q in qids if r in R[q]]
        p(f"  {c}x {r}: " + ", ".join(holders))
    if not shared:
        p("  none")
    p("\nEXPLORATORY: most connected question pairs")
    top = sorted(pairs, key=lambda ij: -S[ij])[:8]
    for i, j in top:
        if S[i, j]:
            p(f"  {S[i, j]} shared: {qids[i]} ({asks[i]}) <-> {qids[j]} ({asks[j]})")
    text = "\n".join(out)
    print(text)
    (Path(__file__).parent / "output.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
