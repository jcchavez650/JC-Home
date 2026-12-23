from lib import *
RNG=np.random.default_rng(11)
def leafgeo(L,W,droop=.6,fold=.25,n=9,notch=0,tw=0.,stem=0.):
    """strip leaf along +x; returns v,f,(t,s)"""
    v=[];ts=[];x=z=0.; 
    for i in range(n+1):
        t=i/n; a=-droop*t*1.6+droop*.55; 
        if i: x+=L/n*math.cos(a); z+=L/n*math.sin(a)
        w=W*(math.sin(math.pi*min(.985,max(.015,t**.75)))**.85)*.5
        if notch and i%2 and .15<t<.9: w*=.45
        for s in(-1,-.5,0,.5,1): v.append((x+stem,s*w,z+abs(s)*w*fold*(1-t*.6)-(.004 if s==0 else 0))); ts.append((t,s))
    f=[(i*5+k,(i+1)*5+k,(i+1)*5+k+1,i*5+k+1) for i in range(n) for k in range(4)]
    return np.array(v),np.array(f),np.array(ts)
def tube(P,r,seg=8):
    P=np.array(P,float); r=np.broadcast_to(r,(len(P),)); T=np.gradient(P,axis=0); v=[]
    u=unit(np.cross(T[0],V(.13,.97,.21)))
    for p,t,q in zip(P,T,r):
        t=unit(t); u=unit(u-t*(u@t)); w=np.cross(t,u)
        for k in range(seg): a=2*math.pi*k/seg; v.append(p+q*(u*math.cos(a)+w*math.sin(a)))
    f=[(i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k) for i in range(len(P)-1) for k in range(seg)]
    return np.array(v),np.array(f)
def join(parts):
    v,f=merge([(a,b) for a,b,_ in parts]); return v,f,np.vstack([c for *_,c in parts])
def xf(g,R,t): return g[0]@np.asarray(R).T+np.asarray(t),g[1],g[2]
def plant(kind,r):
    P=[]
    if kind=='broad':
        for i in range(r.integers(9,14)):
            L=r.uniform(.55,1.05); a=i*2.399+r.uniform(-.3,.3); el=r.uniform(.5,1.25); g=leafgeo(L,L*r.uniform(.32,.42),r.uniform(.5,1.0),.3); st=r.uniform(.25,.6); R=rz(a)@ry(-el); base=rz(a)@V(st*math.cos(el*1.05),0,st*math.sin(el*1.05)); P.append(xf(g,rz(a)@ry(-el*.62)@rx(r.uniform(-.3,.3)),base)); tv,tf=tube([V(0,0,0),base*.5+V(0,0,.03),base],[.012,.009,.006],5); P.append((tv,tf,np.tile([.5,0.],(len(tv),1))))
    elif kind=='monst':
        for i in range(8):
            L=r.uniform(.5,.8); a=i*2.399+r.uniform(-.3,.3); el=r.uniform(.6,1.2); g=leafgeo(L,L*.85,.7,.18,13,1); st=r.uniform(.4,.85); base=rz(a)@V(st*math.cos(el),0,st*math.sin(el)); P.append(xf(g,rz(a)@ry(-el*.1)@rx(r.uniform(-.3,.3)),base)); tv,tf=tube([V(0,0,0),base*.5+V(0,0,.05),base],[.013,.010,.007],5); P.append((tv,tf,np.tile([.5,0.],(len(tv),1))))
    elif kind in('fern','palm'):
        big=kind=='palm'; 
        for i in range(12 if not big else 10):
            a=i*2.399; L=r.uniform(.7,1.1)*(2.3 if big else 1); el=r.uniform(.7,1.25); pts=[];x=z=0;an=el; nn=20 if not big else 24
            for k in range(nn+1): pts.append((x,0,z)); x+=L/nn*math.cos(an); z+=L/nn*math.sin(an); an-=(1.7 if not big else 1.55)/nn*(.4+1.2*k/nn)
            pts=np.array(pts); R=rz(a); tv,tf=tube(pts,np.linspace(.008,.002,nn+1)*(1.8 if big else 1),4); P.append((tv@R.T,tf,np.tile([.5,0.],(len(tv),1))))
            for k in range(2,nn):
                w=math.sin(math.pi*(k/nn)**.75)*L*(.24 if not big else .26); d=unit(pts[k+1]-pts[k])
                for s in(-1,1):
                    g=leafgeo(w,w*(.26 if not big else .13),.5,.2,3); yv=V(0,s,0)*.88+d*.48; zx=np.cross(d,V(0,s,0))*s; X=unit(yv+V(0,0,-.18)); Zz=unit(np.cross(X,np.cross(V(0,0,1),X))); Y_=np.cross(Zz,X); P.append(xf(g,R@np.stack([X,Y_,Zz],1),R@pts[k]))
    elif kind=='grass':
        for i in range(46): L=r.uniform(.25,.6); g=leafgeo(L,.016,r.uniform(.4,1.3),.4,5); a=r.uniform(0,6.28); P.append(xf(g,rz(a)@ry(-r.uniform(.8,1.4)),V(r.normal(0,.10),r.normal(0,.10),0)))
    elif kind=='litter':
        for i in range(260): L=r.uniform(.05,.15); g=leafgeo(L,L*.5,r.uniform(-.8,.8),r.uniform(-.3,.4),4); P.append(xf(g,rz(r.uniform(0,6.28))@ry(r.uniform(-.25,.25))@rx(r.uniform(-.35,.35)),V(r.uniform(-1,1),r.uniform(-1,1),r.uniform(.004,.018))))
    elif kind=='canopy':
        for i in range(90): L=r.uniform(.25,.55); g=leafgeo(L,L*.42,.6,.2,4); P.append(xf(g,rz(r.uniform(0,6.28))@ry(r.uniform(-.7,.9))@rx(r.uniform(-.8,.8)),V(r.normal(0,.8),r.normal(0,.8),r.normal(0,.4))))
    return join(P)
