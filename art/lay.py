# 격자(1200x1800)와 한 줄(800x2400) 프레임. 사용법: lay.py fir-grid 100 40 out.png
import sys
exec(open('/home/claude/v2/lib.py').read())
theme,kind=scene_name.split('-');D='/home/claude/v2/'
W0,H0=(1200,1800) if kind=='grid' else (800,2400)
P=lambda x,y,d=0:Vector(((x-W0/2)/100,-d,(H0/2-y)/100))
CELLS=[(x,y,510,546) for y in(513,1115) for x in(317,883)] if kind=='grid' else [(400,375+510*i,627,470) for i in range(4)]
def _layer(pts,d,m,off=(0,0)):
    _tn[0]+=1;k=1.5;A,B=W0+160,H0+160;im=PI.new('L',(int(A*k),int(B*k)));PD.Draw(im).polygon([((x+80)*k,(y+80)*k) for x,y in pts],fill=255);im=im.filter(PF.GaussianBlur(.8));p=f'/tmp/mask_{scene_name}_{_tn[0]}.png';PI.merge('RGBA',(PI.new('L',im.size,255),)*3+(im,)).save(p)
    bm=bmesh.new();q=[(-80,-80),(W0+80,-80),(W0+80,H0+80),(-80,H0+80)];f=bm.faces.new([bm.verts.new(P(x,y,d)) for x,y in q]);u1=bm.loops.layers.uv.new('UVMap');u2=bm.loops.layers.uv.new('mask')
    for l,(x,y) in zip(f.loops,q):l[u1].uv=((x-off[0])/1080,1-(y-off[1])/1920);l[u2].uv=((x+80)/A,1-(y+80)/B)
    me=bpy.data.meshes.new('pp');bm.to_mesh(me);m=m.copy();t=m.node_tree;b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED');n=t.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(p);n.extension='CLIP';u=t.nodes.new('ShaderNodeUVMap');u.uv_map='mask';t.links.new(u.outputs[0],n.inputs[0]);t.links.new(n.outputs[1],b.inputs['Alpha']);return meshobj('pp',me,m)
def torn(pts,edges,d,m,seed,amp=16,rim=11,off=(0,0)):
    core=bpy.data.materials.get('core') or mat('core',(.90,.84,.72),.95)[0];_layer(jag(pts,edges,amp,seed,rim),d,core);_layer(jag(pts,edges,amp,seed),d+.02,m,off)
def mount(x,y,w,h,d,b=15):
    e=empty(P(x,y,d));shape(rect(0,0,w+2*b,h+2*b),0,paper,e,[rect(0,0,w,h)],.018,.007);shape(rect(0,0,w+14,h+14),-.012,hold,e,(),.002,0)
def note(x,y,w,h,d,seed):torn([(x-w/2,y-h/2+6),(x+w/2,y-h/2-6),(x+w/2+4,y+h/2-4),(x-w/2+6,y+h/2+6)],{0,1,2,3},d,tex('oldp',D+'paper.png'),seed,4,6)
def done(ev):
    global pct;s=pct/100;w,h=(1440,2160) if kind=='grid' else (960,2880);p=pct;pct=99.9;S.render.resolution_percentage=p
    cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=H0/100;co=add(bpy.data.objects.new('c',cam));co.location=(0,-20,0);co.rotation_euler=(math.pi/2,0,0);S.camera=co
    S.render.engine='CYCLES';S.cycles.samples=spp;S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.max_bounces=5;S.cycles.transparent_max_bounces=24;S.cycles.sample_clamp_indirect=4;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.03
    S.render.resolution_x=w;S.render.resolution_y=h;S.render.film_transparent=True;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=ev
    S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.filepath=out;bpy.ops.render.render(write_still=True)
grid=kind=='grid'
# 조명은 화면 높이에 맞춰 여러 개로 나눠 위아래 밝기를 고르게 한다
def keys(e,c):
    n=2 if grid else 3
    for i in range(n):y=H0*(i+.5)/n;light('AREA',P(-250,y-500,8),e/n*1.25,c,3.2,look=P(W0/2,y))
