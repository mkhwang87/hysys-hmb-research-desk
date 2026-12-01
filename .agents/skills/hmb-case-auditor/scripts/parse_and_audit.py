#!/usr/bin/env python3
"""
HYSYS Simulation H&MB Research Desk - Universal Multi-Block CSV Parser & Audit Engine
Pure Python standard library (zero external dependencies).
"""

import argparse
import csv
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

STREAM_HEADER_RE = re.compile(r"^Material Stream:\s*([^,]+),\s*Fluid Package:(.*)$")
NUMBERED_STREAM_RE = re.compile(r"^#(\d{3})-(.+)$")

EPC_CONDITIONS: List[Tuple[str, str, str]] = [
    ("Vapour / Phase Fraction", "Vapour / Phase Fraction", "mol frac"),
    ("Temperature: (C)", "Temperature", "C"),
    ("Pressure: (kPa)", "Pressure", "kPa"),
    ("Molar Flow (kgmole/h)", "Molar Flow", "kgmole/h"),
    ("Mass Flow (kg/h)", "Mass Flow", "kg/h"),
    ("Std Ideal Liq Vol Flow (m3/h)", "Std Ideal Liq Vol Flow", "m3/h"),
    ("Molar Enthalpy (kJ/kgmole)", "Molar Enthalpy", "kJ/kgmole"),
    ("Heat Flow (kJ/h)", "Heat Flow", "kJ/h"),
]

EPC_PROPERTIES: List[Tuple[str, str, str]] = [
    ("Molecular Weight", "Molecular Weight", "kg/kgmole"),
    ("Mass Density (kg/m3)", "Mass Density", "kg/m3"),
    ("Act. Volume Flow (m3/h)", "Act. Volume Flow", "m3/h"),
    ("Mass Enthalpy (kJ/kg)", "Mass Enthalpy", "kJ/kg"),
    ("Mass Heat Capacity (kJ/kg-C)", "Mass Heat Capacity", "kJ/kg-C"),
    ("CO2 Loading", "CO2 Loading", "mol/mol"),
    ("Phase Fraction [Act. Vol. Basis]", "Phase Fraction [Act. Vol. Basis]", "vol frac"),
    ("Std. Gas Flow (STD_m3/h)", "Std. Gas Flow", "STD_m3/h"),
    ("Z Factor", "Z Factor", "-"),
    ("Cp/Cv", "Cp/Cv", "-"),
    ("Surface Tension (dyne/cm)", "Surface Tension", "dyne/cm"),
    ("Thermal Conductivity (W/m-K)", "Thermal Conductivity", "W/m-K"),
    ("Viscosity (cP)", "Viscosity", "cP"),
]

ACID_GAS_KEYS = [("Amine Strength (wt %)", "wt%"), ("CO2 Loading", "mol/mol"), ("CO2 Composition (Mole %)", "mol%")]


def _to_float(val: Optional[str]) -> Optional[float]:
    if val is None or not val.strip():
        return None
    try:
        return float(val.strip())
    except ValueError:
        return None


