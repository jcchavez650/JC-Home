"""python film.py SHOT [pv N | render f0 f1]  - every shot returns (update(t)->None, opts)"""
import sys,time,os,json; from env import *
FPS=24; PI=math.pi
S=dict(s01=(0,2.25),s02=(2.25,4.15),s03=(4.15,5.6),s04=(5.6,8.3),s05=(8.3,9.85),s06=(9.85,11.7),s07=(11.7,14.3),s08=(14.3,16.35),s09=(16.35,18.25),s10=(18.25,23.7),
 s12=(24.95,27.2),s13=(27.2,29.5),s14=(29.5,32.2),s15=(32.2,34.1),s16=(34.1,37.2),s17=(37.2,39.1),s18=(39.1,41.2),s19=(41.2,42.5),s20=(42.5,43.95),s21=(43.95,46.3),s22=(46.3,47.9),s23=(47.9,50.2),s24=(50.2,53.8),s25=(53.8,60.0))
def nz(t,s=0.): return V(math.sin(t*1.9+s)+.6*math.sin(t*3.7+2*s),math.sin(t*2.3+1.3*s+1)+.6*math.sin(t*4.1+s),math.sin(t*2.1+2.1*s+2)+.5*math.sin(t*4.9+s))
def shake(t,a,f=26.): return a*V(math.sin(t*f*1.1),math.sin(t*f*1.37+1),math.sin(t*f*.93+2))
def dof(cam,d,f): cam.data.dof.use_dof=True; cam.data.dof.focus_distance=d; cam.data.dof.aperture_fstop=f
def feet_at(pos,yaw,off=None,z=0.):
    return {k:(place(p+V(*( off[k][:2]+(0,) if off and k in off else (0,0,0))),pos,yaw)+V(0,0,(off[k][2] if off and k in off else 0)+z),off[k][3] if off and k in off and len(off[k])>3 else 0.) for k,p in REST.items()}
def cat_gait(C,kind,ph,stride,pos,yaw,dip=0.,**kw):
    g=gait(kind,ph,stride); f={k:(place(REST[k]+V(g[k][0],0,g[k][1]),(pos[0],pos[1],0),yaw),g[k][2]) for k in g}; a=2*PI*ph
    if kind=='gallop': b=dict(pitch=.10*math.sin(a+.5),spine=(.20*math.cos(a+.3),.18*math.cos(a+.3),.10*math.cos(a+.3)),neck=.12-.12*math.cos(a),head=-.12*math.sin(a+.5),scap=(.35*math.sin(a+2.6),.35*math.sin(a+3.2)),tail=[-.55,-.25+.15*math.sin(a),-.05,.05,.12,.12],taily=[.15*math.sin(a*.5)]*6); z=.05*math.sin(a+1.8)-.05
    elif kind=='walk': b=dict(roll=.03*math.sin(a),spiney=(.05*math.sin(a),.02*math.sin(a),-.05*math.sin(a)),neck=.10,head=.04*math.sin(2*a),scap=(.16*math.sin(a+1),.16*math.sin(a+1+PI)),tail=[-.15,.0,.05,-.10,-.25,-.35],taily=[.16*math.sin(a*.5-i*.5) for i in range(6)]); z=.012*math.sin(2*a)-.02
    b.update(kw); return C.pose(pos=(pos[0],pos[1],z-dip+(pos[2] if len(pos)>2 else 0)),yaw=yaw,feet=f,**b)
def stalk(C,pos,yaw,low=.13,t=0.,**kw):
    b=dict(neck=.42,head=-.40,pitch=-.03,tail=[.1,-.1,0,0,-.1,-.2],taily=[.12*math.sin(t*2.2-i*.6) for i in range(6)],scap=(-.1,-.1)); b.update(kw); return C.pose(pos=(pos[0],pos[1],-low+.004*math.sin(t*3)),yaw=yaw,feet=feet_at((pos[0],pos[1],0),yaw,b.pop('foff',None)),**b)
def base(mb=False,seed=3,day=True,cat=150000,man=True,**kw):
    sc=bpy.context.scene; J=Jungle(seed=seed,**kw) if kw is not None else None
    if day: world(sc,(.33,.50,.47),.60); sun((3,-4,8.5),6.5,(1,.90,.72),.03)
    else: world(sc,(.10,.22,.42),.20); sun((-4,3,9),1.7,(.50,.70,1.),.03)
    C=Cat('jaguar.npz',cat) if cat else None; H=Human() if man else None; cam=camera(sc,32); return sc,J,C,H,cam
FOGD=dict(col=(.105,.20,.155),dens=.055,start=6.); FOGN=dict(col=(.006,.016,.030),dens=.10,start=3.)
HX,CX_=-2.2,2.0
def stand_cat(C,t,x=CX_,yaw=PI,**kw): b=dict(neck=.12,head=.02+.02*math.sin(t*1.5),tail=[0,0,0,-.1,-.2,-.3],taily=[.25*math.sin(t*2.-i*.7) for i in range(6)]); b.update(kw); return C.pose(pos=(x,0,-.03+.003*math.sin(t*4)),yaw=yaw,feet=feet_at((x,0,0),yaw),**b)
# ------------------------------------------------------------------ shots
def s01():
    sc,J,C,H,cam=base(man=False,clear=[(0,0,1.9)],x=(-9,9),nplants=260,ntree=16,cat=300000,wall=110); area('k',(-1.6,-.9,1.2),(-.3,0,.55),.5,16,(1,.85,.62)); area('rim',(1.4,1.3,1.6),(0,0,.6),.8,55,(.55,.8,1)); fog(**FOGD); ce=area('catch',(0,0,2),(0,0,0),.13,1.6,(1,.97,.9))
    for p,y,s,k in(((-.72,.42,0),2.6,.62,'fern'),((-.70,-.50,0),.4,.60,'broad'),((-.55,.62,-.05),0,.8,'monst'),((-.1,-.75,0),1.,.9,'fern'),((.3,.7,0),1.,1.,'broad')): J.inst(J.K[k][1 if k!='palm' else 0],p,y,s)
    def up(t):
        u=ss(0,2.1,t); C.pupil.outputs[0].default_value=lerp(.20,.50,ss(.35,1.0,t)); C.snarl=.18; stalk(C,(0,0),PI,.12,t,ears=.25,headr=.03*math.sin(t*1.1)).apply(1/FPS); e=C.eyepos(1); f=C.G[C.I['head']]@V(1,0,0)
        look(ce,e+f*.55+V(0,.20,.30),e); g=ss(.15,2.1,t)**1.25; d=lerp(.15,1.12,g); tg=lerp(e,C.headpt(.12,0,-.005),ss(.2,1.6,t)); look(cam,tg+f*d+V(0,lerp(.02,-.17,g),lerp(.012,.05,g))+nz(t)*.002,tg,lerp(.10,0,u)); cam.data.lens=60; dof(cam,max(.05,d-.03),lerp(5.6,2.8,g))
    return up,dict(spp=6)
def s02():
    sc,J,C,H,cam=base(cat=0,clear=[(0,0,2.6)],seed=5,x=(-10,10)); area('k',(-.6,-1.6,2.3),(-2.2,0,1.6),.6,42,(1,.88,.70)); area('rim',(-3.6,1.3,2.5),(-2.2,0,1.6),.6,70,(.55,.85,1)); fog(**FOGD); mt=motes(40,((-3.4,-1,.8),(-.8,1,2.3)),.0022)
    def up(t):
        u=ss(.0,1.0,t); H.face={k:v*(.35+.75*u) for k,v in FEAR.items()}; H.face['eyeBlinkLeft']=H.face['eyeBlinkRight']=max(0,1-abs(t-.22)/.09); H.gaze=V(.02*math.sin(t*9)*(t>.8),-.10)
        H.pose(pos=(HX-.05*u,0,0),legs=hstand(),arms={'L':((.12+.1*u,.10,-.40+.12*u),(-1,.5,0)),'R':((.12+.1*u,.10,-.42+.12*u),(-1,.5,0))},shrug=.35*u,neck=-.05,head=.10+.006*math.sin(t*40)*u,hip=-.02*u,curl=(.6,.6)).apply(1/FPS); mt(t)
        hp=H.headpt(-.03,0,-.035); d=lerp(1.55,.66,ss(0,1.85,t)**.9); look(cam,hp+V(d,-.20*d,-.05*d)+nz(t,2)*.004,hp,.05*math.sin(t*1.2)); cam.data.lens=50; dof(cam,d-.05,2.)
    return up,{}
