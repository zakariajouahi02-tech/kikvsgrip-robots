from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from PIL import Image
import os
from recipes import R
F="/usr/share/fonts/truetype/google-fonts/"
for n in ("Regular","Bold","Medium"): pdfmetrics.registerFont(TTFont("P-"+n,F+f"Poppins-{n}.ttf"))
W,H=letter
GREEN,RED,CREAM,INK,GOLD=HexColor("#1F4D3A"),HexColor("#B3261E"),HexColor("#FBF7F0"),HexColor("#2B2B2B"),HexColor("#C8963E")
IMG={0:1,1:2,2:3,3:12,4:13,5:10,6:11,7:4,8:5,9:6,10:7,11:8,12:9,13:15,14:14}
def crop(i,w,h,name):
    im=Image.open(f"img/xmas-{IMG[i]:02d}-z-image-turbo-1.jpg").convert("RGB")
    a=w/h; iw,ih=im.size
    if iw/ih>a: nw=int(ih*a); im=im.crop(((iw-nw)//2,0,(iw-nw)//2+nw,ih))
    else: nh=int(iw/a); im=im.crop((0,(ih-nh)//2,iw,(ih-nh)//2+nh))
    p=f"img/_{name}.jpg"; im.save(p,quality=88); return p
c=canvas.Canvas("/home/claude/Anna Recipes - 15 Christmas Recipes.pdf",pagesize=letter)
c.setTitle("15 Christmas Recipes"); c.setAuthor("Anna Recipes")
def bg():
    c.setFillColor(CREAM); c.rect(0,0,W,H,stroke=0,fill=1)
def footer(n):
    c.setFont("P-Regular",8.5); c.setFillColor(HexColor("#8A8A8A"))
    c.drawString(48,26,"Anna Recipes  ·  15 Christmas Recipes"); c.drawRightString(W-48,26,str(n))
# cover
bg()
tiles=[0,1,7,8]
tw,th=W/2,300
for k,i in enumerate(tiles):
    c.drawImage(crop(i,tw,th,f"cov{k}"),(k%2)*tw,H-th*(k//2+1),tw,th)
c.setFillColor(GREEN); c.rect(0,0,W,H-600,stroke=0,fill=1)
c.setFillColor(GOLD); c.rect(0,H-600-4,W,4,stroke=0,fill=1)
c.setFillColor(white); c.setFont("P-Bold",40); c.drawCentredString(W/2,128,"15 Christmas Recipes")
c.setFont("P-Medium",14); c.drawCentredString(W/2,98,"Easy family favorites for the whole holiday table")
c.setFillColor(GOLD); c.setFont("P-Bold",13); c.drawCentredString(W/2,52,"ANNA RECIPES")
c.showPage()
# contents
bg(); c.setFillColor(GREEN); c.setFont("P-Bold",28); c.drawString(48,H-90,"What's inside")
c.setFillColor(INK); c.setFont("P-Regular",11)
c.drawString(48,H-116,"Mains, sides, breakfast, cookies and a warm drink. Every recipe fits on one page, ready to print.")
y=H-165
for i,r in enumerate(R):
    c.setFont("P-Bold",12); c.setFillColor(RED); c.drawString(48,y,f"{i+1:02d}")
    c.setFillColor(INK); c.setFont("P-Medium",12); c.drawString(82,y,r["t"])
    c.setFont("P-Regular",10); c.setFillColor(HexColor("#7A7A7A")); c.drawRightString(W-48,y,f"{r['cat']}  ·  page {i+3}")
    c.setStrokeColor(HexColor("#E4DCCB")); c.setLineWidth(0.6); c.line(48,y-10,W-48,y-10)
    y-=34
footer(2); c.showPage()
ST_I=ParagraphStyle("i",fontName="P-Regular",fontSize=9.8,leading=13.6,textColor=INK)
ST_S=ParagraphStyle("s",fontName="P-Regular",fontSize=10.1,leading=14.2,textColor=INK)
ST_T=ParagraphStyle("t",fontName="P-Regular",fontSize=10,leading=14,textColor=INK)
for i,r in enumerate(R):
    bg(); ph=238
    c.drawImage(crop(i,W,ph,f"r{i}"),0,H-ph,W,ph)
    c.setFillColor(RED); c.roundRect(48,H-ph-13,118,26,13,stroke=0,fill=1)
    c.setFillColor(white); c.setFont("P-Bold",10); c.drawCentredString(107,H-ph-4,r["cat"].upper())
    y=H-ph-52
    c.setFillColor(GREEN); c.setFont("P-Bold",24 if len(r["t"])<34 else 20); c.drawString(48,y,r["t"])
    y-=22; c.setFont("P-Medium",10.5); c.setFillColor(HexColor("#6B6B6B"))
    c.drawString(48,y,f"Prep {r['prep']}   ·   Cook {r['cook']}   ·   Makes {r['serves']}")
    y-=14; c.setStrokeColor(GOLD); c.setLineWidth(1.2); c.line(48,y,W-48,y)
    top=y-24
    c.setFillColor(RED); c.setFont("P-Bold",12); c.drawString(48,top,"INGREDIENTS"); c.drawString(262,top,"STEPS")
    yy=top-20
    for s in r["ing"]:
        p=Paragraph("•&nbsp; "+s,ST_I); w,h=p.wrap(190,400); p.drawOn(c,48,yy-h+10); yy-=h+3.5
    y2=top-20
    for k,s in enumerate(r["steps"],1):
        c.setFillColor(GREEN); c.circle(271,y2+3,9,stroke=0,fill=1)
        c.setFillColor(white); c.setFont("P-Bold",9.5); c.drawCentredString(271,y2-0.5,str(k))
        p=Paragraph(s,ST_S); w,h=p.wrap(W-48-290,400); p.drawOn(c,290,y2-h+11); y2-=max(h,18)+7
    low=min(yy,y2)
    p=Paragraph("<font name='P-Bold' color='#1F4D3A'>Anna's tip: </font>"+r["tip"],ST_T); w,h=p.wrap(W-96-28,200)
    by=max(46,min(low-h-30,110))
    assert low-4>by+h+20, (r["t"],low,by,h)
    c.setFillColor(HexColor("#F1E9D8")); c.roundRect(48,by,W-96,h+20,8,stroke=0,fill=1); p.drawOn(c,62,by+10)
    footer(i+3); c.showPage()
bg(); c.setFillColor(GREEN); c.rect(0,H-250,W,250,stroke=0,fill=1)
c.setFillColor(white); c.setFont("P-Bold",30); c.drawCentredString(W/2,H-130,"Merry Christmas!")
c.setFont("P-Medium",13); c.drawCentredString(W/2,H-162,"Thank you for cooking with us this season.")
c.setFillColor(INK); c.setFont("P-Bold",15); c.drawCentredString(W/2,H-320,"Want a new recipe every day?")
c.setFont("P-Regular",12); c.drawCentredString(W/2,H-346,"Follow Anna Recipes on Facebook and Pinterest.")
c.drawCentredString(W/2,H-366,"Save your favorites and share this booklet with someone who loves to cook.")
c.setFont("P-Regular",9); c.setFillColor(HexColor("#8A8A8A"))
c.drawCentredString(W/2,70,"Photos are illustrations. Ovens vary, so check doneness a few minutes early.")
c.drawCentredString(W/2,56,"Check labels if you cook for someone with food allergies.")
footer(18); c.showPage(); c.save(); print("ok")