def parse_hysys_streams_report(filepath: Path) -> Dict[str, Any]:
    """Dynamically parse any unstructured multi-block Aspen HYSYS Streams Report CSV."""
    lines = Path(filepath).read_text(encoding="utf-8-sig", errors="replace").splitlines()
    blocks: List[Tuple[str, str, List[str]]] = []
    cur_name, cur_fp, cur_lines = None, "", []

    for line in lines:
        m = STREAM_HEADER_RE.match(line)
        if m:
            if cur_name is not None:
                blocks.append((cur_name, cur_fp, cur_lines))
            cur_name, cur_fp, cur_lines = m.group(1).strip(), m.group(2).strip(), [line]
        elif cur_name is not None:
            cur_lines.append(line)
    if cur_name is not None:
        blocks.append((cur_name, cur_fp, cur_lines))

    streams: Dict[str, Dict[str, Any]] = {}
    all_components: List[str] = []

    for name, fluid_pkg, blines in blocks:
        sdata: Dict[str, Any] = {
            "name": name, "fluid_package": fluid_pkg, "property_package": "",
            "conditions": {}, "properties": {}, "composition": {}, "acid_gas": {},
            "unit_ops": {"feed_to": "", "product_from": "", "logical": ""},
            "raw_liquid_phase_label": None,
        }
        section, phase_map, in_overall_comp, comp_hdr = None, {}, False, False

        for row in list(csv.reader(blines))[1:]:
            if not row or all(c.strip() == "" for c in row):
                continue
            c0 = row[0].strip()
            if c0 == "" and len(row) > 1 and row[1].strip().startswith("Property Package:"):
                sdata["property_package"] = row[1].strip().split(":", 1)[1].strip()
                continue
            if c0 in ("CONDITIONS", "PROPERTIES", "COMPOSITION", "K VALUE", "FUGACITY",
                      "Streams Acid Gas Performance", "UNIT OPERATIONS", "UTILITIES", "PROCESS UTILITY"):
                section, phase_map, in_overall_comp, comp_hdr = c0, {}, False, False
                continue

            if section in ("CONDITIONS", "PROPERTIES"):
                if c0 == "" and any(c.strip() == "Overall" for c in row[1:]):
                    phase_map = {}
                    for idx, col in enumerate(row):
                        cl = col.strip()
                        if cl == "Overall":
                            phase_map[idx] = "Overall"
                        elif cl in ("Vapour Phase", "Vapor Phase"):
                            phase_map[idx] = "Vapor"
                        elif cl in ("Aqueous Phase", "Liquid Phase"):
                            phase_map[idx] = "Liquid"
                            if sdata["raw_liquid_phase_label"] is None:
                                sdata["raw_liquid_phase_label"] = cl
                    continue
                if phase_map and c0:
                    entry: Dict[str, Optional[float]] = {"Overall": None, "Vapor": None, "Liquid": None}
                    for idx, pname in phase_map.items():
                        if idx < len(row):
                            v = _to_float(row[idx])
                            if v is not None:
                                entry[pname] = v
                    (sdata["conditions"] if section == "CONDITIONS" else sdata["properties"])[c0] = entry

            elif section == "COMPOSITION":
                if c0.startswith("Overall Phase"):
                    in_overall_comp, comp_hdr = True, False
                elif c0 in ("Vapour Phase", "Vapor Phase", "Aqueous Phase", "Liquid Phase", "Heavy Liquid"):
                    in_overall_comp = False
                elif in_overall_comp:
                    if c0 == "COMPONENTS":
                        comp_hdr = True
                    elif comp_hdr and c0 and len(row) >= 5:
                        sdata["composition"][c0] = {
                            "molar_flow": _to_float(row[1]), "mole_frac": _to_float(row[2]),
                            "mass_flow": _to_float(row[3]), "mass_frac": _to_float(row[4]),
                            "liq_vol_flow": _to_float(row[5]) if len(row) > 5 else None,
                            "liq_vol_frac": _to_float(row[6]) if len(row) > 6 else None,
                        }
                        if c0 != "Total" and c0 not in all_components:
                            all_components.append(c0)

            elif section == "Streams Acid Gas Performance":
                for cell in row:
                    m = re.match(r"^(.+?)\s+([-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?)$", cell.strip())
                    if m:
                        sdata["acid_gas"][m.group(1).strip()] = float(m.group(2))

            elif section == "UNIT OPERATIONS" and c0 != "FEED TO":
                sdata["unit_ops"]["feed_to"] = row[0].strip() if len(row) > 0 else ""
                sdata["unit_ops"]["product_from"] = row[1].strip() if len(row) > 1 else ""
                sdata["unit_ops"]["logical"] = row[2].strip() if len(row) > 2 else ""

        streams[name] = sdata

    screened = sorted(
        [n for n in streams if NUMBERED_STREAM_RE.match(n)],
        key=lambda s: int(NUMBERED_STREAM_RE.match(s).group(1)),
    )
    return {
        "source_file": Path(filepath).name, "total_streams": len(streams),
        "screened_names": screened, "excluded_names": [n for n in streams if not NUMBERED_STREAM_RE.match(n)],
        "components": all_components, "streams": streams,
    }