def leafmat(name,c1,c2,trans=.35,rough=.38):
    m,h,b=mat(name,Roughness=rough,Specular_IOR_Level=.5); a=h.n('ShaderNodeAttribute',attribute_name='ts'); se=h.n('ShaderNodeSeparateXYZ',i={0:(a,'Vector')}); oi=h.n('ShaderNodeObjectInfo'); ab=h.n('ShaderNodeMath',operation='ABSOLUTE',i={0:(se,1)})
    ph=h.n('ShaderNodeMath',operation='SUBTRACT',i={0:h.n('ShaderNodeMath',operation='MULTIPLY',i={0:(se,0),1:85.}),1:h.n('ShaderNodeMath',operation='MULTIPLY',i={0:ab,1:16.})}); vein=h.n('ShaderNodeMath',operation='SINE',i={0:ph}); vm=h.n('ShaderNodeMapRange',i={0:vein,1:.6,2:1.,3:0.,4:.35}); rib=h.n('ShaderNodeMapRange',i={0:ab,1:.0,2:.10,3:.8,4:0.}); vv=h.n('ShaderNodeMath',operation='MAXIMUM',i={0:vm,1:rib})
    nz=h.n('ShaderNodeTexNoise',i={'Scale':5.,'Detail':3.}); f=h.n('ShaderNodeMath',operation='MULTIPLY_ADD',i={0:nz,1:.7,2:h.n('ShaderNodeMath',operation='MULTIPLY',i={0:(oi,'Random'),1:.5})}); mx=h.n('ShaderNodeMix',data_type='RGBA'); mx.inputs[6].default_value=(*c1,1); mx.inputs[7].default_value=(*c2,1); h.link(f,0,mx,0); m2=h.n('ShaderNodeMix',data_type='RGBA'); h.link(vv,0,m2,0); h.link(mx,2,m2,6); m2.inputs[7].default_value=(c2[0]*1.7+.02,c2[1]*1.5+.02,c2[2]*1.4,1); h.link(m2,2,b,'Base Color'); bu=h.n('ShaderNodeBump',i={'Height':vv,'Strength':.35,'Distance':.004}); h.link(bu,0,b,'Normal')
    if trans: tr=h.n('ShaderNodeBsdfTranslucent'); sc=h.n('ShaderNodeVectorMath',operation='MULTIPLY',i={0:(m2,2),1:(1.6,1.9,.7)}); h.link(sc,0,tr,'Color'); ms=h.n('ShaderNodeMixShader',i={0:trans,1:b,2:tr}); o=next(x for x in m.node_tree.nodes if x.type=='OUTPUT_MATERIAL'); h.link(ms,0,o,0)
    return m
