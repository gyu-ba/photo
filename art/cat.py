# 털을 한 올씩 그려 만드는 고양이 스티커
import cairocffi as C,math,random,sys
import numpy as np
from PIL import Image,ImageFilter
def cat(out,pal,seed,flip=False):
    R=random.Random(seed);K=2;W,H=700,820;s=C.ImageSurface(C.FORMAT_ARGB32,W*K,H*K);c=C.Context(s);c.scale(K,K);c.set_line_cap(C.LINE_CAP_ROUND)
    base,dark,light,stripe=pal
    mix=lambda a,b,t:tuple(p+(q-p)*t for p,q in zip(a,b))
    def fur(cx,cy,rx,ry,rot,n,L,flow=(0,1),fl=.6,tint=None,str_=None,wd=2.2,sh=1):
        ps=[]
        for _ in range(n):
            a=R.random()*6.283;q=math.sqrt(R.random());ps.append((q*math.cos(a),q*math.sin(a)))
        cr,sr=math.cos(rot),math.sin(rot);fx,fy=flow
        ps=[(u,v,cx+u*rx*cr-v*ry*sr,cy+u*rx*sr+v*ry*cr) for u,v in ps];ps.sort(key=lambda p:-(p[2]*fx+p[3]*fy))
        c.save();c.translate(cx,cy);c.rotate(rot);c.scale(rx*.97,ry*.97);c.arc(0,0,1,0,7);c.restore();c.set_source_rgb(*mix(base,dark,.35));c.fill()
        for u,v,x,y in ps:
            ox,oy=(x-cx)/rx,(y-cy)/ry;d=math.hypot(ox,oy)+1e-6;e=min(1,d);dx=fx*fl+ox/d*e*(1.1-fl)+R.gauss(0,.13);dy=fy*fl+oy/d*e*(1.1-fl)+R.gauss(0,.13);m=math.hypot(dx,dy)+1e-6;dx/=m;dy/=m
            l=.52-.42*ox-.62*oy+R.gauss(0,.15)-.25*max(0,d-.75)*2*sh;col=mix(dark,base,min(1,max(0,l*1.7))) if l<.6 else mix(base,light,min(1,(l-.6)*1.7))
            if tint:col=mix(col,tint(ox,oy) or col,.75 if tint(ox,oy) else 0)
            if str_:k=str_(ox,oy);col=mix(col,stripe,k*R.uniform(.55,.95))
            ln=L*R.uniform(.7,1.25);w=wd*R.uniform(.6,1.2);px,py=-dy,dx;bend=R.gauss(0,.12)*ln
            c.move_to(x-px*w/2,y-py*w/2);c.curve_to(x+dx*ln*.5+px*bend,y+dy*ln*.5+py*bend,x+dx*ln,y+dy*ln,x+dx*ln,y+dy*ln);c.curve_to(x+dx*ln*.5+px*(bend+w),y+dy*ln*.5+py*(bend+w),x+px*w/2,y+py*w/2,x+px*w/2,y+py*w/2);c.set_source_rgba(*col,.93);c.fill()
    band=lambda f,p,t=.35:(lambda x,y:max(0,(math.sin(f*(x*p[0]+y*p[1])+p[2])-t)/(1-t)))
    # 꼬리
    for i in range(16):
        t=i/15;a=.2+t*2.5;fur(470+128*math.sin(a),700-math.cos(a)*-34-t*150+40,40-6*t,40-6*t,0,230,30,(math.cos(a),-.7),.7,str_=(lambda x,y,i=i:.8 if i%4==1 else 0))
    fur(352,560,168,212,0,4200,34,(0,1),.7,str_=band(9,(.35,1,.4)))
    for sx in(-1,1):fur(352+sx*112,670,92,104,sx*.12,1700,30,(sx*.2,1),.55,str_=band(8,(.7*sx,1,1)))
    wh=lambda x,y:light
    fur(352,520,104,150,0,2300,36,(0,1),.85,wh)
    for sx in(-1,1):fur(352+sx*50,650,42,116,sx*.03,1300,24,(0,1),.85,str_=(lambda x,y:.75*max(0,math.sin(11*y))*(y<.45)));fur(352+sx*56,756,52,30,0,700,16,(0,.6),.4,wh);[(c.move_to(352+sx*56+q,764),c.line_to(352+sx*56+q*1.05,779),c.set_source_rgba(*mix(dark,(0,0,0),.4),.6),c.set_line_width(2.4),c.stroke()) for q in(-17,0,17)]
    # 귀
    for sx in(-1,1):
        def tri(k,col):
            c.move_to(352+sx*(150-8*k),220);c.curve_to(352+sx*(172-14*k),140+18*k,352+sx*(166-14*k),84+26*k,352+sx*(152-12*k),62+34*k);c.curve_to(352+sx*(112+4*k),84+24*k,352+sx*(66+14*k),130+14*k,352+sx*(42+22*k),178);c.close_path();c.set_source_rgb(*col);c.fill()
        tri(0,mix(base,dark,.4));tri(1,(.86,.56,.52))
        for e0,e1 in(((156,215),(152,64)),((152,64),(44,170))):
            for i in range(260):
                t=R.random();x=352+sx*(e0[0]+(e1[0]-e0[0])*t+R.gauss(0,4));y=e0[1]+(e1[1]-e0[1])*t+R.gauss(0,4);c.move_to(x,y);c.rel_line_to(sx*R.uniform(-3,9),-R.uniform(6,20));c.set_source_rgba(*mix(base,R.choice([dark,light]),R.random()*.6),.9);c.set_line_width(R.uniform(1,2.4));c.stroke()
        for i in range(70):
            x=352+sx*R.uniform(70,136);c.move_to(x,205);c.rel_curve_to(sx*8,-20,sx*R.uniform(4,24),-40,sx*R.uniform(8,34),-R.uniform(45,85));c.set_source_rgba(*mix(light,base,R.random()*.5),.8);c.set_line_width(R.uniform(1,2));c.stroke()
    def face(x,y):
        k=0
        if y<-.25 and abs(x)<.34:k=max(0,math.sin(abs(x)*30+1.2))
        elif abs(x)>.55 and y>-.3:k=max(0,math.sin((y*2.2+abs(x)*.9)*7))*.9
        return k
    def ft(x,y):return light if (abs(x)<.13+max(0,y)*.4 and y>-.35) or y>.52 else None
    for sx in(-1,1):fur(352+sx*122,330,62,66,0,900,34,(sx*.8,.5),.75)
    fur(352,276,168,142,0,5200,24,(0,.25),.25,ft,face,2,.7)
    # 눈
    for sx in(-1,1):
        x,y=352+sx*66,276
        c.save();c.translate(x,y);c.rotate(sx*.10)
        def alm(k):c.move_to(-37*k,3);c.curve_to(-24*k,-35*k,22*k,-35*k,37*k,-1);c.curve_to(26*k,30*k,-24*k,31*k,-37*k,3);c.close_path()
        alm(1.16);c.set_source_rgb(*mix(dark,(0,0,0),.75));c.fill();alm(1);c.clip_preserve();g=C.RadialGradient(0,8,4,0,2,38);[g.add_color_stop_rgb(*q) for q in((0,.80,.86,.42),(.55,.42,.62,.26),(1,.12,.25,.12))];c.set_source(g);c.fill()
        c.save();c.scale(1,1.15);c.arc(0,0,18,0,7);c.restore();c.set_source_rgb(.02,.02,.03);c.fill()
        c.rectangle(-40,-40,80,20);c.set_source_rgba(0,0,0,.28);c.fill();c.arc(-9,-10,7,0,7);c.set_source_rgb(1,1,1);c.fill();c.arc(9,10,3.4,0,7);c.set_source_rgba(1,1,1,.75);c.fill();c.restore()
    # 주둥이
    for sx in(-1,1):fur(352+sx*27,345,34,25,0,600,15,(sx*.4,.4),.4,wh,None,1.6,.4)
    c.move_to(333,318);c.curve_to(342,312,362,312,371,318);c.curve_to(368,331,358,336,352,339);c.curve_to(346,336,336,331,333,318);c.set_source_rgb(.84,.46,.44);c.fill();c.arc(346,320,3,0,7);c.set_source_rgba(1,.9,.88,.7);c.fill()
    c.set_source_rgba(*mix(dark,(.1,0,0),.7),.85);c.set_line_width(2.6);c.move_to(352,339);c.line_to(352,350);c.stroke()
    for sx in(-1,1):c.move_to(352,350);c.curve_to(352+sx*4,361,352+sx*18,363,352+sx*27,354);c.stroke()
    for sx in(-1,1):
        for i in range(5):c.move_to(352+sx*42,338+i*5);c.rel_curve_to(sx*50,-12+i*5,sx*95,-16+i*10,sx*R.uniform(130,165),-20+i*17);c.set_source_rgba(1,.99,.95,.85);c.set_line_width(1.5);c.stroke()
    # 목 리본
    def rib(sx):
        c.move_to(352,428);c.curve_to(352+sx*30,376,352+sx*112,372,352+sx*112,420);c.curve_to(352+sx*116,474,352+sx*36,474,352,434);c.close_path();g=C.LinearGradient(352,0,352+sx*114,0);[g.add_color_stop_rgb(*q) for q in((0,.36,.03,.05),(.4,.74,.10,.12),(.75,.82,.18,.17),(1,.50,.05,.07))];c.set_source(g);c.fill()
        for k in range(3):c.move_to(352+sx*10,430);c.curve_to(352+sx*40,412+k*12,352+sx*66,408+k*14,352+sx*(88-k*8),408+k*16);c.set_source_rgba(.28,.01,.03,.55);c.set_line_width(2.4);c.stroke()
        c.move_to(352,434);c.curve_to(352+sx*18,470,352+sx*24,500,352+sx*56,536);c.line_to(352+sx*22,540);c.curve_to(352+sx*6,500,352-sx*4,470,352,434);c.set_source_rgb(.60,.06,.09);c.fill()
    rib(-1);rib(1);c.save();c.translate(352,430);c.scale(17,19);c.arc(0,0,1,0,7);c.restore();c.set_source_rgb(.72,.10,.12);c.fill()
    a=np.ndarray((H*K,W*K,4),'uint8',s.get_data())[...,[2,1,0,3]].astype('float32');al=a[...,3:]/255;a[...,:3]=np.where(al>0,a[...,:3]/np.maximum(al,1e-3),0);im=Image.fromarray(a.clip(0,255).astype('uint8'));im=im.transpose(0) if flip else im
    im.resize((W,H),Image.LANCZOS).save(out)
cat('cat1.png',((.80,.58,.36),(.38,.21,.12),(.98,.93,.84),(.45,.24,.12)),3)
cat('cat2.png',((.115,.115,.14),(.02,.02,.035),(.30,.31,.36),(.03,.03,.04)),5,True)
