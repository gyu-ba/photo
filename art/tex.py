import numpy as np
from PIL import Image,ImageFilter,ImageDraw
rg=np.random.default_rng(2)
def nz(w,h,s,seed=0):
    r=np.random.default_rng(seed);a=Image.fromarray((r.random((h//s+3,w//s+3))*255).astype('uint8')).resize((w,h),Image.BICUBIC);return np.asarray(a,dtype='float32')/255-.5
def tartan(name,W,H,base,sett,T,rot=0,k=3,fuzz=.16):
    n=int(max(W,H)*1.6);line=np.tile(np.array(base,'float32'),(T,1))
    for o,w,c in sett:line[o:o+w]=c
    L=np.tile(line,(n//T+1,1))[:n];y,x=np.mgrid[0:n,0:n];tw=(((x+y)//k)%4<2)[...,None];a=np.where(tw,L[None,:,:],L[:,None,:]).astype('float32')
    a*=(.86+.2*(((x+y)//k)%2))[...,None];a*=(1+fuzz*2*rg.normal(0,.35,(n,n)).astype('float32'))[...,None];im=Image.fromarray(a.clip(0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(.7)).rotate(rot,Image.BICUBIC);l=(n-W)//2;t=(n-H)//2;im.crop((l,t,l+W,t+H)).save(name)
tartan('tartan_red.png',1080,1920,(150,16,24),[(0,40,(20,52,38)),(16,7,(150,16,24)),(62,5,(226,196,130)),(100,26,(18,26,40)),(112,3,(236,226,206)),(140,4,(20,52,38))],168,-8,2)
tartan('tartan_green.png',1080,1920,(84,112,96),[(0,54,(40,62,50)),(22,8,(108,30,40)),(76,6,(214,170,104)),(104,44,(56,74,52)),(122,8,(214,170,104)),(164,30,(100,34,44)),(206,6,(150,170,150))],226,42,4,.24)
W,H=1080,1920
def age(a,amt=1):
    a=a*(1+.10*amt*nz(W,H,220,4)+.09*amt*nz(W,H,40,5)+.06*nz(W,H,2,6))[...,None];s=np.clip(nz(W,H,160,9)*2-.35,0,1)[...,None];return a*(1-s*.35*amt)+np.array([150,104,54])*s*.35*amt
pap=np.ones((H,W,3),'float32')*np.array([238,222,190]);Image.fromarray(age(pap).clip(0,255).astype('uint8')).save('paper.png')
st=np.zeros((H,W,3),'float32');x=np.arange(W)+0;c=[(236,224,198),(128,22,26),(236,224,198),(38,62,34)]
for i in range(4):st[:,((x//34)%4)==i]=c[i]
Image.fromarray(age(st,.8).clip(0,255).astype('uint8')).save('stripe.png')
# 악보: Jingle Bells (1857, 공유 저작물) 후렴 첫 부분
im=Image.fromarray(age(pap*.97).clip(0,255).astype('uint8'));d=ImageDraw.Draw(im);from PIL import ImageFont
f=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',s)
ink=(58,34,26)
d.text((60,40),'Jingle Bells',font=f(58),fill=(150,28,30))
S=[(4,1),(4,1),(4,2),(4,1),(4,1),(4,2),(4,1),(6,1),(2,1.5),(3,.5),(4,4),(5,1),(5,1),(5,1.5),(5,.5),(5,1),(4,1),(4,1),(4,.5),(4,.5),(4,1),(3,1),(3,1),(4,1),(3,2),(6,2)]
i=0
for r in range(14):
    y=150+r*126;[d.line((20,y+k*13,1060,y+k*13),fill=ink,width=2) for k in range(5)];d.line((20,y,20,y+52),fill=ink,width=3);x=70;bt=0
    while x<1030:
        n,l=S[i%len(S)];i+=1;cy=y+52-(n-2)*6.5;fill=ink if l<2 else None;d.ellipse((x-9,cy-7,x+9,cy+7),fill=fill,outline=ink,width=3)
        if l<4:d.line((x+8,cy,x+8,cy-44),fill=ink,width=3)
        if l<1:d.line((x+8,cy-44,x+20,cy-26),fill=ink,width=4)
        if l==1.5:d.ellipse((x+15,cy-3,x+21,cy+3),fill=ink)
        bt+=l;x+=34+l*22
        if bt>=4:d.line((x-14,y,x-14,y+52),fill=ink,width=2);bt=0;x+=14
im.filter(ImageFilter.GaussianBlur(.6)).save('music.png')
