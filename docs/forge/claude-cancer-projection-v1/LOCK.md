# LOCK — Cancer as a projection of a higher-level cause: environmental fingerprints in tumour DNA
# (claude-cancer-projection-v1)

Locked 2026-12-11 ~23:35 CST before any query. Sajjad: "consider cancer as a projection of a deeper bug in a
system at another level, like smoking or eating certain things".

Data (IMPORTED): cBioPortal TCGA PanCancer Atlas 2018: luad, lusc (lung; tobacco), skcm (melanoma; sunlight),
coadread, brca, ucec. All TP53 mutations in each study (cbioportal_mutations_in_gene, max_records 3000),
single-nucleotide substitutions only (one reference and one variant base, both A/C/G/T).
Each substitution is folded to the pyrimidine strand (G>T counted as C>A, G>A as C>T, and so on).
Shares: C>A share (tobacco signature SBS4 is dominated by C>A), C>T share (sunlight signature SBS7 is C>T).

P1 The two lung studies have the two highest C>A shares of the six (KNOWN-ANSWER calibration: tobacco).
P2 Melanoma has the highest C>T share of the six, and it is > 0.6 (KNOWN-ANSWER calibration: sunlight).
P3 (report) the C>A share of lung minus the mean of the four non-lung studies.
TP53 only (one gene, so shares reflect both mutation process and selection on TP53). Label: descriptive.
