# H&MB Case Audit & Process Engineering Diagnosis Report

- **Audit Date**: `<YYYY-MM-DD>`
- **Process Profile**: `<process_profile>` (Design Basis: `equipment_design_limits.csv`)
- **Base Case Source**: `<base_csv_filename>` (`<N_screened>` screened / `<N_total>` total streams)
- **Alternative Case Source**: `<alt_csv_filename>` (`<N_screened>` screened / `<N_total>` total streams)
- **Overall Engineering Verdict**: **`APPROVED`** | **`REJECTED - PROCESS REDESIGN REQUIRED`**

---

## 1. Executive Summary & Engineering Trap Diagnosis
- Summarize the headline KPI changes between Base Case and Alternative Case (apparent improvements vs. hidden equipment/utility/environmental failures).
- Explicitly state total Design Criteria violations (`CRITICAL` vs. `WARNING`) and whether the alternative case is thermodynamically and mechanically feasible.

---

## 2. Key Process KPIs & Auxiliary Equipment Duties
| Metric | Unit | Base Case | Alt Case | Delta (Alt - Base) | Engineering Signal |
| :--- | :---: | :---: | :---: | :---: | :--- |
| Plant Battery Limit Mass Balance Error | % | | | | Convergence check (`CHK-01`) |
| CO2 Capture Efficiency | % | | | | Separation performance |
| CO2 Product Purity (Wet / Dry) | mol% | | | | Spec check (`CHK-02`) |
| Wash Water Circulation (`#015`) | kg/h | | | | Amine slip control |
| Stripper Reboiler Duty (`QR`) | MW | | | | LP Steam demand |
| Lean Solvent Cooler Duty (`Q-cooler`) | MW | | | | CW cooling load shift |
| Lean/Rich Exchanger Duty (`E-100`) | MW | | | | Heat integration (`CHK-03`) |
| Clean Gas MEA Slip (`#003`) | ppmv (kg/h) | | | | Environmental permit (`DC-05`) |

---

## 3. Design Criteria & Process Integrity Audit
| Rule ID | Criterion | Limit | Base Case | Alt Case | Status | Violation / Margin Note |
| :---: | :--- | :---: | :--- | :--- | :---: | :--- |
| `DC-01` | MEA Thermal Degradation Limit | `<= 120.0 C` | | | | |
| `DC-02` | LP Steam Utility Pinch | `<= 125.0 C` | | | | |
| `DC-03` | Cooling Water Utility Pinch | `>= 37.0 C` | | | | |
| `DC-04` | Stripper System Design Pressure | `<= 200.0 kPa` | | | | |
| `DC-05` | Clean Gas Atmospheric MEA Slip | `<= 3.0 ppmv` | | | | |
| `CHK-01`..`CHK-06` | Process Integrity Checks | Per CSV | | | | Include `#004` Act. Vol. % note |

---

## 4. Chemical Engineering Root-Cause & Causal Chain Analysis
Trace the physical/thermodynamic causal chain linking the parameter perturbation in the Alternative Case to every detected violation:
1. **Pressure-Temperature VLE Coupling**: How elevated Stripper pressure (`DC-04`) elevates bottom boiling point, driving simultaneous MEA thermal degradation (`DC-01`) and LP Steam pinch failure (`DC-02`).
2. **Utility Duty Shift**: Why apparent reboiler steam savings (`QR`) are offset by Lean Cooler duty surge (`Q-cooler`) and degraded `E-100` heat recovery.
3. **Condenser & Wash-Water Cascade**: How infeasible condenser cooling (`DC-03`) and reduced overhead water condensation starve `#015` Wash Water flow, driving Clean Gas MEA slip (`DC-05`).

---

## 5. Optimal Process Redesign Recommendations
Provide concrete, HYSYS-actionable redesign targets that simultaneously satisfy all `DC-01` through `DC-05` criteria:
| Design Parameter | Current Alt Setting | Recommended Operating Window | Governing Criteria Satisfied |
| :--- | :---: | :---: | :--- |
| Stripper Pressure (`COL2`) | | | `DC-01`, `DC-02`, `DC-04` |
| Condenser Outlet Temp (`#007`, `#015`) | | | `DC-03` |
| Wash Water Loop / Make-up (`#015`) | | | `DC-05` |
| E-100 Hot-Side Recovery (`#006` / `#009`) | | | `CHK-03`, `Q-cooler` reduction |

---

## 6. Confirm-Before-Act Approval Gate
Before creating, overwriting, or exporting any final report (`.md`) or H&MB table (`.csv`) to a local folder or Google Drive connector, pause and ask the user for explicit confirmation of the target filename and destination path.
