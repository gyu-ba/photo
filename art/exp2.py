# 격자·한 줄 프레임을 사이트용으로 저장. exp.py의 보정을 그대로 씁니다.
import sys,math,numpy as np
from PIL import Image,ImageChops,ImageEnhance,ImageFilter
suf=sys.argv[1] if len(sys.argv)>1 else ''
D='/home/claude/photo/public/frames/';src=open('/home/claude/v2/exp.py').read()
exec(src[src.index("def warm("):src.index("for n,sat,br in")].replace("k=rgb.width/1080","k=rgb.width/W0").replace("in enumerate(wv(*a))","in enumerate(wv(*a[:6]))"))
exec(open('/home/claude/v2/lay_lights.py').read())
for n,sat,br in(('fir',1.06,1.10),('scrap',1.14,1.08)):
    for kind,W0 in(('grid',1200),('strip',800)):
        a=Image.open(f'{n}-{kind}{suf}.png').convert('RGBA');al=a.getchannel('A');rgb=Image.new('RGB',a.size,(60,50,40));rgb.paste(a.convert('RGB'),(0,0),al.point(lambda v:255*(v>8)));rgb=ImageEnhance.Color(ImageEnhance.Brightness(rgb).enhance(br)).enhance(sat)
        if n=='fir':rgb=warm(rgb,FAIRY[kind])
        b=rgb.convert('RGBA');b.putalpha(al);b.save(f'{D}{n}-{kind}.webp',quality=82,method=6,alpha_quality=95)
