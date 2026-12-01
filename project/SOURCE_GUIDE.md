# Project Source Guide — HYSYS Simulation H&MB Research Desk

## 1. Attached Knowledge Inventory & Token Budget
All documents below are curated, non-proprietary educational/reference specifications kept compact (~3,100 tokens total) to preserve maximum context capacity for Aspen HYSYS Streams Report auditing.

| File | Format | Primary Role | Approx. Tokens |
| :--- | :---: | :--- | :---: |
| `SOURCE_GUIDE.md` | Markdown | Knowledge inventory, authority map, and explicit scope boundaries (`Not in this project`) | ~500 |
| `process_design_basis.md` | Markdown *(PDF->MD)* | Reference case Process Design Basis (utility pinch, thermal degradation, MAWP, EPC V/L H&MB format) | ~1,150 |
| `stream_naming_rules.md` | Markdown | Universal `^#(\d{3})-(.+)$` dynamic stream screening, `Aqueous`/`Liquid` mapping, 10-digit `COMPOSITION` rule | ~850 |
| `equipment_design_limits.csv` | CSV | Machine-readable numerical criteria (`DC-01`–`DC-05`, `CHK-01`–`CHK-06`) keyed by `process_profile` | ~600 |
| **Total Project Context** | **4 files** | **Core engineering knowledge base** | **~3,100** |

## 2. Authority Hierarchy
1. **Numerical Thresholds**: `equipment_design_limits.csv` is the single source of truth for exact limit values, operators, and severity levels.
2. **Engineering Rationale**: `process_design_basis.md` explains thermodynamic, chemical, and mechanical bases behind each criterion.
3. **Parsing & Screening Logic**: `stream_naming_rules.md` governs dynamic stream filtering, phase normalization, and calculation precision.

## Not in this project
The following artifacts and engineering domains are explicitly **excluded** from this project knowledge base. Any query requiring them must be declined rather than estimated or fabricated:

1. **Raw Aspen HYSYS Binary Files (`.hsc`)** and proprietary thermodynamic interaction-parameter regression tables.
2. **Economic & Cost Models**: Equipment CAPEX, steam/cooling-water/electricity OPEX tariffs, carbon pricing, or NPV/IRR financial projections.
3. **Detailed Mechanical & Piping Engineering**: Vessel datasheets, wall thickness calculations, P&IDs, line lists, plot plans, nozzle sizing, and metallurgy specs beyond the high-level Stripper MAWP limit (`200.0 kPa`).
4. **Dynamic Control & Safety Relief Studies**: Process control loops, Pressure Safety Valve (PSV) orifice/set-pressure sizing, flare load calculations, and HAZOP/LOPA reports.
5. **Confidential or Proprietary Industrial Operating Data**: All reference datasets in this workspace are public educational benchmarks.
6. **Unsubmitted Simulation Case Results**: Stream values or violation counts for any simulation case not explicitly provided by the user in the active session.