def corridor(**kw): b=dict(x=(-14,26),nplants=520,ntree=40,path=1.55,wall=230,canopy=60,vines=20); b.update(kw); return base(**b)
def s03():
    sc,J,C,H,cam=corridor(cat=170000); area('k',(0,0,3),(0,0,1),1.2,0.01); fog(**FOGD); kl=area('k2',(0,-1,3),(0,0,1),1.2,90,(1,.9,.75)); 
    def up(t):
        x=-2+5.3*t; ph=t/.58+.1; l,a,b,le=run_cycle(ph,1.22); H.face=dict(SCREAM); H.face['jawOpen']=.75+.2*math.sin(t*17); H.gaze=V(.25*math.sin(t*5),0); H.pose(pos=(x,.34,0),legs=l,arms=a,hip=b,lean=le*.9,neck=-.18,head=-.05,heady=.35*math.sin(t*4.2),stw=.30*math.sin(2*PI*ph),curl=(1.2,1.2)).apply(1/FPS)
        C.claw(True); C.snarl=.7; cx=x-lerp(3.1,1.75,ss(0,1.4,t)); cat_gait(C,'gallop',t/.42+.2,2.5,(cx,-.55),.03,jaw=.35+.15*math.sin(t*9),ears=.6).apply(1/FPS)
        look(cam,V(x+2.15,-.30,.92)+shake(t,.012),V(x-.6,-.02,.94),.04*math.sin(t*6)); cam.data.lens=26; look(kl,V(x+1.4,-1.4,2.4),V(x-.5,-.1,.9)); dof(cam,2.4,5.6)
    return up,dict(mb=True)
def heatmat():
    m=bpy.data.materials.new('heat'); m.use_nodes=True; m.node_tree.nodes.clear(); m['nofog']=1; h=N(m); lw=h.n('ShaderNodeLayerWeight',i={0:.35}); cr=h.n('ShaderNodeValToRGB',i={0:(lw,1)}); e=cr.color_ramp.elements; e[0].position=.0; e[0].color=(1.,.42,.03,1); e[1].position=.80; e[1].color=(.42,.0,.05,1); x=e.new(.28); x.color=(.95,.10,.0,1); s=h.n('ShaderNodeValue'); s.outputs[0].default_value=2.; em=h.n('ShaderNodeEmission',i={0:cr,1:s}); o=h.n('ShaderNodeOutputMaterial'); h.link(em,0,o,0); return m,s
def s04():
    sc,J,C,H,cam=corridor(cat=0); kl=area('k2',(0,-1,3),(0,0,1),1.2,95,(1,.9,.75)); fog(**FOGD); hm,st=heatmat(); done=[0]; bg=sc.world.node_tree.nodes['Background']; sn=bpy.data.objects['sun']
    def up(t):
        x=-2+5.3*t; ph=t/.58+.35; l,a,b,le=run_cycle(ph,1.22); H.pose(pos=(x,.10*math.sin(t*2),0),legs=l,arms=a,hip=b,lean=le,neck=-.1,heady=(1.15*ss(.5,.85,t)*(1-ss(1.0,1.3,t))),stw=.30*math.sin(2*PI*ph),curl=(1.2,1.2)); H.face=SCREAM; H.apply(1/FPS)
        if t>=1.36 and not done[0]:
            done[0]=1
            for o in H.objs: o.data.materials.clear(); o.data.materials.append(hm)
            for m in bpy.data.materials:
                for n in m.node_tree.nodes:
                    if n.type=='EMISSION' and m.get('fogged'): n.inputs[0].default_value=(.006,.02,.085,1)
            bg.inputs[0].default_value=(.02,.10,.50,1); bg.inputs[1].default_value=.40; sn.data.color=(.08,.28,1.); sn.data.energy=1.4
        st.outputs[0].default_value=.95+.7*max(0,math.sin((t-1.36)*13))**3; d=lerp(3.1,1.45,ss(0,2.6,t)); g=t/.42*2*PI
        look(kl,V(x-1.6,-1.6,2.6),V(x,0,1.)); kl.data.energy=95 if not done[0] else 0; look(cam,V(x-d,-.08+.07*math.sin(g*.5),.78+.06*math.sin(g)),V(x+.6,.05,1.02),.05*math.sin(g*.5)); cam.data.lens=24
    return up,dict(mb=True)
def s05():
    sc,J,C,H,cam=corridor(seed=8,lane=(-6.5,-1.3),cat=170000); fog(**FOGD); kl=area('k2',(0,-1,3),(0,0,1),1.2,90,(1,.9,.75))
    def up(t):
        x=-3+5.3*t; ph=t/.56; l,a,b,le=run_cycle(ph,1.22); H.face=SCREAM; H.pose(pos=(x,.35,0),legs=l,arms=a,hip=b,lean=le,neck=-.15,heady=-.9*ss(.35,.7,t),stw=.30*math.sin(2*PI*ph),curl=(1.2,1.2)).apply(1/FPS)
        C.snarl=.6; C.claw(True); cx=x-lerp(2.45,1.60,ss(0,1.55,t)); cat_gait(C,'gallop',t/.40,2.5,(cx,-.15),.04,jaw=.30,ears=.6).apply(1/FPS)
        look(cam,V(x+1.05,-3.35,.62)+shake(t,.008),V(x-.98,.1,.86),-.05); cam.data.lens=25; look(kl,V(x+1.,-2.6,2.8),V(x-1,0,.8))
    return up,dict(mb=True)
def s06():
    sc,J,C,H,cam=corridor(seed=9,man=False,cat=220000,lane=(-6.5,-1.2)); fog(**FOGD); kl=area('k2',(0,-1,3),(0,0,1),1.2,70,(1,.9,.75))
    def up(t):
        x=-6+9.8*t; C.snarl=.35; cat_gait(C,'gallop',t/.33,3.25,(x,0),0.,jaw=.22,ears=.7).apply(1/FPS); u=ss(0,1.85,t)
        look(cam,V(x+lerp(1.5,.55,u),lerp(-1.75,-2.05,u),lerp(.42,.5,u))+shake(t,.008),V(x+.30,0,.60),-.06); cam.data.lens=23; look(kl,V(x+.8,-2.2,2.4),V(x,0,.5))
    return up,dict(mb=True)
def s07():
    sc=bpy.context.scene; sc,J,C,H,cam=base(seed=4,clear=[(0,0,1.6)],path=.2,x=(-8,8),nplants=330,ntree=16,treeclear=lambda x,y:x*x+y*y>9,cat=170000,canopy=6,wall=70); R=.27
    P=[V(.0,0,z) for z in np.linspace(-.1,13,40)]; v,f=tube(P,[R*(1+.9*math.exp(-max(p[2],0)/.4))*(1+.03*math.sin(p[2]*4)) for p in P],30); mesh_obj('bigtree',v,f,J.bark); vv=[V(math.cos(z*2.1)*(R+.02),math.sin(z*2.1)*(R+.02),z) for z in np.linspace(0,12,90)]; mesh_obj('liana',*tube(vv,.022,7),J.bark); area('k',(1.6,-1.4,7.2),(0,0,3.6),.8,170,(1,.92,.78)); fog(col=(.075,.15,.11),dens=.10,start=3.2)
    Az=-.95; d=V(math.cos(Az),math.sin(Az),0)   # man on camera side; cat rounds the trunk
    def up(t):
        zh=3.75+.30*ss(0,2.4,t)+.03*math.sin(t*9); yw=Az+PI; bob=.05*math.sin(t*9); fpos=d*(R+.17); H.face=SCREAM; Yv=rz(yw)
        W=lambda a,z,r=R+.03:V(math.cos(Az+a)*r,math.sin(Az+a)*r,z)
        H.pose(pos=(fpos[0],fpos[1],zh-.95),yaw=yw,lean=.05,arms={'L':((W(-1.75,zh+.62+bob),),(-.3,1,-.3)),'R':((W(1.75,zh+.52-bob),),(-.3,1,-.3))},legs={'L':((W(-1.05,zh-.62-bob,R+.09),),.5,Yv@V(.4,1,.35)),'R':((W(1.05,zh-.50+bob,R+.09),),.5,Yv@V(.4,-1,.35))},neck=.25,head=.55,heady=-1.0+.1*math.sin(t*7),curl=(.5,.5),shrug=.4).apply(1/FPS)
        zc=lerp(1.15,2.72,ss(0,2.6,t)); ph=t*1.9; a2=Az+.62; dd=V(math.cos(a2),math.sin(a2),0); yc=a2+PI; B_=rz(yc)@ry(-PI/2+.10); ctr=dd*(R+.36)
        ft={}
        for k,off,zz in(('FL',0,.62),('FR',.5,.62),('HR',.05,-.42),('HL',.55,-.42)):
            q=(ph+off)%1; s_=(.5-q/.6 if q<.6 else -.5+(q-.6)/.4)*.42; lf=0. if q<.6 else .10*math.sin(PI*(q-.6)/.4); sg=1 if k[1]=='L' else -1; an=a2-sg*(.75 if k[0]=='F' else .6); r_=R+.045+lf; ft[k]=(V(math.cos(an)*r_,math.sin(an)*r_,zc+zz+s_),-.25,rz(an+PI)@ry(-PI/2+.0))
        C.claw(True); C.snarl=.8; C.pose(pos=(ctr[0],ctr[1],zc-.55),yaw=yc,pitch=-PI/2+.12,spine=(.05*math.sin(ph*12.6),0,-.08),neck=-.05,head=.12,jaw=.45+.1*math.sin(t*8),ears=.7,feet=ft,tail=[-.2,.1,.1,.1,-.1,-.2],taily=[.25*math.sin(t*4-i*.6) for i in range(6)]).apply(1/FPS)
        u=ss(0,2.6,t); look(cam,V(1.35+.1*u,-1.75,6.05-.35*u)+nz(t,1)*.012+shake(t,.004),V(.10,-.18,2.95+.25*u),.10*math.sin(t*1.1)); cam.data.lens=27
    return up,{}
