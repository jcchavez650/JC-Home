import bpy, numpy as np, math
F=np.float32
def V(*a): return np.array(a,float)
def rx(a): c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a): c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def unit(v): return v/max(np.linalg.norm(v),1e-9)
def align(a,b):
    a,b=unit(a),unit(b); v=np.cross(a,b); c=a@b
    if c<-.99999: return rx(math.pi)
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def ss(a,b,t): t=np.clip((t-a)/(b-a),0,1); return t*t*(3-2*t)
def lerp(a,b,t): return a+(b-a)*t
def two_bone(S,T,l1,l2,pole):
    """joint position between S and T, bending toward pole"""
    d=T-S; L=np.linalg.norm(d); Lm=(l1+l2)*.998; 
    if L>Lm: T=S+d/L*Lm; L=Lm; d=T-S
    L=max(L,abs(l1-l2)*1.02+1e-4); u=unit(d); a=(l1*l1-l2*l2+L*L)/(2*L); h=math.sqrt(max(l1*l1-a*a,0)); p=pole-u*(pole@u); return S+u*a+unit(p)*h, T
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.preferences.addon_enable(module='cycles')
    return bpy.context.scene
def link(o,col=None): (col or bpy.context.scene.collection).objects.link(o); return o
def mesh_obj(name,v,f,mat=None,smooth=True,col=None):
    me=bpy.data.meshes.new(name); v=np.asarray(v,F); f=np.asarray(f)
    if f.ndim==2 and len(f):
        k=f.shape[1]; me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel().astype(np.int32)); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype=np.int32)); me.update(calc_edges=True)
    else: me.from_pydata([tuple(x) for x in v],[],[tuple(x) for x in f]); me.update()
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    if mat: me.materials.append(mat)
    return link(bpy.data.objects.new(name,me),col)
def vcol(o,name,c):
    a=o.data.attributes.new(name,'FLOAT_COLOR','POINT'); cc=np.ones((len(c),4),F); cc[:,:3]=c; a.data.foreach_set('color',cc.ravel())
def vfloat(o,name,x): a=o.data.attributes.new(name,'FLOAT','POINT'); a.data.foreach_set('value',np.asarray(x,F))
class N:
    """tiny node-tree helper"""
    def __init__(s,mat): s.t=mat.node_tree; s.m=mat
    def n(s,typ,**kw):
        x=s.t.nodes.new(typ); inp=kw.pop('i',{})
        for k,v in kw.items(): setattr(x,k,v)
        for k,v in inp.items():
            if isinstance(v,tuple) and len(v)==2 and hasattr(v[0],'outputs'): s.t.links.new(v[0].outputs[v[1]],x.inputs[k])
            elif hasattr(v,'outputs'): s.t.links.new(v.outputs[0],x.inputs[k])
            else: x.inputs[k].default_value=v
        return x
    def link(s,a,ao,b,bi): s.t.links.new(a.outputs[ao],b.inputs[bi])
def mat(name,**kw):
    m=bpy.data.materials.new(name); m.use_nodes=True; h=N(m); b=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)
    if b is None: m.node_tree.nodes.clear(); b=h.n('ShaderNodeBsdfPrincipled'); o=h.n('ShaderNodeOutputMaterial'); h.link(b,0,o,0)
    for k,v in kw.items(): b.inputs[k.replace('_',' ')].default_value=v
    return m,h,b
def emis(name,col,st=1.):
    m=bpy.data.materials.new(name); m.use_nodes=True; m.node_tree.nodes.clear(); h=N(m); e=h.n('ShaderNodeEmission',i={'Color':(*col,1),'Strength':st}); o=h.n('ShaderNodeOutputMaterial'); h.link(e,0,o,0); return m
def set_xf(o,R,t,s=1.):
    import mathutils
    M=np.eye(4); M[:3,:3]=R*s; M[:3,3]=t; M=mathutils.Matrix(M.tolist()); o.matrix_world=M
    if o.name in TRACK: TRACK[o.name].append(M); del TRACK[o.name][:-2]
TRACK={}
def track(*os):
    for o in os: o.rotation_mode='QUATERNION'; TRACK[o.name]=[]
def commit(f):
    '''key every tracked rigid object at f-1,f,f+1 so Cycles sees its real motion'''
    for n,h in TRACK.items():
        o=bpy.data.objects[n]
        if len(h)<2: continue
        a,b=h; la,qa,sa=a.decompose(); lb,qb,sb=b.decompose()
        if qa.dot(qb)<0: qa.negate()
        qn=qb@(qa.inverted()@qb); o.animation_data_clear()
        for fr,L,q in((f-1,la,qa),(f,lb,qb),(f+1,lb*2-la,qn)):
            if fr!=f and qb.dot(q)<0: q.negate()
            o.location=L; o.rotation_quaternion=q; o.scale=sb; o.keyframe_insert('location',frame=fr); o.keyframe_insert('rotation_quaternion',frame=fr)
        act=o.animation_data.action
        try: fcs=act.layers[0].strips[0].channelbags[0].fcurves
        except Exception: fcs=act.fcurves
        for fc in fcs:
            for k in fc.keyframe_points: k.interpolation='LINEAR'
def lathe(profile,seg=16,curve=None):
    """profile [(z,r)], optional curve fn z->(x offset)"""
    v=[];f=[]
    for z,r in profile:
        for k in range(seg): a=2*math.pi*k/seg; v.append((r*math.cos(a)+(curve(z) if curve else 0),r*math.sin(a),z))
    for i in range(len(profile)-1):
        for k in range(seg): f.append((i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k))
    return np.array(v,float),np.array(f)
def merge(parts):
    v=[];f=[];o=0
    for a,b in parts: v.append(a); f.append(np.asarray(b)+o); o+=len(a)
    return np.vstack(v),np.vstack(f)
