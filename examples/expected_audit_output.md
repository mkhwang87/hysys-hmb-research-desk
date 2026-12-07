# Primary H&MB Case Audit Report (Deterministic Engine Output)

- **Base Case File**: `Base_Case_Streams_Report.csv` (`15` screened / `32` total streams)
- **Alt Case File**: `Alt_Case_Streams_Report.csv` (`15` screened / `32` total streams)
- **Dynamically Discovered Components**: `CO2, H2O, Oxygen, Nitrogen, MEAmine, H2S`
- **Base Design Criteria Violations**: **0**
- **Alt Design Criteria Violations**: **5**

## 1. Key Process KPIs & Auxiliary Heat Duties
| Metric | Unit | Base Case | Alt Case | Delta (Alt - Base) |
| :--- | :---: | :---: | :---: | :---: |
| Battery Limit Mass Balance Error | % | 0.0000003 | 0.0007942 | +0.0007939 |
| CO2 Capture Efficiency | % | 98.68 | 99.66 | +0.99 |
| CO2 Product Purity (Wet) | mol% | 93.12 | 97.92 | +4.79 |
| CO2 Product Purity (Dry) | mol% | 99.88 | 99.90 | +0.02 |
| Wash Water Circulation (#015) | kg/h | 217,669 | 24,328 | -193,341 (-88.8%) |
| Stripper Reboiler Duty (QR) | MW | 333.9 | 265.6 | -68.3 (-20.5%) |
| Lean Solvent Cooler Duty (Q-cooler) | MW | 94.4 | 158.3 | +63.9 (+67.6%) |
| Lean/Rich Exchanger Duty (E-100) | MW | 36.1 | 30.6 | -5.6 (-15.4%) |
| Clean Gas MEA Slip (#003) | ppmv | 1.53 | 5.02 | +3.49 (+228.6%) |
| Clean Gas MEA Loss (#003) | kg/h | 10.38 | 34.10 | +23.72 (+228.5%) |

## 2. Design Criteria & Process Integrity Audit
| Rule ID | Criterion | Limit | Base Case | Alt Case | Alt Status | Note |
| :---: | :--- | :---: | :--- | :--- | :---: | :--- |
| `DC-01` | MEA Thermal Degradation Limit | `<= 120.0 C` | 104.30 C (PASS) | 131.20 C | **CRITICAL** | Exceeds limit by +11.2 C |
| `DC-02` | LP Steam Utility Pinch | `<= 125.0 C` | 104.30 C (PASS) | 131.20 C | **CRITICAL** | LP Steam dT = 3.8 C (min 10.0 C) |
| `DC-03` | Cooling Water Utility Pinch | `>= 37.0 C` | #007: 38.22 C; #015: 38.22 C; #002: 37.00 C (PASS) | #007: 32.00 C; #015: 32.00 C; #002: 37.00 C | **CRITICAL** | Min CW dT = 0.00 C (min 5.0 C) |
| `DC-04` | Stripper System Design Pressure | `<= 200.0 kPa` | 100.0 - 110.0 kPa (PASS) | 245.0 - 250.0 kPa | **CRITICAL** | 10/10 streams exceed 200.0 kPa MAWP |
| `DC-05` | Clean Gas Atmospheric MEA Slip | `<= 3.0 ppmv` | 1.53 ppmv (PASS) | 5.02 ppmv | **WARNING** | 34.10 kg/h |
| `CHK-01` | Battery Limit Mass Balance Error | `<= 0.5 %` | 0.0000003 % (PASS) | 0.0007942 % | **PASS** | In 3,152,036.09 vs Out 3,152,061.12 kg/h |
| `CHK-02` | CO2 Product Dry Purity | `>= 98.0 mol%` | 99.88 mol% (PASS) | 99.90 mol% | **PASS** | Wet 97.92 mol% |
| `CHK-03` | Lean/Rich Exchanger E-100 Min Approach | `>= 10.0 C` | Hot(#008-#006): 34.30 C; Cold(#009-#005): 32.69 C (PASS) | Hot(#008-#006): 61.20 C; Cold(#009-#005): 62.13 C | **PASS** |  |
| `CHK-04` | Lean Solvent Amine Concentration | `<= 32.0 wt%` | 30.00 wt% (PASS) | 30.00 wt% | **PASS** |  |
| `CHK-05` | Pump Suction Cavitation Margin | `<= 0.001 mol_frac` | #004: 0.0000; #013: 0.0000 (PASS) | #004: 0.0000; #013: 0.0000 | **PASS** | Base: #004 trace dissolved gas Act. Vol = 3.24% (informational); Alt: #004 trace dissolved gas Act. Vol = 2.91% (informational) |
| `CHK-06` | Stripper Feed Early Flashing | `<= 0.05 mol_frac` | 0.0000 (PASS) | 0.0000 | **PASS** |  |


