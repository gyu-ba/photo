from PIL import Image,ImageFilter,ImageEnhance,ImageChops
import numpy as np
def st(src,out,rim,print_=True,w=None):
    a=Image.open(src).convert('RGBA');bb=a.getchannel('A').point(lambda v:255*(v>20)).getbbox();a=a.crop(bb);W,H=a.size;c=Image.new('RGBA',(W+rim*4,H+rim*4));c.paste(a,(rim*2,rim*2))
    al=c.getchannel('A');rgb=Image.new('RGB',c.size,(243,234,214));rgb.paste(c.convert('RGB'),(0,0),al)
    if print_:
        x=np.asarray(ImageEnhance.Contrast(rgb.filter(ImageFilter.ModeFilter(5))).enhance(1.12),'float32');r=np.random.default_rng(1);x=np.floor(x/22+r.random(x.shape[:2])[...,None]*.7)*22+8;x=x*.88+np.array([243,226,190])*.12*x/255+np.array([16,11,4]);rgb=Image.fromarray(x.clip(0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(.6))
    # 가위로 오린 듯한 흰 테두리
    m=al.filter(ImageFilter.GaussianBlur(rim*.62)).point(lambda v:255*(v>28)).filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.GaussianBlur(1))
    base=Image.new('RGB',c.size,(243,234,214));base.paste(rgb,(0,0),al);base.putalpha(m);base.save(out)
for s,r in(('tree',16),('garland',16),('bauble',14)):st(s+'-r.png',s+'.png',r,s!='bauble')
st('cat1.png','kit1.png',18);st('cat2.png','kit2.png',18)
