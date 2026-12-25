exec(open('/home/claude/v2/lib.py').read())
world((.8,.85,.95),.7);light('AREA',P(0,200,9),1700,(1,.9,.78),2.5,look=P(540,960))
red=mat('br',(.42,.02,.02),.2)[0];gd=mat('bg',(.75,.45,.12),.22,metal=.8)[0];cr=mat('bc',(.85,.75,.55),.3)[0]
if scene_name=='tree':
    m,b=mat('needle',rough=.5);rand_col(m,b,[(.03,.09,.06),(.05,.14,.09),(.08,.19,.13)])
    B=[branch(l,i) for i,l in enumerate((2.2,2.8,3.3))];[x.materials.append(m) for x in B]
    curve([P(540,1780,-.4),P(540,1500,-.4)],.3,wd)
    dk=mat('dk',(.012,.035,.022),1)[0];sheet([(540,430),(800,1560),(280,1560)],-.9,dk)
    N=460
    for i in range(N):
        t=(i/N)**.75;tier=math.floor(t*9)/9;f=t*9%1;w=(1-tier)**.9*(.62+.0*f)+(1-t)*.30;y=1590-1220*t;a=i*2.399;ca,sa=math.cos(a),math.sin(a)
        o=meshobj('bn',R.choice(B),None,P(540+ca*w*120,y,sa*w*1.2),(0,0,0),(.24+.74*w,)*3);d=Vector((ca,-max(sa,-.3)*.6,-.62+.75*t+R.gauss(0,.10)));o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    for i in range(62):
        t=(i+.5)/62;t=t**.8*.93;y=1660-1250*t;w=(1-t)**.92;x=math.sin(i*2.399)*w*300+540;z=1.3+w*1.6;ball(P(x,y,z),.20*(.7+.4*w),[red,gd,cr,red][i%4])
    for i in range(80):
        t=((i*.618)%1)**1.1*.95;w=(1-t)**.92;x=540+(((i*.7548)%1)*2-1)*w*310;y=1670-1260*t;ball(P(x,y,1.5+w*1.6),.05,glowm)
        if i%2:snowdust(x+15,y+10,34,16,1.6+w*1.6)
    star(540,330,92,8,.9,gd)
if scene_name=='garland':
    pts=[P(120+840*t+70*math.sin(t*5),1250-620*t-90*math.sin(t*6.28),0) for t in [i/110 for i in range(111)]]
    for i,p in enumerate(pts):
        tg=(pts[min(i+1,110)]-pts[max(i-1,0)]).normalized();n=Vector((-tg.z,0,tg.x))
        for s in(-1,1,-.5,.6):sprig(p,tg*.6+n*s+Vector((0,-.4,0)),R.uniform(1.0,1.5),.3)
        if i%5==1:ball(p+n*R.uniform(-.45,.45)+Vector((0,-.6,0)),R.uniform(.12,.17),[red,red,gd][i%3])
        if i%3==0:ball(p+n*R.uniform(-.6,.6)+Vector((0,-.65,0)),.055,glowm)
if scene_name=='bauble':
    def bmesh_ball():
        bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=6,radius=3.3);me=bpy.data.meshes.new('B');bm.to_mesh(me);[setattr(q,'use_smooth',True) for q in me.polygons];meshobj('B',me,b1,P(540,1180,0))
    b1=mat('bb',(.24,.012,.010),.28)[0];bump(b1,next(n for n in b1.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),1.4,.15,.1);bmesh_ball()
    shape(rect(540-540,0,90,60),0,gd).location=P(540,832,0);cu=curve([P(540,800,0),P(512,770,0),P(540,742,0),P(568,770,0),P(540,800,0)],.07,gd)
    velvet.node_tree.nodes;vb.inputs['Base Color'].default_value=(.20,.13,.02,1);vb.inputs['Sheen Tint'].default_value=(1,.85,.4,1);vb.inputs['Sheen Weight'].default_value=.5;bow(540,640,3,1.6,1.05,2)
finish(.35 if scene_name!='bauble' else -.2)
