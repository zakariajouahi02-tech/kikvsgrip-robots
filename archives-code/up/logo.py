from PIL import Image, ImageDraw, ImageFont
F='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
S=2
def make(name, text, sub, circ, letter):
    W,H=930*S,220*S
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.ellipse((20*S,20*S,200*S,200*S),fill=circ)
    f=ImageFont.truetype(F,150*S); d.text((110*S,112*S),'A',font=f,fill=letter,anchor='mm')
    f=ImageFont.truetype(F,96*S); d.text((236*S,92*S),'Anna Recipes',font=f,fill=text,anchor='lm')
    f=ImageFont.truetype(F,27*S); d.text((240*S,165*S),'EASY HOME COOKING',font=f,fill=sub,anchor='lm')
    im=im.resize((930,220),Image.LANCZOS); im.save(name)
G=(31,77,58,255); C=(250,245,236,255)
make('anna-logo-dark.png',G,(178,34,34,255),G,C)
make('anna-logo-light.png',C,(232,184,96,255),C,G)
# previews
for n,bg in (('anna-logo-dark.png',(255,255,255)),('anna-logo-light.png',(60,45,40))):
    l=Image.open(n); b=Image.new('RGB',l.size,bg); b.paste(l,(0,0),l); b.save('prev-'+n.replace('png','jpg'))
