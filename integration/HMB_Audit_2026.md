# Heat & Material Balance (H&MB) Audit & Root-Cause Engineering Diagnosis

- **Document ID**: `integration/HMB_Audit_2026.md` (Workspace Deliverable: `03_Audit_Reports/HMB_Audit_2026.md`)
- **Audit Date**: 2026-12-01 (Reviewed & Signed Off: 2026-12-03)
- **Process Profile**: `MEA_CO2_Capture` (Post-Combustion CO2 Capture, 30 wt% Aqueous MEA - NGCC Flue Gas)
- **Base Case CSV**: `CO2 capture from natural gas power plant using MEA_v15_Base Case Streams Report.csv` (`15` screened / `32` total streams -> `HMB_Base_Case.csv`)
- **Alt Case CSV**: `CO2 capture from natural gas power plant using MEA_v15_Alt Case Streams Report.csv` (`15` screened / `32` total streams -> `HMB_Alt_Case.csv`)
- **Dynamically Discovered Components**: `CO2, H2O, Oxygen, Nitrogen, MEAmine, H2S`
- **Overall Engineering Verdict**: **`REJECTED - PROCESS REDESIGN REQUIRED`** (Base: `0` violations / Alt: `5` Design Criteria violations - `4 CRITICAL`, `1 WARNING`)

---

## 1. Executive Summary
A deterministic Heat & Material Balance (H&MB) audit comparing the **Base Case** against the **Alt Case** reveals a classic process-optimization trap: although the Alt Case achieves an apparent `-20.5%` reduction in Stripper Reboiler Duty (`QR`: `333.9 MW` -> `265.6 MW`) and raises CO2 capture efficiency from `98.68%` to `99.66%`, it violates **four CRITICAL mechanical/thermal/utility criteria (`DC-01` through `DC-04`)** and **one WARNING environmental criterion (`DC-05`)**:

1. **Over-Pressurized Stripper Loop (`DC-04`, CRITICAL)**: Elevating Stripper loop pressure from `100.0-110.0 kPa` to `245.0-250.0 kPa` exceeds the `200.0 kPa` MAWP across all 10 stripper-loop streams (`#005` through `#014`).
2. **MEA Thermal Degradation & LP Steam Pinch Collapse (`DC-01`, `DC-02`, CRITICAL)**: Higher pressure elevates the reboiler bottom bubble point (`#008`) to `131.20 C`, breaching the `120.0 C` MEA thermal degradation limit by `+11.2 C` and collapsing LP Steam approach (`135.0 C` condensing) to `3.8 C` (min `10.0 C`).
3. **Thermodynamic Cooling Water Pinch Violation (`DC-03`, CRITICAL)**: Specifying `#007-CO2 Product` and `#015-Wash Water AbsIn` at `32.00 C` yields `0.00 C` driving force against `32.0 C` Cooling Water supply (min `37.0 C`, `dT_min >= 5.0 C`), requiring infinite exchanger area.
4. **Severed Lean/Rich Heat Integration (`CHK-03` / Utility Shift)**: Wide `E-100` approaches (`61.20 C` hot / `62.13 C` cold) dump `+63.9 MW` (`+67.6%`) of extra heat onto the Lean Solvent Cooler (`Q-cooler`: `94.4 MW` -> `158.3 MW`), largely negating apparent steam savings.
5. **Wash-Water Starvation & Amine Slip (`DC-05`, WARNING)**: Cutting Wash Water circulation (`#015`) by `-88.8%` (`217,669` -> `24,328 kg/h`) causes Clean Gas MEA slip (`#003`) to surge `+228.6%` to `5.02 ppmv` (`34.10 kg/h`), violating the `<= 3.0 ppmv` air-emission limit.

---

## 2. Key Process KPIs & Auxiliary Equipment Duties