def _fmt(val: Optional[float], digits: int = 6) -> str:
    if val is None:
        return ""
    return "0" if val == 0.0 else f"{val:.{digits}g}"


def export_hmb_csv(parsed: Dict[str, Any], out_path: Path) -> Path:
    """Export dynamically screened streams in EPC-standard Total / Vapor / Liquid / Compositions H&MB layout."""
    screened, streams, comps = parsed["screened_names"], parsed["streams"], parsed["components"]
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    stream_nums, stream_descs = [], []
    for s in screened:
        m = NUMBERED_STREAM_RE.match(s)
        stream_nums.append(f"#{m.group(1)}" if m else s)
        stream_descs.append(m.group(2).strip() if m else s)

    def get_c(s: str, key: str, phase: str) -> str:
        return _fmt(streams[s]["conditions"].get(key, {}).get(phase))

    def get_p(s: str, key: str, phase: str) -> str:
        return _fmt(streams[s]["properties"].get(key, {}).get(phase))

    with out_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Stream Number", ""] + stream_nums)
        w.writerow(["Stream Description", ""] + stream_descs)

        w.writerow(["Total Properties", ""] + [""] * len(screened))
        w.writerow(["Mole Fraction Vapor", "mol frac"] + [get_c(s, "Vapour / Phase Fraction", "Overall") for s in screened])
        w.writerow(["Temperature", "C"] + [get_c(s, "Temperature: (C)", "Overall") for s in screened])
        w.writerow(["Pressure", "kPa"] + [get_c(s, "Pressure: (kPa)", "Overall") for s in screened])
        w.writerow(["Molar Flow", "kgmole/h"] + [get_c(s, "Molar Flow (kgmole/h)", "Overall") for s in screened])
        w.writerow(["Actual Volumetric Flow", "m3/h"] + [get_p(s, "Act. Volume Flow (m3/h)", "Overall") for s in screened])
        w.writerow(["Mass Flow", "kg/h"] + [get_c(s, "Mass Flow (kg/h)", "Overall") for s in screened])
        w.writerow(["Mass Density", "kg/m3"] + [get_p(s, "Mass Density (kg/m3)", "Overall") for s in screened])
        w.writerow(["Mass Enthalpy", "kJ/kg"] + [get_p(s, "Mass Enthalpy (kJ/kg)", "Overall") for s in screened])

        w.writerow(["Vapor Properties", ""] + [""] * len(screened))
        w.writerow(["Actual Volumetric Flow", "m3/h"] + [get_p(s, "Act. Volume Flow (m3/h)", "Vapor") for s in screened])
        w.writerow(["Mass Flow", "kg/h"] + [get_c(s, "Mass Flow (kg/h)", "Vapor") for s in screened])
        w.writerow(["Mass Density", "kg/m3"] + [get_p(s, "Mass Density (kg/m3)", "Vapor") for s in screened])
        w.writerow(["Mass Heat Capacity", "kJ/kg-C"] + [get_p(s, "Mass Heat Capacity (kJ/kg-C)", "Vapor") for s in screened])
        w.writerow(["Thermal Conductivity", "W/m-K"] + [get_p(s, "Thermal Conductivity (W/m-K)", "Vapor") for s in screened])
        w.writerow(["Dynamic Viscosity", "cP"] + [get_p(s, "Viscosity (cP)", "Vapor") for s in screened])
        w.writerow(["Molecular Weight", "kg/kgmole"] + [get_p(s, "Molecular Weight", "Vapor") for s in screened])
        w.writerow(["Compressibility", "-"] + [get_p(s, "Z Factor", "Vapor") for s in screened])

        w.writerow(["Liquid Properties", ""] + [""] * len(screened))
        w.writerow(["Actual Volumetric Flow", "m3/h"] + [get_p(s, "Act. Volume Flow (m3/h)", "Liquid") for s in screened])
        w.writerow(["Mass Flow", "kg/h"] + [get_c(s, "Mass Flow (kg/h)", "Liquid") for s in screened])
        w.writerow(["Mass Density", "kg/m3"] + [get_p(s, "Mass Density (kg/m3)", "Liquid") for s in screened])
        w.writerow(["Mass Heat Capacity", "kJ/kg-C"] + [get_p(s, "Mass Heat Capacity (kJ/kg-C)", "Liquid") for s in screened])
        w.writerow(["Thermal Conductivity", "W/m-K"] + [get_p(s, "Thermal Conductivity (W/m-K)", "Liquid") for s in screened])
        w.writerow(["Dynamic Viscosity", "cP"] + [get_p(s, "Viscosity (cP)", "Liquid") for s in screened])
        w.writerow(["Surface Tension", "dyne/cm"] + [get_p(s, "Surface Tension (dyne/cm)", "Liquid") for s in screened])

        w.writerow(["Compositions", "Mole Frac."] + [""] * len(screened))
        for comp in comps + ["Total"]:
            w.writerow([comp, "mol frac"] + [_fmt(streams[s]["composition"].get(comp, {}).get("mole_frac"), 10) for s in screened])

        if any(streams[s]["acid_gas"] for s in screened):
            w.writerow(["Acid Gas Performance", ""] + [""] * len(screened))
            for key, unit in [("Amine Strength (wt %)", "wt%"), ("CO2 Loading", "mol/mol")]:
                w.writerow([key, unit] + [_fmt(streams[s]["acid_gas"].get(key)) for s in screened])
    return out_path


