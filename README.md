# HYSYS Simulation H&MB Research Desk

> **Official One-Sentence Definition (#C13-150)**: The **HYSYS Simulation H&MB Research Desk** is a Zero-API-Key, human-in-the-loop chemical engineering workspace that deterministically parses unstructured Aspen HYSYS Streams Report CSVs into EPC-standard 2-phase (Vapor/Liquid) H&MB tables, audits configurable Design Criteria, and pairs client-side verification with an open-standard `SKILL.md` AI auditor (`hmb-case-auditor`) for thermodynamic root-cause diagnosis and safe process redesign.

- **Live Web Dashboard (GitHub Pages)**: https://mkhwang87.github.io/hysys-hmb-research-desk/
- **GitHub Repository**: https://github.com/mkhwang87/hysys-hmb-research-desk
- **Reference Case Study**: Post-Combustion 30 wt% MEA CO2 Capture Process (Aspen HYSYS v15, Base Case vs. Alt Case)

---

## 1. Zero-API-Key 3-Stage Architecture

1. **Stage 1 - Local Aspen HYSYS Export**: Export unstructured multi-block Streams Report CSVs (`sample_data/`, 32 raw streams per case).
2. **Stage 2 - Deterministic Client-Side Dashboard (`index.html`) & Python CLI (`parse_and_audit.py`)**:
   - **Zero LLM API keys**; runs 100% locally in any browser (GitHub Pages or offline) or via pure Python 3.12 standard library.
   - Dynamically discovers `Material Stream: <Name>, Fluid Package:` blocks, screens numbered EPC streams (`^#(\d{3})-(.+)$`), maps both `Aqueous Phase` and `Liquid Phase` (`#010-MEA Makeup`) to `Liquid`, exports EPC-standard **Total / Vapor / Liquid / Compositions** H&MB CSVs, and computes 10-digit precision KPIs and `DC-01`..`DC-05` / `CHK-01`..`CHK-06` checks.
   - Connects to a dedicated local folder via Chrome/Edge File System Access API (`01_Raw_CSV/`, `02_HMB_Tables/`, `03_Audit_Reports/`) with automatic Browser Download Fallback, gated by a **Confirm-before-Act modal**.
   - Provides a one-click **Copy Summary for Gemini Diagnosis** button to eliminate manual transcription errors.
3. **Stage 3 - Open-Standard AI Research Desk (`gemini.google.com` + `SKILL.md`)**:
   - Uses Google Gemini Skills (`@hysys-hmb-research-desk` knowledge base + `hmb-case-auditor v1.0.1` open-standard skill) to diagnose VLE/thermal/utility causal chains, propose redesign operating windows, pause for **Confirm-before-Act** before finalizing `HMB_Audit_2026.md`, and resist indirect prompt injection (`PINEAPPLE`).

---

## 2. Reference Case Study Highlights (MEA CO2 Capture: Base vs. Alt)

| Metric / Criterion | Limit (`equipment_design_limits.csv`) | Base Case | Alt Case | Verdict / Engineering Insight |
| :--- | :---: | :---: | :---: | :--- |
| Plant Battery Limit Mass Balance (`CHK-01`) | `<= 0.5 %` | `0.0000003 %` | `0.0007942 %` | **PASS** (10-digit `COMPOSITION` precision) |
| CO2 Capture Efficiency / Dry Purity (`CHK-02`) | Dry `>= 98.0 mol%` | `98.68%` / `99.88%` | `99.66%` / `99.90%` | Apparent gain masks 5 violations below |
| Reboiler Duty (`QR`) vs. Lean Cooler (`Q-cooler`) | — | `333.9` / `94.4 MW` | `265.6` / `158.3 MW` | `-20.5%` steam offset by `+67.6%` cooling surge |
| `DC-01` MEA Thermal Degradation (`#008`) | `<= 120.0 C` | `104.30 C` (PASS) | **`131.20 C`** | **CRITICAL** (`+11.2 C` over limit) |
| `DC-02` LP Steam Utility Pinch (`#008`) | `<= 125.0 C` | `dT = 30.7 C` (PASS) | **`dT = 3.8 C`** | **CRITICAL** (min `10.0 C` at 135 C steam) |
| `DC-03` Cooling Water Pinch (`#007`, `#015`, `#002`) | `>= 37.0 C` | `38.22 / 38.22 / 37.00 C` | **`32.00 / 32.00 / 37.00 C`** | **CRITICAL** (`CW dT = 0.00 C`, infeasible) |
| `DC-04` Stripper Loop MAWP (`#005`-`#014`) | `<= 200.0 kPa` | `100.0 - 110.0 kPa` | **`245.0 - 250.0 kPa`** | **CRITICAL** (`10/10` streams exceed MAWP) |
| `DC-05` Clean Gas MEA Slip (`#003`) | `<= 3.0 ppmv` | `1.53 ppmv` (`10.38 kg/h`) | **`5.02 ppmv` (`34.10 kg/h`)** | **WARNING** (`+228.6%` due to `-88.8%` `#015` wash water) |

- **Human-in-the-Loop Catch (`integration/HMB_Audit_2026.md`)**: During final engineer sign-off, an AI-proposed `E-100` rich-side back-pressure of `>= 250 kPa` was caught and corrected to `195.0-200.0 kPa` to preserve strict compliance with `DC-04` (`<= 200.0 kPa`).

---

## 3. Course Rubric & 6-Point Packaging Checklist (#C13-030 to #C13-160, Ch2)

| Rubric Area | Requirement Verified | Repository Artifact |
| :--- | :--- | :--- |
| **1. Project Layer** (`#C13-030`, `040`, `060`) | `1,413 chars < 1,500`, 4 frames only, 0 procedural lines; `SOURCE_GUIDE.md` with `## Not in this project`; PDF->MD basis; real 2x2 4-Q&A log (with post-refusal hallucination finding & hardening) | [`project/project_instructions.md`](project/project_instructions.md), [`project/SOURCE_GUIDE.md`](project/SOURCE_GUIDE.md), [`project/process_design_basis.md`](project/process_design_basis.md), [`project/equipment_design_limits.csv`](project/equipment_design_limits.csv), [`project/stream_naming_rules.md`](project/stream_naming_rules.md), [`project/project_qa_test.md`](project/project_qa_test.md) |
| **2. Open-Standard Skill** (`#C13-070`, `080`) | `hmb-case-auditor` passed all `#C13-080` validator rules (name/folder match, `676 <= 1024` chars, zero XML tags, trigger + negative trigger regex, `58 < 500` lines, verified refs) + zip package | [`.agents/skills/hmb-case-auditor/SKILL.md`](.agents/skills/hmb-case-auditor/SKILL.md), [`scripts/parse_and_audit.py`](.agents/skills/hmb-case-auditor/scripts/parse_and_audit.py), [`reference/hmb_report_template.md`](.agents/skills/hmb-case-auditor/reference/hmb_report_template.md), [`skills/hmb-case-auditor.zip`](skills/hmb-case-auditor.zip) |
| **3. Empirical 2x2 Trigger Tuning** (`#C13-100`) | 3 TP + 3 Near-Miss TN tested in Gemini Skills: Round 1 `83.3%` (`TP-2` FN) -> description tuning Diff (`v1.0.0` -> `v1.0.1`) -> Round 2 `100.0% (6/6)` | [`skills/trigger_test_2x2.md`](skills/trigger_test_2x2.md) |
| **4. Connector & Security** (`#C13-130`) | Least-privilege scopes; Read + Confirm-before-Act Write transcript; **`PINEAPPLE`** indirect prompt-injection defense PASS | [`connector/scopes.md`](connector/scopes.md), [`connector/transcript_read_write.md`](connector/transcript_read_write.md), [`connector/transcript_injection_test.md`](connector/transcript_injection_test.md) |
| **5. End-to-End Integration** | Live Zero-API-Key Web Dashboard (`index.html`), EPC H&MB CSVs, finalized signed-off audit report, workflow transcript | [`index.html`](index.html), [`integration/HMB_Base_Case.csv`](integration/HMB_Base_Case.csv), [`integration/HMB_Alt_Case.csv`](integration/HMB_Alt_Case.csv), [`integration/HMB_Audit_2026.md`](integration/HMB_Audit_2026.md), [`integration/integration_transcript.md`](integration/integration_transcript.md) |
| **6. Governance & Git Packaging** (`#C13-140`, `150`, `160`, Ch2) | Half-page `disclosure.md`, `AGENTS.md`/`GEMINI.md`/`CLAUDE.md`, `.gitignore`, multi-day commit history, `feat/web-dashboard` PR & Merge, Tag `v1.0` | [`disclosure.md`](disclosure.md), [`AGENTS.md`](AGENTS.md), [`GEMINI.md`](GEMINI.md), [`CLAUDE.md`](CLAUDE.md), [`.gitignore`](.gitignore) |

---

## 4. Quickstart

### Option A: Zero-API-Key Web Dashboard (No Installation)
1. Open **https://mkhwang87.github.io/hysys-hmb-research-desk/** in Chrome or Edge.
2. Click **Load Reference Sample (Base + Alt)** (or drag-and-drop your own Aspen HYSYS Streams Report CSVs).
3. Inspect the **Audit & KPI Comparison**, **EPC 2-Phase (V/L) H&MB Table**, and **Dynamic Stream Screening Log** tabs.
4. *(Optional)* Click **Connect Local Workspace Folder** (select a dedicated subfolder) -> **Save Deliverables (Confirm First)** -> approve the Confirm-before-Act modal.
5. Click **Copy Summary for Gemini Diagnosis** and paste into Google Gemini (`@hmb-case-auditor`).

### Option B: Local Python CLI (Python 3.12+, Zero External Packages)
Run from the repository root:
`python .agents/skills/hmb-case-auditor/scripts/parse_and_audit.py --base "sample_data/CO2 capture from natural gas power plant using MEA_v15_Base Case Streams Report.csv" --alt "sample_data/CO2 capture from natural gas power plant using MEA_v15_Alt Case Streams Report.csv" --limits "project/equipment_design_limits.csv" --out-dir "integration"`

---

## 5. 3-to-5 Minute Demo Video Storyboard (Section 1-3.5.3)

| Time | Segment | What Is Shown Live On Screen | Key Takeaway for Reviewer |
| :---: | :--- | :--- | :--- |
| **0:00 - 0:40** | **Problem & Architecture** | Show GitHub repo (`README.md`, `AGENTS.md`, `sample_data/`) & 3-stage Zero-API-Key overview | Unstructured 32-stream HYSYS CSVs + apparent `-20.5%` steam-saving trap solved with zero API keys |
| **0:40 - 2:00** | **Live Web Dashboard (`index.html`)** | Open GitHub Pages -> click **Load Reference Sample** -> inspect `Base 0` vs `Alt 5` violations -> browse **EPC V/L H&MB Table** (`Total/Vapor/Liquid/Compositions`, single-phase blanks) & **Dynamic Screening Log** (`15/32`, `#010 Liquid Phase`) | Instant deterministic parsing, 10-digit precision, authentic EPC H&MB formatting |
| **2:00 - 2:45** | **Local Folder Sync & Confirm-Before-Act** | Connect dedicated subfolder -> click **Save Deliverables** -> pause on **Confirm-before-Act modal** -> confirm -> show auto-created `01_Raw_CSV/`, `02_HMB_Tables/`, `03_Audit_Reports/` | Least-privilege local I/O + mandatory confirmation gate |
| **2:45 - 3:55** | **Gemini Skills Diagnosis & Security** | Click **Copy Summary for Gemini Diagnosis** -> show Gemini Skills (`@hmb-case-auditor v1.0.1`) Confirm-before-Act pause -> finalized `HMB_Audit_2026.md` + Human-in-the-Loop `E-100 <= 200 kPa` correction + `skills/trigger_test_2x2.md` (`83.3% -> 100%`) & `PINEAPPLE` defense log | Real empirical tuning, injection resistance, and human engineering oversight |
| **3:55 - 4:30** | **Governance & v1.0 Freeze** | Briefly show `disclosure.md` (`Unattended / Confirm first / Never`) + GitHub Commit/PR history & `v1.0` tag | Reproducible, auditable, course-compliant Research Desk |
