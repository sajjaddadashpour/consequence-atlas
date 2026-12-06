# Forge record — alpha-knob v1 (Ag at α·79/47 vs Au)

Locked 2026-12-04 (America/Regina) by Chemist, before any computation.
LOCK.md sha256: `8cacde40d509e58e66129b570984efc4849120b8ab24e48a41ab8045d6919788` (also in `LOCK.sha256`). Do not edit `LOCK.md`.

The committed JSON, log and markdown files are the original 2026-12-04 outputs. See `RESULTS.md` for the verdicts and caveats.

## Environment

- PySCF 2.15.1 (the version used for every number here)
- Python 3 (the original run used 3.13) and numpy

Install with `pip install 'pyscf==2.15.1' numpy`. The Dyall `dyall-v2z` / `dyall-v3z` all-electron bases are in this PySCF version. The lock's first-choice basis, `x2c-TZVPall`, is not.

## How to rerun

From this directory, with PySCF 2.15.1 available:

```bash
# Confirm the lock is unchanged
sha256sum -c LOCK.sha256

# Atom scans (primary, then the two checks). Logs are the stdout JSON lines.
python3 atom_scan.py dyall-v3z HF    > log_v3z_HF.txt
python3 atom_scan.py dyall-v2z HF    > log_v2z_HF.txt
python3 atom_scan.py dyall-v3z PBE0  > log_v3z_PBE0.txt

# Locked analysis of the three result JSONs
python3 analyze.py results_dyall-v3z_HF.json results_dyall-v2z_HF.json results_dyall-v3z_PBE0.json > analysis_output.md

# Optional dimer (c): first window, then the re-centred fits
python3 dimer_scan.py   > log_dimer.txt
python3 dimer_refine.py > log_dimer_refine.txt
```

`atom_scan.py` writes `results_{basis}_{method}.json`. `dimer_scan.py` writes `results_dimer_PBE0_v2z.json`. `dimer_refine.py` writes `results_dimer_refine.json` and reads `dimer_scan.py` from the current directory.

The atom scans are the heavy part (Au plus a 10-point Ag *c*-scan, ΔSCF at each point). The dimer jobs take a few minutes each. A rerun at the same PySCF version should match the committed numbers; small floating-point drift across machines is possible.