def rivers(cat=True,man=True):
    sc=bpy.context.scene; J=Jungle(seed=6,x=(-16,8),path=3.6,nplants=380,ntree=26,ground=False,litter=False,wall=170,canopy=14,width=7); world(sc,(.40,.56,.55),.65); sun((-6,-3,6),5.5,(1,.86,.62),.03); g=np.arange(-26,26.01,.4); X,Y=np.meshgrid(g,g,indexing='ij'); Z=-1.+1.12*np.clip((np.abs(Y)-2.9)/1.0,0,1)+.06*np.sin(X*2)*np.cos(Y*3); n=len(g); idx=np.arange(n*n).reshape(n,n); f=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4); mesh_obj('bank',np.stack([X,Y,Z],-1).reshape(-1,3),f,groundmat()); wo,wu=water(26.,1.); return sc,J,wo,wu
def s08():
    sc,J,wo,wu=rivers(); C=Cat('jaguar.npz',170000); H=Human(); cam=camera(sc,30); area('k',(2.2,-1.8,2.4),(0,0,.2),.8,95,(1,.9,.75)); fog(**dict(FOGD,start=7.)); s1,s2,s3=spray(150,1,.0062),spray(150,2,.0062),spray(90,3,.005)
    def up(t):
        x=-1.2+1.05*t; ph=t*1.55; H.face=SCREAM if math.sin(t*5)>-.4 else FEAR; arms={}
        for sd,o in(('L',0),('R',.5)): a=2*PI*(ph+o); arms[sd]=((.05+.46*math.cos(a)*.6-.02,.10,.36+.40*0+.36*math.sin(a) if False else .20+.42*math.sin(a)*.55),(-.3,1,.2)); 
        # swimmer: chest pitched forward, head up
        W=lambda sd,o:(V(x+.42+.42*math.cos(-2*PI*(ph+o)),(.24 if sd=='L' else -.24),.02+.34*math.sin(-2*PI*(ph+o))),)
        H.pose(pos=(x-.75,0,0),hip=-1.12+.04*math.sin(t*9),lean=1.12,bend=-.25,neck=-.35,head=-.55,heady=.25*math.sin(t*4),arms={'L':(W('L',0),(-.3,1,.4)),'R':(W('R',.5),(-.3,1,.4))},legs={'L':((V(x-1.45,.12,-.35+.18*math.sin(t*14)),),1.2),'R':((V(x-1.45,-.12,-.35-.18*math.sin(t*14)),),1.2)},curl=(.2,.2)).apply(1/FPS)
        cx=x-lerp(2.45,1.35,ss(0,2,t)); cy=.62; C.snarl=.3; C.pupil.outputs[0].default_value=.4; pd=2*PI*t*1.7
        C.pose(pos=(cx,cy,-.60+.015*math.sin(pd*2)),yaw=-.06,pitch=-.12,neck=-.02,head=.10,jaw=.10+.05*math.sin(t*5),ears=.35,feet={k:(V(cx,cy,0)+p*V(1,1,0)+V(.18*math.cos(pd+o),0,-.62+.12*math.sin(pd+o)),.4) for (k,p),o in zip(REST.items(),(0,PI,PI,0))},tail=[-.4,-.2,.1,.1,.0,0]).apply(1/FPS)
        wu(t,[(x+.3,0,.030,.5),(cx+.6,cy,.022,.42)]); s1(t+.3,(x+.72,.26,0),0,.62,V(.4,0,0),.55); s2(t+.61,(x+.72,-.26,0),0,.62,V(.4,0,0),.55); s3(t,(cx+.55,cy,0),0,.9,V(.2,0,0),.28)
        look(cam,V(x+1.70,.10,.36+.03*math.sin(t*3))+nz(t)*.008,V(x-.45,.22,.22),.05*math.sin(t*2)); cam.data.lens=27; dof(cam,1.9,5.6)
    return up,dict(mb=True)
def s09():
    sc,J,wo,wu=rivers(); C=Cat('jaguar.npz',200000); cam=camera(sc,30); d=np.load('caiman.npz'); m,h,b=mat('caim',Roughness=.32); a=h.n('ShaderNodeAttribute',attribute_name='col'); h.link(a,0,b,'Base Color'); n=h.n('ShaderNodeTexVoronoi',i={'Scale':70.}); bu=h.n('ShaderNodeBump',i={'Height':n,'Strength':.5,'Distance':.004}); h.link(bu,0,b,'Normal'); v0=d['v'].astype(float); K=mesh_obj('caiman',v0,d['f'],m); vcol(K,'col',d['col']); area('k',(1.2,-2.4,2.2),(0,0,.1),.8,105,(1,.9,.75)); fog(**dict(FOGD,start=7.)); sp=spray(420,4,.0085); s2=spray(240,5,.006); T0=.72
    def up(t):
        hit=ss(T0-.02,T0+.10,t); th=hit*math.exp(-max(t-T0,0)*.25); w=v0.copy(); bend=th*.55*np.sin(t*15-v0[:,0]*2.2)*np.clip(.5-v0[:,0],0,2)**1.3+.03*np.sin(t*2-v0[:,0]*3); w[:,1]+=bend; roll=th*.55*math.sin(t*11); lift=hit*(.10+.05*math.sin(t*9)); w=w@(rz(-.35+.10*th*math.sin(t*7))@ry(-.20*hit)@rx(roll)).T+V(0,0,-.015+lift+.008*math.sin(t*3)); K.data.vertices.foreach_set('co',w.astype(F).ravel()); K.data.update()
        nk=rz(-.35)@V(.42,0,0)+V(0,0,.07+lift)
        # leap arc from the right/back toward the neck of the caiman
        u=np.clip(t/T0,0,1); y0=-PI*.60; hd=rz(y0)@V(1,0,0); st=nk-hd*3.1; p=lerp(st,nk-hd*.80,u); z=lerp(.10,-.12,u)+.72*math.sin(PI*u)**1.0*(1-.18*u); pi=lerp(-.35,.42,ss(.15,1,u)); 
        if t>T0: z=-.14+.03*math.sin(t*9); pi=.30+.06*math.sin(t*9); p=nk-hd*.80
        A=rz(y0); body=V(p[0],p[1],z)
        jw=lerp(.25,.95,ss(.2,.75,u)) if t<T0 else lerp(.95,.34,ss(T0,T0+.09,t))
        ex=1-ss(.65,1.,u); ft={}
        for k,q in REST.items(): fr=k[0]=='F'; o=(V(.26,0,.36) if fr else V(-.32,0,.10))*ex+(V(.22,0,-.02+.10) if fr else V(.05,0,-.35))*(1-ex); ft[k]=(body+A@(q+o),-.6*ex if fr else 1.*ex)
        C.claw(True); C.snarl=1.; C.pose(pos=body,yaw=y0,pitch=pi,neck=.10+.15*hit,head=-.10+.18*hit,heady=.22*th*math.sin(t*12),jaw=jw,ears=.9,feet=ft,spine=(-.10*ex,-.08*ex,0),tail=[-.6,-.2,.1,.1,.1,.1],taily=[.2*math.sin(t*9-i*.6) for i in range(6)]).apply(1/FPS)
        wu(t,[(nk[0],nk[1],.10*hit*math.exp(-(t-T0)*1.2) if t>T0 else .01,.6)]); sp(t-T0,(nk[0]-.1,nk[1]+.05,0),0,None,V(0,0,0),1.); s2(max(t-T0,-1),(nk[0]-.5,nk[1]-.1,0),0,.55,V(0,-.3,0),.6) if t>T0+.1 else s2(-1)
        look(cam,V(.62,-2.25,.50)+nz(t)*.008+shake(t,.028*hit*math.exp(-max(t-T0,0)*3)),V(.22,.25,lerp(.52,.36,ss(.4,1,t))),.05); cam.data.lens=lerp(27,31,ss(T0,1.9,t))
    return up,dict(mb=True)
