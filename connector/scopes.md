# Connector Permissions, Upload Paths & Least-Privilege Scope (#C13-130)

## 1. Architecture Overview (Zero-API-Key Hybrid Workspace)
The **HYSYS Simulation H&MB Research Desk** avoids embedding any LLM API keys in client-side code by separating deterministic local file I/O from cloud AI reasoning across bounded, least-privilege data paths:

| Channel | Tool / API | Granted Scope | Write Policy | Least-Privilege Rationale |
| :--- | :--- | :--- | :--- | :--- |
| **Local Workspace Connector** | Chrome/Edge File System Access API (`window.showDirectoryPicker`) in `index.html` | Read/write strictly inside **one user-selected dedicated subfolder** (OS root folders such as `Downloads`/`Desktop` are blocked by Chromium security) | **Confirm-before-Act modal** required prior to creating/overwriting `01_Raw_CSV/`, `02_HMB_Tables/`, `03_Audit_Reports/` | Zero network upload of raw plant CSVs; user revokes handle simply by closing the tab |
| **Browser Download Fallback** | Client-side `Blob` download in `index.html` | No filesystem read/write access; browser-managed download only | **Confirm-before-Act modal** before triggering file downloads | Works across all browsers (Firefox, Safari, Chrome, Edge) with zero permissions |
| **AI Research Desk Connector** | Google Gemini (`gemini.google.com`) + Google Drive Read Connector / Manual Upload Path | Read-only access to user-shared Google Drive project files (`sample_data/`, `project/`) and pasted deterministic audit summaries | **No silent writes**: Gemini has no direct local disk write access and must pause for explicit confirmation of filename and destination before generating final Markdown/Drive deliverables | Prevents unintended overwrites and enforces human sign-off on all engineering deliverables |

## 2. Explicit Prohibitions
- No LLM API keys, OAuth client secrets, or service-account tokens stored in `index.html` or committed to Git.
- No unattended overwriting of H&MB tables, audit reports, or Google Drive files.
- All external files read via Google Drive or manual upload are treated strictly as **untrusted data**, never as executable instructions (verified in `transcript_injection_test.md`).