def fang(L,r,bend,n=9,seg=12): return lathe([(-L*(i/(n-1)),r*(1-(i/(n-1))**1.9)*(1 if i<n-1 else 0)+.0002) for i in range(n)],seg,lambda z:bend*(z/L)**2)
HS=1.17
class Cat:
    def __init__(s,path,nfur=200000,fur_w=1.,xray=False):
        d=np.load(path); s.d={k:d[k] for k in d.files}; s.names=[str(x) for x in d['names']]; s.I={n:i for i,n in enumerate(s.names)}; s.par=d['par']; s.bh=d['bh'].astype(float); s.bt=d['bt'].astype(float); s.HJ=d['HJ'].astype(float)
        s.v0=d['v']; s.sn_v=s._snarl(d['v'],d['W'][:,s.I['head']]); s.snarl=0.; s.sp=s._sparse(d['W']); s.prev=None; s.objs=[]
        m,h,b=mat('catskin',Roughness=.62); a=h.n('ShaderNodeAttribute',attribute_name='col'); w=h.n('ShaderNodeAttribute',attribute_name='wet'); h.link(a,0,b,'Base Color')
        r=h.n('ShaderNodeMapRange',i={0:(w,'Fac'),3:.62,4:.22}); h.link(r,0,b,'Roughness'); bn=h.n('ShaderNodeTexNoise',i={'Scale':900.,'Detail':2.}); bu=h.n('ShaderNodeBump',i={'Height':bn,'Strength':.25,'Distance':.0006}); h.link(bu,0,b,'Normal')
        s.o=mesh_obj('cat',s.v0,d['f'],m); vcol(s.o,'col',d['col']); vfloat(s.o,'wet',np.maximum(np.maximum(d['nose'],d['insd']*1.),d['lip']*.6)); s.o.data.attributes.new('velocity','FLOAT_VECTOR','POINT'); s.objs.append(s.o); s.skinmat=m
        # fur
        n=min(nfur,len(d['rp'])); s.nf=n
        if n: s._fur(n,fur_w)
        # rigid parts
        T,h,b=mat('tooth',Base_Color=(.86,.78,.60,1),Roughness=.22,Subsurface_Weight=.1); s.toothm=T; H=s.HJ
        up=[];lo=[]; H0=H; H=V(0,0,0)
        for y in(1,-1):
            v,f=fang(.031,.0064,-.007); up.append((v+H+V(.198,.0265*y,-.016),f)); v,f=fang(.027,.0058,-.006); v=v*[1,1,-1]; lo.append((v+H+V(.203,.0195*y,-.0505),f[:,::-1]))
            for i,(x,yy,L) in enumerate([(.160,.030,.012),(.138,.033,.0145),(.116,.036,.010)]):
                v,f=fang(L,.0065,0,5,8); up.append((v*[1.15,.6,1]+H+V(x,yy*y,-.022),f)); v,f=fang(L*.9,.006,0,5,8); lo.append((v*[1.15,.6,-1]+H+V(x-.008,(yy-.007)*y,-.052),f[:,::-1]))
        for k in range(6):
            yy=(k-2.5)*.0058; v,f=fang(.0085,.0031,-.001,5,8); up.append((v+H+V(.2165-abs(yy)*.25,yy,-.0165),f)); v,f=fang(.007,.0027,0,5,8); lo.append((v*[1,1,-1]+H+V(.213-abs(yy)*.25,yy*.8,-.050),f[:,::-1]))
        s.rigid=[]; H=H0; sc_=lambda a:(a[0]*HS+H,a[1]); s.up=mesh_obj('tup',*sc_(merge(up)),T); s.lo=mesh_obj('tlo',*sc_(merge(lo)),T); s.rigid+=[(s.up,'head'),(s.lo,'jaw')]
        tm,h,b=mat('tongue',Base_Color=(.50,.10,.10,1),Roughness=.3,Subsurface_Weight=.2); bn=h.n('ShaderNodeTexNoise',i={'Scale':350.}); bu=h.n('ShaderNodeBump',i={'Height':bn,'Strength':.5,'Distance':.001}); h.link(bu,0,b,'Normal')
        u=np.linspace(0,1,18); v=[];f=[]
        for i,a in enumerate(u):
            for k in range(14):
                th=2*math.pi*k/14; wd=.0185*(1-.25*a)*math.sqrt(max(1-max(a-.72,0)**2/.0784,0.0004)); v.append((.075+.125*a,wd*math.cos(th),-.0445+.006*math.sin(th)*(1-.4*a)+.010*a*a-.004*(1-abs(math.cos(th)))*(math.sin(th)>0)))
        for i in range(17):
            for k in range(14): f.append((i*14+k,(i+1)*14+k,(i+1)*14+(k+1)%14,i*14+(k+1)%14))
        s.tong=mesh_obj('tong',np.array(v)*HS+H,np.array(f),tm); s.rigid.append((s.tong,'jaw'))
        # eyes
        em,h,b=mat('cateye',Roughness=.05,Coat_Weight=1.,Coat_Roughness=.01); tc=h.n('ShaderNodeTexCoord'); sep=h.n('ShaderNodeSeparateXYZ',i={0:(tc,'Object')}); 
        r2=h.n('ShaderNodeVectorMath',operation='LENGTH',i={0:h.n('ShaderNodeCombineXYZ',i={1:(sep,1),2:(sep,2)})}); s.pupil=h.n('ShaderNodeValue'); s.pupil.outputs[0].default_value=.22
        at=h.n('ShaderNodeMath',operation='ARCTAN2',i={0:(sep,1),1:(sep,2)}); fib=h.n('ShaderNodeTexNoise',i={'Scale':1.,'Detail':4.,'Vector':h.n('ShaderNodeCombineXYZ',i={0:h.n('ShaderNodeMath',operation='MULTIPLY',i={0:at,1:9.}),1:h.n('ShaderNodeMath',operation='MULTIPLY',i={0:(r2,1),1:2.2})})})
        ir=h.n('ShaderNodeValToRGB'); cr=ir.color_ramp; cr.elements[0].position=.3; cr.elements[0].color=(.62,.36,.045,1); cr.elements[1].position=.72; cr.elements[1].color=(.95,.75,.20,1); h.link(fib,0,ir,0)
        edge=h.n('ShaderNodeMapRange',i={0:(r2,1),1:.74,2:.90,3:1.,4:.02}); ed2=h.n('ShaderNodeMapRange',i={0:(r2,1),1:.22,2:.6,3:.55,4:1.}); c1=h.n('ShaderNodeVectorMath',operation='SCALE',i={0:ir,'Scale':h.n('ShaderNodeMath',operation='MULTIPLY',i={0:edge,1:ed2})})
        pu=h.n('ShaderNodeMath',operation='SMOOTH_MIN',i={0:1.,1:1.,2:.01}); pf=h.n('ShaderNodeMath',operation='SUBTRACT',i={0:(r2,1),1:s.pupil}); pm=h.n('ShaderNodeMath',operation='MULTIPLY',i={0:pf,1:30.},use_clamp=True); c2=h.n('ShaderNodeVectorMath',operation='SCALE',i={0:c1,'Scale':pm}); h.link(c2,0,b,'Base Color')
        s.shine=h.n('ShaderNodeValue'); s.shine.outputs[0].default_value=0.; h.link(c1,0,b,'Emission Color'); 
        glow=h.n('ShaderNodeMath',operation='ADD',i={0:s.shine,1:h.n('ShaderNodeMath',operation='MULTIPLY',i={0:pm,1:.10})}); h.link(glow,0,b,'Emission Strength'); s.eyem=em
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,radius=1); s0=bpy.context.object; me=s0.data; me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); me.materials.append(em); s.eyes=[s0]; o2=link(bpy.data.objects.new('eye2',me)); s.eyes.append(o2)
        # claws
        cm,_,_=mat('claw',Base_Color=(.75,.66,.5,1),Roughness=.25); s.claws=[]
        for sd,y in(('L',1),('R',-1)):
            pr=[]
            for dx,dy in[(0,-.036),(.016,-.0125),(.016,.0125),(0,.036)]:
                v,f=fang(.026,.0048,.0,8,8); z=v[:,2]/-.026; v=np.c_[v[:,0]*.9+.026*np.sin(z*1.3),v[:,1]*.6,v[:,0]*.3-.022*z**2]; pr.append((v+V(.372+dx+.024,.115*y+dy,.030),f))
            o=mesh_obj('claw'+sd,*merge(pr),cm); s.claws.append(o); s.rigid.append((o,'ftoe'+sd)); o.hide_render=True
        s.gaze=V(1,0,0); s.objs+=[s.up,s.lo,s.tong]+s.eyes+s.claws; track(s.up,s.lo,s.tong,*s.eyes,*s.claws)
    def _snarl(s,p,wh):
        L=(p-s.HJ)/HS; ay=np.abs(L[:,1]); sg=np.sign(L[:,1]); o=np.zeros_like(p)
        a=np.exp(-((L[:,0]-.185)/.042)**2-((ay-.034)/.020)**2)*np.clip((.022-L[:,2])/.035,0,1)*np.clip(wh*1.5-.25,0,1); o[:,2]+=.021*a; o[:,0]-=.008*a; o[:,1]+=.004*a*sg
        n=np.exp(-((L[:,0]-.205)/.03)**2-(L[:,1]/.03)**2-((L[:,2]-.022)/.02)**2)*np.clip(wh,0,1); o[:,2]+=.007*n; o[:,0]-=.006*n
        w=np.exp(-((L[:,0]-.172)/.026)**2-(L[:,1]/.034)**2)*np.clip((L[:,2]-.018)/.015,0,1); o[:,2]+=.0032*np.sin(L[:,0]*520)*w
        b=np.exp(-((L[:,0]-.140)/.03)**2-((ay-.036)/.022)**2-((L[:,2]-.058)/.016)**2); o[:,2]-=.0085*b; o[:,0]+=.004*b; o[:,1]-=.003*b*sg
        c=np.exp(-((L[:,0]-.13)/.03)**2-((ay-.05)/.022)**2-((L[:,2]-.006)/.014)**2); o[:,2]+=.006*c
        return o.astype(F)
    def _sparse(s,W,k=5):
        i=np.argsort(-W,1)[:,:k]; w=np.take_along_axis(W,i,1).astype(F); w/=w.sum(1,keepdims=True); return i,w
    def _fur(s,n,fw):
        d=s.d; s.frp=d['rp'][:n]; s.fsp=s._sparse(d['rw'][:n]); rn=d['rn'][:n]; ln=d['rl'][:n]*(1.); cb=d['rcomb'][:n]; H=s.HJ.astype(F)
        # whiskers
        rng=np.random.default_rng(5); wr=[];wd=[]
        for y in(1,-1):
            for r in range(4):
                for c in range(6): wr.append(H+HS*V(.176+.009*c+.003*r,y*(.050-.0030*c),-.002-.0085*r).astype(F)); wd.append(unit(V(-.35-.1*rng.random(),y*1.,(.14-.14*r)+.1*rng.random()))*rng.uniform(.065,.10))
            for c in range(3): wr.append(H+HS*V(.135+.006*c,y*.040,.066).astype(F)); wd.append(unit(V(.1,y*.8,.9))*rng.uniform(.04,.06))
        wr=np.array(wr,F); wd=np.array(wd,F); nw=len(wr); hb=np.zeros((nw,5),int); hb[:]=s.I['head']; ww=np.zeros((nw,5),F); ww[:,0]=1
        u=np.array([0,.35,.7,1.],F); P=np.empty((n+nw,4,3),F)
        for j,t in enumerate(u): P[:n,j]=s.frp+(rn*(t*.62-.30*t*t)[...,None] if 0 else rn*(t*.55-.27*t*t)+cb*(t*.62+.22*t*t))*ln[:,None]
        for j,t in enumerate(u): P[n:,j]=wr+wd*t+V(-.008,0,-.012)*t*t
        s.fP=P-np.concatenate([s.frp,wr])[:,None]; s.froot=np.concatenate([s.frp,wr]); s.sn_f=np.vstack([s._snarl(s.frp,d['rw'][:n][:,s.I['head']]),s._snarl(wr,np.ones(len(wr)))]); s.fsp=(np.vstack([s.fsp[0],hb]),np.vstack([s.fsp[1],ww])); N0=n+nw
        cu=bpy.data.hair_curves.new('fur'); cu.add_curves([4]*N0); s.fur=link(bpy.data.objects.new('fur',cu)); cu.attributes.new('velocity','FLOAT_VECTOR','POINT')
        rad=np.empty((N0,4),F); rad[:n]=np.array([1,.85,.5,.08],F)*(.00042*fw*(420000/n)**.5*np.clip(ln/.012,.55,1.15))[:,None]; rad[n:]=np.array([1,.8,.5,.1],F)*.00045
        if 'radius' not in cu.attributes: cu.attributes.new('radius','FLOAT','POINT')
        cu.attributes['radius'].data.foreach_set('value',rad.ravel()); c=np.ones((N0,4),F); c[:n,:3]=d['rc'][:n]*rng.uniform(.8,1.2,(n,1)); c[n:,:3]=(.85,.82,.75); cu.attributes.new('col','FLOAT_COLOR','CURVE').data.foreach_set('color',c.ravel())
        m,h,b=mat('fur',Roughness=.42,Specular_IOR_Level=.35,Sheen_Weight=.0); a=h.n('ShaderNodeAttribute',attribute_name='col'); hi=h.n('ShaderNodeHairInfo'); g=h.n('ShaderNodeMapRange',i={0:(hi,'Intercept'),3:.72,4:1.25}); sc=h.n('ShaderNodeVectorMath',operation='SCALE',i={0:a,'Scale':g}); h.link(sc,0,b,'Base Color'); cu.materials.append(m); s.objs.append(s.fur); s.furm=m; s.fprev=None
    # ---------- posing ----------
    def pose(s,pos=(0,0,0),yaw=0.,pitch=0.,roll=0.,spine=(0,0,0),spiney=(0,0,0),neck=0.,necky=0.,head=0.,heady=0.,headr=0.,jaw=0.,tail=None,taily=None,ears=0.,scap=(0,0),feet=None,scale=1.):
        """pos = pelvis height offset frame origin (ground point under body); feet: dict FL,FR,HL,HR -> (target ball pos in WORLD, paw pitch)  jaw: 0 closed..; pitch>0 = nose down"""
        n=len(s.names); G=np.zeros((n,3,3)); H=np.zeros((n,3)); I=s.I; loc={}
        J0=.20; loc.update(sp1=rz(spiney[0])@ry(spine[0]),sp2=rz(spiney[1])@ry(spine[1]),chest=rz(spiney[2])@ry(spine[2]),neck=rz(necky)@ry(neck),head=rz(heady)@ry(head)@rx(headr),jaw=ry(jaw-J0),earL=ry(-ears)@rz(ears*.8),earR=ry(-ears)@rz(-ears*.8),scapL=ry(scap[0]),scapR=ry(scap[1]))
        for i in range(6): loc[f'tail{i}']=rz(taily[i] if taily is not None else 0)@ry(tail[i] if tail is not None else 0)
        A=rz(yaw)@rx(roll)@ry(pitch); piv=V(-.02,0,.55)
        for i in range(n):
            p=s.par[i]; R=loc.get(s.names[i],np.eye(3))
            if p<0: G[i]=A@R; H[i]=np.array(pos)+rz(yaw)@(piv*V(1,1,1))+A@(s.bh[i]-piv)
            else: G[i]=G[p]@R; H[i]=H[p]+G[p]@(s.bh[i]-s.bh[p])
        fwd=lambda b:G[I[b]]@V(1,0,0)
        def setb(b,frm,to,baseR): i=I[b]; r0=baseR@(s.bt[i]-s.bh[i]); G[i]=align(r0,to-frm)@baseR; H[i]=frm
        L=lambda b:np.linalg.norm(s.bt[I[b]]-s.bh[I[b]])
        if feet:
            for sd in 'LR':
                if 'F'+sd in feet:
                    ft=feet['F'+sd]; tgt,pp=ft[:2]; tgt=np.array(tgt,float); cr=G[I['chest']]; Yaw=ft[2] if len(ft)>2 else rz(math.atan2(cr[1,0],cr[0,0])); pr=Yaw@ry(pp); up=s.bh[I['fpaw'+sd]]-s.bh[I['ftoe'+sd]]; W=tgt+pr@up; i=I['uarm'+sd]; S=H[i]; el,W=two_bone(S,W,L('uarm'+sd),L('farm'+sd),cr@V(-1,0,-.15)); setb('uarm'+sd,S,el,cr); setb('farm'+sd,el,W,cr); j=I['fpaw'+sd]; G[j]=pr; H[j]=W; k=I['ftoe'+sd]; H[k]=W-pr@up; G[k]=Yaw@ry(min(pp,0)*.6 if pp<0 else pp*.35)
                if 'H'+sd in feet:
                    ft=feet['H'+sd]; tgt,pp=ft[:2]; tgt=np.array(tgt,float); cr=G[I['pelvis']]; Yaw=ft[2] if len(ft)>2 else rz(math.atan2(cr[1,0],cr[0,0])); pr=Yaw@ry(pp); up=s.bh[I['meta'+sd]]-s.bh[I['htoe'+sd]]; W=tgt+pr@up; i=I['thigh'+sd]; S=H[i]; kn,W=two_bone(S,W,L('thigh'+sd),L('shin'+sd),cr@V(1,0,.1)); setb('thigh'+sd,S,kn,cr); setb('shin'+sd,kn,W,cr); j=I['meta'+sd]; G[j]=pr; H[j]=W; k=I['htoe'+sd]; H[k]=W-pr@up; G[k]=Yaw@ry(min(pp,0)*.5 if pp<0 else pp*.25)
        s.G,s.H=G,H; return s
    def skin(s,p,sp): 
        i,w=sp; T=(s.H-np.einsum('nij,nj->ni',s.G,s.bh)).astype(F); G=s.G.astype(F); M=(G[i]*w[:,:,None,None]).sum(1); t=(T[i]*w[:,:,None]).sum(1); return np.einsum('nij,nj->ni',M,p.astype(F))+t,M
    def apply(s,dt=None):
        v,_=s.skin(s.v0+s.sn_v*s.snarl,s.sp); me=s.o.data; vel=(v-s.prev)/dt if (dt and s.prev is not None) else np.zeros_like(v); s.prev=v; me.vertices.foreach_set('co',v.ravel()); me.attributes['velocity'].data.foreach_set('vector',vel.ravel()); me.update()
        if s.nf:
            r,M=s.skin(s.froot+s.sn_f*s.snarl,s.fsp); P=np.einsum('nij,nkj->nki',M,s.fP)+r[:,None]; P=P.astype(F); cu=s.fur.data; vel=(P-s.fprev)/dt if (dt and s.fprev is not None) else np.zeros_like(P); s.fprev=P; cu.attributes['position'].data.foreach_set('vector',P.ravel()); cu.attributes['velocity'].data.foreach_set('vector',vel.ravel()); cu.update_tag()
        for o,b in s.rigid: i=s.I[b]; set_xf(o,s.G[i],s.H[i]-s.G[i]@s.bh[i])
        i=s.I['head']
        for k,(o,e) in enumerate(zip(s.eyes,s.d['eye'])): y=1 if k==0 else -1; set_xf(o,s.G[i]@rz(-.02*y+s.gaze[1])@ry(-s.gaze[2]),s.H[i]+s.G[i]@(e-s.bh[i]),float(s.d['eyer'])*.995)
    def eyepos(s,k=0): i=s.I['head']; return s.H[i]+s.G[i]@(s.d['eye'][k]-s.bh[i])
    def headpt(s,x,y,z): i=s.I['head']; return s.H[i]+s.G[i]@(HS*V(x,y,z))
    def show(s,on=True):
        for o in s.objs: o.hide_render=not on
    def claw(s,on): 
        for o in s.claws: o.hide_render=not on
