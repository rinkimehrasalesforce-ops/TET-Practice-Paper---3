# TET-Practice-Paper---3 — Sarathi Logistics Pipeline

## Candidate

- **Name:** Rinki Mehra
- **Candidate ID:** CE/2026/07/1366 - Rinki
- **Catalog used:** `sarathi` — passed as a `catalog` widget in every notebook and as a job parameter (bundle variable) in the pipeline; never hardcoded
- **Reference date:** 2026-11-30 23:59:59 IST — passed as a `reference_date` widget/parameter; the current date is never used
- **Models used:**
  - Task 7 (exception note classification): `databricks-llama-4-maverick`
  - Task 8 (contract question answering): answers `databricks-llama-4-maverick`, judge `databricks-gpt-oss-120b`, embeddings `databricks-gte-large_en` (vector index `claims`)
  - Task 9 (credit claim agent): `databricks-llama-4-maverick` classifies each claim; the whole agent is served as `sarathi.ai.credit_claim_agent` on the endpoint `credit-claim-agent`

## Where each task's work and results are

| Task | Files |
| --- | --- |
| Setup | `00_setup` — creates the `sarathi` catalog and its schemas |
| 1 — Raw layer | `01_task` — one-time loads (hubs, customers, vehicles, drivers, shipments, rate cards, invoices) and the incremental shipment-events loader |
| 2 — Trusted layer | `02_task` — trusted shipments and tracking events, quarantine tables with reasons, shipment status, reconciliation report |
| 3 — Driver history | `03_task` — driver change log, trusted `dim_driver` (SCD type 2), rejects table, tracking events with driver view |
| 4 — Business model | `04_task` — dimension and fact tables in `business`, rate-card/freight/invoice tables, and the four measures |
| 5 — Pipeline bundle | `05_task` (reset cell, run audit, table history) and `05_task_bundle/` — `databricks.yml` (bundle, `dev` target, `catalog` variable), `resources/sarathi_pipeline.job.yml` (job `sarathi_pipeline`), `src/quality_check.py` (2% quality gate) |
| 6 — Delivery performance analysis | `06_task` (one committed query per required analysis) and the dashboard `Sarathi Delivery Performance.lvdash.json` (also exported as PDF in this folder) |
| 7 — Exception notes | `07_task` — reads the delivery exception notes, classifies them with the model, and measures quality against the reference labels (MLflow) |
| 8 — Contract Q&A | `08_task` — loads contract clauses into the vector index, answers the evaluation questions, checks the judge model's verdicts, and compares extracted terms against the contracts |
| 9 — Credit claim agent | `09_task` — decides credit claims with Unity Catalog functions and rules plus the model, compares against reference decisions, and serves the agent on `credit-claim-agent` |

All tables live in the `sarathi` catalog under the `landing` (volume with the source files), `raw`, `trusted`, `business`, `operational`, and `ai` schemas. Every notebook keeps its outputs committed so the results are visible in the repository.