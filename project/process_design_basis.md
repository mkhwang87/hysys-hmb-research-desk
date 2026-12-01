# Process Design Basis — Reference Case Study (Post-Combustion MEA CO2 Capture)

> **Document Provenance**: Converted from engineering PDF specification (`Process_Design_Basis_MEA_CO2_Capture_Rev1.pdf`) to structured Markdown for AI Research Desk ingestion.
> **Scope Note**: The HYSYS Simulation H&MB Research Desk parser and screening engine are process-agnostic. This document defines the reference case study Process Design Basis (`MEA_CO2_Capture` profile in `equipment_design_limits.csv`).
> **Data Classification**: Public educational benchmark process (non-proprietary Aspen HYSYS v15 Acid Gas Chemical Solvents model).

---

## 1. Process Overview & Scope
The reference case study models a post-combustion CO2 capture unit treating flue gas from a Natural Gas Combined Cycle (NGCC) power plant using 30 wt% aqueous Monoethanolamine (MEA) solvent.

### Major Process Sections
1. **Flue Gas Absorption (`COL1`)**: Saturated flue gas (`#001`) contacts cooled lean MEA solvent (`#002`) counter-currently in the Absorber. An overhead water-wash loop (`#015`) suppresses volatile MEA vapor carryover before clean gas (`#003`) exits to the stack.
2. **Rich/Lean Heat Integration (`E-100`)**: Rich solvent from the Absorber bottom (`#004`) is pumped (`#005`) and preheated against hot lean solvent (`#008`) before entering the Stripper (`#006`).
3. **Solvent Regeneration (`COL2`)**: CO2 is thermally stripped using Low-Pressure (LP) steam in the Stripper reboiler. Overhead vapor is cooled and condensed to yield wet CO2 product (`#007`) and recycle wash water (`#015`).
4. **Solvent Conditioning & Cooling**: Hot lean solvent (`#008` -> `#009`) receives MEA makeup (`#010`) and water makeup (`#011`), purges a slipstream (`#012`), is pumped (`#013` -> `#014`), and is trimmed in the Lean Solvent Cooler back to Absorber feed temperature (`#002`).

---

## 2. Utility Conditions & Pinch Design Criteria
All simulation cases must remain thermodynamically feasible within existing site utility headers without requiring refrigeration or medium-pressure (MP) steam retrofits.

| Utility / Equipment | Site Supply / Condensing Condition | Minimum Approach ($\Delta T_{\min}$) | Resulting Process Stream Limit | Target Streams |
| :--- | :---: | :---: | :---: | :--- |
| **LP Steam (Reboiler)** | $135.0\,^\circ\text{C}$ saturated | $10.0\,^\circ\text{C}$ | $T \le 125.0\,^\circ\text{C}$ | `#008-Hot Lean Solvent` |
| **Cooling Water (CW)** | $32.0\,^\circ\text{C}$ supply | $5.0\,^\circ\text{C}$ | $T \ge 37.0\,^\circ\text{C}$ | `#007`, `#015`, `#002` |
| **Lean/Rich Exchanger (`E-100`)** | Process-to-process | $10.0\,^\circ\text{C}$ | $(T_{\#008}-T_{\#006}) \ge 10^\circ\text{C}$ and $(T_{\#009}-T_{\#005}) \ge 10^\circ\text{C}$ | `#005`, `#006`, `#008`, `#009` |

---

## 3. Solvent Chemistry, Corrosion & Mechanical Integrity Limits
1. **MEA Thermal Degradation Limit ($T \le 120.0\,^\circ\text{C}$ at `#008`)**:
   - Aqueous MEA undergoes accelerated irreversible thermal degradation (oxazolidone / HEIA formation and carbamate polymerization) above $120\,^\circ\text{C}$, alongside sharp increases in carbon steel corrosion and foaming.
   - Because the chemical thermal limit ($120.0\,^\circ\text{C}$) is stricter than the LP Steam pinch limit ($125.0\,^\circ\text{C}$), both criteria must be audited independently.
2. **Stripper System Design Pressure ($P \le 200.0\text{ kPa}$ abs across `#005`–`#014`)**:
   - Existing Stripper column (`COL2`), reboiler, overhead condenser, and rich/lean loop are rated to a Maximum Allowable Working Pressure (MAWP) ceiling of $200.0\text{ kPa}$ abs.
   - Elevating stripper pressure lowers reboiler latent-heat steam demand (apparent $Q_R$ savings), but raises bottom boiling temperature via VLE, risking simultaneous MAWP, thermal degradation, and LP Steam pinch violations.
3. **Lean Solvent Amine Strength ($\le 32.0\text{ wt\%}$ at `#002`)**:
   - Nominal solvent strength is $30.0\text{ wt\%}$ MEA; exceeding $32.0\text{ wt\%}$ violates corrosion guidelines.
4. **Hydraulic Integrity (`#004`, `#013`, `#006`)**:
   - Pump suction streams (`#004`, `#013`) must maintain molar vapor fraction $\le 0.001$ to prevent cavitation (trace dissolved non-condensable gas actual volume % is recorded as an informational note).
   - Stripper feed (`#006`) must maintain molar vapor fraction $\le 0.05$ to prevent two-phase slugging.

---

## 4. Product Quality & Environmental Emission Criteria
1. **CO2 Product Specification (`#007-CO2 Product`)**: Dry-basis CO2 purity $\ge 98.0\text{ mol\%}$.
2. **Atmospheric Amine Slip (`#003-Clean Gas`)**: Volatile MEA slip $\le 3.0\text{ ppmv}$ (molar basis) to meet air-emission permits; strongly sensitive to wash-water circulation (`#015`) and absorber overhead temperature.
3. **Mass Balance Closure**: Plant battery-limit overall mass balance error $\le 0.5\%$.

---

## 5. EPC Standard 2-Phase (V/L) H&MB Deliverable Format
Every audited simulation case outputs an EPC-standard 2-phase (Vapor + Liquid) H&MB table covering all dynamically screened process streams:
- **CONDITIONS (8 rows)**: Vapour/Phase Fraction, Temperature ($^\circ\text{C}$), Pressure ($\text{kPa}$), Molar Flow ($\text{kgmole/h}$), Mass Flow ($\text{kg/h}$), Std Ideal Liq Vol Flow ($\text{m}^3/\text{h}$), Molar Enthalpy ($\text{kJ/kgmole}$), Heat Flow ($\text{kJ/h}$).
- **PROPERTIES (13 rows)**: Molecular Weight, Mass Density ($\text{kg/m}^3$), Act. Volume Flow ($\text{m}^3/\text{h}$), Mass Enthalpy ($\text{kJ/kg}$), Mass Heat Capacity ($\text{kJ/kg-}^\circ\text{C}$), CO2 Loading, Phase Fraction [Act. Vol. Basis], Std. Gas Flow ($\text{STD\_m}^3/\text{h}$), Z Factor, $C_p/C_v$, Surface Tension ($\text{dyne/cm}$), Thermal Conductivity ($\text{W/m-K}$), Viscosity ($\text{cP}$). *(LHV/HHV and Heavy Liquid excluded.)*
- **COMPOSITION (Overall 10-digit precision)**: Dynamically parsed chemical components and `Total` (Molar Flow, Mole Fraction, Mass Flow, Mass Fraction).
- **Acid Gas Performance** *(when present in raw export)*: Amine Strength ($\text{wt\%}$), CO2 Loading, CO2 Composition ($\text{mol\%}$).
