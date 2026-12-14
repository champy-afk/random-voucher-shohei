"""Place eight full-value vouchers around a packing list on each A4 page."""
import os
sys_path = os.path.join(os.path.dirname(__file__), "python-packages")
import io, json, sys
sys.path.insert(0,sys_path)
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor

W,H = A4
w,h = 61*mm,93*mm
left,top = (W-3*w)/2,(H-3*h)/2
slots=(0,1,2,3,5,6,7,8)
ink='#172E46'
muted='#405B70'
accent='#AC3915'

def paginate(records):
    pages=[]
    used=0
    for r in records:
        done=0
        while done<r['count']:
            if not used: pages.append([])
            take=min(8-used,r['count']-done)
            pages[-1].append(dict(r,start=used,take=take,before=done,after=r['count']-done-take))
            done+=take
            used=(used+take)%8
    return pages

def ticket(c,x,y,amount,number=None):
    c.saveState()
    c.translate(x,y)
    c.drawImage('client/voucher.jpg',0,0,w,h)
    c.scale(w/732,h/1116)
    value=f'{amount:,}'
    font='Helvetica-Bold'
    size=min(85,319/pdfmetrics.stringWidth(value,font,1))
    c.setFillColorRGB(.19,.18,.19)
    c.setFont(font,size)
    c.drawRightString(440,191,value)
    if number is not None:
        # Draw a vector circle so even large sets have matching number marks.
        digits=str(number)
        size=min(60,68/pdfmetrics.stringWidth(digits,font,1))
        c.setLineWidth(5)
        c.setStrokeColorRGB(.19,.18,.19)
        c.circle(115,466,43,stroke=1,fill=0)
        c.setFont(font,size)
        c.drawCentredString(115,466-size*.35,digits)
    c.restoreState()

def center(c,rows,page,total):
    c.saveState()
    c.translate(left+w,top+h)
    def text(x,y,s,size=9,color=ink,font='jp',width=None,right=False):
        c.saveState()
        c.translate(x,y)
        if width: c.scale(min(1,width/max(1,pdfmetrics.stringWidth(s,font,size))),1)
        c.setFillColor(HexColor(color))
        c.setFont(font,size)
        (c.drawRightString if right else c.drawString)(0,0,s)
        c.restoreState()
    c.setFillColor(HexColor(ink))
    c.rect(0,h-28,w,28,fill=1,stroke=0)
    text(9,h-18,'引換券の内訳',11,'#FFFFFF')
    text(w-9,h-18,f'{page} / {total}',10,'#FFFFFF','Helvetica-Bold',right=True)
    text(9,h-41,'左上から横順・中央を除く',7.3,muted)
    text(w-9,h-41,f"計 {sum(r['take'] for r in rows)} 枚",8,ink,right=True)
    y=h-49
    for i,r in enumerate(rows):
        notes=[]
        if r['before']: notes.append(f"前ページからの続き（印字済み {r['before']}枚）")
        if r['after']: notes.append(f"次ページに {min(8,r['after'])}枚"+(f"（残り計 {r['after']}枚）" if r['after']>8 else ''))
        height=(23 if len(rows)>5 else 32)+len(notes)*11
        c.setFillColor(HexColor('#F0F5FA' if i%2==0 else '#FFFFFF'))
        c.rect(4,y-height,w-8,height,fill=1,stroke=0)
        a=r['start']+1
        b=r['start']+r['take']
        slot=str(a) if a==b else f'{a}-{b}'
        text(9,y-10,slot,8,muted,'Helvetica-Bold')
        name=' '.join(r['name'].split())
        text(29,y-10,name,9 if len(rows)>5 else 10,width=w-39)
        baseline=y-(20 if len(rows)>5 else 24)
        text(29,baseline,f"{r['coin']:,} coin",8.5,ink,'Helvetica-Bold',width=75)
        count=f"{r['take']}枚" if not notes else f"今回{r['take']}枚 / 全{r['count']}枚"
        text(w-9,baseline,count,8.5,ink,width=56,right=True)
        for j,note in enumerate(notes):
            text(29,baseline-11*(j+1),note,8,accent,width=w-39)
        y-=height
    c.restoreState()

def sheet(records,preview_page=None):
    buf=io.BytesIO()
    c=canvas.Canvas(buf,pagesize=A4,pageCompression=1)
    c.setTitle('ランダム景品引換券 | A4 8枚＋内訳')
    pdfmetrics.registerFont(TTFont('jp','fonts/ipaexg.ttf'))
    pages=paginate(records)
    for index,rows in enumerate(pages):
        if preview_page is not None and preview_page!=index: continue
        c.setStrokeColorRGB(.45,.47,.5)
        c.setLineWidth(.32)
        for j in range(4):
            for direction in [-1,1]:
                x=left+j*w
                y=H/2+direction*h*1.5
                c.line(x,y+direction*mm,x,y+direction*4*mm)
                x=W/2+direction*w*1.5
                y=top+j*h
                c.line(x+direction*mm,y,x+direction*4*mm,y)
        for r in rows:
            section=slots[r['start']:r['start']+r['take']]
            for number,k in enumerate(section,start=r['before']+1):
                ticket(c,left+(k%3)*w,H-top-(k//3+1)*h,r['coin'],
                       number if r['count']>1 else None)
        center(c,rows,index+1,len(pages))
        c.showPage()
    c.save()
    return buf.getvalue()

if __name__=='__main__':
    req=json.load(sys.stdin)
    data=sheet(req['records'],req.get('page',0) if req.get('preview') else None)
    if req.get('preview'):
        import pypdfium2 as pdf
        page=pdf.PdfDocument(data)
        page[0].render(scale=1.65).to_pil().save(sys.stdout.buffer,format='PNG')
    else:
        sys.stdout.buffer.write(data)
