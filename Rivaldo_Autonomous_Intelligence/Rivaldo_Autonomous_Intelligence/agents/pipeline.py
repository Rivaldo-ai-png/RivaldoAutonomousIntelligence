from datetime import datetime, timezone
from uuid import uuid4
from .quality import assess, profile
from .audit import independent_audit

def run_pipeline(df, dataset_name, id_col=None, date_col=None, required=None, ranges=None, categories=None):
    run_id = str(uuid4())
    started = datetime.now(timezone.utc).isoformat()
    original = df.copy(deep=True)
    p = profile(original)
    findings = assess(original, dataset_name, id_col, date_col, required, ranges, categories)
    audit = independent_audit(original, findings, id_col, date_col, required, ranges, categories)
    return {"run_id":run_id,"started_at":started,"dataset_name":dataset_name,"profile":p,
            "agent1":{"findings":findings},
            "agent2":audit,
            "audit_log":[
                {"agent":"Agent 1 — Data Quality Officer","event":"Completed initial quality assessment","timestamp":started,"findings":len(findings)},
                {"agent":"Agent 2 — Independent Auditor","event":"Recomputed quality rules against original data","timestamp":datetime.now(timezone.utc).isoformat(),"confirmed":len(audit["confirmed"]),"missed":len(audit["missed"]),"disputed":len(audit["disputed"])}
            ],
            "rules":{"id_col":id_col,"date_col":date_col,"required":required or [],"ranges":ranges or {},"categories":categories or {}}}
