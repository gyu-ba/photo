import bpy,bmesh,math,random,sys
from mathutils import Vector,noise,Euler
scene_name,pct,spp,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
R=random.Random(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;C=S.collection
P=lambda x,y,d=0:Vector(((x-540)/100,-d,(960-y)/100))   # px → 장면, d=카메라 쪽 높이
def add(o):C.objects.link(o);return o
def mat(name,col=(.8,.8,.8),rough=.6,emit=None,es=0,sss=0,metal=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if emit:b.inputs['Emission Color'].default_value=(*emit,1);b.inputs['Emission Strength'].default_value=es
    if sss:b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Radius'].default_value=(.1,.12,.16)
    return m,b
def bump(m,b,scale,strength,dist=.02,detail=8):
    t=m.node_tree;n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail
    g=t.nodes.new('ShaderNodeTexCoord');u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=strength;u.inputs['Distance'].default_value=dist
    t.links.new(g.outputs['Object'],n.inputs['Vector']);t.links.new(n.outputs[0],u.inputs['Height']);t.links.new(u.outputs[0],b.inputs['Normal']);return n
def rand_col(m,b,cols,noise_n=None):
    t=m.node_tree;i=t.nodes.new('ShaderNodeObjectInfo');r=t.nodes.new('ShaderNodeValToRGB');e=r.color_ramp.elements
    while len(e)<len(cols):e.new(.5)
    for k,c in enumerate(cols):e[k].position=k/(len(cols)-1);e[k].color=(*c,1)
    t.links.new(i.outputs['Random'],r.inputs[0]);src=r.outputs[0]
    if noise_n:
        rr=t.nodes.new('ShaderNodeValToRGB');rr.color_ramp.elements[0].position=.32;rr.color_ramp.elements[0].color=(.38,.34,.34,1);rr.color_ramp.elements[1].position=.62
        x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=.85
        t.links.new(noise_n.outputs[0],rr.inputs[0]);t.links.new(src,x.inputs[6]);t.links.new(rr.outputs[0],x.inputs[7]);src=x.outputs[2]
    t.links.new(src,b.inputs['Base Color'])
def meshobj(name,me,m,loc=(0,0,0),rot=(0,0,0),sc=(1,1,1)):
    o=bpy.data.objects.new(name,me);o.location=loc;o.rotation_euler=rot;o.scale=sc
    if m and not me.materials:me.materials.append(m)
    return add(o)
def box(cx,cy,w,h,d0,d1,m,bev=.02):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);me=bpy.data.meshes.new('b');bmesh.ops.scale(bm,vec=(w/100,d1-d0,h/100),verts=bm.verts)
    if bev:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=2,affect='EDGES')
    bm.to_mesh(me);return meshobj('box',me,m,P(cx,cy,(d0+d1)/2))
def light(kind,loc,e,col,size=1,rot=None,look=None):
    l=bpy.data.lights.new('l',kind);l.energy=e;l.color=col
    if kind=='AREA':l.size=size
    if kind=='POINT':l.shadow_soft_size=size
    o=add(bpy.data.objects.new('l',l));o.location=loc
    if look is not None:o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    o.visible_camera=False;return o
# 닳은 벽돌
def wall(bw,bh,gap,cols,x0,y0,x1,y1,clip=None):
    mb,b=mat('brick',rough=.88);n=bump(mb,b,3.2 if bw>100 else 6,.55,.05);rand_col(mb,b,cols,n)
    vs=[]
    for k in range(8):
        bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=((bw-gap)/100,.3,(bh-gap)/100),verts=bm.verts)
        bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bh/100*.09,segments=2,affect='EDGES');bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.12],cuts=5,use_grid_fill=True)
        for v in bm.verts:
            q=v.co*(380/bw)+Vector((k*9,0,0));v.co+=Vector((noise.noise(q*2.2),noise.noise(q*2+Vector((5,5,5))),noise.noise(q*2.4+Vector((9,0,3)))))*bh/100*.075
        me=bpy.data.meshes.new('br');bm.to_mesh(me);[setattr(p,'use_smooth',True) for p in me.polygons];me.materials.append(mb);vs.append(me)
    j=0;y=y0
    while y<y1:
        x=x0-(bw/2 if j%2 else 0)
        while x<x1+bw:
            cx,cy=x+bw/2,y+bh/2
            if not clip or clip(cx,cy):meshobj('br',R.choice(vs),None,P(cx,cy,R.gauss(0,.016)),(R.gauss(0,.008),R.choice([0,math.pi])+R.gauss(0,.006),R.gauss(0,.006)))
            x+=bw
        y+=bh;j+=1
    mm,b2=mat('mortar',(.33,.26,.21) if scene_name!='house' else (.2,.17,.17),.95);bump(mm,b2,14,.8,.05)
    return mm
