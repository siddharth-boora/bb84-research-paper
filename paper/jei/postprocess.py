import docx
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
d=docx.Document('/tmp/jei/raw.docx')
normal=d.styles['Normal']
def fmt_run(r,size=11,bold=None,italic=None):
    r.font.name='Arial'; r.font.size=Pt(size); r.font.color.rgb=RGBColor(0,0,0)
    rpr=r._r.get_or_add_rPr(); rf=rpr.find(qn('w:rFonts'))
    if rf is None: rf=OxmlElement('w:rFonts'); rpr.insert(0,rf)
    for a in ('w:ascii','w:hAnsi','w:cs','w:eastAsia'): rf.set(qn(a),'Arial')
    if bold is not None: r.bold=bold
    if italic is not None: r.italic=italic
for p in d.paragraphs:
    name=p.style.name; pf=p.paragraph_format
    size=11; bold=None; italic=None
    if name=='Heading 1':
        for r in p.runs: r.text=r.text.upper()
        bold=True; italic=False
    elif name=='Heading 2': bold=False; italic=True
    elif name=='JTitle': size=16; bold=True
    elif name in ('JAuthors','JBold'): bold=True
    if name.startswith('Heading') or name.startswith('J') or name in ('Body Text','First Paragraph','Compact','Normal','Captioned Figure','Figure','Image Caption'):
        p.style=normal
    pf.line_spacing=1.5; pf.space_before=Pt(0); pf.space_after=Pt(0); pf.first_line_indent=None
    pf.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
    if any(r._r.find(qn('w:drawing')) is not None for r in p.runs): pf.alignment=WD_ALIGN_PARAGRAPH.CENTER
    for r in p.runs: fmt_run(r,size,bold,italic)
for t in d.tables:
    pr=t._tbl.tblPr
    for old in pr.findall(qn('w:tblStyle')): pr.remove(old)
    b=OxmlElement('w:tblBorders')
    for e in ('top','bottom','insideH'):
        x=OxmlElement('w:'+e); x.set(qn('w:val'),'single'); x.set(qn('w:sz'),'6'); x.set(qn('w:color'),'000000'); b.append(x)
    pr.append(b)
    for row in t.rows:
        for c in row.cells:
            for p in c.paragraphs:
                p.style=normal; p.paragraph_format.space_after=Pt(0); p.paragraph_format.line_spacing=1.15
                for r in p.runs: fmt_run(r)
normal.font.name='Arial'; normal.font.size=Pt(11)
for sec in d.sections:
    sp=sec._sectPr
    for old in sp.findall(qn('w:lnNumType')): sp.remove(old)
    ln=OxmlElement('w:lnNumType'); ln.set(qn('w:countBy'),'1'); ln.set(qn('w:restart'),'continuous')
    pgmar=sp.find(qn('w:pgMar')); (pgmar.addnext(ln) if pgmar is not None else sp.append(ln))
    sec.left_margin=sec.right_margin=sec.top_margin=sec.bottom_margin=Inches(1)
d.save('/tmp/jei/paper.docx')