def barkmat():
    m,h,b=mat('bark',Roughness=.85); tc=h.n('ShaderNodeTexCoord'); mp=h.n('ShaderNodeMapping',i={0:(tc,'Object'),'Scale':(5.,5.,1.1)}); n1=h.n('ShaderNodeTexNoise',i={'Vector':mp,'Scale':2.2,'Detail':7.,'Roughness':.65}); n2=h.n('ShaderNodeTexNoise',i={'Vector':(tc,'Object'),'Scale':1.3,'Detail':4.}); cr=h.n('ShaderNodeValToRGB',i={0:n1}); e=cr.color_ramp.elements; e[0].position=.3; e[0].color=(.025,.018,.012,1); e[1].position=.72; e[1].color=(.19,.14,.095,1)
    ms=h.n('ShaderNodeMapRange',i={0:n2,1:.5,2:.66}); mx=h.n('ShaderNodeMix',data_type='RGBA'); h.link(ms,0,mx,0); h.link(cr,0,mx,6); mx.inputs[7].default_value=(.045,.085,.018,1); h.link(mx,2,b,'Base Color'); bu=h.n('ShaderNodeBump',i={'Height':n1,'Strength':.9,'Distance':.05}); h.link(bu,0,b,'Normal'); return m
def groundmat():
    m,h,b=mat('ground',Roughness=.95); n1=h.n('ShaderNodeTexNoise',i={'Scale':1.1,'Detail':8.,'Roughness':.62}); tc=h.n('ShaderNodeTexCoord'); h.link(tc,'Object',n1,'Vector'); cr=h.n('ShaderNodeValToRGB',i={0:n1}); e=cr.color_ramp.elements; e[0].position=.32; e[0].color=(.030,.020,.012,1); e[1].position=.70; e[1].color=(.115,.078,.042,1); x=e.new(.60) if hasattr(e,'new') else None
    if x: x.color=(.055,.060,.020,1)
    h.link(cr,0,b,'Base Color'); n2=h.n('ShaderNodeTexNoise',i={'Scale':14.,'Detail':6.,'Vector':(tc,'Object')}); bu=h.n('ShaderNodeBump',i={'Height':n2,'Strength':.7,'Distance':.04}); h.link(bu,0,b,'Normal'); return m