def xraymat(n,c,edge=2.2,fill=.03,pw=2.4,attr=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; m.node_tree.nodes.clear(); m['nofog']=1; h=N(m); g=h.n('ShaderNodeNewGeometry'); dt=h.n('ShaderNodeVectorMath',operation='DOT_PRODUCT',i={0:(g,'Incoming'),1:(g,'Normal')}); ab=h.n('ShaderNodeMath',operation='ABSOLUTE',i={0:(dt,1)}); f=h.n('ShaderNodeMath',operation='SUBTRACT',i={0:1.,1:ab}); f=h.n('ShaderNodeMath',operation='POWER',i={0:f,1:pw}); s=h.n('ShaderNodeMath',operation='MULTIPLY_ADD',i={0:f,1:edge,2:fill}); e=h.n('ShaderNodeEmission',i={0:(*c,1),1:s}); t=h.n('ShaderNodeBsdfTransparent'); ad=h.n('ShaderNodeAddShader',i={0:e,1:t}); o=h.n('ShaderNodeOutputMaterial'); last=ad; val=None
    if attr: a=h.n('ShaderNodeAttribute',attribute_name=attr); val=h.n('ShaderNodeValue'); e2=h.n('ShaderNodeEmission',i={0:(1,.03,.02,1),1:h.n('ShaderNodeMath',operation='MULTIPLY',i={0:(a,2),1:val})}); last=h.n('ShaderNodeAddShader',i={0:ad,1:e2})
    h.link(last,0,o,0); return m,val
def s10():
    sc=bpy.context.scene; world(sc,(.004,.010,.022),1.); C=Cat('jaguar.npz',0); H=Human(hair=False); cam=camera(sc,60); hm,val=xraymat('xh',(.10,.42,1.),1.5,.012,2.6,'th'); cm,_=xraymat('xc',(1.,.36,.05),1.05,.004,2.6); d=H.d; body=H.parts[0]; e=d['eye'].mean(0); v=body['v']; vfloat(body['o'],'th',np.exp(-(((v[:,2]-(e[2]-.175))/.040)**2+((v[:,0]-(e[0]-.055))/.05)**2+(v[:,1]/.05)**2)))
    for o in H.objs: o.data.materials.clear(); o.data.materials.append(hm)
    for p in H.parts[1:]: p['o'].hide_render=True
    H.parts[1]['o'].hide_render=False
    for x in H.eyes: x.hide_render=True
    C.o.data.materials.clear(); C.o.data.materials.append(cm); bm,h,b=mat('bone',Base_Color=(.80,.76,.66,1),Roughness=.45,Subsurface_Weight=.0); n=h.n('ShaderNodeTexNoise',i={'Scale':60.,'Detail':4.}); bu=h.n('ShaderNodeBump',i={'Height':n,'Strength':.25,'Distance':.002}); h.link(bu,0,b,'Normal'); ck=h.n('ShaderNodeValue'); ck.outputs[0].default_value=0.
    tc=h.n('ShaderNodeTexCoord'); vo=h.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE',i={'Vector':(tc,'Object'),'Scale':26.}); pt=h.n('ShaderNodeCombineXYZ'); ds=h.n('ShaderNodeVectorMath',operation='DISTANCE',i={0:(tc,'Object'),1:pt}); rg=h.n('ShaderNodeMapRange',i={0:(ds,1),1:h.n('ShaderNodeMath',operation='MULTIPLY',i={0:ck,1:.115}),2:h.n('ShaderNodeMath',operation='MULTIPLY',i={0:ck,1:.03}),3:0.,4:1.}); ln=h.n('ShaderNodeMath',operation='LESS_THAN',i={0:(vo,0),1:.045}); em=h.n('ShaderNodeMath',operation='MULTIPLY',i={0:h.n('ShaderNodeMath',operation='MULTIPLY',i={0:ln,1:rg}),1:6.}); b.inputs['Emission Color'].default_value=(1,.10,.02,1); h.link(em,0,b,'Emission Strength')
    sk=mesh_obj('sk1',d['sk1'],d['skf1'],bm); mj=mesh_obj('sk2',d['sk2'],d['skf2'],bm); track(sk,mj); C.toothm.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,.85,.6,1); C.toothm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.35; C.tong.hide_render=True
    area('k',(1.2,-1.6,2.4),(0,0,1.7),.6,26,(.75,.88,1)); area('r',(-1.2,1.,2.2),(0,0,1.7),.6,30,(1,.6,.3)); mt=motes(50,((-.8,-.6,1.2),(.8,.8,2.2)),.0016,(.3,.6,1.),2.); chips=spray(46,9,.0055)
    for q in bpy.data.materials:
        if q.name=='drop': q.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.8,.75,.65,1)
    TB=3.62; SCL=1.32
    # upper canines land on the crown / back of skull; cat comes from behind (−x), nose pointing +x
    def up(t):
        ph=ss(TB-.06,TB+.03,t); rec=math.exp(-max(t-TB,0)*2.5)*ph; H.face=dict(FEAR) if t<TB else dict(SCREAM); H.pose(pos=(0,0,0),legs=hstand(),arms=arms_down(),head=.10*0+.10*ph+.03*rec*math.sin(t*50),neck=.12*ph).apply(1/FPS); i=H.I['head']
        for o in(sk,mj): set_xf(o,H.G[i],H.H[i]-H.G[i]@H.bh[i])
        th=max(0,math.sin(t*9))**2*ss(.35,.6,t)*(1-ss(2.25,2.5,t)); val.outputs[0].default_value=th*2.6
        ctr=H.headpt(-.085,0,.045); pt.inputs[0].default_value,pt.inputs[1].default_value,pt.inputs[2].default_value=[float(x) for x in(e+V(-.075,-.03,.10))]; ck.outputs[0].default_value=ss(TB,TB+.35,t)
        op=lerp(.35,1.28,ss(2.3,3.1,t)); jw=op if t<TB-.10 else lerp(1.28,.86,ss(TB-.10,TB+.02,t)); u=ss(2.25,3.35,t); tilt=.50
        G=ry(tilt); hinge=ctr+V(-.235,0,.030)+V(-.85*(1-u),0,.18*(1-u))+V(.05,0,-.01)*ss(TB-.12,TB,t); 
        # place head bone directly
        n=len(C.names); C.pose(pitch=0,neck=0,jaw=0); hi=C.I['head']; off=hinge-(C.HJ*0); base=hinge-G@(HS*V(.092,0,-.032))*SCL
        for k in range(n): C.G[k]=(G@ry(0))*SCL
        C.H[hi]=base
        for k in range(n): C.H[k]=base+G@(C.bh[k]-C.bh[hi])*SCL
        jj=C.I['jaw']; C.G[hi]=G@ry(-(jw-.2)*.42)*SCL; C.G[jj]=G@ry((jw-.2)*.58)*SCL; C.H[jj]=base+C.G[hi]/1.@(C.bh[jj]-C.bh[hi])
        for s_ in 'LR': k=C.I['ear'+s_]; C.G[k]=C.G[hi]; C.H[k]=base+C.G[hi]@(C.bh[k]-C.bh[hi])
        C.snarl=1.; C.apply(1/FPS); 
        for o in C.eyes: o.hide_render=False
        for o in C.objs:
            if o is not C.tong and not o.name.startswith('claw'): o.hide_render=t<2.2
        mt(t*.6); chips((t-TB)*.45,tuple(ctr+V(.02,-.03,.10)),-9,None,V(0,-.1,0),.42)
        z=ss(2.2,3.3,t); push=ss(TB,5.4,t); an=lerp(-1.22,-1.50,ss(0,5.4,t)); D=lerp(lerp(1.35,1.62,z),1.02,push); tg=lerp(H.headpt(-.05,0,-.09),ctr+V(-.05,0,.0),z); look(cam,tg+V(math.cos(an),math.sin(an),lerp(.0,.10,z))*D+shake(t,.012*rec,40),tg,.04*math.sin(t)+.06*push); cam.data.lens=42
    return up,dict(spp=8,tb=12,exp=.1)
def standoff(seed=3,**kw): b=dict(clear=[(0,0,3.0),(-3.4,-1.2,2.0)],x=(-10,10),nplants=330,ntree=26,wall=190); b.update(kw); r=base(seed=seed,**b); return r
def s12():
    sc,J,C,H,cam=standoff(); area('k',(-.6,-3,3.2),(-.2,0,.8),1.,120,(1,.9,.72)); shafts([((2.2,1.4,7),.5,(-.2,1,0)),((3.6,-1.2,7),.6,(-.1,1,0)),((5.,.4,7),.5,(0,1,0))],st=.10); fog(**FOGD); mt=motes(70,((-4,-3,.2),(4,3,3)),.0024)
    def up(t):
        u=ss(0,2.3,t); H.face=FEAR; H.pose(pos=(HX+.25,0,0),legs=hstand(),arms={'L':((.16,.16,-.38),(-1,.5,0)),'R':((.16,.16,-.38),(-1,.5,0))},head=.12,hip=-.03,curl=(.6,.6)).apply(1/FPS); C.snarl=.1; stand_cat(C,t,1.05,neck=.25,head=-.12).apply(1/FPS); mt(t)
        a=lerp(-2.87,-2.68,u); look(cam,V(-.5+3.7*math.cos(a),3.7*math.sin(a),lerp(1.95,1.45,u)),V(-.35,-.02,lerp(.95,.88,u))); cam.data.lens=lerp(28,31,u)
    return up,{}
