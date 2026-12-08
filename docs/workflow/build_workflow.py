from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import fitz
OUT=Path(__file__).resolve().parent
OUT.mkdir(parents=True,exist_ok=True)
W,H=1600,1050
for name,file in [('Sans','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),('Bold','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')]:pdfmetrics.registerFont(TTFont(name,file))
c=canvas.Canvas(str(OUT/'Academic_Weapon_Workflow_v2.pdf'),pagesize=(W,H));c.setTitle('Academic Weapon - how the assistant works');c.setAuthor('Academic Weapon - Jacobo and Daniel')
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
BG='#091e33';PANEL='#15364f';LINE='#3d617b';INK='#eff7fc';MUTED='#b4cbdc';TEAL='#9edfcf';PURPLE='#c7b7f7';BLUE='#a9d7f2'
def color(h):return tuple(int(h[i:i+2],16)/255 for i in (1,3,5))
def rect(x,y,w,h,fill=PANEL,stroke=LINE,r=20):
 c.setFillColorRGB(*color(fill));c.setStrokeColorRGB(*color(stroke));c.setLineWidth(1.2);c.roundRect(x,H-y-h,w,h,r,fill=1,stroke=1)
 svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>')
def text(x,y,s,size=18,fill=INK,bold=False):
 font='Bold' if bold else 'Sans';c.setFont(font,size);c.setFillColorRGB(*color(fill));c.drawString(x,H-y,s)
 svg.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans,Arial,sans-serif" font-size="{size}" font-weight="{700 if bold else 400}" fill="{fill}">{escape(s)}</text>')
def wrapped(x,y,s,width,size=18,leading=25,fill=MUTED,bold=False):
 words=s.split();lines=[];line='';font='Bold' if bold else 'Sans'
 for word in words:
  candidate=(line+' '+word).strip()
  if pdfmetrics.stringWidth(candidate,font,size)>width and line:lines.append(line);line=word
  else:line=candidate
 if line:lines.append(line)
 for i,line in enumerate(lines):text(x,y+i*leading,line,size,fill,bold)
 return y+len(lines)*leading

def path(points,stroke=BLUE,width=2,dashed=False,arrow=True):
 c.setStrokeColorRGB(*color(stroke));c.setLineWidth(width);c.setDash([5,5] if dashed else [])
 p=c.beginPath();p.moveTo(points[0][0],H-points[0][1])
 for x,y in points[1:]:p.lineTo(x,H-y)
 c.drawPath(p);c.setDash([])
 svg.append('<polyline points="'+' '.join(f'{x},{y}' for x,y in points)+f'" fill="none" stroke="{stroke}" stroke-width="{width}"'+(' stroke-dasharray="5 5"' if dashed else '')+'/>')
 if arrow:
  x,y=points[-1];px,py=points[-2];dx,dy=x-px,y-py;mag=(dx*dx+dy*dy)**.5;dx/=mag;dy/=mag
  a=(x-9*dx+4*dy,y-9*dy-4*dx);b=(x-9*dx-4*dy,y-9*dy+4*dx)
  q=c.beginPath();q.moveTo(x,H-y);q.lineTo(a[0],H-a[1]);q.lineTo(b[0],H-b[1]);q.close();c.setFillColorRGB(*color(stroke));c.drawPath(q,fill=1,stroke=0)
  svg.append(f'<polygon points="{x},{y} {a[0]},{a[1]} {b[0]},{b[1]}" fill="{stroke}"/>')
rect(0,0,W,H,BG,BG,0)
text(60,58,'ACADEMIC WEAPON  /  OBSERVABLE TOOL WORKFLOW',14,BLUE,True)
text(60,115,'From course context to a useful next action',38,INK,True)
text(60,154,'Local tools prepare context. AI teaches. The student controls the request.',22,MUTED)
rect(60,198,700,135)
text(84,230,'01  PRIVATE CLASS WORKSPACE',14,TEAL,True)
wrapped(84,263,'Brightspace + saved calendar + optional Drive + manual uploads',650,19,26,INK)
text(84,309,'Local imports; compare text versions on re-sync. No AI call.',17,MUTED)
rect(820,198,720,135)
text(844,230,'02  THE STUDENT ASKS',14,BLUE,True)
wrapped(844,264,'Ask freely, prepare an assignment, or enter available study time and progress.',660,19,26,INK)
text(844,309,'The latest request wins; tools do not force a fixed study mode.',17,MUTED)
path([(260,333),(260,398)],TEAL)
path([(1180,333),(1180,359),(300,359),(300,398)],BLUE)
xs=[60,440,820,1200]
cards=[
 ('03  /  LOCAL CODE','Review evidence',TEAL,['Search the selected class.','Put assignment directions first.','If essential evidence is missing:','one additional targeted search.','Report gaps; coverage is partial.']),
 ('04  /  PERMISSION','Prepare context',TEAL,['Check AI on, key and consent.','Add recent chat and relevant','same-class learning notes.','Brief: directions + support.','Plan: time + progress + dates.']),
 ('05  /  AI','Draft useful help',PURPLE,['One normal model request.','Follow the latest question.','Short sections and next steps;','expand when asked for depth.','Propose evidenced learning notes.']),
 ('06  /  CODE + STUDENT','Check and show',TEAL,['Check quotes against excerpts.','Withhold unsupported course text.','Show sources; save local chat.','Keep suggestions distinct.','Student reviews key claims.'])]
for x,(role,title,tint,lines) in zip(xs,cards):
 rect(x,398,340,238)
 text(x+22,430,role,13,tint,True)
 text(x+22,466,title,22,INK,True)
 for i,line in enumerate(lines):text(x+22,501+i*24,line,15.5,MUTED)
for i in range(3):path([(xs[i]+340,516),(xs[i+1],516)],BLUE)
text(60,682,'FOCUSED TOOLS  /  EXPAND ONLY WHEN NEEDED',13,BLUE,True)
for x,title,body in [
 (60,'Learning memory - included','Specific practice observations carry across chats in this class. Code requires a quote from the student. Notes are editable, removable and never certify mastery.'),
 (560,'Time-based session plan','Student enters 10-240 minutes, focus and progress. A local allocation fits that budget; AI uses it with learning notes and saved dates. No promise of completion.'),
 (1060,'Source changes','Re-import compares saved text versions. Show before/after changed lines and timestamps. Changes do not silently settle date conflicts or edit the calendar.')]:
 rect(x,702,480,172,fill='#102d44',stroke='#33556e',r=16)
 text(x+20,737,title,18,INK,True)
 wrapped(x+20,767,body,435,16,23,MUTED)
path([(1420,636),(1420,658),(300,658),(300,702)],TEAL)
text(515,651,'A validated practice observation can update learning memory',13,TEAL)
path([(300,874),(300,925),(550,925),(550,670),(607,670),(607,636)],TEAL,dashed=True)
text(625,924,'Relevant learning notes inform the next consented request.',17,TEAL)
text(60,978,'GUARDRAILS',12,TEAL,True)
text(181,978,'Quote matching checks wording, not truth. No automatic coursework submissions or calendar edits.',17,MUTED)
text(60,1018,'Prototype PR #14, study-tools revision. Local fixture checks; live model quality and Mac acceptance testing remain pending.',13,'#8eabc1')
c.showPage();c.save();svg.append('</svg>');(OUT/'Academic_Weapon_Workflow_v2.svg').write_text('\n'.join(svg))
doc=fitz.open(OUT/'Academic_Weapon_Workflow_v2.pdf');page=doc[0];page.get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False).save(OUT/'Academic_Weapon_Workflow_v2.png')
print('Created PDF, SVG and PNG.')
