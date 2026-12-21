# Rivaldo Autonomous Intelligence

Independent Streamlit application for multi-agent data quality assessment, independent audit, reporting and CQI.

## Included agents
1. **Data Quality Officer** — screens completeness, uniqueness, validity, consistency, date plausibility, configured ranges/categories and potential IQR outliers.
2. **Independent Auditor** — independently recomputes checks against the original dataset and reports confirmed, disputed and missed findings.
3. **Reporting Officer** — creates Excel (`.xlsx`), Word (`.docx`) and PowerPoint (`.pptx`) reports.
4. **Staff Performance & CQI Officer** — analyses task completion, timeliness, error correction and review error rates from an explicitly supplied staff activity dataset.

## Run locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud
1. Create a new public or private GitHub repository.
2. Upload the contents of this project (not the parent folder).
3. In Streamlit Community Cloud, create an app from that repository.
4. Set the main file path to `app.py`.
5. Deploy.

## Scheduled overnight processing
The included GitHub Actions workflow runs every night on CSV/XLSX files placed in `data/inbox/` and stores generated reports as workflow artifacts. GitHub Actions is the background runner; Streamlit is the interactive dashboard. GitHub Actions scheduled runs can be delayed and are not a real-time SLA.

To enable the workflow: in GitHub, open **Actions**, enable workflows, and allow the workflow to read repository contents. Add datasets to `data/inbox/` only when permitted by your data governance rules. Do not commit identifiable participant or clinical data to GitHub.

## Important production requirements
- Streamlit Community Cloud local files are not durable shared storage. This starter system keeps interactive session state in memory.
- For persistent multi-user use, add managed PostgreSQL/object storage, authentication, role-based access, encryption, backups and retention controls.
- Never put API keys, database passwords or participant identifiers in source code or GitHub.
- Do not upload identifiable health/participant data to a public repository.
- Accuracy cannot be proven from a spreadsheet alone; it requires comparison with source records. Timeliness requires a schedule. Referential integrity requires linked tables and relationship rules.
- Agent outputs are screening and decision-support outputs. Human review is required before editing source data, closing serious findings or making employment decisions.
- Staff comparisons must account for role, workload, opportunity, leave, training and data completeness. Do not use automated scores as standalone disciplinary evidence.

## Staff activity template
Required columns:
`staff, assigned_tasks, completed_tasks, on_time_tasks, records_reviewed, errors_found, errors_corrected`
Optional: `period, role, facility`.
Use pseudonymous staff IDs where possible and only the minimum necessary information.
