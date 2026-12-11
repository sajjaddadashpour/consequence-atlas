#!/usr/bin/env python3
"""Locked consistency checks for arXiv:2612.15890v1 (Gaia DR4 NS triage).
LOCK commit 7d29057, before this script."""
import math
import re
from pathlib import Path

paper = Path(__file__).with_name("paper-2612.15890.txt").read_text(errors="replace")

def has(pattern):
    return re.search(pattern, paper) is not None

# Quoted integers (IMPORTED). Confirm the strings exist in the extracted text.
quotes = {
    "cut7_3644": r"Period\s+3644",
    "low_3162": r"M2 < 0\.9 M\S*\s+3162",
    "high_482": r"M2 \S+ 0\.9 M\S*\s+482",
    "fig4_3161": r"3161 sources",
    "rv_1498": r"1498 have one",
    "rv_1194": r"1194 of the 3162",
    "rv_304": r"304 of the 482",
    "ref_38": r"38 have a DR4 result",
}
print("QUOTE PRESENCE")
for k, pat in quotes.items():
    print(f"  {k}: {has(pat)}")

cut7 = 3644
low = 3162
high = 482
fig4_low = 3161
rv_total = 1498
rv_low = 1194
rv_high = 304
ns_dr3 = 21
bh_dr4_ref = 26
ref_total_quoted_components = ns_dr3 + bh_dr4_ref
ref_with_dr4 = 38
about_300 = 300
abstract_about_3200 = 3200
abstract_about_500 = 500

print("\nP1 cut7 == low+high:", cut7, low + high, "PASS" if cut7 == low + high else "FAIL")
print("P2 fig2 caption uses 3644 (see quote cut7 / fig caption):", "3644 class-III" in paper or "3644 class-III sources" in paper)
# fig 2 caption check
print("  caption snippet present:", has(r"3644 class-III sources"))

print("P3 fig4 low", fig4_low, "table low", low, "diff", low - fig4_low,
      "PASS" if fig4_low == low else "FAIL (off by %d)" % (low - fig4_low))

print("P4 rv", rv_low + rv_high, "quoted", rv_total, "PASS" if rv_low + rv_high == rv_total else "FAIL")

print("P5 reference 21+26 =", ref_total_quoted_components, "with DR4", ref_with_dr4,
      "PASS" if ref_total_quoted_components == 47 and ref_with_dr4 <= 47 else "FAIL")

rel_3200 = abs(low - abstract_about_3200) / abstract_about_3200
rel_500 = abs(high - abstract_about_500) / abstract_about_500
print(f"P6 abstract more-than-3600 vs 3644: {'PASS' if cut7 > 3600 else 'FAIL'}")
print(f"   |3162-3200|/3200 = {rel_3200:.4f}  (<0.02 {'PASS' if rel_3200 < 0.02 else 'FAIL'})")
print(f"   |482-500|/500 = {rel_500:.4f}  (<0.05 {'PASS' if rel_500 < 0.05 else 'FAIL'})")

ratio = about_300 / ns_dr3
print(f"P7 300/21 = {ratio:.4f}  in [5,20] {'PASS' if 5 <= ratio <= 20 else 'FAIL'}")

nbh = 8
w_bh = math.log(17 / 7)
w_gap = math.log(7 / 2.5)
exp_log = nbh * w_gap / w_bh
p0_log = math.exp(-exp_log)
print(f"P8 log-flat expected = {exp_log:.6f}  in [8.5,10.0] {'PASS' if 8.5 <= exp_log <= 10.0 else 'FAIL'}")
print(f"   Poisson P(0) = {p0_log:.6e}  < 1e-3 {'PASS' if p0_log < 1e-3 else 'FAIL'}")
few_ok = exp_log <= 5
pct_ok = p0_log <= 0.05
print(f"   paper 'expect a few' (<=5) reproduced: {few_ok}")
print(f"   paper 'at most a few percent' (<=5%) reproduced: {pct_ok}")
print(f"   P8 wording verdict: {'SURVIVED' if (few_ok and pct_ok) else 'KILLED as worded'}")

exp_lin = nbh * (7.0 - 2.5) / (17 - 7)
p0_lin = math.exp(-exp_lin)
print(f"P9 linear-in-mass expected = {exp_lin:.6f}  in [3.0,4.2] {'PASS' if 3.0 <= exp_lin <= 4.2 else 'FAIL'}")
print(f"   Poisson P(0) = {p0_lin:.6f}  in [0.015,0.05] {'PASS' if 0.015 <= p0_lin <= 0.05 else 'FAIL'}")
