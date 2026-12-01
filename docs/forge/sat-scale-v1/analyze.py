"""Locked analysis. usage: analyze.py <outdir> [--sizes 50,100,...]. Writes <outdir>/analysis.json and analysis.md"""
import sys, json, numpy as np
from scipy import stats
from config import *

def q3(x):
    x = np.asarray(x, float); return float(np.median(x)), float(np.percentile(x, 25)), float(np.percentile(x, 75))

def aic(rss, N, k=3):
    return N * np.log(max(rss, 1e-12) / N) + 2 * k

def ols(x, y):
    A = np.vstack([np.ones_like(x), x]).T; b, *_ = np.linalg.lstsq(A, y, rcond=None); r = y - A @ b
    return b, float(r @ r)

def fit_decide(ns, meds):
    """ns, meds arrays (len>=5). Exponential: ln(c)=a+b n ; polynomial: ln(c)=a+b ln n. Returns dict."""
    ns = np.asarray(ns, float); y = np.log(np.maximum(np.asarray(meds, float), 1.0)); N = len(ns)
    bE, rE = ols(ns, y); bP, rP = ols(np.log(ns), y)
    d = aic(rP, N) - aic(rE, N)  # >0 favours exponential
    bE4, _ = ols(ns[:-1], y[:-1]); bP4, _ = ols(np.log(ns[:-1]), y[:-1])
    resE = float(y[-1] - (bE4[0] + bE4[1] * ns[-1])); resP = float(y[-1] - (bP4[0] + bP4[1] * np.log(ns[-1])))
    if d > DAIC and abs(resE) < abs(resP): v = "EXPONENTIAL"
    elif d < -DAIC and abs(resP) < abs(resE): v = "POLYNOMIAL"
    else: v = "INCONCLUSIVE"
    return dict(delta_aic_P_minus_E=float(d), heldout_resid_E=resE, heldout_resid_P=resP, verdict=v,
                exp_rate_per_var=float(bE[1]), exp_doubling_vars=float(np.log(2) / bE[1]) if bE[1] > 0 else None,
                poly_exponent=float(bP[1]), rss_E=rE, rss_P=rP)

def load(outdir, sizes):
    R = {}
    for n in sizes:
        R[n] = [json.loads(l) for l in open(f"{outdir}/results_n{n}.jsonl")]
        R[n].sort(key=lambda r: r["i"])
    return R

def cost(rec, kind):  # annealing steps / CDCL conflicts; failure = cap value
    if kind == "ann": return rec["steps"] if rec["ann_solved"] else STEP_CAP
    return rec["conflicts"] if rec["cdcl_status"] == "SAT" else CDCL_CAP
def failed(rec, kind): return (not rec["ann_solved"]) if kind == "ann" else rec["cdcl_status"] != "SAT"