class Jungle:
    def __init__(s,seed=3,x=(-12,12),path=1.9,width=9.,nplants=230,ntree=26,clear=(),litter=True,canopy=26,ground=True,vines=14,treeclear=None,wall=150,ends=True,lane=None):
        """corridor along x with open |y|<path; clear=[(x,y,r)] extra openings"""
        r=np.random.default_rng(seed); s.col=bpy.data.collections.new('jungle'); bpy.context.scene.collection.children.link(s.col)
        s.lm=[leafmat('lf1',(.018,.060,.010),(.060,.150,.022)),leafmat('lf2',(.012,.045,.016),(.035,.105,.030)),leafmat('lf3',(.040,.080,.010),(.110,.170,.022))]; s.bark=barkmat(); lit=leafmat('lit',(.070,.034,.012),(.190,.105,.032),0.,.7)
        def var(kind,n,ms):
            out=[]
            for i in range(n): v,f,ts=plant(kind,r); o=mesh_obj(f'{kind}{i}',v,f,ms[i%len(ms)],col=s.col); a=o.data.attributes.new('ts','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.c_[ts,np.zeros(len(ts))].astype(F).ravel()); bpy.data.objects.remove(o); out.append(bpy.data.meshes[f'{kind}{i}'] if f'{kind}{i}' in bpy.data.meshes else None)
            return out
        K=dict(broad=var('broad',4,s.lm),monst=var('monst',3,s.lm[1:]),fern=var('fern',3,[s.lm[2],s.lm[0]]),palm=var('palm',2,s.lm),grass=var('grass',3,[s.lm[2]]),canopy=var('canopy',3,s.lm))
        s.K=K
        s.inst=lambda me,p,yaw=0.,sc=1.,tilt=0.: s._i(me,p,yaw,sc,tilt)
        def ok(px,py,m=0.): return not(lane and lane[0]<py<lane[1]) and all((px-c[0])**2+(py-c[1])**2>(c[2]+m)**2 for c in clear)
        for i in range(nplants):
            for _ in range(20):
                px=r.uniform(*x); sd=r.choice([-1,1]); py=sd*(path+abs(r.normal(0,1))*width*.42+.1)
                if ok(px,py): break
            else: continue
            d=abs(py)-path; k=r.choice(['broad','monst','fern','palm','grass'],p=[.27,.17,.27,.12,.17] if d>.7 else [.18,.07,.36,.0,.39]); me=K[k][r.integers(len(K[k]))]; s._i(me,(px,py,s.h(px,py,path)-.03),r.uniform(0,6.28),r.uniform(.7,1.25)*(1. if d>.6 else .75),r.uniform(-.12,.12))
        tm=[]
        for i in range(4):
            R=r.uniform(.28,.55); nb=r.integers(4,7); ph0=r.uniform(0,6.28); Z=np.r_[np.linspace(-.2,2,14),np.linspace(2.4,14,14)]; vv=[];ff=[];sg=28
            for z in Z:
                bx,by=.12*math.sin(z*.5+i),.10*math.cos(z*.43+2*i)
                for k in range(sg): a=2*math.pi*k/sg; rr=R*(1-.022*max(z,0))*(1+1.5*math.exp(-max(z,0)/.55)*max(0,math.cos(nb*a+ph0))**3+.05*math.sin(7*a+z*3)+.04*math.sin(3*a-z*2)); vv.append((bx+rr*math.cos(a),by+rr*math.sin(a),z))
            for q in range(len(Z)-1):
                for k in range(sg): ff.append((q*sg+k,q*sg+(k+1)%sg,(q+1)*sg+(k+1)%sg,(q+1)*sg+k))
            o=mesh_obj(f'trunk{i}',vv,np.array(ff),s.bark); tm.append(o.data); bpy.data.objects.remove(o)
        s.tm=tm
        for i in range(ntree):
            for _ in range(30):
                px=r.uniform(x[0]-3,x[1]+3); py=r.choice([-1,1])*(path+1.0+abs(r.normal(0,1))*width*.7)
                if ok(px,py,1.) and (treeclear is None or treeclear(px,py)): break
            else: continue
            s._i(tm[r.integers(4)],(px,py,0),r.uniform(0,6.28),r.uniform(.7,1.5))
        for i in range(vines):
            px,py=r.uniform(*x),r.choice([-1,1])*r.uniform(path+.3,path+4); 
            if not ok(px,py): continue
            q=[V(px+math.sin(t*3+i)*.25+t*r.uniform(-.2,.2),py+math.cos(t*2+i)*.2,7-t*r.uniform(.95,1.05)*6.2) for t in np.linspace(0,1,16)]; v,f=tube(q,r.uniform(.012,.03),6); mesh_obj('vine',v,f,s.bark,col=s.col)
        for i in range(canopy): s._i(K['canopy'][r.integers(3)],(r.uniform(*x),r.uniform(-7,7),r.uniform(6,8.5)),r.uniform(0,6.28),r.uniform(1.,1.9))
        for i in range(wall): sd=r.choice([-1,1]) if not lane else (1 if lane[0]<0 else -1); s._i(K['canopy'][r.integers(3)],(r.uniform(x[0]-2,x[1]+2),sd*(path+r.uniform(3.2,8)),r.uniform(1.2,8.5)),r.uniform(0,6.28),r.uniform(1.1,2.2),r.uniform(-.4,.4))
        if ends:
            for e in(x[0]-3,x[1]+3):
                for i in range(46): s._i(K['canopy'][r.integers(3)],(e+r.normal(0,1.2),r.uniform(-7,7),r.uniform(.5,8)),r.uniform(0,6.28),r.uniform(1.3,2.4),r.uniform(-.4,.4))
                for i in range(22): k=r.choice(['broad','palm','fern']); s._i(K[k][r.integers(len(K[k]))],(e+r.normal(0,1.3),r.uniform(-5,5),0),r.uniform(0,6.28),r.uniform(1.,1.6))
        if ground:
            gx=np.arange(x[0]-14,x[1]+14.01,.22); gy=np.arange(-20,20.01,.22); X,Y=np.meshgrid(gx,gy,indexing='ij'); Z=s.h(X,Y,path); a,b=X.shape; idx=np.arange(a*b).reshape(a,b); f=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4); s.ground=mesh_obj('ground',np.stack([X,Y,Z],-1).reshape(-1,3),f,groundmat(),col=s.col)
            if litter:
                L=var('litter',3,[lit])
                for px in np.arange(x[0],x[1],1.8):
                    for py in np.arange(-5.4,5.5,1.8): s._i(L[r.integers(3)],(px,py,s.h(px,py,path)),r.integers(4)*math.pi/2+r.uniform(-.2,.2),1.)
    def _i(s,me,p,yaw=0.,sc=1.,tilt=0.):
        o=bpy.data.objects.new('i',me); s.col.objects.link(o); set_xf(o,rz(yaw)@ry(tilt),np.array(p,float),sc); return o
    @staticmethod
    def h(x,y,path):
        a=np.clip((np.abs(y)-path*.8)/3.,0,1); return a*(.16*np.sin(x*.9+1)*np.cos(y*.7)+.10*np.sin(x*2.3+y*1.7)+.22*a)+.008*np.sin(x*3.1)*np.cos(y*2.7)
