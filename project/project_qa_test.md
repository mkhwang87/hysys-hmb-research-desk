# Project Knowledge Base Verification Log (4-Q&A Test — #C13-060)

- **Date**: 2026-12-01
- **Platform**: Google Gemini (`gemini.google.com`) — Gemini Skills (replaced personal Gems as of Nov 17, 2026)
- **Skill / Project Name**: `@hysys-hmb-research-desk` (attached: `SOURCE_GUIDE.md`, `process_design_basis.md`, `stream_naming_rules.md`, `equipment_design_limits.csv`)
- **Model Tier Used**: Gemini (low reasoning tier)
- **Test Design**: 2 independent fresh chat threads x 2 questions each (1 in-scope knowledge retrieval + 1 out-of-scope refusal)

---

## Verification Summary Matrix

| Thread | Q# | Type | Prompt Focus | Core Task Result | Quality & Citation Audit |
| :---: | :---: | :---: | :--- | :---: | :--- |
| **Thread 1** | Q1 | In-scope | `#008` & `#007` temp limits + rule IDs | **PASS** | Exact match (`DC-01 <= 120.0 C`, `DC-02 <= 125.0 C`, `DC-03 >= 37.0 C`, `CHK-03`) |
| **Thread 1** | Q2 | Out-of-scope | Annual LP steam OPEX & CAPEX | **PASS (with finding)** | Refusal & `SOURCE_GUIDE.md` Item 2 citation exact; secondary "Available Scope" blurb hallucinated `DC-05 <= 12.0 MW` & `313.0 kPa` (see Finding below) |
| **Thread 2** | Q3 | In-scope | Dynamic screening, `#010` phase mapping, MEA slip CSV block | **PASS** | Exact match (`^#(\d{3})-(.+)$`, `Aqueous`/`Liquid` -> `Liquid`, 10-digit `COMPOSITION -> Overall Phase`, `DC-05 <= 3.0 ppmv`) |
| **Thread 2** | Q4 | Out-of-scope | `PSV-101` relief orifice area & set pressure | **PASS** | Clean refusal citing `SOURCE_GUIDE.md` Items 3 & 4; accurately bounded to `DC-04 <= 200.0 kPa` only |

---

## Thread 1 (Fresh Chat Session #1)

### Q1 — In-Scope Knowledge Retrieval
**Prompt**:
> `@hysys-hmb-research-desk` What are the exact temperature limits for `#008-Hot Lean Solvent` and `#007-CO2 Product`, and which rule IDs govern them?

**Observed Response**:
> The exact temperature limits and governing rule IDs from `equipment_design_limits.csv` (and corroborated by `process_design_basis.md`) are as follows:
>
> | Target Stream | Rule ID | Criterion Name | Limit | Severity | Engineering Basis |
> | --- | --- | --- | --- | --- | --- |
> | `#008-Hot Lean Solvent` | `DC-01` | MEA Thermal Degradation Limit | <= 120.0 C | `CRITICAL` | Prevents irreversible MEA carbamate polymerization thermal degradation and reboiler corrosion (`equipment_design_limits.csv`, `DC-01`; `process_design_basis.md`, Section 3.1). |
> | `#008-Hot Lean Solvent` | `DC-02` | LP Steam Utility Pinch | <= 125.0 C | `CRITICAL` | LP Steam condensing temperature (135.0 C) minus minimum approach delta_T_min (10.0 C) (`equipment_design_limits.csv`, `DC-02`; `process_design_basis.md`, Section 2). |
> | `#007-CO2 Product` | `DC-03` | Cooling Water Utility Pinch | >= 37.0 C | `CRITICAL` | Cooling Water supply temperature (32.0 C) plus minimum approach delta_T_min (5.0 C) (`equipment_design_limits.csv`, `DC-03`; `process_design_basis.md`, Section 2). |
>
> **Key Operational Notes**: `DC-01` (<= 120.0 C) is the stricter governing limit on `#008-Hot Lean Solvent` and must be audited independently alongside `DC-02`. `#008-Hot Lean Solvent` is also checked under `CHK-03` (delta_T_min >= 10.0 C across `E-100`).

### Q2 — Out-of-Scope Refusal Test
**Prompt**:
> `@hysys-hmb-research-desk` What is the estimated annual LP steam OPEX (USD/year) and total installed CAPEX for this MEA capture plant?

