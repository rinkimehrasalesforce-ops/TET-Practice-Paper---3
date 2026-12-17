# PE-SL-03 — Sarathi Logistics Pipeline

## Candidate

- **Name:** Rinki Mehra
- **Candidate ID:** CE/2026/07/1366 - Rinki
- **Catalog used:** `sarathi` — passed as a `catalog` widget in every notebook and as a bundle variable/job parameter in the pipeline; never hardcoded
- **Reference date:** `2026-11-30 23:59:59` IST — passed as a `reference_date` widget/parameter; the current date is never used
- **Models used:**
  - **Task 7 (exception note classification):** `databricks-llama-4-maverick`
  - **Task 8 (contract question answering):** answers `databricks-llama-4-maverick`, judge `databricks-gpt-oss-120b`, embeddings `databricks-gte-large-en` (vector search endpoint `claims`, index `sarathi.ai.contract_chunks_index`)
  - **Task 9 (credit claim agent):** `databricks-llama-4-maverick` classifies each claim; the agent is registered as `sarathi.ai.credit_claim_agent` and served on the endpoint `credit-claim-agent`

## Where Each Task's Work and Results Are

| Task | Files & Results |
| --- | --- |
| Setup | `00_setup.ipynb` — creates the `sarathi` catalog and its schemas (`landing`, `raw`, `trusted`, `business`, `operational`, `ai`) |
| 1 — Raw layer | `01_task.ipynb` — one-time loads (`hubs`, `customers`, `vehicles`, `drivers`, `shipments`, `rate_cards`, `invoices`), incremental shipment-events loader, ingestion log, raw row counts, and idempotency verification |
| 2 — Trusted layer | `02_task.ipynb` — trusted shipments and tracking events, quarantine tables with rejection reasons, shipment current status, and row reconciliation report |
| 3 — Driver history | `03_task.ipynb` — driver change log, SCD Type 2 `dim_driver` (total and current rows), rejected changes table, run logs, and deliveries credited by hub |
| 4 — Business model | `04_task.ipynb` — star schema in `business` (shipment and tracking-event facts; customer, hub, driver, vehicle, and date dimensions), rate-card overlap check, freight calculation, invoice reconciliation, and the four KPI measures |
| 5 — Pipeline bundle | `05_task.ipynb` (reset cell, audit table across runs 1, 2, 3, and repeat 3, Delta table history) and `05_task_bundle/` (`databricks.yml`, `resources/sarathi_pipeline.job.yml`, `src/quality_check.py` with 2% quality gate) |
| 6 — Delivery performance analysis | `06_task.ipynb` (four analytical SQL queries with committed results) and AI/BI dashboard `Sarathi Delivery Performance.lvdash.json` (plus exported PDF `Sarathi Delivery Performance 2026-12-17 13_33.pdf`) |
| 7 — Exception notes | `07_task.ipynb` — classifies delivery exception notes with `databricks-llama-4-maverick`, evaluates against the 40 reference labels in MLflow, and includes the Task 9 usability judgement |
| 8 — Contract knowledge base | `08_task.ipynb` — indexes contract clauses into `sarathi.ai.contract_chunks_index`, answers the 20 evaluation questions with citations, logs judge evaluation in MLflow, and produces the verified `contract_terms` and `contract_terms_corrections` tables |
| 9 — Credit claim agent | `09_task.ipynb` — assesses all 12 credit claims using Unity Catalog functions, ordered contract rules, and `databricks-llama-4-maverick`; logs MLflow evaluation and traces; registers `sarathi.ai.credit_claim_agent` and queries `credit-claim-agent` |

All tables reside in the `sarathi` catalog under the `landing` (volume holding the source files), `raw`, `trusted`, `business`, `operational`, and `ai` schemas. Every notebook is exported with its cell outputs committed so all results are visible in the repository[cite: 33, 34, 44].