if theme=='fir':
    world((.6,.68,.85),.32);keys(2600,(1,.88,.72));light('AREA',P(W0+400,H0*.7,7),1400,(1,.78,.55),4,look=P(W0*.6,H0*.6))
    m,b=mat('needle',rough=.42);rand_col(m,b,[(.022,.068,.028),(.045,.125,.045),(.07,.17,.06),(.10,.21,.085)])
    B=[branch(l,i) for i,l in enumerate((3.0,3.6,4.2,2.6))];[x.materials.append(m) for x in B]
    dk=mat('dark',(.004,.010,.006),1)[0];sheet([(-200,-200),(W0+200,-200),(W0+200,H0+200),(-200,H0+200)],-1.1,dk);n=int(230*W0*H0/2073600)+30
    for i in range(n):x=-60+(W0+120)*((i*.6180)%1);y=-40+(H0+90)*((i*.7548+.13)%1);meshobj('bn',R.choice(B),None,P(x,y,-.85+1.1*i/n),(R.gauss(0,.08),R.uniform(0,6.283),R.gauss(0,.08)))
    copper=mat('copper',(.5,.2,.07),.3,metal=1)[0]
    exec(open(D+'lay_lights.py').read())
    for a in FAIRY[kind]:
        q=[P(x,y,(1.42 if len(a)>6 else .75)+.05*math.sin(i*.7)) for i,(x,y) in enumerate(wv(*a[:6]))];curve(q,.011,copper)
        for i,p in enumerate(q):
            if i%9==4:ball(p+Vector((0,-.05,0)),.052,glowm);light('POINT',p+Vector((0,-.25,0)),3.2,(1,.6,.27),.06)
    tart=tex('tartan',D+'tartan_red.png');wood=mat('wstar',(.62,.42,.20),.6)[0]
    for c in CELLS:mount(*c,1.3)
    if grid:
        torn([(1260,1470),(1260,1860),(800,1860)],{2},.95,tart,3,18);torn([(-60,-60),(330,-60),(-60,250)],{1},.95,tart,8,14)
        note(600,1594,640,236,1.22,5);bow(600,112,0,1.75,.80,1)
        berries(58,262,8,50,1.5);berries(1146,828,7,42,1.5);berries(300,1735,7,46,1.2)
        pinecone(118,1600,1.12,(1.0,.5,.3),1.35);pinecone(1085,1655,1.2,(1.15,-.4,.2),1.4);pinecone(972,1742,.85,(.9,.9,0),1.2)
        for a in((930,120,34,12,1.2),(1130,205,26,-12,1.5),(215,1455,28,16,1.5),(60,1130,24,-8,1.5),(985,1470,30,-16,1.5)):star(*a,wood)
        for c in((330,110,60,60),(860,60,60,60),(1100,90,50,50),(200,1700,60,50),(640,1760,70,60),(60,1440,40,40)):snowdust(*c,.95)
        snowdust(600,72,50,20,2.1)
    else:
        torn([(860,2120),(860,2460),(520,2460)],{2},.95,tart,3,16);torn([(-60,-60),(250,-60),(-60,210)],{1},.95,tart,8,12)
        note(400,2262,470,196,1.22,5);bow(640,78,10,1.75,.58,1)
        berries(52,634,7,38,1.5,.14);berries(752,1648,7,36,1.5,.14)
        pinecone(82,2262,.92,(1.0,.5,.3),1.35);pinecone(722,2290,.98,(1.15,-.4,.2),1.4)
        for a in((330,78,28,12,1.2),(742,626,20,-12,1.5),(60,1140,22,16,1.5),(745,2170,22,-8,1.5),(200,2368,20,8,1.2)):star(*a,wood)
        for c in((250,60,50,50),(430,100,50,40),(60,1500,30,60),(745,1100,30,60),(560,2370,60,50)):snowdust(*c,.95)
        snowdust(640,52,36,14,2.1)
    done(.3)
else:
    world((.9,.92,1),.55);keys(1900,(1,.93,.82));light('AREA',P(W0+400,H0,8),420,(1,.85,.7),5,look=P(W0*.6,H0*.6))
    g=tex('green',D+'tartan_green_big.png',.95);sheet([(-40,-40),(W0+40,-40),(W0+40,H0+40),(-40,H0+40)],-.02,g,(1320,2520))
    src=open(D+'scrap.py').read();a=src.index("lea,lb=mat(");exec(src[a:src.index("torn([(1150,1010)")])
    st=tex('str',D+'stripe.png');mu=tex('mus',D+'music.png');pb.inputs['Base Color'].default_value=(.95,.82,.58,1)
    if grid:
        torn([(640,-60),(1260,-60),(1260,1000),(560,1000)],{3},.04,st,2,26);torn([(-60,820),(620,780),(560,1860),(-60,1860)],{0,1},.09,mu,6,14,off=(0,1330))
        torn([(1260,1130),(1260,1860),(250,1860),(430,1640),(900,1420)],{2,3,4},.14,lea,4,24,13)
        for c in CELLS:mount(*c,.36)
        note(600,1594,640,236,.44,5)
        sticker(D+'garland.png',430,150,360,24,.62);sticker(D+'kit1.png',985,128,195,4,.74);sticker(D+'bauble.png',100,165,165,-8,.70)
        sticker(D+'tree.png',1090,1570,240,3,.72);sticker(D+'kit2.png',140,1578,262,-4,.74)
        for a in((700,120,44,14,.24),(790,60,24,-10,.24),(800,185,20,24,.24),(640,205,22,0,.24),(1168,60,26,20,.24),(600,814,26,10,.6),(1165,1120,22,-14,.6),(36,830,22,8,.6)):star(*a)
        for x,y,r in((905,1735,58),(420,1738,46),(985,1768,30)):star(x,y,r,0,.4,gold,4,.10,.02);star(x,y,r*.5,45,.42,gold,4,.14,.02)
    else:
        torn([(430,-60),(860,-60),(860,1180),(380,1180)],{3},.04,st,2,26);torn([(-60,1020),(450,980),(420,2140),(-60,2140)],{0,1},.09,mu,6,14,off=(0,990))
        torn([(860,1560),(860,2460),(-60,2460),(-60,2200),(500,2110)],{3,4},.14,lea,4,24,13)
        for c in CELLS:mount(*c,.36)
        note(400,2262,470,196,.44,5)
        sticker(D+'kit1.png',640,92,158,4,.74);sticker(D+'bauble.png',84,108,118,-8,.70);sticker(D+'garland.png',360,86,210,30,.62)
        sticker(D+'tree.png',716,2228,170,3,.72);sticker(D+'kit2.png',86,2256,172,-4,.74)
        for a in((250,60,24,14,.24),(505,62,26,-10,.24),(745,60,20,20,.24),(752,630,26,14,.6),(44,1138,24,-12,.6),(750,1650,22,8,.6),(48,1650,18,20,.6)):star(*a)
        for x,y,r in((300,2376,34),(560,2378,42)):star(x,y,r,0,.4,gold,4,.10,.02);star(x,y,r*.5,45,.42,gold,4,.14,.02)
    done(.3)
