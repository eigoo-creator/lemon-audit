from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import FileResponse
import csv, os, uuid, datetime, subprocess

app = FastAPI(title="Lemon-Audit API", version="2.0")
REPORTS = "output/"

@app.post("/audit")
def audit(file: UploadFile = File(...)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="CSV only")
    uid = uuid.uuid4().hex
    in_path  = os.path.join(REPORTS, f"{uid}_in.csv")
    out_path = os.path.join(REPORTS, f"{uid}_audit.csv")
    pdf_path = os.path.join(REPORTS, f"{uid}_report.pdf")

    with open(in_path, "wb") as f:
        f.write(file.file.read())

    # audit
    with open(in_path, newline='', encoding='utf-8') as f_in, open(out_path, 'w', newline='', encoding='utf-8') as f_out:
        rows = [r for r in csv.DictReader(f_in)]
        out = []
        for r in rows:
            gbp = 0
            if not r.get('website'): gbp += 5
            if r.get('claimed') == 'False': gbp += 10
            if not r.get('rating') or float(r['rating']) < 4: gbp += 5
            if not r.get('review_count') or int(r['review_count'].split()[0]) < 5: gbp += 5
            site = 15 if not r.get('website') or 'google.com/maps' in r['website'] else 0
            out.append({'place_id': r['place_id'], 'name': r['name'], 'gbp_score': gbp, 'website_score': site, 'total_score': min(gbp + site, 100), 'audit_date': datetime.datetime.now(datetime.timezone.utc).isoformat()})
        w = csv.DictWriter(f_out, fieldnames=out[0].keys())
        w.writeheader(); w.writerows(out)

    # PDF
    subprocess.run(["python3", "-c",
        "import csv, datetime, os; from reportlab.lib.pagesizes import letter; from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer; from reportlab.lib.styles import getSampleStyleSheet; from reportlab.lib import colors; CSV='" + out_path + "'; PDF='" + pdf_path + "'; data=[r for r in csv.DictReader(open(CSV))]; style=getSampleStyleSheet(); story=[]; story.append(Paragraph('Local Lemon Audit – {} Businesses'.format(len(data)), style['Title'])); story.append(Spacer(1,12)); table_data=[['Name','GBP','Website','Total']]; [table_data.append([r['name'],r['gbp_score'],r['website_score'],r['total_score']]) for r in data]; t=Table(table_data); t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.grey),('TEXTCOLOR',(0,0),(-1,0),colors.whitesmoke),('ALIGN',(0,0),(-1,-1),'CENTER'),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('FONTSIZE',(0,0),(-1,0),10),('BOTTOMPADDING',(0,0),(-1,0),8),('GRID',(0,0),(-1,-1),1,colors.grey)])); story.append(t); SimpleDocTemplate(PDF, pagesize=letter).build(story)"],
        check=True)

    return {"download_pdf": f"/download/{uid}_report.pdf", "download_csv": f"/download/{uid}_audit.csv"}

@app.get("/download/{filename}")
def download(filename: str):
    path = os.path.join(REPORTS, filename)
    if not os.path.isfile(path):
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(path, media_type='application/pdf' if filename.endswith(".pdf") else 'text/csv')

@app.get("/")
def root():
    return {"status": "ok"}
