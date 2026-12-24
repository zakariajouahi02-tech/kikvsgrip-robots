import sys; sys.path.insert(0,'/home/claude/kikvsgrip-robots/episodes')
from flag_gratter_long import *
from PIL import Image, ImageDraw
def fleche(im, x0,y0,x1,y1, col=(255,214,0), w=26):
    import math
    from PIL import ImageDraw
    # courbe de Bezier douce, trait effile, contour noir fin
    cx,cy=x0-170, y1-40
    pts=[]
    N=400
    for i in range(N+1):
        t=i/N
        x=(1-t)**2*x0+2*(1-t)*t*cx+t*t*x1; y=(1-t)**2*y0+2*(1-t)*t*cy+t*t*y1
        pts.append((x,y,t))
    tx,ty=pts[-1][0]-pts[-25][0], pts[-1][1]-pts[-25][1]
    ang=math.atan2(ty,tx)
    big=im.resize((im.width*2,im.height*2)) if False else None
    d=ImageDraw.Draw(im)
    for c,extra in (((20,20,20),7),(col,0)):
        for x,y,t in pts[:-30]:
            r=(w*(0.35+0.65*t))/2+extra
            d.ellipse([x-r,y-r,x+r,y+r],fill=c)
        L=62+extra*1.4; Wd=44+extra*1.2
        hx,hy=x1-L*math.cos(ang), y1-L*math.sin(ang)
        p=[(x1+extra*math.cos(ang),y1+extra*math.sin(ang)),(hx+Wd*math.cos(ang+1.5708),hy+Wd*math.sin(ang+1.5708)),(hx+Wd*math.cos(ang-1.5708),hy+Wd*math.sin(ang-1.5708))]
        d.polygon(p,fill=c)
im = fond16()
c = Carte("GB")
for k in (0, 3):
    for p in chemin(ZONES[k]): c.gratte(p)
    c.leve()
V.colle_sc(im, c.image(), 500, 540, 0.9)
V.colle_sc(im, V.txt_sprite("?", 280, WHITE, 20), 370, 470)
V.colle_sc(im, G.piece(), 500 + CW*0.9*0.36, 540 + CH*0.9*0.3, 1.3)
V.colle_sc(im, V.pilule_sp("SCRATCH & GUESS", 66, WHITE, RED), 400, 150)
kk = Image.open(f"{ASSETS}/kik_sneakers.png").convert("RGBA")
gg = Image.open(f"{ASSETS}/grip_sneakers_full.png").convert("RGBA")
V.colle_sc(im, V.ombre_portee(kk.resize((260, round(260*kk.height/kk.width)), Image.LANCZOS), 8,10,6,120), 1180, 800)
V.colle_sc(im, V.ombre_portee(gg.resize((370, round(370*gg.height/gg.width)), Image.LANCZOS), 8,10,6,120), 1510, 730)
fleche(im, 1230, 570, 900, 360)
V.colle_sc(im, V.txt_sprite("ONLY 1%", 170, YEL, 18), 1430, 135)
V.colle_sc(im, V.txt_sprite("CAN GUESS", 125, WHITE, 16), 1430, 295)
V.colle_sc(im, V.txt_sprite("ALL 25!", 125, WHITE, 16), 1430, 425)
im.convert("RGB").save("/tmp/w/gl/Miniature_Scratch_25_Flags_UK.jpg", quality=93)
im.convert("RGB").resize((640,360)).save("/tmp/w/gl/m2s.jpg")
