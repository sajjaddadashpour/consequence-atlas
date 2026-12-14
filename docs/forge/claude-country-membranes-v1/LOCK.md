# LOCK — Do borders work like cell membranes? Migration, war and growth by country (claude-country-membranes-v1)

Locked 2026-12-11 ~22:55 CST after downloading, before any analysis. Sajjad: "check per permeable-membrane
subcategories, like countries with immigration, war and GDP through time, to see if the permeable
membrane really does an important job". Follows claude-cells-membranes-evolution-v1 (in a chemical
tissue, a leaky-but-present membrane maximised the awareness score).

## Data (IMPORTED; World Bank API, fetched 2026-12-11, summaries computed in the browser and saved here)
wb_netmig_1990_2019.txt: per country, sum of yearly net migration (SM.POP.NETM) 1990-2019 and years count.
wb_pop_gdp_battle_1990_2019.txt: per country, mean population (SP.POP.TOTL) 1990-2019; first and last
year with GDP per capita (NY.GDP.PCAP.KD, constant USD) and the values; sum of battle-related deaths
(VC.BTL.DETH) 1990-2019.
Exclusions (fixed now): World Bank aggregate codes (the 44 codes before AFG in the file); countries with
mean population < 1 million; countries whose GDP series spans fewer than 20 years.

## Variables
Permeability m = |net migration sum| / mean population / 30 x 1000 (people per 1000 per year, gross size).
Direction = sign of net migration (+ receiving, - sending).
Growth g = annualised growth of GDP per capita between first and last year (% per year).
War w = battle deaths / mean population / 30 x 1e6 (per million per year).

## Predictions
C1 Inverted U: in g = a + b m + c m^2, c < 0 with p < 0.05 and the vertex inside the 10th-90th percentile
   range of m.
C2 The middle third of m has a higher median g than both the lowest and highest thirds.
C3 Rupture: countries with w > 10 have a lower median g than countries with w = 0 (Mann-Whitney p < 0.05).
C4 (report only) median g for receiving vs sending countries.
Caveats: observational; reverse causation (growth attracts migrants), oil states, refugee flows driven by
war. Label: CONJECTURE / descriptive; one period; no controls.