def load_design_limits(limits_csv: Path, profile: str = "MEA_CO2_Capture") -> List[Dict[str, Any]]:
    rules = []
    with Path(limits_csv).open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row.get("process_profile", "").strip() == profile:
                row["limit_value_float"] = float(row["limit_value"])
                rules.append(row)
    return rules


def _cmp(v: float, op: str, lim: float) -> bool:
    return {"<=": v <= lim + 1e-12, ">=": v >= lim - 1e-12, "<": v < lim, ">": v > lim}[op]


def _find_stream(streams: Dict[str, Any], token: str) -> Optional[str]:
    tok = token.strip()
    return tok if tok in streams else next((n for n in streams if n.startswith(tok)), None)


def compute_kpis(parsed: Dict[str, Any]) -> Dict[str, Any]:
    s, kpis = parsed["streams"], {}
    in_k, out_k = ["#001-Flue Gas", "#010-MEA Makeup", "#011-Water Makeup"], ["#003-Clean Gas", "#007-CO2 Product", "#012-Solvent Purge"]
    if all(k in s for k in in_k + out_k):
        m_in = sum(s[k]["composition"]["Total"]["mass_flow"] for k in in_k)
        m_out = sum(s[k]["composition"]["Total"]["mass_flow"] for k in out_k)
        kpis["mass_balance"] = {"in_kgh": m_in, "out_kgh": m_out, "error_pct": abs(m_in - m_out) / m_in * 100.0 if m_in else 0.0}
    if "#001-Flue Gas" in s and "#003-Clean Gas" in s:
        c_in = s["#001-Flue Gas"]["composition"].get("CO2", {}).get("mass_flow")
        c_out = s["#003-Clean Gas"]["composition"].get("CO2", {}).get("mass_flow")
        if c_in and c_out is not None:
            kpis["co2_capture_rate_pct"] = (1.0 - c_out / c_in) * 100.0
    if "#007-CO2 Product" in s:
        c7 = s["#007-CO2 Product"]["composition"]
        co2_m, h2o_m, tot_m = c7.get("CO2", {}).get("molar_flow"), c7.get("H2O", {}).get("molar_flow") or 0.0, c7.get("Total", {}).get("molar_flow")
        if co2_m is not None and tot_m:
            kpis["co2_purity_wet_mol_pct"] = co2_m / tot_m * 100.0
            if tot_m - h2o_m > 0:
                kpis["co2_purity_dry_mol_pct"] = co2_m / (tot_m - h2o_m) * 100.0
    if "#003-Clean Gas" in s:
        c3 = s["#003-Clean Gas"]["composition"]
        mea_m, tot_m = c3.get("MEAmine", {}).get("molar_flow"), c3.get("Total", {}).get("molar_flow")
        if mea_m is not None and tot_m:
            kpis["mea_slip_ppmv"] = (mea_m / tot_m) * 1e6
            kpis["mea_slip_kgh"] = c3.get("MEAmine", {}).get("mass_flow")
    if "#015-Wash Water AbsIn" in s:
        kpis["wash_water_kgh"] = s["#015-Wash Water AbsIn"]["composition"]["Total"]["mass_flow"]
    if all(k in s for k in ("Boilup @COL2", "Bottom1 @COL2", "To Reboiler @COL2")):
        kpis["reboiler_duty_mw"] = (
            s["Boilup @COL2"]["conditions"]["Heat Flow (kJ/h)"]["Overall"]
            + s["Bottom1 @COL2"]["conditions"]["Heat Flow (kJ/h)"]["Overall"]
            - s["To Reboiler @COL2"]["conditions"]["Heat Flow (kJ/h)"]["Overall"]
        ) / 3.6e6
    if "#014-Lean Solvent Pumped" in s and "To RCY" in s:
        kpis["lean_cooler_duty_mw"] = (
            s["#014-Lean Solvent Pumped"]["conditions"]["Heat Flow (kJ/h)"]["Overall"]
            - s["To RCY"]["conditions"]["Heat Flow (kJ/h)"]["Overall"]
        ) / 3.6e6
    if all(k in s for k in ("#008-Hot Lean Solvent", "#009-Warm Lean Solvent", "#005-Rich Solvent Pump Out", "#006-Rich Solvent Stripin")):
        kpis["e100_duty_mw"] = (s["#008-Hot Lean Solvent"]["conditions"]["Heat Flow (kJ/h)"]["Overall"] - s["#009-Warm Lean Solvent"]["conditions"]["Heat Flow (kJ/h)"]["Overall"]) / 3.6e6
        kpis["e100_dt_hot_c"] = s["#008-Hot Lean Solvent"]["conditions"]["Temperature: (C)"]["Overall"] - s["#006-Rich Solvent Stripin"]["conditions"]["Temperature: (C)"]["Overall"]
        kpis["e100_dt_cold_c"] = s["#009-Warm Lean Solvent"]["conditions"]["Temperature: (C)"]["Overall"] - s["#005-Rich Solvent Pump Out"]["conditions"]["Temperature: (C)"]["Overall"]
        kpis["e100_dt_min_c"] = min(kpis["e100_dt_hot_c"], kpis["e100_dt_cold_c"])
    if "#004-Rich Solvent Abs Out" in s:
        av = s["#004-Rich Solvent Abs Out"]["properties"].get("Phase Fraction [Act. Vol. Basis]", {}).get("Overall")
        if av is not None:
            kpis["pump_004_act_vol_gas_pct"] = av * 100.0
    return kpis