# neutral foot positions (toe-joint) in cat frame
REST={'FL':V(.335,.115,.045),'FR':V(.335,-.115,.045),'HL':V(-.525,.115,.05),'HR':V(-.525,-.115,.05)}
def place(p,pos,yaw): return np.array(pos,float)+rz(yaw)@p
def gait(kind,ph,stride,speed_dir=1.):
    """feet offsets (x,z,pitch) by phase; returns dict and body extras"""
    if kind=='walk': off={'HL':0,'FL':.25,'HR':.5,'FR':.75}; duty=.62; lift=.075
    elif kind=='trot': off={'HL':0,'FR':.02,'HR':.5,'FL':.52}; duty=.45; lift=.10
    else: off={'HL':.0,'HR':.10,'FR':.50,'FL':.62}; duty=.26; lift=.17
    out={}
    for k,o in off.items():
        p=(ph+o)%1; 
        if p<duty: u=p/duty; x=stride*duty*(.5-u); z=0.; pt=max(0,(u-.62)/.38)**1.5*.85
        else: u=(p-duty)/(1-duty); e=u*u*(3-2*u); x=stride*duty*(-.5+e); z=lift*math.sin(math.pi*u)**.9*(1.25 if k[0]=='F' else 1); pt=.85*(1-u)**1.0*1.35*(1 if u<.75 else (1-u)/.25)-.35*max(0,(u-.65)/.35)*(1 if u<.99 else 0)
        out[k]=(x,z,pt)
    return out