| Metric | Unit | Base Case | Alt Case | Delta (Alt - Base) | Engineering Assessment |
| :--- | :---: | :---: | :---: | :---: | :--- |
| Battery Limit Mass Balance Error | % | 0.0000003 | 0.0007942 | +0.0007939 | Converged (`CHK-01` PASS) |
| CO2 Capture Efficiency | % | 98.68 | 99.66 | +0.99 | Deeper lean loading driven by high T_reb |
| CO2 Product Purity (Wet / Dry) | mol% | 93.12 / 99.88 | 97.92 / 99.90 | +4.79 / +0.02 | Artificially boosted by infeasible 32 C condenser |
| Wash Water Circulation (`#015`) | kg/h | 217,669 | 24,328 | -193,341 (-88.8%) | Severely starved L/G in water-wash bed |
| Stripper Reboiler Duty (`QR`) | MW | 333.9 | 265.6 | -68.3 (-20.5%) | Apparent steam savings via high pressure |
| Lean Solvent Cooler Duty (`Q-cooler`) | MW | 94.4 | 158.3 | +63.9 (+67.6%) | Severe cooling penalty from poor E-100 recovery |
| Lean/Rich Exchanger Duty (`E-100`) | MW | 36.1 | 30.6 | -5.6 (-15.4%) | Wide dT_min (`61.20 C / 62.13 C`) |
| Clean Gas MEA Slip (`#003`) | ppmv | 1.53 | 5.02 | +3.49 (+228.6%) | Violates `DC-05` (`<= 3.0 ppmv`) |
| Clean Gas MEA Loss (`#003`) | kg/h | 10.38 | 34.10 | +23.72 (+228.5%) | +207.8 tonnes/yr excess MEA loss |

---

## 3. Design Criteria & Process Integrity Audit Matrix

| Rule ID | Criterion | Design Limit | Base Case | Alt Case | Alt Status | Root-Cause / Audit Note |
| :---: | :--- | :---: | :--- | :--- | :---: | :--- |
| `DC-01` | MEA Thermal Degradation Limit | `<= 120.0 C` | 104.30 C (PASS) | 131.20 C | **CRITICAL** | Exceeds limit by +11.2 C; rapid carbamate polymerization |
| `DC-02` | LP Steam Utility Pinch | `<= 125.0 C` | 104.30 C (PASS) | 131.20 C | **CRITICAL** | LP Steam dT = 3.8 C (min 10.0 C at 135 C steam) |
| `DC-03` | Cooling Water Utility Pinch | `>= 37.0 C` | #007: 38.22 C; #015: 38.22 C; #002: 37.00 C (PASS) | #007: 32.00 C; #015: 32.00 C; #002: 37.00 C | **CRITICAL** | Min CW dT = 0.00 C (min 5.0 C at 32 C CW) |
| `DC-04` | Stripper System Design Pressure | `<= 200.0 kPa` | 100.0 - 110.0 kPa (PASS) | 245.0 - 250.0 kPa | **CRITICAL** | 10/10 streams (`#005`-`#014`) exceed 200.0 kPa MAWP |
| `DC-05` | Clean Gas Atmospheric MEA Slip | `<= 3.0 ppmv` | 1.53 ppmv (PASS) | 5.02 ppmv | **WARNING** | 34.10 kg/h atmospheric slip; wash water starved |
| `CHK-01` | Battery Limit Mass Balance Error | `<= 0.5 %` | 0.0000003 % (PASS) | 0.0007942 % | **PASS** | In 3,152,036.09 vs Out 3,152,061.12 kg/h |
| `CHK-02` | CO2 Product Dry Purity | `>= 98.0 mol%` | 99.88 mol% (PASS) | 99.90 mol% | **PASS** | Wet purity 97.92 mol% (`#007`) |
| `CHK-03` | Lean/Rich Exchanger E-100 Approach | `>= 10.0 C` | Hot: 34.30 C; Cold: 32.69 C (PASS) | Hot: 61.20 C; Cold: 62.13 C | **PASS** | Under-recovered cross-exchanger duty |
| `CHK-04` | Lean Solvent Amine Concentration | `<= 32.0 wt%` | 30.00 wt% (PASS) | 30.00 wt% | **PASS** | Maintained at 30.00 wt% nominal |
| `CHK-05` | Pump Suction Cavitation Margin | `<= 0.001 mol_frac` | #004: 0.0000; #013: 0.0000 (PASS) | #004: 0.0000; #013: 0.0000 | **PASS** | Base `#004` Act. Vol = 3.24%; Alt `#004` Act. Vol = 2.91% (informational) |
| `CHK-06` | Stripper Feed Early Flashing | `<= 0.05 mol_frac` | 0.0000 (PASS) | 0.0000 | **PASS** | Subcooled liquid feed entering Stripper |

