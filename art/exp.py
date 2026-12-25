from PIL import Image,ImageFilter,ImageChops,ImageEnhance
D='/home/claude/photo/public/frames/'
def bloom(im,th,amt):
    w,h=im.size;s=im.resize((w//4,h//4)).point(lambda v:max(0,v-th)*255//(255-th)).filter(ImageFilter.GaussianBlur(w/170)).resize((w,h),Image.BICUBIC);return ImageChops.screen(im,s.point(lambda v:min(255,int(v*amt))))
import numpy as np,math
def rot(a,cx,cy,deg,x0,x1,y0,y1,fn):
    # 카드 기준 좌표의 사각형 안 픽셀을 고친다
    k=4/3;r=math.radians(deg);H,W=a.shape[:2];Y,X=np.mgrid[0:H,0:W];dx=X/k-cx;dy=Y/k-cy;u=dx*math.cos(r)+dy*math.sin(r);v=-dx*math.sin(r)+dy*math.cos(r);m=(u>=x0)&(u<=x1)&(v>=y0)&(v<=y1);fn(a,m,u,v,lambda uu,vv:a[np.clip(((cy+uu*math.sin(r)+vv*math.cos(r))*k).round().astype(int),0,H-1),np.clip(((cx+uu*math.cos(r)-vv*math.sin(r))*k).round().astype(int),0,W-1)].astype(float))
def clean():
    a=np.array(Image.open('fir.png').convert('RGBA'))
    def strip(a,m,u,v,at):
        t=((v[m]+40)/210)[:,None];p=at(u[m],np.full(m.sum(),-40.))*(1-t)+at(u[m],np.full(m.sum(),170.))*t;a[m]=p.clip(0,255).astype('uint8')
    def hole(a,m,*_):a[m]=0
    rot(a,280,560,-5,-224,-195,-40,170,strip);rot(a,280,560,-5,-194.5,-90,-92,208,hole);rot(a,806,1398,-6,120,194.5,-208.5,-120,hole);Image.fromarray(a).save('fir-c.png')
clean()
wv=lambda x0,y0,x1,y1,am,k,n=60:[(x0+(x1-x0)*i/n+am*math.sin(i/n*k)*.4,y0+(y1-y0)*i/n+am*math.sin(i/n*k+1)) for i in range(n+1)]
FL=((-40,330,560,250,40,7),(560,560,1120,470,45,7),(-40,900,560,1010,40,7),(540,1130,1120,1010,40,7),(-40,1800,620,1610,50,8),(560,1800,1120,1600,30,6),(700,120,1120,40,30,5));BL=((-40,240,1120,120,60,9),(-40,820,1120,640,70,8),(-40,1240,1120,1420,60,10),(-40,1820,1120,1700,50,9))
def warm(rgb,sets,al=None):
    # 보이는 전구에만 따뜻한 빛을 더한다
    k=rgb.width/1080;gl=np.zeros((rgb.height,rgb.width,3),'float32');px=rgb.convert('L').load()
    for a in sets:
        for i,(x,y) in enumerate(wv(*a)):
            if i%9!=4:continue
            x,y=int(x*k),int(y*k)
            if not(0<=x<rgb.width and 0<=y<rgb.height) or px[x,y]<246:continue
            R=int(62*k);x0,x1,y0,y1=max(0,x-R),min(rgb.width,x+R),max(0,y-R),min(rgb.height,y+R);Y,X=np.mgrid[y0:y1,x0:x1];d=np.hypot(X-x,Y-y)/k;gl[y0:y1,x0:x1]+=((np.exp(-(d/9)**2)*.55+np.exp(-d/15)*.62*np.clip(1-d/60,0,1))[...,None]*np.array([255,158,58],'float32'))
            q=np.asarray(rgb,'float32')[y0:y1,x0:x1].copy();c=(np.clip(1-(d-4.2)/2,0,1)*np.clip((d-1.6)/2,0,1))[...,None]*.75;q=q*(1-c)+np.array([255,196,96])*c;rgb.paste(Image.fromarray(q.clip(0,255).astype('uint8')),(x0,y0))
    return ImageChops.screen(rgb,Image.fromarray(gl.clip(0,235).astype('uint8')))
for n,sat,br in(('fir',1.06,1.06),('scrap',1.14,1.08)):
    a=Image.open('fir-c.png' if n=='fir' else 'scrap.png').convert('RGBA');al=a.getchannel('A');rgb=Image.new('RGB',a.size,(60,50,40));rgb.paste(a.convert('RGB'),(0,0),al.point(lambda v:255*(v>8)))
    rgb=ImageEnhance.Color(ImageEnhance.Brightness(rgb).enhance(br)).enhance(sat)
    if n=='fir':
        rgb=warm(rgb,FL)
    b=rgb.convert('RGBA');b.putalpha(al);b.save(D+n+'.webp',quality=82,method=6,alpha_quality=95)
    t=Image.new('RGB',a.size,(52,47,43));t.paste(rgb,(0,0),al);t.resize((360,640),Image.LANCZOS).save(D+n+'-thumb.webp',quality=80)
    g=Image.open('bg-'+n+'.png').convert('RGB');g=warm(g,BL) if n=='fir' else ImageEnhance.Brightness(g).enhance(.8);g.save(D+n+'-bg.webp',quality=74,method=6)
Image.open('tartan_red.png').convert('RGB').crop((300,300,840,340)).resize((270,20),Image.LANCZOS).save(D+'ribbon.webp',quality=85)
