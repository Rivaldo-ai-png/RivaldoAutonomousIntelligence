import pandas as pd
import numpy as np

def assess(df, dataset_name="dataset", id_col=None, date_col=None, required=None, ranges=None, categories=None):
    required, ranges, categories = required or [], ranges or {}, categories or {}
    findings = []
    def add(rule, dimension, severity, variable, row, record, value, finding, recommendation):
        findings.append({"rule_id":rule,"dimension":dimension,"severity":severity,"variable":str(variable),
                         "row_number":int(row) if row is not None else None,"record_key":str(record) if record is not None else "",
                         "value":str(value)[:200],"finding":finding,"recommendation":recommendation})
    n = len(df)
    for col in df.columns:
        miss = df[col].isna()
        for idx in df.index[miss][:500]:
            add("MISSING_VALUE","Completeness","High" if col in required else "Medium",col,df.index.get_loc(idx)+2,
                df.loc[idx,id_col] if id_col in df.columns else "", "", "Value is missing.",
                "Verify against the source record and complete if evidence supports it.")
        if df[col].dtype == "object":
            mask = df[col].notna() & df[col].astype(str).str.strip().eq("")
            for idx in df.index[mask][:500]:
                add("WHITESPACE_ONLY","Validity","Low",col,df.index.get_loc(idx)+2,"",df.loc[idx,col],
                    "Value contains whitespace only.","Check whether the field should be completed.")
            trim = df[col].notna() & df[col].astype(str).ne(df[col].astype(str).str.strip())
            for idx in df.index[trim][:500]:
                add("SURROUNDING_WHITESPACE","Consistency","Low",col,df.index.get_loc(idx)+2,"",df.loc[idx,col],
                    "Value has leading or trailing whitespace.","Standardise after confirming the intended value.")
    dup = df.duplicated(keep=False)
    for idx in df.index[dup][:500]:
        add("DUPLICATE_ROW","Uniqueness","High", "*",df.index.get_loc(idx)+2,
            df.loc[idx,id_col] if id_col in df.columns else "", "", "Entire row duplicates another row.",
            "Compare source records; do not delete without confirmation.")
    if id_col and id_col in df.columns:
        for idx in df.index[df[id_col].notna() & df[id_col].duplicated(keep=False)][:500]:
            add("DUPLICATE_ID","Uniqueness","Critical",id_col,df.index.get_loc(idx)+2,df.loc[idx,id_col],df.loc[idx,id_col],
                "Identifier occurs more than once.","Check identifier rules and source documents.")
    for col, rule in ranges.items():
        if col in df.columns and pd.api.types.is_numeric_dtype(df[col]):
            lo, hi = rule.get("min"), rule.get("max")
            mask = pd.Series(False,index=df.index)
            if lo is not None: mask |= df[col] < lo
            if hi is not None: mask |= df[col] > hi
            for idx in df.index[mask][:500]:
                add("OUT_OF_RANGE","Validity","High",col,df.index.get_loc(idx)+2,
                    df.loc[idx,id_col] if id_col and id_col in df.columns else "",df.loc[idx,col],
                    f"Value is outside configured range ({lo} to {hi}).","Verify against source and approved indicator definitions.")
    for col, allowed in categories.items():
        if col in df.columns:
            mask = df[col].notna() & ~df[col].astype(str).isin([str(x) for x in allowed])
            for idx in df.index[mask][:500]:
                add("UNEXPECTED_CATEGORY","Validity","Medium",col,df.index.get_loc(idx)+2,
                    df.loc[idx,id_col] if id_col and id_col in df.columns else "",df.loc[idx,col],
                    "Value is not in the configured allowed category list.","Check the data dictionary and source record.")
    if date_col and date_col in df.columns:
        parsed = pd.to_datetime(df[date_col], errors="coerce")
        for idx in df.index[df[date_col].notna() & parsed.isna()][:500]:
            add("INVALID_DATE","Validity","High",date_col,df.index.get_loc(idx)+2,"",df.loc[idx,date_col],
                "Date cannot be parsed.","Verify date format and source record.")
        future = parsed.notna() & (parsed > pd.Timestamp.now().normalize())
        for idx in df.index[future][:500]:
            add("FUTURE_DATE","Validity","Medium",date_col,df.index.get_loc(idx)+2,"",df.loc[idx,date_col],
                "Date is in the future.","Confirm whether future dates are valid for this dataset.")
    # IQR flags are review prompts, never automatic exclusions.
    for col in df.select_dtypes(include="number").columns:
        s = df[col].dropna()
        if len(s) >= 4:
            q1,q3 = s.quantile(.25),s.quantile(.75); iqr=q3-q1
            if iqr > 0:
                mask = (df[col] < q1-1.5*iqr) | (df[col] > q3+1.5*iqr)
                for idx in df.index[mask][:500]:
                    add("IQR_POTENTIAL_OUTLIER","Plausibility","Low",col,df.index.get_loc(idx)+2,
                        df.loc[idx,id_col] if id_col and id_col in df.columns else "",df.loc[idx,col],
                        "Potential IQR outlier; review, do not auto-delete.",
                        "Check clinical/programmatic plausibility and source documentation.")
    return findings

def profile(df):
    return {"rows":len(df),"columns":len(df.columns),"duplicate_rows":int(df.duplicated().sum()),
            "missing_cells":int(df.isna().sum().sum()),
            "completeness_pct":round(100*(1-df.isna().sum().sum()/max(1,df.size)),2),
            "column_types":{str(k):str(v) for k,v in df.dtypes.items()}}
