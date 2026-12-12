# RESULTS — cancer as a change of orientation (v1)

Lock ba537d4. Source: cBioPortal, TCGA PanCancer Atlas 2018 studies brca, luad, coadread, ucec, skcm, stad
(3559 sequenced samples, whole-exome). Queried through the sci-bio-cancer-genomics skill; cell recorded in Claude Science.

| group | median truncating share T | median mutated share F | genes (T) |
|---|---|---|---|
| boundary (tie to tissue) | 0.21 | 3.2% | CDH1 0.53, CTNNA1 0.28, NF2 0.22, GJA1 0.21, FAT1 0.18, SCRIB 0.16 |
| guardians (blueprint) | 0.42 | 11.7% | ARID1A 0.72, PTEN 0.56, RB1 0.51, ATM 0.33, TP53 0.32, BRCA2 0.22 |
| energy machinery | 0.14 | 1.4% | ATP1B1 0.26, LDHA 0.21, SLC2A1 0.20, ATP1A1 0.17, PKM 0.12, ATP2A2 0.10, HK2 0.05, ATP5F1A 0.04 |

G1 boundary median T > 0.30: KILLED (0.21; only CDH1, the main adhesion gene, is clearly switched off).
G2 guardians median T > 0.30: SURVIVED (0.42). G3 machinery median T < 0.15: SURVIVED (0.14, narrowly).
G4 machinery mutated less often than guardians: SURVIVED (1.4% vs 11.7%).
Reading: tumours destroy the blueprint's guardians and keep the cell's own engine (ATP synthase and
hexokinase almost never truncated). The boundary is cut mainly through one gene (E-cadherin) in these
cancer types; other boundary genes are hit moderately. Caveat: six cancer types; F depends on gene length.
