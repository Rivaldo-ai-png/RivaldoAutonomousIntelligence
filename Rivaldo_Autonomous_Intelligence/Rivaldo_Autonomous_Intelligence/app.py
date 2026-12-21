import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import datetime
import json

from agents.pipeline import run_pipeline
from agents.reporting import build_reports
from agents.cqi import analyse_staff

st.set_page_config(page_title="Rivaldo Autonomous Intelligence", page_icon="🧠", layout="wide")
st.markdown("""
<style>
:root { --pink:#e85d9e; }
.block-container {padding-top:1.5rem;}
h1,h2,h3 {color:#e85d9e;}
[data-testid="stMetric"] {border:1px solid rgba(232,93,158,.25);padding:14px;border-radius:12px;}
</style>
""", unsafe_allow_html=True)

st.title("RIVALDO AUTONOMOUS INTELLIGENCE")
st.caption("Multi-agent data quality assurance, independent audit, reporting and continuous quality improvement")
with st.sidebar:
    st.header("Control Centre")
    page = st.radio("Workspace", ["Command Centre", "Run Data Quality Agents", "Staff Performance & CQI", "Agent Audit Trail", "About & Deployment"])
    st.divider()
    st.caption("Independent agents • Evidence-led findings • Human approval")

if "last_run" not in st.session_state:
    st.session_state.last_run = None
if "staff_result" not in st.session_state:
    st.session_state.staff_result = None

if page == "Command Centre":
    st.subheader("Operational overview")
    result = st.session_state.last_run
    if result:
        a,b,c,d = st.columns(4)
        a.metric("Agent 1 findings", len(result["agent1"]["findings"]))
        b.metric("Agent 2 confirmed", len(result["agent2"]["confirmed"]))
        c.metric("Missed by Agent 1", len(result["agent2"]["missed"]))
        d.metric("Audit agreement", f'{result["agent2"]["agreement_rate"]:.1f}%')
        st.success(f'Latest run completed: {result["run_id"]}')
        st.write("**Agent status**")
        st.dataframe(pd.DataFrame([
            {"Agent":"1 — Data Quality Officer","Status":"Completed","Output":"Initial quality findings"},
            {"Agent":"2 — Independent Auditor","Status":"Completed","Output":"Independent checks and discrepancies"},
            {"Agent":"3 — Reporting Officer","Status":"Ready","Output":"Excel, Word and PowerPoint reports"},
            {"Agent":"4 — Staff Performance & CQI","Status":"Requires staff activity data","Output":"Performance analysis and improvement plan"},
        ]), use_container_width=True, hide_index=True)
    else:
        st.info("No analysis has been run in this session. Upload a CSV or Excel dataset in **Run Data Quality Agents**.")
    st.markdown("### Operating principles")
    st.write("Original data is never silently edited. Agent 2 independently rechecks the source data. Human review is required before corrections, issue closure or staff-management decisions.")