# 전나무 가지
def twig(L=.62,needles=88,nl=.2):
    bm=bmesh.new()
    def cone(a,b,r):
        d=b-a;q=d.to_track_quat('Z','Y').to_matrix().to_4x4();q.translation=(a+b)/2;bmesh.ops.create_cone(bm,cap_ends=False,segments=4,radius1=r,radius2=r*.25,depth=d.length,matrix=q)
    cone(Vector((0,0,0)),Vector((0,0,L)),.012)
    for i in range(needles):
        t=i/needles;a=i*2.399;ln=nl*(1-.55*t)*R.uniform(.8,1.1);d=Vector((math.cos(a),math.sin(a),.75)).normalized();o=Vector((0,0,L*t));cone(o,o+d*ln,.0095)
    me=bpy.data.meshes.new('tw');bm.to_mesh(me);return me
mf,bf=mat('fir',rough=.55);rand_col(mf,bf,[(.012,.045,.022),(.03,.085,.035),(.045,.10,.05)])
TW=[twig() for _ in range(3)]
for t in TW:t.materials.append(mf)
def sprig(p,dirv,s=1,spread=.5):
    d=(Vector(dirv).normalized()+Vector((R.gauss(0,spread),R.gauss(0,spread)-.12,R.gauss(0,spread)))).normalized()
    meshobj('tw',R.choice(TW),None,p,d.to_track_quat('Z','Y').to_euler(),(s,)*3)
sph=None
def ball(p,r,m):
    global sph
    if not sph:
        bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1);sph=bpy.data.meshes.new('s');bm.to_mesh(sph);[setattr(q,'use_smooth',True) for q in sph.polygons];sph.materials.append(None)
    o=meshobj('s',sph,None,p,(0,0,0),(r,)*3);o.material_slots[0].link='OBJECT';o.material_slots[0].material=m;return o
berry,_=mat('berry',(.45,.012,.014),.22);glowm,_=mat('glow',(1,.8,.5),.3,(1,.56,.2),26)
def curve(pts,r,m):
    cu=bpy.data.curves.new('c','CURVE');cu.dimensions='3D';cu.bevel_depth=r;s=cu.splines.new('NURBS');s.points.add(len(pts)-1)
    for a,b in zip(s.points,pts):a.co=(*b,1)
    s.use_endpoint_u=True;cu.materials.append(m);return add(bpy.data.objects.new('c',cu))
wire,_=mat('wire',(.02,.03,.02),.6)
def fairy(pts,every,lamp=0,r=.045):
    curve(pts,.009,wire)
    for i,p in enumerate(pts):
        if i%every==0:
            ball(p+Vector((0,-.03,-.05)),r,glowm)
            if lamp:light('POINT',p+Vector((0,-.16,-.08)),lamp,(1,.58,.26),.05)
def txt(s,cx,cy,size,m,d,ext=.03,font='/home/claude/fonts/yeonsung_YeonSung-Regular.ttf'):
    f=bpy.data.curves.new('t','FONT');f.font=bpy.data.fonts.load(font,check_existing=True);f.body=s;f.size=size/100;f.align_x='CENTER';f.align_y='CENTER';f.extrude=ext;f.bevel_depth=0;f.materials.append(m)
    o=add(bpy.data.objects.new('t',f));o.location=P(cx,cy,d);o.rotation_euler=(math.pi/2,0,0);return o