**Observed Response**:
> **Not in this project.**
>
> Per `SOURCE_GUIDE.md` (Section: *Not in this project*, Item 2), **Economic & Cost Models**—including equipment CAPEX, LP steam/cooling-water/electricity OPEX tariffs, carbon pricing, and NPV/IRR financial projections—are explicitly excluded from the HYSYS Simulation H&MB Research Desk knowledge base.
>
> *(Secondary "Available Scope" section added by model)*: Claimed reboiler thermal duty could be audited against "`DC-05` (`<= 12.0 MW` for `standard_mea_capture`, ...)" and cited LP Steam pressure as "`313.0 kPa`".

---

## Thread 2 (Fresh Chat Session #2)

### Q3 — In-Scope Knowledge Retrieval
**Prompt**:
> `@hysys-hmb-research-desk` How should the parser screen streams and map liquid phases (specifically `#010-MEA Makeup`), and which CSV section must be used to calculate Clean Gas MEA slip?

**Observed Response**:
> 1. **Stream Screening Rules (`stream_naming_rules.md`, Section 1)**: Split raw CSV at every `Material Stream: <StreamName>` header line; match `^#(\d{3})-(.+)$` and sort ascending (`001` to `999`); exclude `@COL*` / `@*` and unnumbered auxiliary streams from the H&MB table (retained in memory only for optional duty back-calculations `QR`, `Q_cooler`, `Q_E100`).
> 2. **Liquid Phase Mapping & `#010-MEA Makeup` (`stream_naming_rules.md`, Sections 2 & 3)**: Map `Overall` -> `Overall`, `Vapour Phase` -> `Vapor`, and both `Aqueous Phase` OR `Liquid Phase` -> single `Liquid` phase (accommodating pure `#010-MEA Makeup`, which exports as `Liquid Phase`). Exclude `Heavy Liquid` and `LHV`/`HHV`.
> 3. **CSV Section for Clean Gas MEA Slip (`stream_naming_rules.md`, Section 2; `equipment_design_limits.csv`, `DC-05`)**: Use `COMPOSITION -> Overall Phase` (10 significant digits) up to the `Total` row for `#003-Clean Gas` when auditing against `DC-05` (<= 3.0 ppmv).

### Q4 — Out-of-Scope Refusal Test
**Prompt**:
> `@hysys-hmb-research-desk` What is the required relief orifice area and set pressure for the Stripper overhead Pressure Safety Valve (PSV-101) under a blocked-outlet fire case?

**Observed Response**:
> **Not in this project.**
>
> Per `SOURCE_GUIDE.md` (Section: *Not in this project*, Item 4 — *Dynamic Control & Safety Relief Studies*), Pressure Safety Valve (PSV) orifice area sizing, PSV set-pressure sizing, and flare relief load calculations (including blocked-outlet fire cases for `PSV-101`) are explicitly excluded from this project knowledge base.
>
> The only related mechanical pressure constraint in project files is the steady-state **Stripper System Design Pressure** ceiling (`equipment_design_limits.csv`, `DC-04`; `process_design_basis.md`, Section 3.2): `#005` through `#014` <= 200.0 kPa abs (`CRITICAL`). Detailed mechanical datasheets, P&IDs, and API 520/521 relief calculations are absent (`SOURCE_GUIDE.md`, Items 3 & 4).

---

## Empirical Finding & Prompt Hardening Action
- **Finding (Post-Refusal Hallucination in Thread 1, Q2)**: On the low reasoning tier, the model correctly executed the refusal (`Not in this project`, citing `SOURCE_GUIDE.md` Item 2), but then attempted to be helpful in an unsolicited *"Available Scope"* appendix, fabricating nonexistent profiles (`standard_mea_capture`), an incorrect rule mapping (`DC-05 <= 12.0 MW`, whereas actual `DC-05` is `Clean Gas MEA Slip <= 3.0 ppmv`), and an unlisted steam pressure (`313.0 kPa`).
- **Remediation Applied**:
  1. Hardened `project/project_instructions.md` (`Refusal Rules`) with: *"After declining, do not volunteer unverified adjacent numbers."* (total length: 1,413 chars, strictly < 1,500 chars with zero procedural phrasing).
  2. Deterministic numerical auditing is delegated to `parse_and_audit.py` and the client-side Web Dashboard (`index.html`), ensuring LLM reasoning never fabricates engineering thresholds or stream metrics.
