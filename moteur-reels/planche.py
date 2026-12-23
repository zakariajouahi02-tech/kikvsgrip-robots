import glob, sys
from PIL import Image
for m in sys.argv[1:]:
    fs=sorted(glob.glob(f"still_{m}_*.jpg"))
    ims=[Image.open(f).resize((360,640)) for f in fs]
    cols=7; rows=(len(ims)+cols-1)//cols
    sheet=Image.new("RGB",(cols*360,rows*640),"black")
    for i,im in enumerate(ims): sheet.paste(im,((i%cols)*360,(i//cols)*640))
    sheet.save(f"planche_{m}.jpg",quality=85)
