# HEART

Hybrid Evidence-based AI Risk Taxonomy for General, Agentic, and Physical AI.

The final reviewed hierarchy contains 55 L3 categories and 592 bilingual L4 risk cards, comprising General 481, Agentic 58, and Physical 53. IDs, names, and definitions follow the 12 November 2026 Technical Report and current reviewed taxonomy.

## Downloads

- [Complete bilingual hierarchy CSV](data/taxonomy.csv)
- [Hierarchy JSON](data/taxonomy.json)
- [Definitions Markdown](data/taxonomy.md)
- [L4 workbook](data/HEART_L4_Risk_Cards.xlsx)
- [L3 workbook](data/HEART_L3_Definitions.xlsx)
- [Technical Report PDF](reports/HEART_Technical_Report_20261112.pdf)

## Data and provenance

`data/heart_l4_risk_cards.json` drives the existing explorer. `data/heart_l3_categories.json` supplies current bilingual category definitions. `data/id_migration.json` records ID correspondence; `data/card_history.json` preserves all previous cards and evidence. Individual evidence is retained when supported by a recorded predecessor. Eleven newly proposed cards have no individual reference fields in the received final dataset; no evidence is fabricated.

The prior release inputs remain in `archive/20261026/data`. The risk space preserves prior coordinates and semantic relationships through ID reconciliation. New cards without prior embeddings use category layout anchors and receive no inferred semantic edges. Incident records and original assignments are preserved. Current indices deduplicate incident-card pairs, retain unmapped previous assignments separately, and recompute counts and centrality. The AIID channel was updated on 24 December 2026 to the 21 December 2026 snapshot (1,899 records) with `scripts/update_aiid_snapshot.py`; only the 148 new records and one reworded record were embedded and linked. The previous AIID release is in `archive/20261112`. Card embeddings and OECD AIM retrieval have not been rerun. Historical statistical analyses remain tied to their original inputs.

## Validation

Run `python scripts/validate_final_sync.py`. The original frozen-input analysis builders are retained for historical reproduction and must not overwrite current release files.
