"""LOCKED parameters (see LOCK.md). Do not edit after lock except via a dated amendment."""
SIZES = [50, 100, 150, 200, 250, 300]
N_PER_SIZE = 50
STREAM = 1                 # scored seed stream; stream 999 = non-scored smoke tests
ETA = 0.4                  # FMS temperature parameter (IMPORTED, Seitz-Alava-Orponen 2005)
STEP_CAP = 500_000_000     # annealing cap (Metropolis attempts); cap hit = failure
CDCL_CAP = 5_000_000       # Minisat22 conflict cap for scored CDCL runs; cap hit = failure
FILTER_SECS = 300          # Cadical153 wall cap for SAT/UNSAT decision of candidates
MAX_CAND = 400
FRACS = [0.10, 0.25, 0.50]
SCREEN_CAP = 20_000        # conflict cap of Minisat22 screening check for random-fix draws
R_MAX = 200                # max random-fix draws per (instance, fraction)
MIN_PAIRED = 20            # min paired instances for a P4 cell to be evaluable
DAIC = 10.0
ALPHA = 0.05