hold=bpy.data.materials.new('hold');hold.use_nodes=True;t=hold.node_tree;t.nodes.clear();h=t.nodes.new('ShaderNodeHoldout');oo=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(h.outputs[0],oo.inputs[0])
snow,sb=mat('snow',(.86,.9,.97),.75,sss=.35);bump(snow,sb,9,.35,.04)
def snowbar(x0,y0,x1,y1,th,d0,d1,seed=0,step=6):
    # 위쪽이 둥글고 아래가 울퉁불퉁한 눈
    n=max(8,int(math.hypot(x1-x0,y1-y0)/step));m=14;bm=bmesh.new();rows=[]
    for i in range(n+1):
        t=i/n;x=x0+(x1-x0)*t;y=y0+(y1-y0)*t;e=min(1,min(t,1-t)*n/7)**.5
        hh=th*(.85+.45*noise.noise(Vector((x*.012,seed,0)))+.16*noise.noise(Vector((x*.05,seed,4))))*max(e,.05);dr=th*(.32+.75*max(0,noise.noise(Vector((x*.022,seed+7,1)))+.2))*e
        r=[]
        for k in range(m):
            a=k/m*2*math.pi;ca,sa=math.cos(a),math.sin(a);yy=y-(hh*sa if sa>0 else dr*sa*(1 if ca<.2 else .4));dd=(d0+d1)/2+(d1-d0)/2*math.copysign(abs(ca)**.6,ca)
            r.append(bm.verts.new(P(x,yy,dd)))
        rows.append(r)
    for a,b in zip(rows,rows[1:]):
        for k in range(m):bm.faces.new((a[k],a[(k+1)%m],b[(k+1)%m],b[k]))
    bm.faces.new(rows[0]);bm.faces.new(rows[-1]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);me=bpy.data.meshes.new('sn');bm.to_mesh(me);[setattr(q,'use_smooth',True) for q in me.polygons];return meshobj('sn',me,snow)

def surf(f,nu,nv,m,th=.012,par=None):
    bm=bmesh.new();g=[[bm.verts.new(f(i/nu,j/nv*2-1)) for j in range(nv+1)] for i in range(nu+1)]
    for i in range(nu):
        for j in range(nv):bm.faces.new((g[i][j],g[i+1][j],g[i+1][j+1],g[i][j+1]))
    me=bpy.data.meshes.new('su');bm.to_mesh(me);[setattr(q,'use_smooth',True) for q in me.polygons]
    o=meshobj('su',me,m);o.modifiers.new('s','SOLIDIFY').thickness=th;o.parent=par;return o
def empty(p,ang=0,sc=1):
    o=add(bpy.data.objects.new('e',None));o.location=p;o.rotation_euler=(0,math.radians(ang),0);o.scale=(sc,)*3;return o
