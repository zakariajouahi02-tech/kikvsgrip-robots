from PIL import Image, ImageDraw, ImageFont, ImageOps
FB='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
FS='/usr/share/fonts/truetype/google-fonts/Poppins-SemiBold.ttf'
import os
if not os.path.exists(FS): FS=FB
W,H=1080,1350
G=(31,77,58); C=(250,245,236); R=(178,34,34); GOLD=(232,184,96)
im=Image.new('RGB',(W,H),G); d=ImageDraw.Draw(im)
# 2x2 photos on top (810 px high)
ids=['01','02','03','04']
import glob
src=sorted(glob.glob('img/xmas-*.jpg'))
pick=[src[i] for i in (0,1,3,6)]
cw,ch=W//2,405
for k,p in enumerate(pick):
    t=ImageOps.fit(Image.open(p).convert('RGB'),(cw-6,ch-6),Image.LANCZOS)
    im.paste(t,((k%2)*cw+3,(k//2)*ch+3))
# FREE badge at the center of the grid
cx,cy=W//2,ch
d.ellipse((cx-120,cy-120,cx+120,cy+120),fill=R,outline=C,width=8)
d.text((cx,cy-22),'FREE',font=ImageFont.truetype(FB,72),fill=C,anchor='mm')
d.text((cx,cy+42),'EBOOK',font=ImageFont.truetype(FB,42),fill=GOLD,anchor='mm')
# text block
y=810
d.text((W//2,y+95),'15 Christmas Recipes',font=ImageFont.truetype(FB,84),fill=C,anchor='mm')
d.text((W//2,y+185),'Free printable cookbook',font=ImageFont.truetype(FS,50),fill=GOLD,anchor='mm')
d.line((W//2-90,y+245,W//2+90,y+245),fill=GOLD,width=4)
d.text((W//2,y+310),'Mains, sides, cookies and desserts',font=ImageFont.truetype(FS,38),fill=C,anchor='mm')
# button
bw,bh=560,96; bx,by=(W-bw)//2,y+385
d.rounded_rectangle((bx,by,bx+bw,by+bh),radius=48,fill=C)
d.text((W//2,by+bh//2),'Download it free',font=ImageFont.truetype(FB,44),fill=G,anchor='mm')
d.text((W//2,H-32),'ANNA RECIPES',font=ImageFont.truetype(FB,26),fill=GOLD,anchor='mm')
im.save('/home/claude/Anna Recipes - pub cookbook gratuit.jpg',quality=92)