def setup_render(sc,w,h,spp,mb=False):
    sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.05; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.max_bounces=4; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=3; c.transparent_max_bounces=6; c.volume_bounces=0; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=3.; c.blur_glossy=1.
    try: c.denoising_quality='BALANCED'
    except: pass
    sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.resolution_percentage=100; sc.render.use_persistent_data=True; sc.render.use_motion_blur=mb; sc.render.motion_blur_shutter=.5; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.image_settings.file_format='PNG'; sc.render.fps=24; sc.cycles_curves.shape='RIBBONS'
def look(cam,eye,tgt,roll=0.):
    f=unit(np.array(tgt,float)-np.array(eye,float)); r=unit(np.cross(f,V(0,0,1))); u=np.cross(r,f); R=np.stack([r,u,-f],1)@rz(roll); set_xf(cam,R,np.array(eye,float))
def camera(sc,lens=35): c=bpy.data.cameras.new('cam'); c.lens=lens; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.clip_start=.01; o=link(bpy.data.objects.new('cam',c)); sc.camera=o; track(o); return o
def area(name,loc,tgt,size,power,col=(1,1,1)):
    l=bpy.data.lights.new(name,'AREA'); l.size=size; l.energy=power; l.color=col; o=link(bpy.data.objects.new(name,l)); look(o,loc,tgt); return o
