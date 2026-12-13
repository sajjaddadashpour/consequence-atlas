# LOCK — Cancer as a change of orientation: what tumours switch off and what they keep (claude-cancer-orientation-v1)

Locked 2026-12-11 ~23:15 CST before any query. Sajjad: "check cancer and its specific effect on the cell ...
another orientation of the cell, what each part goes through in its own system and in regard to its
surrounding environment".

## Data (IMPORTED): cBioPortal, through the sci-bio-cancer-genomics skill's calls
Six TCGA PanCancer Atlas 2018 studies (whole-exome, so every gene is sequenced in every sample):
brca, luad, coadread, ucec, skcm, stad (study IDs <type>_tcga_pan_can_atlas_2018).
Per gene and study: mutation_type_counts and mutated_sample_count (cbioportal_mutations_in_gene) and
sequenced_samples (cbioportal_mutation_frequency).

## Gene groups (fixed now)
Boundary / tie to the tissue (adhesion, contact inhibition, gap junctions, polarity): CDH1, CTNNA1, FAT1, GJA1, NF2, SCRIB.
Blueprint guardians (genome and chromatin): TP53, RB1, BRCA2, ATM, ARID1A, PTEN.
Own energy machinery (pumps, glucose uptake, glycolysis, ATP synthase): ATP1A1, ATP1B1, ATP2A2, SLC2A1, HK2, PKM, LDHA, ATP5F1A.

## Measures
Truncating fraction T = (Nonsense_Mutation + Frame_Shift_Del + Frame_Shift_Ins + Splice_Site + Nonstop_Mutation)
/ all mutations of the gene, pooled over the six studies (length-independent: switched-off genes carry many
truncating hits; needed genes few; random passengers few).
Mutation frequency F = pooled mutated samples / pooled sequenced samples.

## Predictions
G1 Boundary genes: median T > 0.30 (switched off).
G2 Guardian genes: median T > 0.30.
G3 Machinery genes: median T < 0.15 (kept intact).
G4 Median F of machinery genes < median F of guardian genes.
Caveats: six cancer types; gene length still affects F (not T); TP53 is mostly missense by nature
(dominant-negative), which can pull G2 down. Label: CONJECTURE / descriptive.