---

## 4. Chemical Engineering Root-Cause & Causal Chain Analysis
1. **Coupled VLE Mechanism (`DC-04` -> `DC-01` & `DC-02`)**: Raising Stripper pressure from `100-110 kPa` to `245-250 kPa` elevates the 30 wt% MEA bubble point by `+26.9 C` (`104.30 C` -> `131.20 C`). This simultaneously breaches the `200.0 kPa` MAWP (`DC-04`), triggers rapid thermal degradation (oxazolidinone/HEEDA polymerization, corrosion, foaming) above `120.0 C` (`DC-01`), and collapses LP Steam reboiler `dT` to `3.8 C` (`DC-02`).
2. **Condenser Pinch Collapse (`DC-03`)**: Setting `#007` and `#015` to `32.00 C` against `32.0 C` CW supply produces `LMTD = 0` (`A -> infinity`), rendering the reported `97.92 mol%` wet CO2 purity thermodynamically impossible on existing cooling water utilities.
3. **Heat-Integration Penalty (`E-100` -> `Q-cooler`)**: Holding `#006` at `70.00 C` leaves a `>61 C` approach on `E-100`, dumping `+63.9 MW` of sensible heat directly into `Q-cooler` (`158.3 MW`) instead of preheating the Stripper feed.
4. **Water-Wash Starvation (`#015` -> `DC-05`)**: Dropping `#015` wash water flow by `-88.8%` reduces packing wetting below minimum irrigation rate, allowing volatile MEA vapor breakthrough in `#003-Clean Gas` (`5.02 ppmv`, `+228.6%`).

---

## 5. Recommended Redesign Operating Window

| Subsystem / Parameter | Unit | Base Case | Alt Case (Invalid) | Recommended Redesign Window | Governing Criteria Satisfied |
| :--- | :---: | :---: | :---: | :---: | :--- |
| Stripper Top / Bottom Pressure | kPa | 100.0 / 110.0 | 245.0 / 250.0 | **175.0-185.0 / 185.0-195.0** | `DC-04` (`<= 200.0 kPa` MAWP with safety margin) |
| Stripper Reboiler Temp (`#008`) | C | 104.30 | 131.20 | **117.5 - 119.5** | `DC-01` (`<= 120.0 C`), `DC-02` (`dT >= 15.5 C`) |
| Condenser & Wash Water Temp (`#007`, `#015`) | C | 38.22 | 32.00 | **37.5 - 39.0** | `DC-03` (`>= 37.0 C`, `CW dT >= 5.5 C`) |
| Wash Water Circulation (`#015`) | kg/h | 217,669 | 24,328 | **145,000 - 175,000** | `DC-05` (target MEA slip `<= 2.0 ppmv`) |
| Lean/Rich Exchanger `E-100` `dT_min` | C | 32.69 - 34.30 | 61.20 - 62.13 | **12.0 - 15.0** | `CHK-03` (`>= 10.0 C`), reduces `Q-cooler` & `QR` |
| Rich-Side `E-100` Back-Pressure (`#005`/`#006`) | kPa | 110.0 / 105.0 | 250.0 / 245.0 | **195.0 - 200.0** *(Engineer-corrected)* | `DC-04` (`<= 200.0 kPa`), `CHK-06` (`VF <= 0.05`) |

### Human-in-the-Loop Process Engineer Review & Sign-Off
- **Engineer Verification Catch**: In the raw AI redesign draft (Section 5.2, Item 3), the LLM suggested holding `E-100` rich-side pressure at `>= 250 kPa` upstream of the Stripper feed nozzle to prevent flashing. Because `#005-Rich Solvent Pump Out` and `#006-Rich Solvent Stripin` are explicitly governed by `DC-04` (`<= 200.0 kPa` MAWP), the reviewing process engineer **rejected `>= 250 kPa` and constrained the `E-100` rich-side pressure to `195.0-200.0 kPa`** (still maintaining subcooled/low-flash feed within `CHK-06 <= 0.05`).
- **Sign-Off Status**: Verified against deterministic `parse_and_audit.py` and `index.html` outputs (`HMB_Base_Case.csv`, `HMB_Alt_Case.csv`). Ready for Aspen HYSYS Rev 3 re-simulation.