def s13():
    sc,J,C,H,cam=standoff(); area('k',(-.4,-2.6,3.),(-1.9,0,1.),1.,120,(1,.9,.72)); fog(**FOGD); mt=motes(60,((-4,-3,.2),(2,3,3)),.0024)
    G=Human(hair=False); gm,_=xraymat('ghost',(1.,.02,.01),1.7,.10,1.6)
    for o in G.objs: o.data.materials.clear(); o.data.materials.append(gm); o.visible_shadow=False
    def up(t):
        fz=ss(.0,.95,t); q=min(t,.98); H.face=dict(FEAR) if t<1. else dict(FOCUS,eyeWideLeft=.6,eyeWideRight=.6); H.pose(pos=(HX+.12*fz-.12,0,0),legs={'L':((.02,.11,.078),0),'R':((lerp(-.30,-.06,fz),.12,.078+.06*math.sin(PI*fz)),0)},arms={'L':((.24*fz+.05,.18,-.34),(-1,.5,0)),'R':((.24*fz+.05,.18,-.34),(-1,.5,0))},hand=((-.5*fz,0),(-.5*fz,0)),head=.12,hip=-.02,curl=(.1,.1)).apply(1/FPS)
        g=t-1.42; on=g>0
        G.show(on); 
        if on: ph=g/.56+.2; l,a,b,le=run_cycle(ph,1.2); yw=lerp(.0,-2.2,ss(0,.22,g)); dr=rz(yw)@V(1,0,0); G.face=SCREAM; G.pose(pos=(HX-.15-1.7*ss(.12,1.1,g)*1.35,-1.55*ss(.12,1.1,g),0),yaw=yw,legs=l,arms=a,hip=b,lean=le*.8,curl=(1.,1.)).apply(1/FPS)
        else: G.pose(pos=(HX,0,0),legs=hstand(),arms=arms_down()).apply(1/FPS)
        C.snarl=.12; stand_cat(C,min(t,99),.85,neck=.10,head=-.05).apply(1/FPS); mt(q)
        u=ss(0,2.3,t); look(cam,V(lerp(1.55,1.2,u),-.80,lerp(1.05,1.12,u))+nz(t)*.004,V(-1.75,.10,.93)); cam.data.lens=29; dof(cam,3.4,4.)
    return up,{}
def s14():
    sc,J,C,H,cam=standoff(seed=12,clear=[(0,0,2.0),(-1.6,.5,1.2)]); area('k',(1.3,-1.5,2.7),(-.4,0,1.3),.8,120,(1,.9,.72)); area('ck',(-.6,1.9,1.7),(-2.0,.6,.6),.6,95,(1,.85,.6)); fog(**dict(FOGD,start=5.)); mt=motes(40,((-4,-2,.2),(2,2,3)),.003)
    for p,y,s,k in(((-3.3,-.55,0),1.2,.9,'fern'),((-3.4,1.5,0),2.2,1.,'broad'),((-4.,.4,0),.2,1.1,'fern')): J.inst(J.K[k][1],p,y,s)
    def up(t):
        H.face=dict(RELIEF) if t<1.7 else dict(FEAR); H.gaze=V(.45*ss(1.25,1.5,t),0); H.pose(pos=(.20,-.24,0),yaw=.10,legs=hstand(),arms=arms_down(),head=.06,neck=.02,heady=.35*ss(1.4,1.75,t)).apply(1/FPS)
        C.snarl=lerp(.25,1.,ss(1.6,2.1,t)); C.pupil.outputs[0].default_value=.45; g=max(t-1.72,0); L=ss(1.72,2.5,t); x=-2.75+.42*min(t,1.72)+1.35*g**1.5; y=.56
        if L<=0: cat_gait(C,'walk',t*.62,.68,(x,y),0.,.17,neck=.45,head=-.40,ears=.2).apply(1/FPS)
        else:
            z=.62*L; ft={}
            for k,p in REST.items(): fr=k[0]=='F'; sd=1 if k[1]=='L' else -1; s0=place(p,(-2.75+.42*1.72,y,0),0); a_=V(x,y,z)+rz(0)@(p+(V(.24,.06*sd,.46) if fr else V(-.30,0,.0))); f=ss(1.75,2.05,t) if fr else ss(2.0,2.4,t); ft[k]=(lerp(s0,a_,f),(-.8*f if fr else .9*f))
            C.claw(True); C.pose(pos=(x,y,-.17+z),yaw=0.,pitch=-.42*L,neck=lerp(.45,.22,L),head=lerp(-.40,.12,L),jaw=.10+.85*ss(1.7,2.3,t),ears=.9,feet=ft,tail=[-.4,-.2,0,.1,.1,.1]).apply(1/FPS)
        mt(t); u=ss(0,2.7,t); look(cam,V(1.68,.34,1.42)+nz(t)*.004+shake(t,.006*L),V(-.75,.10,lerp(1.16,1.18,u))); cam.data.lens=lerp(24,27,u); f=ss(.3,.9,t); dof(cam,lerp(1.5,3.6,f),lerp(2.2,3.4,f))
    return up,dict(mb=True)
def s15():
    sc,J,C,H,cam=base(cat=0,clear=[(0,0,2.6)],seed=5,x=(-10,10)); area('k',(-.9,-1.2,2.1),(-2.2,0,1.6),.5,46,(1,.88,.70)); area('rim',(-3.6,1.3,2.5),(-2.2,0,1.6),.6,70,(.55,.85,1)); fog(**FOGD)
    def up(t):
        u=ss(.2,1.5,t); H.face={**{k:v*(.5+.5*u) for k,v in FOCUS.items()}}; b=max(0,1-abs(t-.30)/.10); H.face['eyeBlinkLeft']=H.face['eyeBlinkRight']=b; H.gaze=V(.0,-.06); H.pose(pos=(HX,0,0),legs=hstand(),arms=arms_down(),head=.10,neck=-.02).apply(1/FPS); hp=H.headpt(0,0,.0); d=lerp(.80,.33,ss(0,1.9,t)); look(cam,hp+V(d,-.06*d,-.02)+nz(t,2)*.0015,hp+V(0,0,-.004)); cam.data.lens=58; dof(cam,d-.012,2.8)
    return up,dict(spp=6)
def s16():
    sc,J,C,H,cam=standoff(clear=[(0,0,3.4)],canopy=0,path=2.2,treeclear=lambda x,y:abs(y)>3.4 or abs(x)>7); area('k',(0,-3,5),(0,0,.5),1.5,240,(1,.92,.78)); 
    ar=bpy.data.materials.new('arrow'); ar.use_nodes=True; ar.node_tree.nodes.clear(); ar['nofog']=1; h=N(ar); e=h.n('ShaderNodeEmission',i={0:(.0,.75,.10,1),1:.95}); o=h.n('ShaderNodeOutputMaterial'); h.link(e,0,o,0); ch=[]
    for i in range(6): w=.62; q=.26; ch.append(mesh_obj('chev',[(0,-w/2,0),(q,0,0),(0,w/2,0),(-.17,w/2,0),(q-.17,0,0),(-.17,-w/2,0)],[(0,1,4,5),(1,2,3,4)],ar,False))
    fog(**dict(FOGD,start=9.)); mt=motes(40,((-4,-3,.4),(4,3,3)),.0024)
    def up(t):
        ph=t*.80; x=-1.35-.50*t; H.face=FOCUS; l={}
        for sd,of in(('L',0),('R',.5)): p=(ph+of)%1; l[sd]=((( -.20+.40*p/.6) if p<.6 else (.20-.40*(p-.6)/.4),.11,.078+(.07*math.sin(PI*(p-.6)/.4) if p>.6 else 0)),0)
        H.pose(pos=(x,0,0),legs=l,arms={'L':((.34,.24,-.18),(-1,.6,-.3)),'R':((.34,.24,-.18),(-1,.6,-.3))},hand=((-.9,0),(-.9,0)),head=.12,hip=-.04,curl=(.05,.05)).apply(1/FPS); C.snarl=0.; stand_cat(C,t,1.35,neck=.15,head=-.02).apply(1/FPS); mt(t)
        for i,o in enumerate(ch): xx=2.35+i*.52; on=ss(1.55+i*.09,1.75+i*.09,t); s_=on*(1+.12*math.sin(t*9-i*1.1)); set_xf(o,rz(0),V(xx,0,.06),max(s_,.001))
        u=ss(0,3.1,t); look(cam,V(lerp(-1.0,.1,u),lerp(-1.6,-1.1,u),lerp(5.1,6.3,u)),V(lerp(-.15,.12,u),0,0),lerp(1.05,1.35,u)); cam.data.lens=25
    return up,{}