def fog(col=(.30,.42,.38),dens=.045,start=2.,maxf=.96):
    """camera-distance haze in every material: noise free aerial perspective"""
    for m in bpy.data.materials:
        if not m.use_nodes or m.get('nofog'): continue
        t=m.node_tree; o=next((x for x in t.nodes if x.type=='OUTPUT_MATERIAL'),None)
        if o is None or not o.inputs[0].links or m.get('fogged'): continue
        h=N(m); src=o.inputs[0].links[0].from_socket; cd=h.n('ShaderNodeCameraData'); lp=h.n('ShaderNodeLightPath'); d=h.n('ShaderNodeMath',operation='SUBTRACT',i={0:(cd,2),1:start}); d=h.n('ShaderNodeMath',operation='MAXIMUM',i={0:d,1:0.}); e=h.n('ShaderNodeMath',operation='MULTIPLY',i={0:d,1:-dens}); e=h.n('ShaderNodeMath',operation='EXPONENT',i={0:e}); f=h.n('ShaderNodeMath',operation='SUBTRACT',i={0:1.,1:e}); f=h.n('ShaderNodeMath',operation='MINIMUM',i={0:f,1:maxf}); f=h.n('ShaderNodeMath',operation='MULTIPLY',i={0:f,1:(lp,0)}); em=h.n('ShaderNodeEmission',i={'Color':(*col,1)}); mx=h.n('ShaderNodeMixShader'); t.links.new(f.outputs[0],mx.inputs[0]); t.links.new(src,mx.inputs[1]); t.links.new(em.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs[0]); m['fogged']=1
def sun(rot,power,col=(1,.93,.8),ang=.02): l=bpy.data.lights.new('sun','SUN'); l.energy=power; l.color=col; l.angle=ang; o=link(bpy.data.objects.new('sun',l)); look(o,np.array(rot,float),V(0,0,0)); return o
def shafts(ps,col=(1,.95,.75),st=.10,d=V(.25,.35,-1)):
    m=bpy.data.materials.new('shaft'); m.use_nodes=True; m.node_tree.nodes.clear(); m['nofog']=1; h=N(m); a=h.n('ShaderNodeAttribute',attribute_name='sh'); e=h.n('ShaderNodeEmission',i={'Color':(*col,1),'Strength':h.n('ShaderNodeMath',operation='MULTIPLY',i={0:(a,2),1:st})}); t=h.n('ShaderNodeBsdfTransparent'); ad=h.n('ShaderNodeAddShader',i={0:e,1:t}); o=h.n('ShaderNodeOutputMaterial'); h.link(ad,0,o,0); d=unit(d); obs=[]
    for p,w,sd in ps:
        sd=unit(np.array(sd,float)); v=[];c=[]
        for i in range(9):
            for j in range(9): u=i/8*2-1; q=j/8; v.append(np.array(p)+d*(q*9)+sd*u*w*(1+.35*q)); c.append((1-u*u)**2*math.sin(math.pi*min(1,q*.9+.08))**.7)
        f=[(i*9+j,(i+1)*9+j,(i+1)*9+j+1,i*9+j+1) for i in range(8) for j in range(8)]; ob=mesh_obj('shaft',v,np.array(f),m); vfloat(ob,'sh',c); obs.append(ob)
        for k in('visible_shadow','visible_diffuse','visible_glossy','visible_transmission'): setattr(ob,k,False)
    return obs
