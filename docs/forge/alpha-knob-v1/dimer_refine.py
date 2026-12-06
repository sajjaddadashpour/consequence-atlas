"""Re-centred scans where the first fit landed at/outside the window edge."""
import json, numpy as np
import importlib.util, sys
src = open('dimer_scan.py').read().split('jobs = [')[0]; exec(src)
jobs = [('Au', 1e6, False, 2.77), ('Ag', 1e6, False, 2.65), ('Ag', C0*47/79, True, 2.39)]
res = [re(*j) for j in jobs]
json.dump(res, open('results_dimer_refine.json', 'w'), indent=1)
