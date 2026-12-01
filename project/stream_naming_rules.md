# Universal HYSYS Stream Screening & H&MB Mapping Rules

> **Architecture Note**: Both the Python engine (`parse_and_audit.py`) and the client-side Web Dashboard (`index.html`) perform stream screening, phase normalization, and component extraction **dynamically at runtime** from any Aspen HYSYS Streams Report CSV. Process stream names are **never hardcoded** in the parser.

---

## 1. Automated Rule-Based Stream Screening (Process-Agnostic)
Raw Aspen HYSYS Streams Report CSV exports contain unsorted multi-block records mixing numbered EPC process streams with unnumbered conditioning dummies, recycle tear streams, and column sub-flowsheet internal trays.

1. **Block Discovery**: Split the raw CSV dynamically at every `Material Stream: <StreamName>` header line.
2. **Dynamic Inclusion Filter**:
   - Apply regular expression `^#(\d{3})-(.+)$` to `<StreamName>`.
   - Automatically **include** all matching numbered process streams in the EPC H&MB table, sorted ascending by the 3-digit integer prefix (`001` -> `999`).
3. **Dynamic Exclusion Filter**:
   - Automatically **exclude** streams containing sub-flowsheet tags (`@COL*` / `@*`) and unnumbered auxiliary streams (dummy conditioners, recycle tear streams) from the H&MB deliverable table.
4. **Optional Auxiliary Duty Lookup**:
   - Excluded streams remain indexed in memory strictly for optional equipment heat-duty back-calculation (e.g., column reboiler `QR` or cooler duty) when configured by an active process profile, without appearing as H&MB columns.

---

## 2. Universal EPC 2-Phase (V/L) Normalization & Precision Rules
1. **Dynamic Phase Mapping**:
   - `Overall` -> Overall column
   - `Vapour Phase` -> Single `Vapor` phase
   - `Aqueous Phase` **or** `Liquid Phase` -> Dynamically mapped to the single `Liquid` phase (accommodating both aqueous mixtures and pure single-component makeup streams)
   - Exclude `Heavy Liquid` and heating-value rows (`LHV` / `HHV`) when generating standard non-combustion V/L H&MB tables.
2. **Dynamic Component Discovery & Precision Rule**:
   - Read all chemical component rows dynamically from each stream's `COMPOSITION -> Overall Phase` table up to the `Total` row (no hardcoded component list).
   - Because `COMPOSITION -> Overall Phase` retains 10 significant digits (whereas summary `CONDITIONS` values are rounded), all mass-balance closure, recovery/capture efficiency, dry purity, and trace ppmv slip calculations must use `COMPOSITION -> Overall Phase`.

---

## 3. Verification Example: Dynamic Screening Output on Reference Case (MEA CO2 Capture)
*The table below is NOT a hardcoded input list; it records the expected runtime output when the universal `^#(\d{3})-(.+)$` parser processes the 32-stream reference case study CSVs.*

- **Raw Streams Detected**: `32` (unsorted)
- **Auto-Screened for EPC H&MB (`^#(\d{3})-(.+)$`)**: `15` (`#001` through `#015`, sorted numerically)
- **Auto-Excluded**: `17`
  - Unnumbered Saturator dummies (`2`): `Dry Flue Gas`, `Satuate Water`
  - Unnumbered Recycle tear streams (`2`): `To RCY`, `Distilled water`
  - Sub-flowsheet internals `@COL1` / `@COL2` (`13`)

### Observed Edge Cases Validated in the Reference CSVs
- **Exact Spelling Preservation**: `#006-Rich Solvent Stripin` contains a lowercase `i` in the raw HYSYS export; dynamic discovery preserves exact source labels without brittle name matching.
- **Mixed Liquid Phase Headers**: Mixtures report `Aqueous Phase`, whereas pure `#010-MEA Makeup` reports `Liquid Phase`; the universal phase mapper merges both cleanly into `Liquid`.
- **Profile-Specific Battery Limit & Duty Equations (`MEA_CO2_Capture` profile)**:
  - Battery Limit Inlets: `#001` + `#010` + `#011` | Battery Limit Outlets: `#003` + `#007` + `#012`
  - Reboiler Duty (`QR`, MW): `(Heat("Boilup @COL2") + Heat("Bottom1 @COL2") - Heat("To Reboiler @COL2")) / 3.6e6`
  - Lean Cooler Duty (`Q_cooler`, MW): `(Heat("#014-Lean Solvent Pumped") - Heat("To RCY")) / 3.6e6`
  - E-100 Exchanger Duty (`Q_E100`, MW): `(Heat("#008-Hot Lean Solvent") - Heat("#009-Warm Lean Solvent")) / 3.6e6`
