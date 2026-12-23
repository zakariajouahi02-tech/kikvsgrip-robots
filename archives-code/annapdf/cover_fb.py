from PIL import Image, ImageDraw, ImageFont, ImageOps
import glob
FB='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
FS='/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf'
import os
if not os.path.exists(FS): FS=FB
W,H=1640,924
G=(31,77,58); C=(250,245,236); GOLD=(232,184,96)
im=Image.new('RGB',(W,H),G); d=ImageDraw.Draw(im)
src=sorted(glob.glob('img/xmas-*.jpg'))
top=[src[i] for i in (0,1,3,6)]; bot=[src[i] for i in (7,9,11,13)]
cw=W//4; band=(372,552)  # bande centrale, dans la zone visible partout
for k,p in enumerate(top):
    im.paste(ImageOps.fit(Image.open(p).convert('RGB'),(cw-6,band[0]-3),Image.LANCZOS),(k*cw+3,0))
for k,p in enumerate(bot):
    im.paste(ImageOps.fit(Image.open(p).convert('RGB'),(cw-6,H-band[1]-3),Image.LANCZOS),(k*cw+3,band[1]+3))
d.rectangle((0,band[0],W,band[1]),fill=C)
cy=(band[0]+band[1])//2
d.text((W//2,cy-38),'Easy home recipes  ·  Free printable cookbook',font=ImageFont.truetype(FS,44),fill=G,anchor='mm')
d.text((W//2,cy+36),'payhip.com/AnnaRecipes',font=ImageFont.truetype(FB,64),fill=(178,34,34),anchor='mm')
im.save('/home/claude/Anna Recipes - couverture Facebook.jpg',quality=92)
# apercus: bureau (1640x624 centre) et mobile (centre 1280 de large)
im.crop((0,150,W,774)).resize((820,312)).save('/tmp/cov_desk.jpg')
