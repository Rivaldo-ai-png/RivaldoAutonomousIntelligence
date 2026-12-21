from pathlib import Path
from datetime import datetime
import pandas as pd
from docx import Document
from docx.shared import Inches, Pt
from pptx import Presentation
from pptx.util import Inches as PInches, Pt as PPt
from openpyxl.styles import Font, PatternFill

OUT = Path("generated_reports")
OUT.mkdir(exist_ok=True)

def build_reports(result, source_df=None):
    stamp=datetime.now().strftime("%Y%m%d_%H%M%S")
    base=f"Rivaldo_Intelligence_{stamp}"
    a=pd.DataFrame(result["agent1"]["findings"])
    confirmed=pd.DataFrame(result["agent2"]["confirmed"])
    missed=pd.DataFrame(result["agent2"]["missed"])
    disputed=pd.DataFrame(result["agent2"]["disputed"])
    profile=pd.DataFrame([result["profile"]])
    xlsx=OUT/f"{base}.xlsx"
    with pd.ExcelWriter(xlsx,engine="openpyxl") as w:
        profile.to_excel(w,index=False,sheet_name="Dataset profile")
        a.to_excel(w,index=False,sheet_name="Agent 1 findings")
        confirmed.to_excel(w,index=False,sheet_name="Confirmed")
        missed.to_excel(w,index=False,sheet_name="Missed findings")
        disputed.to_excel(w,index=False,sheet_name="Disputed")
        pd.DataFrame(result["audit_log"]).to_excel(w,index=False,sheet_name="Audit trail")
        for ws in w.book.worksheets:
            ws.freeze_panes="A2"; ws.auto_filter.ref=ws.dimensions
            for cell in ws[1]:
                cell.font=Font(bold=True,color="FFFFFF"); cell.fill=PatternFill("solid",fgColor="C94F8C")
            for col in ws.columns:
                ws.column_dimensions[col[0].column_letter].width=min(42,max(12,max(len(str(c.value or "")) for c in col)+2))
    doc=Document()
    doc.add_heading("Data Quality Assurance & Independent Audit Report",0)
    doc.add_paragraph(f"Dataset: {result['dataset_name']} | Run ID: {result['run_id']}")
    doc.add_heading("Executive summary",1)
    doc.add_paragraph(f"{result['profile']['rows']} rows and {result['profile']['columns']} columns were assessed. Completeness was {result['profile']['completeness_pct']}%. Agent 1 raised {len(a)} findings. Agent 2 independently confirmed {len(confirmed)}, disputed {len(disputed)} and identified {len(missed)} additional findings. Agreement rate: {result['agent2']['agreement_rate']}%.")
    doc.add_heading("Key audit results",1)
    for label, val in [("Agent 1 findings",len(a)),("Confirmed findings",len(confirmed)),("Missed by Agent 1",len(missed)),("Disputed findings",len(disputed))]:
        doc.add_paragraph(f"{label}: {val}",style="List Bullet")
    doc.add_heading("Interpretation and limitations",1)
    doc.add_paragraph("Automated flags are screening signals, not proof of error. Outliers require contextual review. Accuracy cannot be established without source-document verification; timeliness requires reporting schedules; referential integrity requires linked tables and defined relationships.")
    doc.add_heading("Recommended actions",1)
    doc.add_paragraph("Prioritise critical and high-severity findings, verify against source records, assign accountable owners, document corrective actions and require independent verification before closure.")
    doc.add_heading("Finding details",1)
    for _,r in a.head(100).iterrows():
        doc.add_paragraph(f"{r.get('severity')} | {r.get('rule_id')} | {r.get('variable')} | Row {r.get('row_number')}: {r.get('finding')} Recommendation: {r.get('recommendation')}",style="List Bullet")
    docx=OUT/f"{base}.docx"; doc.save(docx)
    prs=Presentation()
    slide=prs.slides.add_slide(prs.slide_layouts[0]); slide.shapes.title.text="Data Quality & Independent Audit"; slide.placeholders[1].text=f"{result['dataset_name']}\\nRivaldo Autonomous Intelligence"
    def add_slide(title, lines):
        s=prs.slides.add_slide(prs.slide_layouts[1]); s.shapes.title.text=title
        tf=s.placeholders[1].text_frame; tf.clear()
        for i,line in enumerate(lines):
            p=tf.paragraphs[0] if i==0 else tf.add_paragraph(); p.text=str(line); p.font.size=PPt(22)
    add_slide("Executive snapshot",[f"Records: {result['profile']['rows']}",f"Completeness: {result['profile']['completeness_pct']}%",f"Agent 1 findings: {len(a)}",f"Independent agreement: {result['agent2']['agreement_rate']}%"])
    add_slide("Independent audit",[f"Confirmed: {len(confirmed)}",f"Disputed: {len(disputed)}",f"Additional missed findings: {len(missed)}","Agent 2 recomputed checks against the original dataset."])
    add_slide("Priority actions",["Verify critical/high-severity flags against source documents.","Assign owners and due dates to corrective actions.","Document evidence before issue closure.","Review recurring patterns and provide targeted coaching."])
    add_slide("Interpretation safeguards",["Potential outliers are not automatically errors.","Accuracy needs source verification.","Timeliness needs reporting schedules.","No automated staff disciplinary conclusions."])
    pptx=OUT/f"{base}.pptx"; prs.save(pptx)
    return {"Excel":str(xlsx),"Word":str(docx),"PowerPoint":str(pptx)}