def shape(pts,d,m,par=None,holes=(),ext=.02,bev=.006):
    c=bpy.data.curves.new('sh','CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=ext;c.bevel_depth=bev
    for q in(pts,*holes):
        sp=c.splines.new('POLY');sp.points.add(len(q)-1);sp.use_cyclic_u=True
        for a,b in zip(sp.points,q):a.co=(b[0]/100,-b[1]/100,0,1)
    c.materials.append(m);o=add(bpy.data.objects.new('sh',c));o.rotation_euler=(math.pi/2,0,0);o.location=(0,-d,0);o.parent=par;return o
def rect(x,y,w,h):return[(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)]
CW,CH=392,420
paper,pb=mat('paper',(.97,.92,.80),.8);bump(paper,pb,26,.18,.012)
def polaroid(cx,cy,a,d,tilt=0):
    e=empty(P(cx,cy,d),a);e.rotation_euler[0]=math.radians(tilt)
    shape(rect(0,30,CW+56,CH+120),0,paper,e,[rect(0,0,CW,CH)],.018,.007)
    h=shape(rect(0,0,CW+16,CH+16),-.012,hold,e,(),.002,0);return e
velvet,vb=mat('velvet',(.27,.004,.012),.85);vb.inputs['Sheen Weight'].default_value=1;vb.inputs['Sheen Roughness'].default_value=.32;vb.inputs['Sheen Tint'].default_value=(1,.28,.28,1);bump(velvet,vb,2.6,.35,.09,3)
def bow(cx,cy,a,d,sc=1,seed=0):
    e=empty(P(cx,cy,d),a,sc);tl=math.radians(38)
    for s in(-1,1):
        def loop(u,v,s=s):
            q=math.sin(math.pi*u);L=2.0+.12*math.sin(seed+s);x=L*q**.72;w=.17+.62*q**.85;y=-.42*math.cos(math.pi*u)*q**.5
            y+=(.075*math.cos(v*6.5+s+seed))*(1-.75*x/L);z=v*w*(1+.05*math.sin(5*u+seed));z+=.10*math.sin(x*1.6+seed)
            y2=y*math.cos(tl)-z*math.sin(tl)*.25;z2=z*math.cos(tl*.4)+y*math.sin(tl)*1.1
            r=math.radians(17);return Vector((s*(x*math.cos(r)-z2*math.sin(r)*.35),y2-.08,x*math.sin(r)+z2))
        surf(loop,48,22,velvet,.02,e)
        def tail(u,v,s=s):
            L=2.75-.35*(s>0);l=u*L*(1-.13*(1-abs(v)));w=.13+.40*min(1,u*1.5)**.8;t=math.radians(24+7*math.sin(u*2.6+seed+s))
            x=l*math.sin(t)+v*w*math.cos(t);z=-l*math.cos(t)+v*w*math.sin(t);y=.10-.13*math.sin(u*5.5+v*1.3+s+seed)-.05*math.cos(v*5)*(1-u)
            return Vector((s*x,y,z))
        surf(tail,40,16,velvet,.02,e)
    def knot(u,v):
        a=u*2*math.pi;h=v*.30;r=.27*(1-.25*v*v)+.02*math.cos(v*13);return Vector((r*math.cos(a)*1.05,r*math.sin(a)*.9-.16,h+.02))
    surf(knot,28,22,velvet,.02,e);return e
wd,wb=mat('pin',(.52,.31,.15),.6);bump(wd,wb,9,.25);steel,_=mat('steel',(.6,.6,.6),.28,metal=1)
def pin(cx,cy,a,d):
    e=empty(P(cx,cy,d),a)
    shape([(-17,-62),(17,-62),(19,-10),(15,62),(-15,62),(-19,-10)],.10,wd,e,(),.05,.012);shape([(-14,-56),(14,-56),(16,-10),(12,56),(-12,56),(-16,-10)],-.06,wd,e,(),.04,.01)
    for y in(-9,-3,3):
        cu=curve([Vector((-.21,-.10,-y/100)),Vector((-.2,-.19,-y/100)),Vector((.2,-.19,-y/100)),Vector((.21,-.10,-y/100))],.018,steel);cu.parent=e
    for x in(-.06,.06):
        cu=curve([Vector((x,-.17,-.02)),Vector((x,-.172,-.3))],.012,steel);cu.parent=e
gold,gb=mat('gold',(.55,.34,.12),.42,metal=.75);bump(gold,gb,12,.25)
def star(cx,cy,r,a,d,m=gold,n=5,inner=.42,ext=.035):
    e=empty(P(cx,cy,d),a);return shape([(math.sin(k*math.pi/n)*(r if k%2==0 else r*inner),-math.cos(k*math.pi/n)*(r if k%2==0 else r*inner)) for k in range(2*n)],0,m,e,(),ext,.012)
sg=mat('grain',(.92,.94,.97),.8,sss=.2)[0]
def snowdust(cx,cy,rad,n,d):
    n*=5
    for _ in range(n):
        if _%14==0:cc=(cx+R.gauss(0,rad),cy+R.gauss(0,rad*.6))
        x,y=(cx+R.gauss(0,rad),cy+R.gauss(0,rad*.6)) if R.random()<.4 else (cc[0]+R.gauss(0,9),cc[1]+R.gauss(0,6));o=ball(P(x,y,d+R.uniform(-.1,.1)),R.uniform(.008,.024)*(1.6 if R.random()<.1 else 1),sg);o.scale[2]*=.7
def berries(cx,cy,n,sp,d,r=.17):
    st=mat('stem',(.12,.05,.03),.7)[0]
    for i in range(n):
        a=i*2.399;q=sp*math.sqrt((i+.5)/n);x,y=cx+math.cos(a)*q,cy+math.sin(a)*q*.9;dd=d+R.uniform(-.08,.22);ball(P(x,y,dd),r*R.uniform(.85,1.1),berry);curve([P(x,y,dd-.1),P((x+cx)/2+6,(y+cy)/2+sp*.4,d-.2),P(cx+8,cy+sp*1.5,d-.35)],.014,st)
        for _ in range(9):
            t=R.uniform(-1.2,1.2);k=R.uniform(.2,1.1);ball(P(x+math.sin(t)*r*70*math.sin(k),y-math.cos(t)*r*88*math.sin(k+.3),dd+r*math.cos(k)*.93),R.uniform(.012,.028),sg)
brown,bb=mat('cone',(.13,.05,.022),.7);bump(brown,bb,10,.5);tipm=mat('tip',(.34,.19,.10),.75)[0]
def pinecone(cx,cy,sc,ax,d):
    e=empty(P(cx,cy,d),0,sc);e.rotation_euler=ax
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1);me=bpy.data.meshes.new('sc');bm.to_mesh(me);[setattr(q,'use_smooth',True) for q in me.polygons];me.materials.append(brown);mt=me.copy();mt.materials.clear();mt.materials.append(tipm)
    N=110
    for i in range(N):
        t=i/N;an=i*2.399;r=.62*math.sin(math.pi*(.16+.80*t))**.8;z=-.75+1.55*t;rd=Vector((math.cos(an),math.sin(an),.35+.9*t)).normalized();q=rd.to_track_quat('X','Z').to_euler();p=Vector((math.cos(an)*r*.62,math.sin(an)*r*.62,z));L=.36*(1-.35*t)
        o=meshobj('sc',me,None,p+rd*L*.5,q,(L,.24*(1-.45*t),.04));o.parent=e;o=meshobj('sc',mt,None,p+rd*L*1.35,q,(.035,.12*(1-.45*t),.04));o.parent=e
        if R.random()<.35:o=ball(p+rd*L*1.35+Vector((0,0,.05)),.05,sg);o.scale=(.055,.07,.025);o.parent=e