def audit_case(parsed: Dict[str, Any], rules: List[Dict[str, Any]]) -> Dict[str, Any]:
    s, kpis, findings = parsed["streams"], compute_kpis(parsed), []
    for r in rules:
        rid, cat, cname, param, op, lim, unit, sev = (
            r["rule_id"], r["category"], r["criterion_name"], r["parameter"],
            r["operator"], r["limit_value_float"], r["unit"], r["severity"],
        )
        meas: List[Tuple[str, float]] = []
        note = ""
        if param in ("Temperature", "Pressure", "Molar_Vapour_Fraction", "Amine_Strength"):
            for tok in r["target_streams"].split(";"):
                sn = _find_stream(s, tok)
                if not sn:
                    continue
                if param == "Temperature":
                    v = s[sn]["conditions"].get("Temperature: (C)", {}).get("Overall")
                elif param == "Pressure":
                    v = s[sn]["conditions"].get("Pressure: (kPa)", {}).get("Overall")
                elif param == "Molar_Vapour_Fraction":
                    v = s[sn]["conditions"].get("Vapour / Phase Fraction", {}).get("Overall")
                    if sn == "#004-Rich Solvent Abs Out" and "pump_004_act_vol_gas_pct" in kpis:
                        note = f"#004 trace dissolved gas Act. Vol = {kpis['pump_004_act_vol_gas_pct']:.2f}% (informational)"
                else:
                    v = s[sn]["acid_gas"].get("Amine Strength (wt %)")
                if v is not None:
                    meas.append((sn, v))
        elif param == "MEA_Slip" and "mea_slip_ppmv" in kpis:
            meas.append(("#003-Clean Gas", kpis["mea_slip_ppmv"]))
            note = f"{kpis.get('mea_slip_kgh', 0.0):.2f} kg/h"
        elif param == "Mass_Balance_Error" and "mass_balance" in kpis:
            mb = kpis["mass_balance"]
            meas.append(("Plant Battery Limit", mb["error_pct"]))
            note = f"In {mb['in_kgh']:,.2f} vs Out {mb['out_kgh']:,.2f} kg/h"
        elif param == "CO2_Dry_Mole_Pct" and "co2_purity_dry_mol_pct" in kpis:
            meas.append(("#007-CO2 Product", kpis["co2_purity_dry_mol_pct"]))
            note = f"Wet {kpis.get('co2_purity_wet_mol_pct', 0.0):.2f} mol%"
        elif param == "Delta_T_Min" and "e100_dt_min_c" in kpis:
            meas.extend([("Hot(#008-#006)", kpis["e100_dt_hot_c"]), ("Cold(#009-#005)", kpis["e100_dt_cold_c"])])

        if not meas:
            findings.append({"rule_id": rid, "category": cat, "criterion_name": cname, "status": "N/A",
                             "severity": sev, "limit": f"{op} {lim} {unit}", "measured": "Target stream(s) absent",
                             "violating_streams": [], "note": note})
            continue

        viol = [(sn, v) for sn, v in meas if not _cmp(v, op, lim)]
        passed = len(viol) == 0
        if len(meas) == 1:
            v0 = meas[0][1]
            mstr = f"{v0:.7f} %" if param == "Mass_Balance_Error" else (f"{v0:.4f}" if param == "Molar_Vapour_Fraction" else f"{v0:.2f} {unit}")
        elif param == "Pressure":
            mstr = f"{min(v for _, v in meas):.1f} - {max(v for _, v in meas):.1f} {unit}"
        elif param == "Delta_T_Min":
            mstr = "; ".join(f"{sn}: {v:.2f} {unit}" for sn, v in meas)
        elif param == "Molar_Vapour_Fraction":
            mstr = "; ".join(f"{sn.split('-')[0]}: {v:.4f}" for sn, v in meas)
        else:
            mstr = "; ".join(f"{sn.split('-')[0]}: {v:.2f} {unit}" for sn, v in meas)

        if rid == "DC-01" and not passed:
            note = f"Exceeds limit by +{meas[0][1] - lim:.1f} C"
        elif rid == "DC-02":
            note = f"LP Steam dT = {135.0 - meas[0][1]:.1f} C (min 10.0 C)"
        elif rid == "DC-03":
            note = f"Min CW dT = {min(v for _, v in meas) - 32.0:.2f} C (min 5.0 C)"
        elif rid == "DC-04" and not passed:
            note = f"{len(viol)}/{len(meas)} streams exceed {lim:.1f} {unit} MAWP"

        findings.append({"rule_id": rid, "category": cat, "criterion_name": cname,
                         "status": "PASS" if passed else sev, "severity": sev, "limit": f"{op} {lim} {unit}",
                         "measured": mstr, "violating_streams": [f"{sn} ({v:.2f} {unit})" for sn, v in viol], "note": note})

    dc_v = sum(1 for f in findings if f["category"] == "Design Criteria" and f["status"] not in ("PASS", "N/A"))
    tot_v = sum(1 for f in findings if f["status"] not in ("PASS", "N/A"))
    return {
        "source_file": parsed["source_file"], "total_streams": parsed["total_streams"],
        "screened_count": len(parsed["screened_names"]), "excluded_count": len(parsed["excluded_names"]),
        "screened_streams": parsed["screened_names"], "components": parsed["components"],
        "kpis": kpis, "findings": findings, "design_criteria_violations": dc_v, "total_violations": tot_v,
    }


