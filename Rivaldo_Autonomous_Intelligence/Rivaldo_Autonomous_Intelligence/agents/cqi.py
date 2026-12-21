import pandas as pd

def analyse_staff(df):
    required = ["staff","assigned_tasks","completed_tasks","on_time_tasks","records_reviewed","errors_found","errors_corrected"]
    missing = [c for c in required if c not in df.columns]
    if missing: raise ValueError("Missing required columns: " + ", ".join(missing))
    x = df.copy()
    for c in required[1:]: x[c] = pd.to_numeric(x[c],errors="coerce").fillna(0)
    x["completion_pct"] = (100*x.completed_tasks/x.assigned_tasks.replace(0,pd.NA)).fillna(0).round(1)
    x["on_time_pct"] = (100*x.on_time_tasks/x.completed_tasks.replace(0,pd.NA)).fillna(0).round(1)
    x["error_correction_pct"] = (100*x.errors_corrected/x.errors_found.replace(0,pd.NA)).fillna(0).round(1)
    x["review_error_rate_pct"] = (100*x.errors_found/x.records_reviewed.replace(0,pd.NA)).fillna(0).round(1)
    rec=[]
    if (x.completion_pct < 90).any():
        rec.append({"area":"Task completion","finding":"Some staff records show completion below 90% of assigned tasks.","action":"Review workload, task clarity, staffing constraints and support needs; agree a realistic improvement target."})
    if (x.on_time_pct < 90).any():
        rec.append({"area":"Timeliness","finding":"Some staff records show on-time completion below 90%.","action":"Map workflow bottlenecks, review deadlines and introduce a weekly follow-up."})
    if (x.error_correction_pct < 90).any():
        rec.append({"area":"Corrective action","finding":"Some recorded errors remain uncorrected.","action":"Provide targeted coaching, clarify escalation routes and track closure with evidence."})
    if not rec:
        rec.append({"area":"Sustain performance","finding":"No threshold breach was identified in the supplied metrics.","action":"Validate data completeness, share effective practices and continue monthly monitoring."})
    return {"table":x,"recommendations":rec}