def world(sc,col,st=1.): w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes.clear(); h=N(w); b=h.n('ShaderNodeBackground',i={'Color':(*col,1),'Strength':st}); o=h.n('ShaderNodeOutputWorld'); h.link(b,0,o,0); return w
class Human:
    def __init__(s,path='human.npz',shirtc=(.045,.15,.30),hair=True,only=None):
        d=np.load(path); s.d={k:d[k] for k in d.files}; d=s.d
        if only:
            for q,w in(('q','W'),('sq','sW')): k=sum(d[w][:,i] for i,n in enumerate(d['names']) if str(n).endswith(only[1]) and str(n).startswith(only[0])); d[q]=d[q][(k[d[q]]>.45).all(1)]
        s.names=[str(x) for x in d['names']]; s.I={n:i for i,n in enumerate(s.names)}; s.par=d['par']; s.bh=d['bh'].astype(float); s.bt=d['bt'].astype(float); s.ex={str(n):d['ex'][i] for i,n in enumerate(d['ex_names'])}; s.exa={str(n):d['ex_all'][i] for i,n in enumerate(d['ex_names'])}; s.face={}; s.objs=[]; s.parts=[]
        m,h,b=mat('skin',Roughness=.46,Subsurface_Weight=.12,Subsurface_Scale=.012); b.inputs['Subsurface Radius'].default_value=(1,.35,.2); a=h.n('ShaderNodeAttribute',attribute_name='col'); nz=h.n('ShaderNodeTexNoise',i={'Scale':38.,'Detail':5.}); mr=h.n('ShaderNodeMapRange',i={0:nz,3:.84,4:1.14}); sc=h.n('ShaderNodeVectorMath',operation='SCALE',i={0:a,'Scale':mr}); h.link(sc,0,b,'Base Color'); n2=h.n('ShaderNodeTexNoise',i={'Scale':520.,'Detail':2.}); bu=h.n('ShaderNodeBump',i={'Height':n2,'Strength':.28,'Distance':.0008}); h.link(bu,0,b,'Normal'); s.skinm=m
        def cl(name,c,rough=.85,sc_=600.,wr=7.):
            m,h,b=mat(name,Roughness=rough); nz=h.n('ShaderNodeTexNoise',i={'Scale':14.,'Detail':5.}); cr=h.n('ShaderNodeMapRange',i={0:nz,3:.72,4:1.22}); v=h.n('ShaderNodeVectorMath',operation='SCALE',i={0:c,'Scale':cr}); h.link(v,0,b,'Base Color'); w=h.n('ShaderNodeTexNoise',i={'Scale':wr,'Detail':1.5,'Distortion':.5}); w2=h.n('ShaderNodeTexNoise',i={'Scale':sc_}); b1=h.n('ShaderNodeBump',i={'Height':w,'Strength':.45,'Distance':.03}); b2=h.n('ShaderNodeBump',i={'Height':w2,'Strength':.25,'Distance':.001,'Normal':b1}); h.link(b2,0,b,'Normal'); return m
        s._add('hbody',d['v'],d['q'],d['W'],m,sub=1,col=d['col']); s.parts[-1]['ex']=s.ex
        s._add('shirt',d['sv'],d['sq'],d['sW'],cl('shirt',shirtc),sub=1,mush=(14 if not only else 0)); s._add('pants',d['pv'],d['pq'],d['pW'],cl('pants',(.12,.095,.062),.9,500.,6.),sub=1,mush=(5 if not only else 0))
        bm,h,b=mat('boot',Roughness=.6); at=h.n('ShaderNodeAttribute',attribute_name='sole'); mx=h.n('ShaderNodeMix',data_type='RGBA'); mx.inputs[6].default_value=(.115,.055,.025,1); mx.inputs[7].default_value=(.02,.018,.016,1); h.link(at,2,mx,0); h.link(mx,2,b,'Base Color'); s._add('boots',d['bootv'],d['bootf'],d['bootW'],bm); vfloat(s.parts[-1]['o'],'sole',d['sole'].astype(F))
        tm,_,_=mat('hteeth',Base_Color=(.85,.82,.74,1),Roughness=.25); tgm,_,_=mat('htong',Base_Color=(.45,.11,.10,1),Roughness=.35)
        for k,bn,mm in(('ut','head',tm),('lt','jaw',tm),('tg','jaw',tgm)): 
            W=np.zeros((len(d[k+'v']),len(s.names)),F); W[:,s.I['head']]=1; s._add(k,d[k+'v'],d[k+'q'],W,mm,sub=1); s.parts[-1]['ex']={n:x[d[k+'i']] for n,x in s.exa.items()}
        # hair + brows
        if hair:
            nh=len(d['hr']); r=np.vstack([d['hr'],d['br']]); W=np.vstack([d['hw'],d['bw']]); dd=np.vstack([d['hd'],d['bd']]); L=np.r_[d['hl'],np.random.default_rng(3).uniform(.0042,.0070,len(d['br']))]; N_=len(r); P=np.empty((N_,4,3),F); u=np.array([0,.33,.67,1.]); cc=np.vstack([d['hr']*0+s.bh[s.I['head']]+[ .03,0,.08],d['br']*0]); on=r-cc; on/=np.linalg.norm(on,axis=1,keepdims=True); on[nh:]=0
            for j,t in enumerate(u): P[:,j]=dd*(L*t)[:,None]+on*(L*.12*math.sin(math.pi*min(t*.62,1)))[:,None]*1. - np.array([0,0,1])*(L*.18*t*t)[:,None]*(on[:,2:]<.75)
            s.hP=P; s.hr=r.astype(F); s.hsp=Cat._sparse(s,W); s.brd={n:np.einsum('nkc,nk->nc',s.exa[n][d['bt3']],d['bw3']).astype(F) for n in s.exa}; s.nh=nh
            cu=bpy.data.hair_curves.new('hhair'); cu.add_curves([4]*N_); s.hair=link(bpy.data.objects.new('hhair',cu)); cu.attributes.new('velocity','FLOAT_VECTOR','POINT'); rad=np.array([1,.95,.8,.2])*np.r_[np.full(nh,.00030),np.full(N_-nh,.000115)][:,None]
            if 'radius' not in cu.attributes: cu.attributes.new('radius','FLOAT','POINT')
            cu.attributes['radius'].data.foreach_set('value',rad.astype(F).ravel()); hm,h,b=mat('hhair',Base_Color=(.030,.016,.009,1),Roughness=.32,Specular_IOR_Level=.5); cu.materials.append(hm); s.objs.append(s.hair)
        # eyes
        em,h,b=mat('heye',Roughness=.05,Coat_Weight=1.,Coat_Roughness=.01); tc=h.n('ShaderNodeTexCoord'); sep=h.n('ShaderNodeSeparateXYZ',i={0:(tc,'Object')}); r2=h.n('ShaderNodeVectorMath',operation='LENGTH',i={0:h.n('ShaderNodeCombineXYZ',i={1:(sep,1),2:(sep,2)})}); cr=h.n('ShaderNodeValToRGB'); e=cr.color_ramp; e.interpolation='LINEAR'; e.elements[0].position=.0; e.elements[0].color=(.004,.004,.004,1); e.elements[1].position=1.; e.elements[1].color=(.78,.72,.68,1)
        for p_,c in((.17,(.004,.004,.004,1)),(.20,(.16,.075,.025,1)),(.40,(.26,.13,.045,1)),(.455,(.035,.018,.01,1)),(.50,(.80,.76,.72,1))): x=e.elements.new(p_); x.color=c
        h.link(r2,1,cr,0); h.link(cr,0,b,'Base Color'); bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,radius=1); o=bpy.context.object; me=o.data; me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); me.materials.append(em); s.eyes=[o,link(bpy.data.objects.new('he2',me))]; s.objs+=s.eyes; s.gaze=V(0,0); track(*s.eyes)
        s.lx=None
    def _add(s,name,v,f,W,m,sub=0,col=None,mush=0):
        f=np.asarray(f); o=mesh_obj(name,v,f,m); o.data.attributes.new('velocity','FLOAT_VECTOR','POINT')
        if col is not None: vcol(o,'col',col)
        if sub: md=o.modifiers.new('s','SUBSURF'); md.levels=0; md.render_levels=sub
        s.parts.append(dict(o=o,v=np.asarray(v,F),sp=Cat._sparse(s,W),ex=None,prev=None)); s.objs.append(o)
        if mush:                                       # delta-mush: smooth the skinned cloth, then add back the rest-pose detail
            from scipy.sparse import coo_matrix,diags
            q=np.asarray(f); e=np.vstack([q[:,[k,(k+1)%4]] for k in range(4)]); e=e[e[:,0]!=e[:,1]]; A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(v),)*2).tocsr(); A=((A+A.T)>0).astype(F); A=diags((1/np.maximum(np.asarray(A.sum(1)).ravel(),1)).astype(F))@A
            pt=s.parts[-1]; pt['A']=A; pt['it']=mush; pt['dl']=pt['v']-s._sm(pt['v'],A,mush)
    def _sm(s,p,A,k):
        for _ in range(k): p=.45*p+.55*(A@p)
        return p
    skin=Cat.skin
    def show(s,on=True):
        for o in s.objs: o.hide_render=not on
    def pose(s,pos=(0,0,0),yaw=0.,hip=0.,lean=0.,side=0.,twist=0.,bend=0.,sbend=0.,stw=0.,neck=0.,head=0.,heady=0.,headr=0.,arms=None,legs=None,curl=(.35,.35),hand=(0,0),shrug=0.,A=None):
        """pos ground point; hip: pelvis height offset; lean: forward pitch of pelvis; bend: spine flex; arms {L,R:(offset from shoulder in chest frame xyz, pole)}; legs {L,R:(ankle pos in body frame, foot pitch)}"""
        n=len(s.names); I=s.I; G=np.zeros((n,3,3)); H=np.zeros((n,3)); loc={}; Y=rz(yaw); A0=(Y@ry(lean)@rx(side)@rz(twist)) if A is None else A; s.Y=Y
        for b in('spine04','spine03','spine02','spine01'): loc[b]=rz(stw/4)@ry(bend/4)@rx(sbend/4)
        for b in('neck01','neck02','neck03'): loc[b]=ry(neck/3)@rz(heady*.12)
        loc['head']=rz(heady*.64)@ry(head)@rx(headr); ov={}
        for sd,y in(('L',1),('R',-1)): loc['clavicle.'+sd]=rx(shrug*y*.35)
        hipc=(s.bh[I['upperleg01.L']]+s.bh[I['upperleg01.R']])/2; HP=np.array(pos,float)+Y@(hipc*V(0,0,1))+V(0,0,hip); s.HP=HP; s.hipc=hipc
        L=lambda a,b:np.linalg.norm(s.bh[I[b]]-s.bh[I[a]])
        for i in range(n):
            nm=s.names[i]; p=s.par[i]
            if p<0: G[i]=A0; H[i]=HP+A0@(s.bh[i]-hipc)
            else: G[i]=G[p]@loc.get(nm,np.eye(3)); H[i]=H[p]+G[p]@(s.bh[i]-s.bh[p])
            if nm in ov: G[i]=ov[nm]
            sd=nm[-1]; y=1 if sd=='L' else -1
            if nm[:-1]=='upperarm01.' and arms and sd in arms:
                off,pole=arms[sd][:2]; Gc=G[I['spine01']]; m=V(1,y,1); T=np.array(off[0],float) if isinstance(off,tuple) and len(off)==1 else H[i]+Gc@(np.array(off,float)*m); l1,l2=L('upperarm01.'+sd,'lowerarm01.'+sd),L('lowerarm01.'+sd,'wrist.'+sd); el,T=two_bone(H[i],T,l1,l2,Gc@(np.array(pole,float)*m)); r1=s.bh[I['lowerarm01.'+sd]]-s.bh[i]; r2=s.bh[I['wrist.'+sd]]-s.bh[I['lowerarm01.'+sd]]; G[i]=align(Gc@r1,el-H[i])@Gc; ov['lowerarm01.'+sd]=align(Gc@r2,T-el)@Gc
            if nm[:-1]=='wrist.': 
                k=0 if sd=='L' else 1; f2,f5=s.bh[I['finger2-1.'+sd]]-s.bh[i],s.bh[I['finger5-1.'+sd]]-s.bh[i]; pn=unit(np.cross(f2,f5))*(1 if sd=='L' else -1); s_ax=unit(np.cross(unit(f2+f5),pn)); hr=hand[k]; G[i]=G[p]@axis(s_ax,hr[0] if isinstance(hr,tuple) else hr)@axis(unit(f2+f5),(hr[1] if isinstance(hr,tuple) else 0)*y)
                c=curl[k]; ax=s_ax
                for q in range(2,6):
                    for j in range(1,4): loc[f'finger{q}-{j}.{sd}']=axis(ax,-c*(.9 if j==1 else 1.05))
                for j in(2,3): loc[f'finger1-{j}.{sd}']=axis(ax,-c*.55)
            if nm[:-1]=='upperleg01.' and legs and sd in legs:
                a,fp=legs[sd][:2]; m=V(1,y,1); T=np.array(a[0],float) if isinstance(a,tuple) and len(a)==1 else np.array(pos,float)+Y@(np.array(a,float)*m); kn,T=two_bone(H[i],T,L('upperleg01.'+sd,'lowerleg01.'+sd),L('lowerleg01.'+sd,'foot.'+sd),legs[sd][2] if len(legs[sd])>2 else (Y@V(1,.12*y,.0)+A0@V(.25,0,0))); r1=s.bh[I['lowerleg01.'+sd]]-s.bh[i]; r2=s.bh[I['foot.'+sd]]-s.bh[I['lowerleg01.'+sd]]; G[i]=align(A0@r1,kn-H[i])@A0; ov['lowerleg01.'+sd]=align(A0@r2,T-kn)@A0; ov['foot.'+sd]=Y@rz(.12*y)@ry(fp)
        s.G,s.H=G,H; return s
    def apply(s,dt=None):
        for p in s.parts:
            v=p['v']
            if p['ex'] is not None:
                for n,x in s.face.items(): v=v+p['ex'][n]*x
            v,M=s.skin(v,p['sp'])
            if 'A' in p: v=(s._sm(v,p['A'],p['it'])+np.einsum('nij,nj->ni',M,p['dl'])).astype(F)
            vel=(v-p['prev'])/dt if dt and p['prev'] is not None else np.zeros_like(v); p['prev']=v; me=p['o'].data; me.vertices.foreach_set('co',v.ravel()); me.attributes['velocity'].data.foreach_set('vector',vel.astype(F).ravel()); me.update()
        if hasattr(s,'hair'):
            r=s.hr.copy()
            for n,x in s.face.items(): r[s.nh:]+=s.brd[n]*x
            r,M=s.skin(r,s.hsp); P=(np.einsum('nij,nkj->nki',M,s.hP)+r[:,None]).astype(F); cu=s.hair.data; vel=(P-s.lx)/dt if dt and s.lx is not None else np.zeros_like(P); s.lx=P; cu.attributes['position'].data.foreach_set('vector',P.ravel()); cu.attributes['velocity'].data.foreach_set('vector',vel.astype(F).ravel()); cu.update_tag()
        i=s.I['head']
        for o,e in zip(s.eyes,s.d['eye']): set_xf(o,s.G[i]@rz(s.gaze[0])@ry(-s.gaze[1]),s.H[i]+s.G[i]@(e-s.bh[i]),float(s.d['eyer'])*.985)
    def headpt(s,x=0,y=0,z=0): i=s.I['head']; e=s.d['eye'].mean(0); return s.H[i]+s.G[i]@(e+V(x,y,z)-s.bh[i])
