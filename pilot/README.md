# `pilot/` — Live Human UX Pilot Kit

- **Version:** `0.1.0`
- **Timestamp:** `2026-12-10`
- **Branch:** `unsaid`
- **Rollback:** `git checkout v0.2.0-exp-archive` or `git checkout main`

## Contents Index

| File | Purpose |
| :--- | :--- |
| `UX_PILOT_PROTOCOL.md` | 12-task bilingual (TR/EN) human UX pilot checklist, Go/No-Go threshold (`>=10` tasks, `>=80%` Hit, `<=10%` Annoying), and CLI logging examples. |
| `simulated_ux_cases.json` | **Simulated Human UX Pilot (AI Persona Simulation):** 12 realistic engineering/business tasks (`P01..P12`) matching the protocol slots. |
| `simulated_human_pilot.jsonl` | **Simulated Human UX Pilot:** Recorded `unsaid pilot` JSONL log across all 12 simulated tasks (`10/12` Hit, `0/12` Annoying). |
| `simulated_ux_pilot.json` | **Simulated Human UX Pilot:** Full paired Baseline vs Unsaid transcripts, real hook latencies, and blind UX judge scores. |
| `SIMULATED_UX_PILOT_REPORT.md` | **Simulated Human UX Pilot:** Side-by-side UX scorecard comparing Baseline vs Unsaid Full Plugin across `P01..P12`. |