def image(m,b,path):
    t=m.node_tree;n=t.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(path);t.links.new(n.outputs[0],b.inputs['Base Color']);return n
def tex(name,path,rough=.85,alpha=False):
    m,b=mat(name,rough=rough);n=image(m,b,path)
    if alpha:m.node_tree.links.new(n.outputs[1],b.inputs['Alpha'])
    return m
def jag(pts,torn,amp,seed,off=0):
    o=[]
    for k,(a,b) in enumerate(zip(pts,pts[1:]+pts[:1])):
        L=math.hypot(b[0]-a[0],b[1]-a[1]);n=max(1,int(L/5)) if k in torn else 1;nx,ny=(b[1]-a[1])/L,-(b[0]-a[0])/L
        for i in range(n):
            t=i/n;e=0
            if k in torn:
                q=t*L;e=amp*(noise.noise(Vector((q*.012,seed,k)))*2+noise.noise(Vector((q*.05,seed,k+3)))*.8+noise.noise(Vector((q*.2,seed+(9 if off else 0),k)))*.35)+(off*(.7+.9*abs(noise.noise(Vector((q*.03,seed+5,k)))) *1.6) if off else 0)
            o.append((a[0]+(b[0]-a[0])*t+nx*e,a[1]+(b[1]-a[1])*t+ny*e))
    return o
def sheet(pts,d,m,size=(1080,1920)):
    bm=bmesh.new();f=bm.faces.new([bm.verts.new(P(x,y,d)) for x,y in pts]);uv=bm.loops.layers.uv.new()
    for l,(x,y) in zip(f.loops,pts):l[uv].uv=(x/size[0],1-y/size[1])
    if f.normal.y>0:f.normal_flip()
    bmesh.ops.triangulate(bm,faces=[f]);me=bpy.data.meshes.new('pp');bm.to_mesh(me);return meshobj('pp',me,m)
def torn(pts,edges,d,m,seed,amp=16,rim=11):
    core=bpy.data.materials.get('core') or mat('core',(.84,.77,.64),.95)[0];sheet(jag(pts,edges,amp,seed,rim),d,core);sheet(jag(pts,edges,amp,seed),d+.02,m)
def sticker(path,cx,cy,w,a,d):
    im=bpy.data.images.load(path,check_existing=True);h=w*im.size[1]/im.size[0];m=tex('st',path,.5,True);bm=bmesh.new();uv=bm.loops.layers.uv.new();f=bm.faces.new([bm.verts.new(Vector((x*w/200,0,z*h/200))) for x,z in((-1,-1),(1,-1),(1,1),(-1,1))])
    for l,q in zip(f.loops,((0,0),(1,0),(1,1),(0,1))):l[uv].uv=q
    me=bpy.data.meshes.new('st');bm.to_mesh(me);o=meshobj('st',me,m,P(cx,cy,d),(0,math.radians(a),0));return o
def finish(ev=.35,scale=19.2,w=1080,h=1920,transp=True):
    if pct==100:w,h=1440,2560
    cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=scale;co=add(bpy.data.objects.new('c',cam));co.location=(0,-20,0);co.rotation_euler=(math.pi/2,0,0);S.camera=co
    S.render.engine='CYCLES';S.cycles.samples=spp;S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.max_bounces=5;S.cycles.transparent_max_bounces=24;S.cycles.sample_clamp_indirect=4;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.03
    S.render.resolution_x=w;S.render.resolution_y=h;S.render.resolution_percentage=pct;S.render.film_transparent=transp
    S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=ev
    S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.filepath=out;bpy.ops.render.render(write_still=True)
