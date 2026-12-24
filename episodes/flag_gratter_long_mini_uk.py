import sys; sys.path.insert(0,'/home/claude/kikvsgrip-robots/episodes')
from flag_gratter_long import *
from PIL import Image, ImageDraw
def fleche(im, x0,y0,x1,y1, col=(230,30,40), w=34):
    import math
    d=ImageDraw.Draw(im)
    ang=math.atan2(y1-y0,x1-x0)
    hx=x1-70*math.cos(ang); hy=y1-70*math.sin(ang)
    for c,ww in ((( 0,0,0),w+16),(col,w)):
        d.line([(x0,y0),(hx,hy)],fill=c,width=ww)
        p=[(x1,y1),(hx+55*math.cos(ang+1.57),hy+55*math.sin(ang+1.57)),(hx+55*math.cos(ang-1.57),hy+55*math.sin(ang-1.57))]
        if c==(0,0,0):
            p=[(x1+12*math.cos(ang),y1+12*math.sin(ang)),(hx+66*math.cos(ang+1.57),hy+66*math.sin(ang+1.57)),(hx+66*math.cos(ang-1.57),hy+66*math.sin(ang-1.57))]
        d.polygon(p,fill=c)
im = fond16()
c = Carte("GB")
for k in (0, 3):
    for p in chemin(ZONES[k]): c.gratte(p)
    c.leve()
V.colle_sc(im, c.image(), 500, 540, 0.9)
V.colle_sc(im, V.txt_sprite("?", 280, WHITE, 20), 370, 470)
V.colle_sc(im, G.piece(), 500 - CW*0.45, 540 + CH*0.45, 1.4)
V.colle_sc(im, V.pilule_sp("25 FLAGS", 80, WHITE, RED), 330, 150)
kk = Image.open(f"{ASSETS}/kik_sneakers.png").convert("RGBA")
gg = Image.open(f"{ASSETS}/grip_sneakers_full.png").convert("RGBA")
V.colle_sc(im, V.ombre_portee(kk.resize((260, round(260*kk.height/kk.width)), Image.LANCZOS), 8,10,6,120), 1180, 800)
V.colle_sc(im, V.ombre_portee(gg.resize((370, round(370*gg.height/gg.width)), Image.LANCZOS), 8,10,6,120), 1510, 730)
fleche(im, 1255, 660, 880, 420)
V.colle_sc(im, V.txt_sprite("SCRATCH &", 130, WHITE, 16), 1430, 120)
V.colle_sc(im, V.txt_sprite("FIND YOUR", 130, YEL, 16), 1430, 260)
V.colle_sc(im, V.txt_sprite("COUNTRY!", 130, YEL, 16), 1430, 400)
im.convert("RGB").save("/tmp/w/gl/Miniature_Scratch_25_Flags_UK.jpg", quality=93)
im.convert("RGB").resize((640,360)).save("/tmp/w/gl/m2s.jpg")
