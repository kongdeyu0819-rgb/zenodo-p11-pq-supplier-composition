# Reproducibility package: Supplier composition of WHO-prequalified medicines and vaccines

This repository contains the analysis code, derived result tables and figures for the manuscript
"Supplier composition of WHO-prequalified medicines and vaccines: a descriptive measurement of the current list"
(submitted to the Bulletin of the World Health Organization, Research).

The source WHO prequalification lists are **not** redistributed here. They are public and were accessed on 10 December 2026 at:
- https://www.who.int/initiatives/prequalification-of-medicines-and-public-health-products
- https://extranet.who.int/prequal/content/prequalified-lists/medicines
- https://extranet.who.int/prequal/content/prequalified-lists/vaccines

## Contents

- `scripts/` — analysis scripts (Python 3.13, pandas 2.3.3, matplotlib)
- `results/` — derived result tables (CSV)
- `results/figures/` — figures (PNG)
- `SHA256_manifest.csv` — SHA-256 checksums and byte sizes for all 24 deposited files

## Data source and permissions

Only public WHO prequalification list extracts were used. No procurement, price, coverage or health-outcome data are included.
The source lists remain the property of the World Health Organization and are not redistributed in this package.

## Reproduction order

The scripts are numbered by analysis stage and should be run in this order from the paper root directory:

1. `scripts/p11_stage1_data_gate.py` — load source extracts, verify row/field counts, emit gate decision table and manufacturer rosters.
2. `scripts/p11_stage1_pilot_country.py` — 20-firm country-coding pilot.
3. `scripts/p11_stage2_build_report.py` — assemble the frozen protocol report from the protocol file.
4. `scripts/p11_stage3_country_map.py` — full 189-firm country-of-registration mapping (raw name → consolidated legal entity → country → evidence → verdict).
5. `scripts/p11_stage3_measure.py` — concentration (HHI, CR4, CR8), country shares, therapeutic-area and vaccine-type distributions.
6. `scripts/p11_stage3_figures.py` — render Figures 1–3 from the saved CSV tables.
7. `scripts/p11_v3_framing_edits.py` — reproducible text-framing edits applied to the manuscript; included for completeness of the writing chain and not required to reproduce the numeric results.

Scripts 1–6 reproduce all numeric results and figures in `results/`. Script 7 concerns manuscript wording only.

## Analytical notes

- Unit of observation: one medicine list row (655 rows) and one vaccine `productReference` (275 entries).
- HHI is the sum of squared supplier shares on a 0–1 scale, also shown on a ×10000 scale; CR4 and CR8 are the summed shares of the four and eight largest consolidated legal entities.
- Two medicine denominators are reported side by side (655 all rows; 564 dated rows) and are never pooled.
- Country of registration was coded for 189 firms under a fixed rule; uncertain assignments (12 firms) are retained as a separate category.

## Authors and licence

Authors: Kong Deyu (ORCID 0009-0002-3621-5719), Huang Minghao (ORCID 0000-0001-9129-1744), Dong Jige (ORCID 0009-0006-5606-8305).
The associated manuscript is licensed under Creative Commons Attribution 3.0 IGO (CC BY 3.0 IGO).