def render_markdown_audit(base: Dict[str, Any], alt: Optional[Dict[str, Any]] = None) -> str:
    out = [
        "# Primary H&MB Case Audit Report (Deterministic Engine Output)", "",
        f"- **Base Case File**: `{base['source_file']}` (`{base['screened_count']}` screened / `{base['total_streams']}` total streams)",
    ]
    if alt:
        out.append(f"- **Alt Case File**: `{alt['source_file']}` (`{alt['screened_count']}` screened / `{alt['total_streams']}` total streams)")
    out.append(f"- **Dynamically Discovered Components**: `{', '.join(base['components'])}`")
    out.append(f"- **Base Design Criteria Violations**: **{base['design_criteria_violations']}**")
    if alt:
        out.append(f"- **Alt Design Criteria Violations**: **{alt['design_criteria_violations']}**")
    out.extend(["", "## 1. Key Process KPIs & Auxiliary Heat Duties"])
    if alt:
        out.extend(["| Metric | Unit | Base Case | Alt Case | Delta (Alt - Base) |", "| :--- | :---: | :---: | :---: | :---: |"])
    else:
        out.extend(["| Metric | Unit | Base Case |", "| :--- | :---: | :---: |"])

    bk, ak = base["kpis"], (alt["kpis"] if alt else {})
    rows = [
        ("Battery Limit Mass Balance Error", "%", bk.get("mass_balance", {}).get("error_pct"), ak.get("mass_balance", {}).get("error_pct"), ".7f", False),
        ("CO2 Capture Efficiency", "%", bk.get("co2_capture_rate_pct"), ak.get("co2_capture_rate_pct"), ".2f", False),
        ("CO2 Product Purity (Wet)", "mol%", bk.get("co2_purity_wet_mol_pct"), ak.get("co2_purity_wet_mol_pct"), ".2f", False),
        ("CO2 Product Purity (Dry)", "mol%", bk.get("co2_purity_dry_mol_pct"), ak.get("co2_purity_dry_mol_pct"), ".2f", False),
        ("Wash Water Circulation (#015)", "kg/h", bk.get("wash_water_kgh"), ak.get("wash_water_kgh"), ",.0f", True),
        ("Stripper Reboiler Duty (QR)", "MW", bk.get("reboiler_duty_mw"), ak.get("reboiler_duty_mw"), ".1f", True),
        ("Lean Solvent Cooler Duty (Q-cooler)", "MW", bk.get("lean_cooler_duty_mw"), ak.get("lean_cooler_duty_mw"), ".1f", True),
        ("Lean/Rich Exchanger Duty (E-100)", "MW", bk.get("e100_duty_mw"), ak.get("e100_duty_mw"), ".1f", True),
        ("Clean Gas MEA Slip (#003)", "ppmv", bk.get("mea_slip_ppmv"), ak.get("mea_slip_ppmv"), ".2f", True),
        ("Clean Gas MEA Loss (#003)", "kg/h", bk.get("mea_slip_kgh"), ak.get("mea_slip_kgh"), ".2f", True),
    ]
    for label, unit, bv, av, fmt, pct in rows:
        bs = f"{bv:{fmt}}" if bv is not None else "N/A"
        if not alt:
            out.append(f"| {label} | {unit} | {bs} |")
        else:
            as_ = f"{av:{fmt}}" if av is not None else "N/A"
            if bv is not None and av is not None:
                d = av - bv
                ds = f"{d:+{fmt}} ({d / bv * 100:+.1f}%)" if (pct and bv != 0) else f"{d:+{fmt}}"
            else:
                ds = "N/A"
            out.append(f"| {label} | {unit} | {bs} | {as_} | {ds} |")

    out.extend(["", "## 2. Design Criteria & Process Integrity Audit"])
    if alt:
        out.extend(["| Rule ID | Criterion | Limit | Base Case | Alt Case | Alt Status | Note |",
                    "| :---: | :--- | :---: | :--- | :--- | :---: | :--- |"])
        for bf, af in zip(base["findings"], alt["findings"]):
            note = f"Base: {bf['note']}; Alt: {af['note']}" if (bf["rule_id"] == "CHK-05" and bf["note"] and af["note"]) else (af["note"] or bf["note"])
            out.append(f"| `{bf['rule_id']}` | {bf['criterion_name']} | `{bf['limit']}` | {bf['measured']} ({bf['status']}) | {af['measured']} | **{af['status']}** | {note} |")
    else:
        out.extend(["| Rule ID | Criterion | Limit | Measured | Status | Note |",
                    "| :---: | :--- | :---: | :--- | :---: | :--- |"])
        for bf in base["findings"]:
            out.append(f"| `{bf['rule_id']}` | {bf['criterion_name']} | `{bf['limit']}` | {bf['measured']} | **{bf['status']}** | {bf['note']} |")
    out.append("")
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description="Parse Aspen HYSYS Streams Report CSVs and audit Design Criteria.")
    ap.add_argument("--base", required=True, help="Path to Base Case (or single case) HYSYS Streams Report CSV")
    ap.add_argument("--alt", default=None, help="Optional path to Alt Case HYSYS Streams Report CSV")
    ap.add_argument("--limits", default="project/equipment_design_limits.csv", help="Path to equipment_design_limits.csv")
    ap.add_argument("--profile", default="MEA_CO2_Capture", help="Process profile inside limits CSV")
    ap.add_argument("--out-dir", default=None, help="Optional output directory to write HMB CSVs and audit report")
    ap.add_argument("--json", action="store_true", help="Print structured JSON summary to stdout")
    args = ap.parse_args()

    base_p = parse_hysys_streams_report(Path(args.base))
    rules = load_design_limits(Path(args.limits), args.profile) if Path(args.limits).exists() else []
    base_a = audit_case(base_p, rules)
    alt_p = parse_hysys_streams_report(Path(args.alt)) if args.alt else None
    alt_a = audit_case(alt_p, rules) if alt_p else None
    md = render_markdown_audit(base_a, alt_a)

    if args.out_dir:
        od = Path(args.out_dir)
        od.mkdir(parents=True, exist_ok=True)
        export_hmb_csv(base_p, od / "HMB_Base_Case.csv")
        if alt_p:
            export_hmb_csv(alt_p, od / "HMB_Alt_Case.csv")
        (od / "audit_summary.json").write_text(json.dumps({"base": base_a, "alt": alt_a}, indent=2), encoding="utf-8")
        (od / "audit_report_primary.md").write_text(md, encoding="utf-8")

    print(json.dumps({"base": base_a, "alt": alt_a}, indent=2) if args.json else md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