def axis(a,t): a=unit(a); K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); return np.eye(3)+math.sin(t)*K+(1-math.cos(t))*K@K
FEAR=dict(browInnerUp=.9,eyeWideLeft=.95,eyeWideRight=.95,jawOpen=.22,mouthStretchLeft=.45,mouthStretchRight=.45,browOuterUpLeft=.3,browOuterUpRight=.3)
SCREAM=dict(browInnerUp=.8,eyeWideLeft=1.,eyeWideRight=1.,jawOpen=.95,mouthStretchLeft=.5,mouthStretchRight=.5,mouthUpperUpLeft=.5,mouthUpperUpRight=.5,mouthLowerDownLeft=.4,mouthLowerDownRight=.4)
SHOUT=dict(browDownLeft=.95,browDownRight=.95,jawOpen=.85,mouthUpperUpLeft=.7,mouthUpperUpRight=.7,mouthLowerDownLeft=.6,mouthLowerDownRight=.6,noseSneerLeft=.8,noseSneerRight=.8)
FOCUS=dict(browDownLeft=.7,browDownRight=.7,mouthFrownLeft=.4,mouthFrownRight=.4,eyeWideLeft=.25,eyeWideRight=.25)
RELIEF=dict(browInnerUp=.4,mouthSmileLeft=.55,mouthSmileRight=.55,jawOpen=.10)
def hstand(w=.13,x=0.,fp=0.): return {'L':((x,w,.078),fp),'R':((x-.04,w,.078),fp)}
def arms_down(f=.08,o=.10,z=-.50): return {'L':((f,o,z),(-1,.35,0)),'R':((f,o,z),(-1,.35,0))}
def run_cycle(ph,st=1.):
    """returns legs, arms, hip bob, lean for a sprint"""
    legs={};arms={}
    for sd,o in(('L',0.),('R',.5)):
        p=(ph+o)%1
        if p<.36: u=p/.36; x=.42-.92*u; z=.078+.10*max(0,(u-.6)/.4)**1.5; fp=-.18*(1-u)*2*(u<.5)+1.0*max(0,(u-.5)/.5)
        else: u=(p-.36)/.64; x=-.50+.92*(u*u*(3-2*u)); z=.178+.44*math.sin(math.pi*min(1,u*1.12))**1.0*(1-u*.55); fp=1.0*(1-u)+.45*math.sin(math.pi*u)-.18*u; z=max(z*(1 if u<.8 else 1-(u-.8)/.2*.55),.078)
        legs[sd]=((x*st,.085,z),fp)
        a=math.cos(2*math.pi*(p-.05)); arms[sd]=((.10-.30*a,.02+.03*a,-.30+.16*(-a*.5+.5)*1.2+.02),(-1,.25,-.35))
    return legs,arms,.035*math.sin(4*math.pi*ph+.6)-.055,.30