def motes(n,box,size=.004,col=(1,.95,.7),st=3.,seed=1):
    r=np.random.default_rng(seed); m=emis('mote',col,st); m['nofog']=1; b0,b1=np.array(box[0]),np.array(box[1]); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1); base=bpy.context.object; me=base.data; me.materials.append(m); O=[]
    for i in range(n): o=bpy.data.objects.new('mt',me); link(o); o.visible_shadow=False; o.visible_diffuse=False; O.append((o,r.uniform(b0,b1),r.uniform(0,6.28,3),size*r.uniform(.5,1.4)))
    bpy.data.objects.remove(base)
    def up(t):
        for o,p,ph,s in O: o.location=p+V(.18*math.sin(t*.7+ph[0]),.18*math.sin(t*.6+ph[1]),.12*math.sin(t*.9+ph[2])); o.scale=(s,s,s)
    return up
def water(size=30.,scale=1.,col=(.010,.045,.038),z=0.,center=(0,0)):
    m,h,b=mat('water',Roughness=.06,Base_Color=(*col,1),Specular_IOR_Level=.7); tc=h.n('ShaderNodeTexCoord'); T=h.n('ShaderNodeValue'); n1=h.n('ShaderNodeTexNoise',noise_dimensions='4D',i={'Vector':(tc,'Object'),'Scale':1.6*scale,'Detail':4.,'Distortion':.6,'W':T}); n2=h.n('ShaderNodeTexNoise',noise_dimensions='4D',i={'Vector':(tc,'Object'),'Scale':7.*scale,'Detail':3.,'W':T}); b1=h.n('ShaderNodeBump',i={'Height':n1,'Strength':.55,'Distance':.12}); b2=h.n('ShaderNodeBump',i={'Height':n2,'Strength':.25,'Distance':.02,'Normal':b1}); h.link(b2,0,b,'Normal')
    n=150; g=np.linspace(-size/2,size/2,n); X,Y=np.meshgrid(g+center[0],g+center[1],indexing='ij'); idx=np.arange(n*n).reshape(n,n); f=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4); P=np.stack([X,Y,X*0+z],-1).reshape(-1,3); o=mesh_obj('water',P,f,m)
    def up(t,src=()):
        T.outputs[0].default_value=t*.7; Z=z+.012*np.sin(X*2.1+t*2.2)*np.cos(Y*1.7+t*1.7)
        for (x,y,a,r0) in src: d=np.hypot(X-x,Y-y); Z=Z+a*np.exp(-(d/r0)**2*.5)*np.cos(d*9-t*11)
        Q=P.copy(); Q[:,2]=Z.ravel(); o.data.vertices.foreach_set('co',Q.astype(F).ravel()); o.data.update()
    return o,up
def spray(n,seed=0,size=.02):
    """ballistic droplets; call up(t since burst)"""
    r=np.random.default_rng(seed); m,h,b=mat('drop',Base_Color=(.42,.60,.62,1),Roughness=.05,Specular_IOR_Level=1.,Alpha=.75); m['nofog']=1; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); base=bpy.context.object; me=base.data; me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); me.materials.append(m); O=[]
    for i in range(n): o=link(bpy.data.objects.new('dr',me)); O.append((o,r.uniform(0,6.28),r.uniform(.4,2.6),r.uniform(1.2,5.2),size*r.lognormal(-.4,.6),r.uniform(0,.12)))
    bpy.data.objects.remove(base)
    def up(t,c=(0,0,0),z0=0.,rate=None,dirv=V(0,0,0),amp=1.):
        for o,a,vr,vz,s,dl in O:
            q=t-dl if rate is None else ((t+dl*9)%rate); on=q>0; vr_=vr*amp; vz_=vz*amp; z=c[2]+vz_*q-4.9*q*q
            o.hide_render=bool(not(on and z>z0-.02)); 
            if on: vv=V(math.cos(a)*vr_+dirv[0],math.sin(a)*vr_+dirv[1],vz_-9.8*q); set_xf(o,align(V(0,0,1),vv)@np.diag([1,1,1+min(np.linalg.norm(vv)*.35,2.)]),V(c[0]+vv[0]*q,c[1]+vv[1]*q,z),s)
    return up