def main(outdir, sizes):
    R = load(outdir, sizes); out = {"sizes": sizes}; md = []
    insts = {n: json.load(open(f"{outdir}/instances_n{n}.json"))["summary"] for n in sizes}
    out["filter"] = insts
    md.append("### Instance filter (Cadical153, 300 s wall cap)\n\n| n | candidates | SAT | UNSAT | UNDECIDED (dropped) | selected |\n|---|---|---|---|---|---|")
    for n in sizes:
        s = insts[n]; md.append(f"| {n} | {s['candidates_up_to_last_selected']} | {s['SAT']} | {s['UNSAT']} | {s['UNDEC']} | {s['selected']} |")
    # ---- scaling tables
    fits = {}
    for fam in ["hard", "planted"]:
        for kind, nm, unit in [("ann", "annealing (FMS)", "steps"), ("cdcl", "CDCL (Minisat22)", "conflicts")]:
            rows = []; meds = []; ok = True
            for n in sizes:
                cs = [cost(r[fam], kind) for r in R[n]]; fl = sum(failed(r[fam], kind) for r in R[n])
                m, a, b = q3(cs); assert a <= m <= b, "median outside IQR"
                secs = [r[fam]["ann_secs" if kind == "ann" else "cdcl_secs"] for r in R[n]]
                ms = q3(secs)
                capv = STEP_CAP if kind == "ann" else CDCL_CAP
                rows.append(dict(n=n, N=len(cs), median=m, q1=a, q3=b, fail=fl, censored_median=bool(m >= capv), median_secs=ms[0]))
                meds.append(m)
            f = fit_decide(sizes, meds); f["any_median_censored"] = any(r["censored_median"] for r in rows)
            # bootstrap over instances (supplementary)
            rng = np.random.default_rng(12345); cnt = {"EXPONENTIAL": 0, "POLYNOMIAL": 0, "INCONCLUSIVE": 0}
            for _ in range(1000):
                mm = [np.median(rng.choice([cost(r[fam], kind) for r in R[n]], size=len(R[n]))) for n in sizes]
                cnt[fit_decide(sizes, mm)["verdict"]] += 1
            f["bootstrap_verdict_counts_of_1000"] = cnt
            fits[f"{fam}/{kind}"] = dict(rows=rows, fit=f)
            md.append(f"\n### {fam} set, {nm}: {unit}\n\n| n | N | median | IQR (q1–q3) | failures (cap hit) | median wall s |\n|---|---|---|---|---|---|")
            for r in rows: md.append(f"| {r['n']} | {r['N']} | {r['median']:.4g}{'*' if r['censored_median'] else ''} | {r['q1']:.4g} – {r['q3']:.4g} | {r['fail']}/{r['N']} | {r['median_secs']:.3g} |")
            md.append(f"\nFit: ΔAIC(P−E) = {f['delta_aic_P_minus_E']:.2f}; held-out residual at n={sizes[-1]} (ln units): E {f['heldout_resid_E']:+.3f}, P {f['heldout_resid_P']:+.3f}; **verdict: {f['verdict']}**; "
                      f"exp rate {f['exp_rate_per_var']:.4f}/var (cost doubles every {f['exp_doubling_vars'] if f['exp_doubling_vars'] is None else round(f['exp_doubling_vars'],1)} vars), poly exponent {f['poly_exponent']:.2f}; bootstrap {cnt}"
                      + ("; NOTE a median is censored at the cap (*)" if f["any_median_censored"] else ""))
    out["scaling"] = fits
    # ---- P1,P2,P3
    v = {}
    v["P1"] = {"EXPONENTIAL": "SURVIVED", "POLYNOMIAL": "KILLED", "INCONCLUSIVE": "INCONCLUSIVE"}[fits["hard/ann"]["fit"]["verdict"]]
    v["P2"] = {"EXPONENTIAL": "SURVIVED", "POLYNOMIAL": "KILLED", "INCONCLUSIVE": "INCONCLUSIVE"}[fits["hard/cdcl"]["fit"]["verdict"]]
    pf = fits["planted/ann"]; hf = fits["hard/ann"]
    maxfail = max(r["fail"] / r["N"] for r in pf["rows"]); ratio = hf["rows"][-1]["median"] / max(pf["rows"][-1]["median"], 1)
    pv = pf["fit"]["verdict"]
    if pv == "EXPONENTIAL": v["P3"] = "KILLED"
    elif pv == "POLYNOMIAL" and maxfail <= 0.05 and ratio >= 10: v["P3"] = "SURVIVED"
    elif pv == "POLYNOMIAL": v["P3"] = "MIXED"
    else: v["P3"] = "INCONCLUSIVE"
    out["P3_detail"] = dict(planted_fit=pv, max_fail_share=maxfail, median_ratio_hard_over_planted_at_top=ratio,
                            exp_rate_ratio_planted_over_hard=pf["fit"]["exp_rate_per_var"] / hf["fit"]["exp_rate_per_var"] if hf["fit"]["exp_rate_per_var"] else None)
    # ---- revealed arm
    md.append("\n### Revealed-records arm (annealing steps; paired by instance; random-fix arm = same instance, same k variables, random values, resampled until CDCL-confirmed SAT)\n")
    md.append("| n | fraction | k | N true | paired N | median true | median random | share paired true<rand | Wilcoxon p (1-sided) | cell |\n|---|---|---|---|---|---|---|---|---|---|")
    cells = []
    for n in sizes:
        for f in FRACS:
            T = []; Q = []; Tc = []; Qc = []
            for r in R[n]:
                o = r["rev"][str(f)]
                if o["rand"] is not None:
                    T.append(o["true"]["steps"] if o["true"]["ann_solved"] else STEP_CAP); Q.append(o["rand"]["steps"] if o["rand"]["ann_solved"] else STEP_CAP)
                    Tc.append(min(o["true"]["conflicts"], SCREEN_CAP)); Qc.append(min(o["rand"]["conflicts"], SCREEN_CAP))
            cells.append(dict(n=n, f=f, k=int(np.floor(f * n)), n_true=len(R[n]), paired=len(T), T=T, Q=Q, Tc=Tc, Qc=Qc))
    nev = sum(c["paired"] >= MIN_PAIRED for c in cells); alpha = ALPHA / max(nev, 1)
    for c in cells:
        T, Q = np.array(c["T"]), np.array(c["Q"])
        if c["paired"] >= MIN_PAIRED:
            try: p = float(stats.wilcoxon(T, Q, alternative="less").pvalue)
            except ValueError: p = 1.0  # all differences zero
            mt, mq = float(np.median(T)), float(np.median(Q))
            c.update(p=p, med_true=mt, med_rand=mq)
            c["verdict"] = "PASS" if (mt < mq and p < alpha) else ("NS" if mt < mq else "FAIL")
            sh = float(np.mean(T < Q))
            md.append(f"| {c['n']} | {c['f']} | {c['k']} | {c['n_true']} | {c['paired']} | {mt:.4g} | {mq:.4g} | {sh:.2f} | {p:.3g} | {c['verdict']} |")
        else:
            c["verdict"] = "UNAVAILABLE"
            md.append(f"| {c['n']} | {c['f']} | {c['k']} | {c['n_true']} | {c['paired']} | – | – | – | – | UNAVAILABLE (<{MIN_PAIRED} paired; control not constructible) |")
        # CDCL secondary
        if c["paired"] >= MIN_PAIRED:
            try: c["p_cdcl"] = float(stats.wilcoxon(c["Tc"], c["Qc"], alternative="less").pvalue)
            except ValueError: c["p_cdcl"] = 1.0
            c["med_true_cdcl"] = float(np.median(c["Tc"])); c["med_rand_cdcl"] = float(np.median(c["Qc"]))
        for kk in ("T", "Q", "Tc", "Qc"): c.pop(kk)
    vs = [c["verdict"] for c in cells if c["verdict"] != "UNAVAILABLE"]
    if not vs: v["P4"] = "INCONCLUSIVE"
    elif all(x == "PASS" for x in vs): v["P4"] = "SURVIVED" if len(vs) == len(cells) else "MIXED"   # cells without a control are untested
    elif not any(x == "PASS" for x in vs): v["P4"] = "KILLED"
    else: v["P4"] = "MIXED"
    out["P4_cells"] = cells; out["P4_alpha_bonferroni"] = alpha; out["P4_n_evaluable"] = nev
    md.append(f"\nBonferroni α = {ALPHA}/{max(nev,1)} = {alpha:.4g}. Evaluable cells {nev}/{len(cells)}.\n")
    # secondary CDCL P4 table
    md.append("Secondary (CDCL conflicts, both arms censored at the 20,000-conflict screening cap):\n\n| n | f | paired | median true | median random | p (1-sided) |\n|---|---|---|---|---|---|")
    for c in cells:
        if c["paired"] >= MIN_PAIRED: md.append(f"| {c['n']} | {c['f']} | {c['paired']} | {c['med_true_cdcl']:.4g} | {c['med_rand_cdcl']:.4g} | {c['p_cdcl']:.3g} |")
    # random-fix sat/unsat rows and densities
    md.append("\n### Random-fix draws: UNSAT share and resamples (per size, fraction; pooled over instances)\n\n| n | f | instances | instances with accepted SAT draw | total draws | trivially UNSAT (empty clause) | UNSAT (CDCL-proved) | undecided at 20k conflicts | UNSAT share of draws | mean draws per accepted instance |\n|---|---|---|---|---|---|---|---|---|---|")
    rc = []
    for n in sizes:
        for f in FRACS:
            os_ = [r["rev"][str(f)] for r in R[n]]
            dr = sum(o["rand_counts"]["draws"] for o in os_); tu = sum(o["rand_counts"]["trivial_unsat"] for o in os_)
            un = sum(o["rand_counts"]["unsat"] for o in os_); ud = sum(o["rand_counts"]["undec"] for o in os_)
            accn = [o["rand_counts"]["draws"] for o in os_ if o["rand"] is not None]
            row = dict(n=n, f=f, inst=len(os_), accepted=len(accn), draws=dr, trivial=tu, unsat=un, undec=ud, unsat_share=(tu + un) / dr if dr else None,
                       mean_draws_accepted=float(np.mean(accn)) if accn else None); rc.append(row)
            md.append(f"| {n} | {f} | {len(os_)} | {len(accn)} | {dr} | {tu} | {un} | {ud} | {row['unsat_share']:.3f} | {'–' if not accn else round(row['mean_draws_accepted'],1)} |")
    out["random_fix_counts"] = rc
    # densities
    md.append("\n### Densities left after fixing (mean over instances; per free variable; 3-clause density of the untouched instance is 4.27)\n\n| n | f | free vars | arm | mean 2-clause density | mean 3-clause density | mean 1-clause count |\n|---|---|---|---|---|---|---|")
    dens = []
    for n in sizes:
        for f in FRACS:
            for arm in ["true", "rand"]:
                ds = [r["rev"][str(f)][arm]["dens"] for r in R[n] if r["rev"][str(f)][arm] is not None]
                if ds:
                    row = dict(n=n, f=f, arm=arm, n_free=ds[0]["n_free"], d2=float(np.mean([d["d2"] for d in ds])), d3=float(np.mean([d["d3"] for d in ds])), n1=float(np.mean([d["n1"] for d in ds])), N=len(ds))
                    dens.append(row); md.append(f"| {n} | {f} | {row['n_free']} | {arm} (N={row['N']}) | {row['d2']:.3f} | {row['d3']:.3f} | {row['n1']:.2f} |")
    out["densities"] = dens
    # true-arm scaling at each f (context)
    md.append("\n### True-answer-fix arm: annealing median steps (all instances; context, not a decision)\n\n| n | f=0 (hard set) | f=0.1 | f=0.25 | f=0.5 |\n|---|---|---|---|---|")
    for n in sizes:
        row = [f"{np.median([cost(r['hard'],'ann') for r in R[n]]):.4g}"]
        for f in FRACS: row.append(f"{np.median([r['rev'][str(f)]['true']['steps'] for r in R[n]]):.4g}")
        md.append(f"| {n} | " + " | ".join(row) + " |")
    out["verdicts"] = v
    md.insert(0, "## Verdicts\n\n" + "\n".join(f"- {k}: **{x}**" for k, x in v.items()) + "\n")
    json.dump(out, open(f"{outdir}/analysis.json", "w"), indent=1, default=float)
    open(f"{outdir}/analysis.md", "w").write("\n".join(md) + "\n")
    print("\n".join(md))

if __name__ == "__main__":
    sizes = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else SIZES
    main(sys.argv[1], sizes)
