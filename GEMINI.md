@AGENTS.md

## Gemini-Specific Workspace Notes
- Primary AI Research Desk host: Google Gemini (`gemini.google.com`) via native **Gemini Skills** (replacing personal Gems as of Nov 17, 2026).
- Project-layer knowledge skill: `@hysys-hmb-research-desk` (`project/project_instructions.md` + 4 knowledge files under `project/`).
- Procedural audit skill source of truth: `.agents/skills/hmb-case-auditor/SKILL.md` (`v1.0.1`, packaged at `skills/hmb-case-auditor.zip`).
- Because web-chat Gemini Skills do not directly execute bundled Python scripts, deterministic parsing and 10-digit arithmetic run in `index.html` or local `parse_and_audit.py`, while Gemini executes deep chemical engineering causal diagnosis and redesign synthesis.
- Enforce Confirm-before-act prior to finalizing or saving any audit deliverable (`HMB_Audit_2026.md`).
