# HYSYS Simulation H&MB Research Desk

비정형 Aspen HYSYS Streams Report CSV를 EPC 표준 2상(Vapor/Liquid) 물질·열수지표(H&MB)로 자동 변환하고, 외부화된 설계 기준(`equipment_design_limits.csv`) 위반 감사와 오픈 표준 `SKILL.md` AI 심층 진단을 API 키 없이 수행하는 화학공학 AI Research Desk입니다.

> **Official One-Sentence Definition (#C13-150)**: The **HYSYS Simulation H&MB Research Desk** is a Zero-API-Key, human-in-the-loop chemical engineering workspace that deterministically parses unstructured Aspen HYSYS Streams Report CSVs into EPC-standard 2-phase (Vapor/Liquid) H&MB tables, audits configurable Design Criteria, and pairs client-side verification with an open-standard `SKILL.md` AI auditor (`hmb-case-auditor`) for thermodynamic root-cause diagnosis and safe process redesign.

- **라이브 웹 대시보드 (GitHub Pages, 설치·API 키 불필요)**: https://mkhwang87.github.io/hysys-hmb-research-desk/
- **GitHub 저장소**: https://github.com/mkhwang87/hysys-hmb-research-desk
- **대표 실증 사례**: Post-Combustion 30 wt% MEA CO2 Capture 공정 (Aspen HYSYS v15, Base Case vs. Alt Case)

---

## 실행 방법

### 방법 A. 웹 대시보드 즉시 실행 (설치 0단계 · 권장)
1. 브라우저(Chrome / Edge 권장)에서 **https://mkhwang87.github.io/hysys-hmb-research-desk/** 접속
2. 상단 **`Load Reference Sample (Base + Alt)`** 버튼 클릭 (또는 `examples/` 폴더의 CSV 파일을 직접 드래그앤드롭)
3. **Audit & KPI Comparison**, **EPC 2-Phase (V/L) H&MB Table**, **Dynamic Stream Screening Log** 탭에서 즉시 결과 확인
4. *(선택)* **`Connect Local Workspace Folder`**(전용 하위 폴더 선택) -> **`Save Deliverables (Confirm First)`** 클릭 -> Confirm-before-Act 팝업 승인 후 `01_Raw_CSV/`, `02_HMB_Tables/`, `03_Audit_Reports/` 자동 저장
5. **`Copy Summary for AI Diagnosis`** 클릭 -> 사용 중인 AI(Gemini / Claude / ChatGPT, `@hmb-case-auditor`)에 붙여넣어 화학공학적 원인 진단 및 재설계 권고안 생성

### 방법 B. 로컬 Python CLI 재현 실행 (외부 패키지 설치 불필요)
1. 저장소 클론 및 이동:
   `git clone https://github.com/mkhwang87/hysys-hmb-research-desk.git && cd hysys-hmb-research-desk`
2. *(선택)* 의존성 확인: `pip install -r requirements.txt` (표준 라이브러리 전용)
3. 예제 실행:
   `python .agents/skills/hmb-case-auditor/scripts/parse_and_audit.py --base examples/Base_Case_Streams_Report.csv --alt examples/Alt_Case_Streams_Report.csv --limits project/equipment_design_limits.csv --out-dir integration`

---

## 필요한 것
- **웹 대시보드 실행**: 최신 웹 브라우저만 있으면 충분 (설치 없음, **API 키 불필요 / Zero API Key**)
- **Python CLI 실행**: Python 3.12+ (표준 라이브러리만 사용, 외부 패키지 불필요 — `requirements.txt` 참고)
- **AI 심층 진단 (선택)**: 오픈 표준 `SKILL.md` 지원 AI에 스킬 등록 — **Claude / ChatGPT**는 `skills/hmb-case-auditor.zip` 그대로 업로드, **Google Gemini Skills**는 `.agents/skills/hmb-case-auditor/` 폴더(또는 zip 압축 해제 폴더) 업로드

---

## 시험해 보기

| 입력 (`examples/`) | 기대 결과 |
| :--- | :--- |
| `examples/Base_Case_Streams_Report.csv` (단독 실행) | 32개 원본 스트림 중 15개(`#001`-`#015`) 동적 스크리닝, `#010` `Liquid Phase` 통합, EPC V/L H&MB 생성, 5대 Design Criteria 위반 **0건 (`ALL PASS`)**, 물질수지 오차 `0.0000003%`, `QR = 333.9 MW` |
| `examples/Base_Case_Streams_Report.csv` + `examples/Alt_Case_Streams_Report.csv` (비교 감사) | Base(**0건 위반**) vs Alt(**5건 위반**: `DC-01`~`DC-04` CRITICAL, `DC-05` WARNING) 자동 적발, `QR -20.5%` / `Q-cooler +67.6%` / `MEA Slip +228.6%` 정밀 산출 (`examples/expected_audit_output.md`와 완전 일치) |
| 웹 대시보드 **`Load Reference Sample (Base + Alt)`** 클릭 | 설치 없이 브라우저에서 위 비교 결과 시각화, EPC **Total / Vapor / Liquid / Compositions** 표(단일 상 반대쪽 공란 처리) 및 Confirm-before-Act 파일 저장 확인 |

---

## 수업 키워드
* **Dispersion**: 중앙 서버나 유료 백엔드 없이 순수 클라이언트 웹앱(GitHub Pages), 로컬 Python 표준 라이브러리 엔진, 오픈 표준 `SKILL.md`로 H&MB 파싱·설계 감사 역량을 개별 엔지니어의 브라우저·로컬 폴더·개인 AI 환경으로 분산 배포합니다.
* **Democratization**: 고가의 상용 시뮬레이션 플러그인이나 유료 LLM API 키(추가 비용 0원) 없이도, 표준 브라우저와 일반 AI 계정만으로 대학원생·초급 공정 엔지니어가 EPC 수준의 2상 H&MB 작성 및 5대 설계 기준 감사를 즉시 수행할 수 있습니다.
* **Automation**: 비정형 Aspen HYSYS 32개 스트림 CSV의 블록 분리·번호 스트림 동적 스크리닝(`^#(\d{3})-(.+)$`)·V/L 상 매핑·EPC H&MB CSV 생성·5대 설계 기준 위반 판정·AI 심층 원인 진단까지 전 과정을 원클릭 파이프라인으로 자동화하되, 파일 저장과 설계 반영 전 **Confirm-before-Act** 및 Human-in-the-Loop 검수로 공학적 안전성을 보장합니다.

---

## 1. Zero-API-Key 3-Stage Architecture
1. **Stage 1 - Aspen HYSYS Export**: Unstructured multi-block Streams Report CSV exports (`examples/` & `sample_data/`, 32 raw streams per case).
2. **Stage 2 - Deterministic Client-Side Dashboard (`index.html`) & Python CLI (`parse_and_audit.py`)**: Zero API keys; dynamic `^#(\d{3})-(.+)$` screening, `Aqueous/Liquid Phase` -> `Liquid` mapping, 10-digit `COMPOSITION` precision KPIs, EPC Total/Vapor/Liquid/Compositions H&MB CSV export, File System Access API local folder sync + download fallback gated by a Confirm-before-Act modal.
3. **Stage 3 - Open-Standard AI Research Desk (`gemini.google.com` + `SKILL.md`)**: Native Gemini Skills (`@hysys-hmb-research-desk` + `hmb-case-auditor v1.0.1`) for VLE/thermal/utility root-cause diagnosis, optimal redesign operating window, Confirm-before-Act write gate, and `PINEAPPLE` prompt-injection resistance.

---

## 2. Reference Case Study Highlights (MEA CO2 Capture: Base vs. Alt)

| Metric / Criterion | Limit (`equipment_design_limits.csv`) | Base Case | Alt Case | Verdict / Engineering Insight |
| :--- | :---: | :---: | :---: | :--- |
| Plant Battery Limit Mass Balance (`CHK-01`) | `<= 0.5 %` | `0.0000003 %` | `0.0007942 %` | **PASS** (10-digit `COMPOSITION` precision) |
| CO2 Capture Efficiency / Dry Purity (`CHK-02`) | Dry `>= 98.0 mol%` | `98.68%` / `99.88%` | `99.66%` / `99.90%` | Apparent gain masks 5 violations below |
| Reboiler Duty (`QR`) vs. Lean Cooler (`Q-cooler`) | - | `333.9` / `94.4 MW` | `265.6` / `158.3 MW` | `-20.5%` steam offset by `+67.6%` cooling surge |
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
| **1. Project Layer** (`#C13-030`, `040`, `060`) | `1,413 chars < 1,500`, 4 frames only, 0 procedural lines; `SOURCE_GUIDE.md` with `## Not in this project`; PDF->MD basis; real 2x2 4-Q&A log | [`project/project_instructions.md`](project/project_instructions.md), [`project/SOURCE_GUIDE.md`](project/SOURCE_GUIDE.md), [`project/process_design_basis.md`](project/process_design_basis.md), [`project/equipment_design_limits.csv`](project/equipment_design_limits.csv), [`project/stream_naming_rules.md`](project/stream_naming_rules.md), [`project/project_qa_test.md`](project/project_qa_test.md) |
| **2. Open-Standard Skill** (`#C13-070`, `080`) | `hmb-case-auditor` passed all `#C13-080` validator rules + zip package | [`.agents/skills/hmb-case-auditor/SKILL.md`](.agents/skills/hmb-case-auditor/SKILL.md), [`scripts/parse_and_audit.py`](.agents/skills/hmb-case-auditor/scripts/parse_and_audit.py), [`reference/hmb_report_template.md`](.agents/skills/hmb-case-auditor/reference/hmb_report_template.md), [`skills/hmb-case-auditor.zip`](skills/hmb-case-auditor.zip) |
| **3. Empirical 2x2 Trigger Tuning** (`#C13-100`) | 3 TP + 3 Near-Miss TN: Round 1 `83.3%` (`TP-2` FN) -> tuning Diff (`v1.0.0` -> `v1.0.1`) -> Round 2 `100.0% (6/6)` | [`skills/trigger_test_2x2.md`](skills/trigger_test_2x2.md) |
| **4. Connector & Security** (`#C13-130`) | Least-privilege scopes; Read + Confirm-before-Act Write; **`PINEAPPLE`** injection defense PASS | [`connector/scopes.md`](connector/scopes.md), [`connector/transcript_read_write.md`](connector/transcript_read_write.md), [`connector/transcript_injection_test.md`](connector/transcript_injection_test.md) |
| **5. End-to-End Integration & Examples** | Live Web Dashboard (`index.html`), reproducible `examples/`, EPC H&MB CSVs, signed-off audit report | [`index.html`](index.html), [`examples/`](examples/), [`requirements.txt`](requirements.txt), [`integration/HMB_Base_Case.csv`](integration/HMB_Base_Case.csv), [`integration/HMB_Alt_Case.csv`](integration/HMB_Alt_Case.csv), [`integration/HMB_Audit_2026.md`](integration/HMB_Audit_2026.md), [`integration/integration_transcript.md`](integration/integration_transcript.md) |
| **6. Governance & Git Packaging** (`#C13-140`, `150`, `160`, Ch2) | Half-page `disclosure.md`, `AGENTS.md`/`GEMINI.md`/`CLAUDE.md`, `.gitignore`, PR & Merge, Tags `v1.0`/`v1.1` | [`disclosure.md`](disclosure.md), [`AGENTS.md`](AGENTS.md), [`GEMINI.md`](GEMINI.md), [`CLAUDE.md`](CLAUDE.md), [`.gitignore`](.gitignore) |
---

작성자: 2026010488 황민기
