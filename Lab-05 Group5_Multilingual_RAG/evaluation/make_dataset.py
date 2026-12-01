"""Authoring utility; bundled PDFs/CSV already generated. Requires reportlab."""
from pathlib import Path
import csv
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
ROOT=Path(__file__).resolve().parents[1]
rows=list(csv.reader((ROOT/'evaluation/benchmark_source.tsv').open(encoding='utf-8'),delimiter='\t'))
queries=[]
for group in ('Admissions','Academic','Services'):
    name=f'Demo_{group}.pdf'; c=canvas.Canvas(str(ROOT/'documents'/name),pagesize=A4)
    c.setTitle(f'Fictional demonstration university | {group}')
    for page,row in enumerate([r for r in rows if r[0]==group],1):
        _,topic,text,en,si,ta,ref=row
        c.setFillColorRGB(.11,.22,.34); c.rect(0,730,595,112,fill=1,stroke=0)
        c.setFillColorRGB(1,1,1); c.setFont('Helvetica-Bold',18); c.drawString(50,787,'Demonstration University')
        c.setFont('Helvetica',11); c.drawString(50,762,f'{group} | Fictional benchmark document')
        c.setFillColorRGB(.1,.15,.22); c.setFont('Helvetica-Bold',18); c.drawString(50,680,topic)
        c.setFont('Helvetica',12)
        for i,line in enumerate(simpleSplit(text,'Helvetica',12,495)): c.drawString(50,644-i*19,line)
        c.setFont('Helvetica-Oblique',10); c.drawString(50,70,'Synthetic teaching data. Not an actual university policy.')
        c.drawRightString(545,45,f'Page {page}'); c.showPage()
        for lang,q in [('en',en),('si',si),('ta',ta)]:
            queries.append(dict(id=f'{group[:3].lower()}{page:02}_{lang}',concept=f'{group[:3].lower()}{page:02}',language=lang,question=q,reference_answer_en=ref,source=name,page=page,evidence=text))
    c.save()
with (ROOT/'evaluation/questions.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(queries[0])); writer.writeheader();writer.writerows(queries)
print(f'Generated {len(queries)} questions')