def s17():
    sc,J,C,H,cam=standoff(man=False,cat=300000,clear=[(0,0,1.9)],seed=14); area('k',(-1.4,-1.1,1.5),(-.3,0,.7),.5,30,(1,.86,.62)); area('rim',(1.5,1.3,1.8),(0,0,.7),.7,80,(.55,.8,1)); fog(**FOGD)
    def up(t):
        u=ss(.25,1.0,t); C.snarl=u; C.pupil.outputs[0].default_value=.30; tr=.010*math.sin(t*46)*u; stalk(C,(0,0),PI,.08,t,ears=.95*u,jaw=lerp(.02,.50,ss(.35,1.05,t))+tr,head=-.42+.05*u,headr=.10*math.sin(t*1.8)).apply(1/FPS); tg=C.headpt(.12,0,-.01); f=C.G[C.I['head']]@V(1,0,0); d=lerp(1.05,.58,ss(0,1.9,t)); look(cam,tg+f*d+V(0,-.28*d,.02)+nz(t)*.002+shake(t,.0022*u),tg+V(0,0,-.01)); cam.data.lens=46; dof(cam,d-.06,3.2)
    return up,dict(spp=6)
def branch(J):
    P=[V(0,0,z)+V(.04*math.sin(z*3),.03*math.cos(z*4),0) for z in np.linspace(-.55,1.15,14)]; v,f=tube(P,np.linspace(.024,.010,14),8); pr=[(v,f)]; b=mesh_obj('branch',v,f,J.bark); r=np.random.default_rng(3); L=[]
    for i in range(30): z=r.uniform(.25,1.2); l=r.uniform(.16,.30); g=leafgeo(l,l*.42,.6,.2,5); g=xf(g,rz(r.uniform(0,6.28))@ry(-r.uniform(-.2,.9)),V(0,0,z)); L.append(g)
    v,f,ts=join(L); o=mesh_obj('brl',v,f,J.lm[2]); a=o.data.attributes.new('ts','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.c_[ts,np.zeros(len(ts))].astype(F).ravel()); track(b,o); return b,o
def hold(H,objs,sd,R):
    i=H.I['wrist.'+sd]; j=H.I['finger3-1.'+sd]; p=(H.H[i]*.25+H.H[j]*.75)
    for o in objs: set_xf(o,R,p)
def s18():
    sc,J,C,H,cam=standoff(cat=0,seed=5); area('k',(-.2,-2.2,2.6),(-2.2,0,1.6),.9,110,(1,.9,.72)); area('rim',(-4,1.5,3.2),(-2.2,0,1.6),.7,120,(.6,.85,1)); sh=shafts([((-3.4,1.6,7),.5,(0,1,0)),((-3.9,-.8,7),.4,(0,1,0))],st=.10); fog(**FOGD); br=branch(J); mt=motes(50,((-4,-2,.2),(0,2,3.4)),.0024)
    def up(t):
        u=ss(.02,.34,t)+.06*math.sin(PI*ss(.3,.65,t)); w=.05*math.sin(t*13)*ss(.5,.8,t); g=ss(.75,1.05,t); H.face=dict(SHOUT,jawOpen=.25+.25*ss(1.2,1.7,t)); aL=(lerp(.05,.02,u),lerp(.10,.34,u),lerp(-.48,.42,u)+w); aR=(lerp(.05,.05,u),lerp(.10,.30,u),lerp(-.48,.44,u)-w)
        H.pose(pos=(HX,0,0),legs=hstand(lerp(.12,.27,u)),arms={'L':(aL,(-.4,1,-.1)),'R':(aR,(-.4,1,-.1))},hip=-.02*u,shrug=.75*u,bend=-.16*u,neck=.0,head=.12,curl=(lerp(.3,.05,u),lerp(.3,1.5,u))).apply(1/FPS)
        for o in br: o.hide_render=t<.70
        hold(H,br,'R',ry(.25+w*3)@rx(.35+.5*math.sin(t*9)*g*.5)); mt(t)
        z=ss(0,2.1,t); look(cam,V(lerp(-.05,-.35,z),lerp(-.55,-.75,z),lerp(.55,.38,z))+shake(t,.006*math.exp(-abs(t-.35)*6)),V(-2.2,-.05,lerp(1.25,1.42,ss(.1,.5,t))),.05*math.sin(t)); cam.data.lens=lerp(31,28,z)
    return up,dict(mb=True)
def s19():
    sc,J,C,H,cam=standoff(cat=0,seed=5); area('k',(-.9,-1.5,2.2),(-2.2,0,1.6),.5,46,(1,.88,.70)); area('rim',(-3.6,1.3,2.5),(-2.2,0,1.6),.6,95,(.55,.85,1)); fog(**FOGD); sp=spray(40,8,.0011)
    def up(t):
        o=ss(.18,.42,t); tr=o*.02*math.sin(t*60); H.face={k:v*(.35+.65*o)+(tr if 'jaw' in k else 0) for k,v in SHOUT.items()}; H.pose(pos=(HX+.10*o,0,0),legs=hstand(.24),arms={'L':((.0,.38,.26),(-.4,1,-.1)),'R':((.0,.38,.26),(-.4,1,-.1))},shrug=.55,lean=.10*o,neck=lerp(-.12,.16,o),head=lerp(-.05,.02,o)+tr,curl=(.1,1.4)).apply(1/FPS); hp=H.headpt(-.02,0,-.04); sp(t-.35,tuple(H.headpt(.05,0,-.08)),0,None,V(1.6,0,-1.6),.35)
        d=lerp(.95,.60,ss(0,1.2,t)); look(cam,hp+V(d,.12*d,-.16*d)+shake(t,.007*o,38),hp,.06*math.sin(t*3)); cam.data.lens=40; dof(cam,d-.05,2.8)
    return up,{}
def s20():
    sc,J,C,H,cam=standoff(man=False,cat=300000,clear=[(0,0,1.9)],seed=14); area('k',(-1.4,-1.1,1.5),(-.3,0,.7),.5,34,(1,.86,.62)); area('rim',(1.5,1.3,1.8),(0,0,.7),.7,90,(.55,.8,1)); fog(**FOGD); sp=spray(70,11,.0013)
    def up(t):
        u=ss(.0,.28,t)*(1-.45*ss(1.15,1.45,t)); tr=.018*math.sin(t*58)*u; C.snarl=.6+.4*u; stalk(C,(0,0),PI,.05,t,ears=.95,jaw=.2+.75*u+tr,neck=.30-.12*u,head=-.36-.12*u,headr=.12*math.sin(t*3.1)).apply(1/FPS); tg=C.headpt(.13,0,-.03); f=C.G[C.I['head']]@V(1,0,0); fl=unit(f*V(1,1,.2)); d=lerp(.80,.50,ss(0,1.4,t)); sp(t-.22,tuple(C.headpt(.18,0,-.05)),0,1.2,V(-1.7,0,-1.),.35); look(cam,tg+fl*d+V(0,.20*d,-.03)+shake(t,.0095*u,44),tg,.05*math.sin(t*5)); cam.data.lens=36; dof(cam,d-.05,4.)
    return up,{}
def s21():
    sc,J,C,H,cam=standoff(man=False,cat=260000,seed=15,canopy=0); area('k',(-2.6,-1.6,2.2),(0,0,.8),.8,120,(1,.88,.68)); area('rim',(3,1.8,2.6),(0,0,.8),.8,130,(.55,.8,1)); fog(**FOGD); lv=[]; r=np.random.default_rng(1)
    g=leafgeo(.09,.045,.5,.2,3); 
    for i in range(36): o=mesh_obj('fl',g[0],g[1],bpy.data.materials['lit']); a=o.data.attributes.new('ts','FLOAT_VECTOR','POINT'); lv.append((o,r.uniform(-.5,.5),r.uniform(-.5,.5),r.uniform(.8,2.6),r.uniform(-1.2,.6),r.normal(0,.8),r.uniform(0,6,3),r.uniform(-7,7,3)))
    TL=1.02
    def up(t):
        x0=1.75
        if t<TL:
            cr=ss(0,.45,t); wg=math.sin(t*22)*.022*ss(.35,.55,t)*(1-ss(.85,.98,t)); C.snarl=.7+.3*cr; C.claw(False); stalk(C,(x0,wg),PI,.08+.13*cr,t,ears=.9,jaw=.10+.15*cr,neck=.40,head=-.36,pitch=-.02-.10*ss(.80,1.02,t),roll=wg*1.2).apply(1/FPS)
        else:
            g=t-TL; k=.62; u=g*k; px=x0-2.32*u; pz=.0+1.75*u-1.45*u*u; pi=lerp(-.40,-.10,ss(.1,1.1,g)); ex=ss(.05,.55,g); body=V(px,0,pz); A=rz(PI); ft={}
            for q,p in REST.items():
                fr=q[0]=='F'; sd=1 if q[1]=='L' else -1; o=V(.30,.05*sd,.40) if fr else V(-.40,0,.02); s0=place(p,(x0,0,0),PI); a=body+A@(p+o*ex); fl=ss(.0,.22,g) if fr else ss(.12,.36,g); ft[q]=(lerp(s0,a,fl),(-.9*ex if fr else 1.1*(1-.3*ex)*fl))
            C.claw(True); C.snarl=1.; C.pose(pos=body,yaw=PI,pitch=pi,spine=(.02,.02,.04),neck=.16,head=.02,jaw=lerp(.2,.95,ss(.15,.9,g)),ears=1.,feet=ft,scap=(-.45*ex,-.45*ex),tail=[-.55,-.2,0,.1,.1,.1],taily=[.15*math.sin(g*5-i*.5) for i in range(6)])
            w=ss(0,.25,g)                                  # spring out of the crouch instead of snapping upright
            if w<1:
                G1,H1=C.G.copy(),C.H.copy(); stalk(C,(x0,0),PI,.21,TL,ears=.9,jaw=.25,neck=.40,head=-.36,pitch=-.12); U,_,Vt=np.linalg.svd(C.G*(1-w)+G1*w); C.G=U@Vt; C.H=C.H*(1-w)+H1*w
            C.apply(1/FPS)
        for o,lx,ly,vz,vx,vy,rr,wv in lv: g=(t-TL)*.62; o.hide_render=g<0; g=max(g,0); q=rr+wv*g; set_xf(o,rz(q[0])@ry(q[1])@rx(q[2]),V(x0+.35+lx+vx*g*-1.,ly+vy*g,max(.02,vz*g-3.*g*g+.02)))
        u=ss(TL,2.35,t); look(cam,V(lerp(-.75,-1.35,ss(0,1.,t)),-.10,lerp(.70,1.02,u))+shake(t,.004+.006*u),V(1.2,0,lerp(.50,1.0,ss(TL,TL+.7,t))),.05*math.sin(t*2)); cam.data.lens=lerp(32,25,u)
    return up,dict(mb=True)
def s22():
    sc,J,C,H,cam=standoff(seed=5,cat=220000,canopy=0); area('k',(-.6,-2.4,2.6),(-1.4,0,1.),.9,120,(1,.9,.72)); area('rim',(-1.6,2.2,2.8),(-1.4,0,1.),.7,120,(.6,.85,1)); fog(**FOGD); mt=motes(40,((-4,-2,.2),(1,2,3)),.0024)
    def up(t):
        hit=ss(.0,.16,t); r_=.03*math.sin(t*17); hx=HX+.55; H.face=dict(SHOUT,jawOpen=.35,eyeSquintLeft=.0) if True else {}; H.face.pop('eyeSquintLeft',0); yh=.0
        H.pose(pos=(hx-.10*hit,0,0),legs={'L':((.26,.16,.078),0),'R':((-.42,.14,.10),.35)},hip=-.17-.03*hit+r_*.3,lean=.10-.12*hit,bend=.22,neck=.35,head=.25,shrug=1.,arms={'L':((.30,-.10,.10+r_),(.2,1,-.6)),'R':((-.02,-.12,.17),(.7,1,.2))},curl=(1.4,1.0)).apply(1/FPS)
        C.claw(True); C.snarl=1.; cx=hx+lerp(1.55,1.02,hit); pz=lerp(.75,.62,hit); A=rz(PI); body=V(cx,.04,pz); sh=H.H[H.I['lowerarm01.L']]; ft={'FL':(V(hx+.27,-.20,1.02+r_),-.9),'FR':(V(hx+.24,.24,1.22-r_),-.9),'HL':(place(REST['HL'],(cx-.12,0,0),PI)*V(1,1,1),.35),'HR':(place(REST['HR'],(cx+.10,0,0),PI),.35)}
        C.pose(pos=(body[0]-.10,body[1],.24),yaw=PI,pitch=-1.12+.05*math.sin(t*9),spine=(.06,.06,.08),neck=.30,head=.40,heady=.14*math.sin(t*11),jaw=.72+.14*math.sin(t*13),ears=1.,feet=ft,tail=[.4,-.2,-.2,-.1,0,.1],taily=[.3*math.sin(t*8-i*.6) for i in range(6)]).apply(1/FPS); mt(t)
        u=ss(0,1.6,t); a=lerp(-1.35,-1.75,u); look(cam,V(hx+.40+2.75*math.cos(a),2.75*math.sin(a),lerp(.95,1.15,u))+shake(t,.010),V(hx+.42,0,lerp(1.02,1.10,u)),.05*math.sin(t*3)); cam.data.lens=lerp(27,31,u)
    return up,dict(mb=True)
def s23():
    sc,J,C,H,cam=standoff(man=False,cat=300000,seed=14,clear=[(0,0,2.2)]); area('k',(-1.3,-1.2,1.7),(-.3,0,.7),.5,34,(1,.86,.62)); area('rim',(1.5,1.3,1.8),(0,0,.7),.7,85,(.55,.8,1)); fog(**FOGD); T1=1.55; sp=spray(20,12,.003)
    H=Human(hair=False,only=(('upperarm','lowerarm','wrist','finger','metacarpal'),'.R'))
    for p in H.parts[2:]: p['o'].hide_render=True
    for o in H.eyes: o.hide_render=True
    vis=[H.parts[0]['o'],H.parts[1]['o']]
    def up(t):
        imp=ss(T1-.03,T1+.05,t); rc=ss(T1,T1+.22,t); C.snarl=1.-.5*rc; stalk(C,(.55*rc*.5,0),PI,.02,t,ears=.95,jaw=.42+.05*math.sin(t*10)-.38*rc,neck=.30-.55*rc,head=-.34-.35*rc,headr=.05*math.sin(t*3)+.35*rc,heady=-.35*rc).apply(1/FPS); tg=C.headpt(.13,0,.0)
        if t<=T1+.02: up.nose=C.headpt(.247,0,.012); up.tg=tg
        n=up.nose; w=ss(T1-.34,T1,t); wr=lerp(n+V(-.45,-.36,-.10),n-unit(V(.42,.40,.14))*.118,w**1.6)-V(.14,.12,.04)*ss(T1+.12,T1+.5,t); H.pose(pos=(0,0,0),arms=arms_down()); sh=H.H[H.I['upperarm01.R']]; so=wr+unit(V(-.42,-.40,-.14))*.50-sh; H.pose(pos=so,arms={'R':((wr,),(-.1,.6,-1.)),'L':((.2,.1,-.2),(-1,.4,0))},curl=(1.5,1.30),hand=(0,(.0,-.9))).apply(1/FPS); hi=t>T1-.36
        for o in vis: o.hide_render=bool(not hi)
        f=V(-1,0,0); d=lerp(.86,.72,ss(0,1.4,t))+.30*rc; up.tg2=up.tg+V(-.025,.065,.01); look(cam,up.tg2+V(-d,-.30*d,.06)+shake(t,.016*imp*math.exp(-max(t-T1,0)*6),40),up.tg2+V(.06*rc,-.03*rc,.03*rc)); cam.data.lens=42; dof(cam,d-.02,4.); sp(t-T1,tuple(n),0,None,V(.8,0,.2),.35)
        up.pts=[C.eyepos(0),C.eyepos(1),C.headpt(.247,0,.012)]
    return up,dict(mb=True,targets=True)
def s24():
    sc,J,C,H,cam=standoff(seed=3); area('k',(-1.2,-2.8,3.),(-.4,0,.9),1.,150,(1,.9,.70)); shafts([((1.4,1.0,7),.45,(-.2,1,0)),((3.0,-1.6,7),.65,(0,1,0)),((4.6,.6,7),.6,(.1,1,0))],col=(1,.90,.62),st=.15); fog(**dict(FOGD,col=(.16,.26,.17))); mt=motes(90,((-3,-3,.2),(6,3,3)),.0026)
    def up(t):
        ph=t*.80; tn=ss(0,1.2,t); yaw=PI-tn*PI*.93; x=.15+.62*max(0,t-.55)*1.; y=.10+.12*tn; C.snarl=0.; cat_gait(C,'walk',ph,.80*(.35+.65*ss(.4,1.2,t)),(x,y),yaw,0.,heady=.25*math.sin(t*1.3)*(1-tn)-.75*ss(2.0,2.5,t)*(1-ss(3.1,3.6,t)),neck=.12).apply(1/FPS)
        u=ss(.8,2.2,t); H.face={k:v*(1-u) for k,v in FEAR.items()}; [H.face.__setitem__(k,H.face.get(k,0)+v*u) for k,v in RELIEF.items()]; br=.02*math.sin(t*2.6); H.pose(pos=(HX+.25,.05,0),legs=hstand(),arms={'L':((lerp(.28,.08,u),lerp(.2,.12,u),lerp(-.2,-.49,u)),(-1,.5,0)),'R':((lerp(.28,.08,u),lerp(.2,.12,u),lerp(-.2,-.49,u)),(-1,.5,0))},shrug=.5*(1-u)-.2*u+br,head=.10+.10*u,bend=.05*u+br,curl=(.3,.3)).apply(1/FPS); mt(t)
        z=ss(0,3.6,t); look(cam,V(lerp(-3.75,-3.35,z),lerp(-.92,-.80,z),lerp(1.75,1.58,z))+nz(t)*.006,V(.4,.0,lerp(.82,.84,z))); cam.data.lens=lerp(29,32,z)
    return up,{}
def s25():
    sc,J,C,H,cam=corridor(day=False,seed=21,cat=220000,x=(-12,12),nplants=430); C.shine.outputs[0].default_value=0.
    fl=bpy.data.lights.new('torch','SPOT'); fl.energy=420; fl.spot_size=.80; fl.spot_blend=.7; fl.color=(1,.90,.72); fl.shadow_soft_size=.03; fo=link(bpy.data.objects.new('torch',fl)); tb,tf=lathe([(-.09,.017),(.03,.017),(.045,.026),(.075,.027)],16); tm,_,_=mat('torchm',Base_Color=(.02,.02,.02,1),Roughness=.35); to=mesh_obj('torchb',tb,tf,tm); gl=mesh_obj('torchg',*lathe([(.0755,.024),(.0757,.0001)],16),emis('tg',(1,.92,.75),14.)); track(to,gl); bm=bpy.data.materials.new('beam'); bm.use_nodes=True; bm.node_tree.nodes.clear(); bm['nofog']=1; h=N(bm); a=h.n('ShaderNodeAttribute',attribute_name='sh'); em=h.n('ShaderNodeEmission',i={0:(1,.92,.75,1),1:h.n('ShaderNodeMath',operation='MULTIPLY',i={0:(a,2),1:.014})}); tr=h.n('ShaderNodeBsdfTransparent'); ad=h.n('ShaderNodeAddShader',i={0:em,1:tr}); oo=h.n('ShaderNodeOutputMaterial'); h.link(ad,0,oo,0); pr=[(.08+3.2*q,.025+3.2*q*.30) for q in np.linspace(0,1,12)]; bv,bf=lathe(pr,24); be=mesh_obj('beam',bv,bf,bm); vfloat(be,'sh',np.repeat((1-np.linspace(0,1,12))**2.2,24)); track(be); be.hide_render=True                 # the cone reads as a hard-edged slab; the pool of light on the ground is enough
    if 'i.557' in bpy.data.objects: bpy.data.objects['i.557'].hide_render=True   # leaf hanging right next to the key light
    for k in('visible_shadow','visible_diffuse','visible_glossy','visible_transmission'): setattr(be,k,False)
    area('k',(1.8,-1.4,2.6),(-.6,0,1.3),.8,62,(.62,.78,1)); ck=area('ck',(-3.2,-1.2,1.5),(-4.6,.45,.7),.4,0.,(.6,.75,1)); fog(**FOGN); mt=motes(50,((-4,-2,.3),(1.5,2,2.6)),.003,(.75,1,.35),6.)
    for p,y,s,k in(((-4.0,-.25,0),1.2,.72,'fern'),((-4.05,1.15,0),2.2,.85,'broad'),((-5.3,.1,0),.2,1.1,'broad'),((-5.2,1.2,0),1.2,1.1,'fern')): J.inst(J.K[k][1],p,y,s)
    CXN=-5.15; E0=1.30
    def up(t):
        v=.80; x=-1.6+v*min(t,3.05)+.0; ph=t*.95; w=1-ss(3.4,3.6,t); l={}
        for sd,of in(('L',0),('R',.5)): p=(ph+of)%1; l[sd]=(((.21-.42*p/.6) if p<.6 else (-.21+.42*(p-.6)/.4),.10,.078+(.09*math.sin(PI*(p-.6)/.4) if p>.6 else 0)),.35*max(0,(p-.4)/.2) if p<.6 else .35*(1-(p-.6)/.4))
        sw=math.sin(2*PI*ph); H.face=dict(RELIEF,browInnerUp=.3); H.gaze=V(.15*math.sin(t*1.1),0); x=-1.6+v*t; H.pose(pos=(x,-.18,0),legs=l,hip=-.03+.015*math.sin(4*PI*ph),lean=.05,arms={'R':((.30,.06,-.20+.01*sw),(-1,.5,0)),'L':((.05+.16*sw,.10,-.48),(-1,.35,0))},head=.05,heady=.25*math.sin(t*1.4),curl=(.4,1.45)).apply(1/FPS)
        i=H.I['wrist.R']; j=H.I['finger3-1.R']; hp=H.H[i]*.3+H.H[j]*.7; dr=rz(.18*math.sin(t*1.7)+.06)@V(1,0,-.16); R=align(V(0,0,1),dr); set_xf(to,R,hp); set_xf(gl,R,hp); set_xf(be,R,hp); look(fo,hp+unit(dr)*.085,hp+dr*3)
        on=ss(E0,E0+.10,t)*(1-(1-abs(t-2.55)/.07 if abs(t-2.55)<.07 else 0)); q=ss(3.6,6.1,t); C.shine.outputs[0].default_value=on*lerp(7.,.0,ss(3.9,5.2,t)**.6); C.pupil.outputs[0].default_value=lerp(.55,.20,ss(5.2,6.1,t)); C.snarl=.18; ck.data.energy=26*ss(3.2,5.2,t)
        for o in C.eyes: o.hide_render=bool(on<.02)
        stalk(C,(CXN,.45),0.,.06,t,ears=.15,neck=.40,head=-.38,headr=.05*math.sin(t*.9)).apply(1/FPS); mt(t); e=C.eyepos(1); f=C.G[C.I['head']]@V(1,0,0); mid=C.headpt(.12,0,0)
        # start leading the man, let him pass, then push into the eyes
        a=ss(.0,2.9,t); c0=lerp(V(1.05,.32,1.45),V(.30,.30,1.32),a); t0=lerp(V(-1.6,-.05,1.38),V(-3.,.28,1.0),ss(.6,2.9,t)); c1=e+f*.15+V(0,-.0,.012); k=ss(3.0,6.0,t)**1.05; pos=lerp(c0,mid+f*1.0+V(0,.0,.10),ss(2.9,4.9,t)); pos=lerp(pos,c1,ss(4.4,6.05,t)); tg=lerp(t0,mid,ss(2.7,3.9,t)); tg=lerp(tg,e,ss(4.2,5.6,t)); look(cam,pos+nz(t)*.004*(1-k),tg,.10*ss(5.,6.1,t)); cam.data.lens=lerp(30,60,ss(3.4,5.9,t)); dof(cam,max(.10,np.linalg.norm(tg-pos)-.02),lerp(4.,5.6,k))
    return up,dict(spp=6,mb=True,exp=.35)
def run(name,frames,w,h,spp,out,pv=False):
    sc=clear(); t0=time.time(); up,o=globals()[name](); tb=o.get('tb'); setup_render(sc,w,h,spp or o.get('spp',4),mb=o.get('mb',False) and not pv); c=sc.cycles; c.use_light_tree=False; c.use_adaptive_sampling=False; c.diffuse_bounces=1; c.glossy_bounces=1; c.transmission_bounces=1; c.max_bounces=2; sc.render.motion_blur_shutter=.36; c.use_fast_gi=True; c.ao_bounces=1; c.ao_bounces_render=1; sc.world.light_settings.distance=4.; c.denoising_prefilter='FAST'
    for m in bpy.data.materials:
        if m.name in('ground','bark') or m.name.startswith(('lf','lit')):
            for n in m.node_tree.nodes:
                if n.type=='TEX_NOISE': n.inputs['Detail'].default_value=min(n.inputs['Detail'].default_value,2.5)
    c.denoising_quality='FAST' if pv else 'BALANCED'; c.seed=1; sc.view_settings.exposure=o.get('exp',.45)
    if tb: c.transparent_max_bounces=tb; 
    a,b=S[name]; last=None; os.makedirs(out,exist_ok=True); print(name,'built',round(time.time()-t0,1),flush=True)
    for f in frames:
        p=f'{out}/{f:05d}.png'
        if os.path.exists(p) and not pv: last=None; continue
        t=f/FPS-a
        if last!=f-1:
            for d in TRACK.values(): d.clear()
            up(t-1/FPS)
        up(t); last=f; t1=time.time()
        if sc.render.use_motion_blur: commit(f)
        sc.frame_set(f); c.seed=f; sc.render.filepath=p[:-4]+('.tmp.png' if not pv else '.png'); bpy.ops.render.render(write_still=True)
        if o.get('targets'):
            from bpy_extras.object_utils import world_to_camera_view as wv; import mathutils; json.dump([list(wv(sc,sc.camera,mathutils.Vector(q))) for q in up.pts],open(f'{out}/{f:05d}.json','w'))
        if not pv: os.replace(p[:-4]+'.tmp.png',p)
        print(name,f,round(time.time()-t1,2),flush=True)
def frange(n): a,b=S[n]; return list(range(round(a*FPS),round(b*FPS)))
if __name__=='__main__':
    n=sys.argv[1]; fr=frange(n)
    if sys.argv[2]=='pv': k=int(sys.argv[3]); run(n,[fr[int(i*(len(fr)-1)/(k-1))] for i in range(k)],270,480,4,f'pv/{n}',True)
    elif sys.argv[2]=='one': W_=int(os.environ.get('W','720')); run(n,[int(x) for x in sys.argv[3:]],W_,W_*16//9,int(os.environ.get('SPP','0')),os.environ.get('OUT','pv/one'),False)
    else: a,b=int(sys.argv[3]),int(sys.argv[4]); run(n,[f for f in fr if a<=f<b],720,1280,0,'frames')
