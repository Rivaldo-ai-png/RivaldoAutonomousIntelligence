from pathlib import Path
import pandas as pd
from agents.pipeline import run_pipeline
from agents.reporting import build_reports

inbox=Path("data/inbox")
files=list(inbox.glob("*.csv"))+list(inbox.glob("*.xlsx"))+list(inbox.glob("*.xls"))
if not files:
    print("No datasets in data/inbox; nothing to process.")
for path in files:
    try:
        df=pd.read_csv(path) if path.suffix.lower()==".csv" else pd.read_excel(path)
        result=run_pipeline(df,path.name)
        outputs=build_reports(result,df)
        print(f"Processed {path.name}: {outputs}")
    except Exception as exc:
        print(f"FAILED {path.name}: {exc}")
        raise