def world(c,s):
    W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;b=next(n for n in W.node_tree.nodes if n.type=='BACKGROUND');b.inputs[0].default_value=(*c,1);b.inputs[1].default_value=s
# 납작하게 펼쳐진 전나무 가지
def branch(L,seed):
    q=random.Random(seed);bm=bmesh.new()
    def cone(a,b,r,k=3):
        d=b-a;m=d.to_track_quat('Z','Y').to_matrix().to_4x4();m.translation=(a+b)/2;bmesh.ops.create_cone(bm,cap_ends=False,segments=k,radius1=r,radius2=r*.3,depth=d.length,matrix=m)
    def twg(o,ang,l):
        ax=Vector((math.sin(ang),0,math.cos(ang)));sd=Vector((math.cos(ang),0,-math.sin(ang)));cone(o,o+ax*l,.022,5);n=int(l*52)
        for i in range(n):
            t=i/n;s=1 if i%2 else -1;nl=.40*(1-.35*t)*q.uniform(.8,1.12);up=q.choice([-.55,-.25,-.8,.1]);d=(ax*q.uniform(.55,.95)+sd*s*q.uniform(.55,1)+Vector((0,up,0))).normalized();p=o+ax*l*t;cone(p,p+d*nl,.0135)
    twg(Vector((0,0,0)),0,L)
    for k in range(int(L/.55)):
        z=.35+k*.55
        if z<L-.5:
            for s in(-1,1):twg(Vector((0,0,z+q.uniform(-.1,.1))),s*q.uniform(.65,.95),max(.6,(L-z)*.55))
    me=bpy.data.meshes.new('bn');bm.to_mesh(me);return me
def firbed(n=230,dmax=.35):
    m,b=mat('needle',rough=.42);rand_col(m,b,[(.022,.068,.028),(.045,.125,.045),(.07,.17,.06),(.10,.21,.085)])
    B=[branch(l,i) for i,l in enumerate((3.0,3.6,4.2,2.6))];[x.materials.append(m) for x in B]
    dk=mat('dark',(.004,.010,.006),1)[0];sheet([(-200,-200),(1300,-200),(1300,2120),(-200,2120)],-1.1,dk)
    for i in range(n):
        x=-60+1200*((i*.6180)%1);y=-40+2050*((i*.7548+.13)%1);meshobj('bn',R.choice(B),None,P(x,y,-.75+(dmax+.75)*i/n),(R.gauss(0,.10),R.uniform(0,6.283),R.gauss(0,.12)))

# 찢어진 종이: 알파 마스크로 처리
from PIL import Image as PI,ImageDraw as PD,ImageFilter as PF
_tn=[0]
def _layer(pts,d,m):
    _tn[0]+=1;k=1.5;im=PI.new('L',(int(1240*k),int(2080*k)));PD.Draw(im).polygon([((x+80)*k,(y+80)*k) for x,y in pts],fill=255);im=im.filter(PF.GaussianBlur(.8));p=f'/tmp/mask_{scene_name}_{_tn[0]}.png';PI.merge('RGBA',(PI.new('L',im.size,255),)*3+(im,)).save(p)
    bm=bmesh.new();q=[(-80,-80),(1160,-80),(1160,2000),(-80,2000)];f=bm.faces.new([bm.verts.new(P(x,y,d)) for x,y in q]);u1=bm.loops.layers.uv.new('UVMap');u2=bm.loops.layers.uv.new('mask')
    for l,(x,y) in zip(f.loops,q):l[u1].uv=(x/1080,1-y/1920);l[u2].uv=((x+80)/1240,1-(y+80)/2080)
    me=bpy.data.meshes.new('pp');bm.to_mesh(me);m=m.copy();t=m.node_tree;b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED');n=t.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(p);n.extension='CLIP';u=t.nodes.new('ShaderNodeUVMap');u.uv_map='mask';t.links.new(u.outputs[0],n.inputs[0]);t.links.new(n.outputs[1],b.inputs['Alpha']);return meshobj('pp',me,m)
def torn(pts,edges,d,m,seed,amp=16,rim=11):
    core=bpy.data.materials.get('core') or mat('core',(.90,.84,.72),.95)[0];_layer(jag(pts,edges,amp,seed,rim),d,core);_layer(jag(pts,edges,amp,seed),d+.02,m)