elif page == "Run Data Quality Agents":
    st.subheader("Dataset assessment")
    upload = st.file_uploader("Upload a CSV or Excel dataset", type=["csv","xlsx","xls"])
    c1,c2,c3 = st.columns(3)
    id_col = c1.text_input("Unique record ID column (optional)")
    date_col = c2.text_input("Date column (optional)")
    required = c3.text_input("Required columns (comma-separated, optional)")
    ranges_text = st.text_area("Numeric rules (optional JSON)", value='{"age": {"min": 0, "max": 120}}', height=90)
    categories_text = st.text_area("Allowed-category rules (optional JSON)", value="{}", height=90)
    if upload and st.button("RUN ALL DATA QUALITY AGENTS", type="primary", use_container_width=True):
        try:
            df = pd.read_csv(upload) if upload.name.lower().endswith(".csv") else pd.read_excel(upload)
            ranges = json.loads(ranges_text or "{}")
            categories = json.loads(categories_text or "{}")
            req = [x.strip() for x in required.split(",") if x.strip()]
            with st.spinner("Agents 1 and 2 are assessing the dataset independently..."):
                result = run_pipeline(df, upload.name, id_col or None, date_col or None, req, ranges, categories)
            st.session_state.last_run = result
            st.session_state.source_df = df
            st.success("Agents 1 and 2 completed. Agent 3 can now generate the reports.")
            m1,m2,m3,m4 = st.columns(4)
            m1.metric("Rows", f'{len(df):,}')
            m2.metric("Columns", len(df.columns))
            m3.metric("Agent 1 findings", len(result["agent1"]["findings"]))
            m4.metric("Agent 2 agreement", f'{result["agent2"]["agreement_rate"]:.1f}%')
        except Exception as e:
            st.error(f"Could not complete assessment: {e}")
    result = st.session_state.last_run
    if result:
        st.markdown("### Agent 1 — Initial findings")
        st.dataframe(pd.DataFrame(result["agent1"]["findings"]), use_container_width=True, hide_index=True)
        st.markdown("### Agent 2 — Independent audit")
        st.write(f'Agreement: **{result["agent2"]["agreement_rate"]:.1f}%**')
        st.write(f'Confirmed: {len(result["agent2"]["confirmed"])} · Missed: {len(result["agent2"]["missed"])} · Disputed: {len(result["agent2"]["disputed"])}')
        with st.expander("Independent audit details"):
            st.json(result["agent2"])
        st.markdown("### Agent 3 — Generate management reports")
        if st.button("GENERATE EXCEL + WORD + POWERPOINT REPORTS", type="primary"):
            paths = build_reports(result, st.session_state.get("source_df"))
            st.session_state.report_paths = paths
        for label, path in st.session_state.get("report_paths", {}).items():
            with open(path, "rb") as f:
                st.download_button(f"Download {label}", f.read(), file_name=Path(path).name)
elif page == "Staff Performance & CQI":
    st.subheader("Agent 4 — Staff performance and CQI")
    st.warning("Use documented work-allocation and output data. Do not upload sensitive HR records or use this output as an automated disciplinary decision.")
    staff_file = st.file_uploader("Upload staff activity CSV/XLSX", type=["csv","xlsx","xls"], key="staff")
    st.caption("Expected columns: staff, assigned_tasks, completed_tasks, on_time_tasks, records_reviewed, errors_found, errors_corrected. Optional: period, role, facility.")
    if staff_file and st.button("ANALYSE STAFF PERFORMANCE"):
        sdf = pd.read_csv(staff_file) if staff_file.name.endswith(".csv") else pd.read_excel(staff_file)
        st.session_state.staff_result = analyse_staff(sdf)
    if st.session_state.staff_result:
        sr = st.session_state.staff_result
        st.dataframe(sr["table"], use_container_width=True, hide_index=True)
        st.markdown("### CQI opportunities")
        for item in sr["recommendations"]:
            st.write(f"**{item['area']}** — {item['finding']}  \nRecommended action: {item['action']}")
        st.download_button("Download CQI report (CSV)", sr["table"].to_csv(index=False), "staff_cqi_summary.csv")
elif page == "Agent Audit Trail":
    st.subheader("Agent activity and governance")
    result = st.session_state.last_run
    if result:
        st.json(result["audit_log"])
        st.download_button("Download audit trail", json.dumps(result["audit_log"], indent=2), "agent_audit_trail.json")
    else:
        st.info("Run a dataset assessment to populate the audit trail.")
    st.markdown("### Governance safeguards")
    st.write("- Every run has a unique identifier and timestamp.")
    st.write("- Source data is not modified.")
    st.write("- Agent 2 is independent of Agent 1's finding-generation logic.")
    st.write("- Findings are recommendations, not proof of misconduct or data falsification.")
elif page == "About & Deployment":
    st.subheader("Deployment")
    st.markdown("**Independent application:** this system is separate from Just Rivaldo Anyika.")
    st.write("Deploy this repository to Streamlit Community Cloud using `app.py` as the entry point.")
    st.write("For scheduled overnight execution, use the included GitHub Actions workflow. Streamlit Cloud alone is not a reliable always-on background worker.")
    st.write("For persistent multi-user production use, connect managed PostgreSQL/object storage and authentication before handling identifiable or sensitive participant data.")
    st.markdown("### Included capabilities")
    st.write("Four agent roles, independent data audit, data-quality rules, CQI analysis, Excel/Word/PowerPoint reporting, audit trail, GitHub Actions scheduled runner.")
