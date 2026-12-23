"""Procedural jaguar: SDF sculpt -> marching cubes -> bone weights -> coat -> fur. Rest pose: x forward, y left, z up (m)."""
import numpy as np, sys, time
from skimage.measure import marching_cubes
from scipy.spatial import cKDTree
F=np.float32
def V(*a): return np.array(a,dtype=F)
# ---------- skeleton (name: parent, head, tail) ----------
HS=1.17
HJ=V(.565,0,.725)                                   # head joint
B={}
def bone(n,p,h,t): B[n]=(p,V(*h),V(*t))
bone('pelvis',None,(-.48,0,.60),(-.30,0,.61)); bone('sp1','pelvis',(-.30,0,.61),(-.08,0,.60)); bone('sp2','sp1',(-.08,0,.60),(.14,0,.60))
bone('chest','sp2',(.14,0,.60),(.36,0,.62)); bone('neck','chest',(.36,0,.62),tuple(HJ)); bone('head','neck',tuple(HJ),(.80,0,.735)); bone('jaw','head',tuple(HJ+V(.062,0,-.03)),tuple(HJ+V(.2,0,-.075)))
TP=[(-.60,0,.60),(-.72,0,.52),(-.81,0,.41),(-.89,0,.30),(-.98,0,.21),(-1.08,0,.165),(-1.19,0,.16)]
for i in range(6): bone(f'tail{i}','pelvis' if i==0 else f'tail{i-1}',TP[i],TP[i+1])
for s,y in(('L',1),('R',-1)):
    bone('ear'+s,'head',tuple(HJ+V(.022,.052*y,.07)),tuple(HJ+V(.01,.078*y,.115)))
    bone('scap'+s,'chest',(.24,.075*y,.68),(.365,.115*y,.48)); bone('uarm'+s,'scap'+s,(.365,.115*y,.48),(.245,.125*y,.345))
    bone('farm'+s,'uarm'+s,(.245,.125*y,.345),(.29,.115*y,.105)); bone('fpaw'+s,'farm'+s,(.29,.115*y,.105),(.335,.115*y,.045)); bone('ftoe'+s,'fpaw'+s,(.335,.115*y,.045),(.41,.115*y,.03))
    bone('thigh'+s,'pelvis',(-.46,.095*y,.55),(-.335,.125*y,.35)); bone('shin'+s,'thigh'+s,(-.335,.125*y,.35),(-.575,.115*y,.185))
    bone('meta'+s,'shin'+s,(-.575,.115*y,.185),(-.525,.115*y,.05)); bone('htoe'+s,'meta'+s,(-.525,.115*y,.05),(-.44,.115*y,.03))
NAMES=list(B); BI={n:i for i,n in enumerate(NAMES)}
# ---------- primitives ----------
P=[]   # (kind, bone, k, params)
def cone(b,a,c,r1,r2,k=.03,sq=None): P.append(('cone',BI[b],k,(V(*a),V(*c),r1,r2,sq)))
def ell(b,c,r,k=.03,rot=None): P.append(('ell',BI[b],k,(V(*c),V(*r),rot)))
def hell(b,c,r,k=.03,rot=None): ell(b,c,tuple(x*HS for x in r),k*HS,rot)
def hcone(b,a,c,r1,r2,k=.03,sq=None): cone(b,a,c,r1*HS,r2*HS,k*HS,sq)
def roty(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]],F)
def rotz(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]],F)
def rotx(a): c,s=np.cos(a),np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]],F)
# torso
ell('chest',(.15,0,.495),(.27,.172,.198),.05); ell('sp2',(0,0,.495),(.27,.168,.180),.05); ell('sp1',(-.2,0,.50),(.25,.154,.158),.05)
ell('pelvis',(-.44,0,.545),(.18,.140,.142),.05); cone('sp1',(-.38,0,.62),(.0,0,.605),.062,.066,.06); cone('chest',(.0,0,.605),(.30,0,.625),.066,.075,.06)
ell('chest',(.33,0,.50),(.14,.140,.158),.05); cone('neck',(.33,0,.585),tuple(HJ+V(.01,0,-.005)),.148,.118,.05); cone('neck',(.36,0,.50),tuple(HJ+V(.02,0,-.06)),.115,.092,.05)
r=[.056,.041,.035,.032,.030,.029,.027]
for i in range(6): cone(f'tail{i}',TP[i],TP[i+1],r[i],r[i+1],.025)
for s,y in(('L',1),('R',-1)):
    cone('scap'+s,(.235,.078*y,.655),(.36,.108*y,.49),.070,.092,.045); cone('uarm'+s,(.355,.112*y,.485),(.25,.123*y,.355),.090,.066,.035)
    ell('uarm'+s,(.265,.118*y,.435),(.075,.045,.085),.04)       # triceps
    cone('farm'+s,(.250,.124*y,.345),(.288,.116*y,.12),.064,.043,.03); ell('farm'+s,(.268,.128*y,.30),(.053,.050,.080),.03)
    cone('fpaw'+s,(.288,.115*y,.108),(.33,.115*y,.052),.043,.045,.025); ell('fpaw'+s,(.325,.115*y,.042),(.056,.055,.038),.02)
    for j,(dx,dy) in enumerate([(0,-.036),(.016,-.0125),(.016,.0125),(0,.036)]): ell('ftoe'+s,(.372+dx,.115*y+dy,.030),(.032,.0165,.026),.009)
    cone('thigh'+s,(-.45,.085*y,.545),(-.345,.122*y,.365),.128,.080,.045); ell('thigh'+s,(-.48,.098*y,.47),(.085,.055,.12),.045,roty(.35))
    cone('shin'+s,(-.345,.123*y,.355),(-.565,.115*y,.195),.073,.036,.03); ell('shin'+s,(-.42,.120*y,.315),(.072,.042,.055),.03,roty(-.6))
    cone('meta'+s,(-.572,.115*y,.185),(-.53,.115*y,.06),.037,.038,.022); ell('meta'+s,(-.515,.115*y,.040),(.05,.045,.034),.02)
    for j,(dx,dy) in enumerate([(0,-.033),(.015,-.0115),(.015,.0115),(0,.033)]): ell('htoe'+s,(-.468+dx,.115*y+dy,.028),(.030,.0152,.024),.008)
# head (local -> world)
def h(x,y,z): return tuple(HJ+HS*V(x,y,z))
hell('head',h(.052,0,.030),(.100,.080,.072),.03); hell('head',h(.10,0,.052),(.06,.05,.040),.03)
hcone('head',h(.115,0,.052),h(.212,0,.020),.036,.0265,.022,(1,1.12,1)); hell('head',h(.185,0,-.004),(.050,.046,.036),.02)
hell('head',h(.2275,0,.0195),(.0165,.0235,.0120),.009); hell('head',h(.2310,0,.0105),(.0120,.0125,.0120),.008)
hell('jaw',h(.125,0,-.060),(.085,.037,.022),.018); hell('jaw',h(.197,0,-.053),(.025,.024,.0185),.012)
for y in(1,-1):
    hell('head',h(.078,.060*y,-.004),(.062,.038,.048),.025); hell('jaw',h(.055,.052*y,-.040),(.060,.032,.042),.025)
    hell('head',h(.128,.036*y,.055),(.030,.023,.0145),.012,rotz(-.30*y)); hell('head',h(.203,.0265*y,-.012),(.037,.0295,.0275),.010)
    hell('head',h(.13,.048*y,.010),(.042,.022,.022),.016)            # infraorbital cheek
    hell('jaw',h(.10,.032*y,-.056),(.075,.018,.022),.012)
    hell('ear'+('L' if y>0 else 'R'),h(.016,.068*y,.084),(.015,.033,.036),.012,rotx(-.52*y))
def sd_ell(p,c,r,rot):
    q=p-c
    if rot is not None: q=q@rot
    k0=np.sqrt(((q/r)**2).sum(-1)); k1=np.sqrt(((q/(r*r))**2).sum(-1)); return k0*(k0-1)/np.maximum(k1,1e-6)
def sd_cone(p,a,c,r1,r2,sq):
    q=p-a; d=c-a
    if sq is not None: s=V(*sq); q=q/s; d=d/s
    t=np.clip((q@d)/(d@d),0,1); return np.sqrt(((q-t[...,None]*d)**2).sum(-1))-(r1+(r2-r1)*t)
def smin(a,b,k): h_=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h_*h_*k*.25
EYE=[HJ+HS*V(.1455,.0445*y,.0325) for y in(1,-1)]; EYER=.0205*1.06
MC=HJ+HS*V(.092,0,-.032)                                # mouth corner (hinge line of the opening)
OPEN0=.20                                              # rest jaw opening
def prim_d(pr,p):
    kind,b,k,a=pr; return sd_cone(p,*a) if kind=='cone' else sd_ell(p,*a)
def sdf(p,want_w=False,head=False):
    d=None; W=np.zeros((len(p),len(NAMES)),F) if want_w else None
    for pr in P:
        di=prim_d(pr,p)
        if want_w: W[:,pr[1]]+=np.exp(-np.clip(di,-.05,1)/.016)
        d=di if d is None else smin(d,di,pr[2])
    if head:
        for y,e in zip((1,-1),EYE):                    # eyelid bulge + opening
            q=p-e; r_=np.sqrt((q**2).sum(-1)); d=smin(d,r_-(EYER+.0034),.008)
            tilt=.42*y; zz=q[:,2]-(-.0005)-(.0)*q[:,1]-q[:,1]*tilt*.9
            lens=np.sqrt((q[:,1]*np.cos(.25)-0)**2*.52+zz**2*2.75)-.0142
            cut=np.maximum(lens,-(q[:,0]*.80+q[:,1]*.60*y)); d=np.maximum(d,-np.maximum(cut,(.0)-(q[:,0]*.8+q[:,1]*.6*y)))
            d=np.maximum(d,-(r_-EYER))
            c=HJ+HS*V(.032,.071*y,.090); d=np.maximum(d,-np.maximum(sd_ell(p,c,HS*V(.017,.023,.026),rotx(-.52*y)),-(p[:,0]-(HJ[0]+HS*.015)))) # ear cup
            c=HJ+HS*V(.2470,.0105*y,.0165); s=sd_ell(p,c,HS*V(.007,.0058,.0044),rotx(.5*y)); d=-smin(-d,s,.003)      # nostril
        # mouth wedge
        q=p-MC; ang=np.arctan2(q[:,2],np.maximum(q[:,0],1e-5)); c_=-.02; rr=np.hypot(q[:,0],q[:,2])
        slit=np.maximum((np.abs(ang-(c_-OPEN0/2))-OPEN0/2)*rr,-q[:,0])
        cav=sd_ell(p,HJ+HS*V(.135,0,-.037),HS*V(.085,.028,.018),None)
        d=-smin(-d,slit,.004); d=-smin(-d,cav,.008)
        # philtrum
        d=d+.0022*np.exp(-(p[:,1]/.0022)**2)*np.exp(-((p[:,0]-(HJ[0]+HS*.236))/.02)**2)*(p[:,2]<HJ[2]+.004)
    return (d,W) if want_w else d
def eyelens(p,y,e):
    q=p-e; zz=q[:,2]+.0005-q[:,1]*.42*y*.9; return np.where(q[:,0]*.8+q[:,1]*.6*y>-.004,np.sqrt((q[:,1]*np.cos(.25))**2*.52+zz**2*2.75)-.0142,1.)
def nosemask(L):
    z=np.clip((L[:,2]-.0010)/.0265,0,1); hw=.0045+.0185*z**.75; d=np.maximum(np.abs(L[:,1])-hw,np.maximum(L[:,2]-(.0262-.10*np.abs(L[:,1])),(.0010-L[:,2]))); return np.where(L[:,0]>.2215,d,1.)
def grid_mesh(lo,hi,h_,head):
    ax=[np.arange(l,u+h_,h_,dtype=F) for l,u in zip(lo,hi)]; shp=[len(a) for a in ax]; vol=np.empty(shp,F)
    yy,zz=np.meshgrid(ax[1],ax[2],indexing='ij'); step=max(1,int(4e5/yy.size))
    for i in range(0,shp[0],step):
        xs=ax[0][i:i+step]; p=np.empty((len(xs),)+yy.shape+(3,),F); p[...,0]=xs[:,None,None]; p[...,1]=yy; p[...,2]=zz
        vol[i:i+step]=sdf(p.reshape(-1,3),head=head).reshape(p.shape[:3])
    v,f,n,_=marching_cubes(vol,0,spacing=(h_,)*3); return (v+np.array(lo)).astype(F),f[:,::-1].astype(np.int32)
def keep_big(v,f):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    e=np.vstack([f[:,:2],f[:,1:]]); _,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(v),)*2)); b=np.bincount(l).argmax(); m=l==b
    idx=-np.ones(len(v),int); idx[m]=np.arange(m.sum()); return v[m],idx[f[m[f].all(1)]]
def normals(v,head):
    e=.0012; g=np.stack([sdf(v+V(*(e*np.eye(3)[i])),head=head)-sdf(v-V(*(e*np.eye(3)[i])),head=head) for i in range(3)],-1); return g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9)
def noise3(p,f,seed=0):
    rng=np.random.default_rng(seed); o=0
    for i in range(5):
        k=rng.normal(size=3)*f*(1+.5*i); o=o+np.sin(p@k+rng.uniform(0,6.28))/(1+.4*i)
    return o/2.6
CX=.445+0  # head/body split plane x
def region(p):
    """0..1 masks"""
    L=(p-HJ)/HS; headm=np.clip((p[:,0]-(HJ[0]-.02))/.05,0,1)*(p[:,2]>.55); return L,headm
def coat(p,n,cent):
    """returns rgb linear albedo"""
    L,hm=region(p); z=p[:,2]
    gold=V(.52,.275,.085); dark=V(.40,.175,.042); cream=V(.72,.60,.42); blk=V(.012,.009,.007)
    down=np.clip((-n[:,2]+.10)/.65,0,1); inner=np.clip(-n[:,1]*np.sign(p[:,1])*1.6-.35,0,1)*(z<.46)*(np.abs(p[:,1])>.04)
    back=np.clip((n[:,2]-.25)/.7,0,1); c=gold*(1-back[:,None]*.55)+dark*back[:,None]*.55
    lowbody=np.clip((.44-z)/.10,0,1)*(np.abs(p[:,0]-.0)<.30)*np.clip((.115-np.abs(p[:,1]))/.05,0,1)
    w=np.clip(np.maximum.reduce([down*np.where(z<.12,.3,1),inner*.8,lowbody]),0,1)
    # face: white muzzle, chin, throat, above eyes, cheeks
    mz=np.clip(1.25*np.exp(-(((L[:,0]-.212)/.040)**2+((L[:,2]+.026)/.031)**2)),0,1); mz=np.maximum(mz,np.clip((-.043-L[:,2])/.015,0,1)*hm)
    ey=np.zeros(len(p),F)
    for e in EYE: ey=np.maximum(ey,.8*np.exp(-(((p[:,0]-e[0]+.004)/.017)**2+((p[:,2]-e[2]-.024)/.008)**2+((p[:,1]-e[1])/.016)**2)),.75*np.exp(-(((p[:,2]-e[2]+.026)/.009)**2+((p[:,1]-e[1])/.02)**2+((p[:,0]-e[0])/.03)**2))) if False else np.maximum(ey,np.maximum(.8*np.exp(-(((p[:,0]-e[0]+.004)/.017)**2+((p[:,2]-e[2]-.024)/.008)**2+((p[:,1]-e[1])/.016)**2)),.75*np.exp(-(((p[:,2]-e[2]+.026)/.009)**2+((p[:,1]-e[1])/.02)**2+((p[:,0]-e[0])/.03)**2))))
    w=np.maximum(np.maximum(w,mz),ey); w=w*w*(3-2*w); c=c*(1-w[:,None])+cream*w[:,None]
    mzw=np.clip(np.exp(-(((L[:,0]-.212)/.034)**2+((L[:,2]+.022)/.026)**2))*1.25,0,1)*hm; mzw=np.maximum(mzw,ey*.8)*w; c=c*(1-mzw[:,None])+V(.80,.72,.58)*mzw[:,None]; c=c*(1+.10*noise3(p,60,3)[:,None])
    # spots
    k=np.zeros(len(p),F); inn=np.zeros(len(p),F)
    C,S,T,N_=cent; tr=cKDTree(C); D,I=tr.query(p,k=3,workers=-1)
    for j in range(3):
        i=I[:,j]; q=p-C[i]; nn=N_[i]; ax=V(1,0,0)-nn*nn[:,:1]; ax/=np.maximum(np.linalg.norm(ax,axis=1,keepdims=True),1e-6); by=np.cross(nn,ax)
        a=(q*ax).sum(1)*.84; b=(q*by).sum(1); r_=np.hypot(a,b); th=np.arctan2(b,a); s=S[i]; ph=(i*2.399)%6.283
        R=s*(1+.13*np.sin(2*th+ph)+.10*np.sin(3*th+2.1*ph))
        ros=T[i]==1; wd=s*.23*(1+.35*np.sin(4*th+1.7*ph)); gaps=np.sin((4+i%3)*th+ph)*.5+.5
        ring=np.clip((wd*np.clip(gaps*2.3,.0,1)-np.abs(r_-R*.86))/(.0022),0,1)
        dots=np.zeros(len(p),F)
        for m in range(3):
            on=((i*7+m*5)%4)<2+(m==0); dx=s*.36*np.cos(ph+m*2.2)*(m>0); dy=s*.36*np.sin(ph+m*2.2)*(m>0); dots=np.maximum(dots,on*np.clip((s*.13-np.hypot(a-dx,b-dy))/.0022,0,1))
        solid=np.clip((R*.88-r_)/(.0025),0,1)
        k=np.maximum(k,np.where(ros,np.maximum(ring,dots),solid)); inn=np.maximum(inn,np.where(ros,np.clip((R*.8-r_)/.006,0,1),0))
    c=c*(1-inn[:,None]*.34*V(.7,1.,1.1))
    # tail bands / tip, ears back black w/ pale spot, lip + eye liner, tear marks
    tail=(p[:,0]<-.70); k=np.where(tail,np.maximum(k,np.clip((np.sin((p[:,0])*62)-.35)*3,0,1)*(p[:,0]<-.93)),k); k=np.maximum(k,np.clip((-1.165-p[:,0])/.01,0,1))
    earz=(L[:,2]>.080)&(np.abs(L[:,1])>.043+.25*np.clip(.098-L[:,2],0,1)); eb=earz&(n[:,0]<.15); k=np.where(eb,np.where(np.hypot(L[:,2]-.108,np.abs(L[:,1])-.074)<.013,.0,1),np.where(earz,k*.0,k))
    for y_,e in zip((1,-1),EYE):
        r_=np.linalg.norm(p-e,axis=1); le=eyelens(p,y_,e); k=np.maximum(k,np.clip((.0062-le)/.0022,0,1)*(r_<EYER*1.6))
        s=np.sign(e[1]); t=np.clip((p[:,0]-e[0])/.035,0,1); dl=np.hypot(np.abs(p[:,1])-(np.abs(e[1])-.016-.006*t),p[:,2]-(e[2]-.008-.022*t)); k=np.maximum(k,np.clip((.0042-dl)/.0015,0,1)*(p[:,0]>e[0]-.002)*(p[:,0]<e[0]+.034))
    q=p-MC; ang=np.arctan2(q[:,2],np.maximum(q[:,0],1e-5)); lip=(q[:,0]>-.004)*np.clip((.0075-np.abs(np.abs(ang+.02+OPEN0/2)-OPEN0/2)*np.hypot(q[:,0],q[:,2]))/.002,0,1)*hm; k=np.maximum(k,lip*.96)
    # whisker rows
    for r0 in range(3):
        zz=-.004-.0085*r0; m=(np.abs(L[:,1])>.02)&(L[:,0]>.175); k=np.maximum(k,m*np.clip((.0021-np.hypot(np.mod(L[:,0]+.004*r0,.013)-.0065,L[:,2]-zz))/.0008,0,1)*.9)
    c=c*(1-k[:,None])+blk*k[:,None]
    nd=nosemask(L); nose=nd<0; rim=np.clip((nd+.0030)/.0022,0,1)[:,None]; mot=np.clip(.5+.9*noise3(p,420,9),0,1)[:,None]; nc=V(.30,.115,.090)*(.62+.38*mot)*(1-rim)+V(.030,.016,.014)*rim; c=np.where(nose[:,None],nc,c); c=np.where(((nd>=0)&(nd<.0016))[:,None],V(.03,.018,.014),c)
    # mouth interior
    cv=np.abs(sd_ell(p,HJ+HS*V(.135,0,-.037),HS*V(.085,.028,.018),None)); wr_=np.abs(np.abs(ang+.02+OPEN0/2)-OPEN0/2)*np.hypot(q[:,0],q[:,2]); insd=hm.astype(bool)&(q[:,0]>-.03)&(np.abs(L[:,1])<.036)&(L[:,0]<.220)&(L[:,2]<.0)&(L[:,2]>-.068)&((cv<.0045)|((q[:,0]>0)&(wr_<.0045))); insd0=(q[:,0]>.0)&(np.abs(ang+.02+OPEN0/2)<OPEN0/2+.03)&(np.abs(n[:,2])>.0)&(np.abs(L[:,1])<.036)&(L[:,0]<.222)&(((q[:,2]>-.02)&(n[:,2]<-.3))|((n[:,2]>.3)&(q[:,2]<.0))); c=np.where(insd[:,None],V(.42,.09,.085)*(.25+.75*np.clip((L[:,0]-.09)/.07,0,1))[:,None],c)
    return np.clip(c,.004,1).astype(F),nose,insd,lip>.3
def centers(v,n):
    """poisson-disc rosette seeds over the surface with region dependent size"""
    rng=np.random.default_rng(7); o=rng.permutation(len(v)); C=[];S=[];T=[];N_=[]; L=(v-HJ)/HS
    x,y,z=v.T; hm=(x>HJ[0]-.0)&(z>.58); leg=(z<.40)&~((np.abs(x)<.2)); neck=(x>.36)&(z>.5)&~hm; tail=x<-.62
    size=np.full(len(v),.050); typ=np.ones(len(v),int); size[n[:,2]>.86]=.030; typ[n[:,2]>.90]=0; size[neck]=.034
    size[leg]=.0185; typ[leg]=0; size[(z<.14)]=.0095; low=(n[:,2]<-.45)&~hm; size[low]=.020; typ[low]=0; size[tail]=.019; typ[tail]=0
    size[hm]=.0078; typ[hm]=0; size[hm&(L[:,0]>.13)]=.0042; mid=(z<.47)&(z>.40)&(np.abs(x)>.25); size[mid]=.032
    cell={}
    g=.03
    def ok(p,s):
        c=tuple((p//g).astype(int)); R=3
        for i in range(-R,R+1):
            for j in range(-R,R+1):
                for k in range(-R,R+1):
                    for q,sq in cell.get((c[0]+i,c[1]+j,c[2]+k),()):
                        d=p-q
                        if d@d<((s+sq)*1.06)**2*.92: return False
        return True
    muz=hm&(L[:,0]>.165)|(hm&(L[:,2]<-.035))|((L[:,2]>.08)&hm)
    cand=o[~muz[o]][:26000]
    for i in cand:
        s=size[i]*rng.uniform(.85,1.12)
        if ok(v[i],s): C.append(v[i]);S.append(s);T.append(typ[i]);N_.append(n[i]); cell.setdefault(tuple((v[i]//g).astype(int)),[]).append((v[i],s))
    return np.array(C,F),np.array(S,F),np.array(T),np.array(N_,F)
def main(out):
    t=time.time()
    import concurrent.futures as cf
    with cf.ProcessPoolExecutor(3) as ex:
        a=ex.submit(grid_mesh,(-1.26,-.29,-.02),(.56,.29,.80),.0055,False); b=ex.submit(grid_mesh,(CX-.005,-.21,.525),(.90,.21,.905),.0024,True)
        (vb,fb),(vh,fh)=a.result(),b.result()
    vb,fb=keep_big(vb,fb); vh,fh=keep_big(vh,fh); print('meshed',len(vb),len(vh),time.time()-t)
    # drop cap faces at split plane
    t_=vb[fb]; fb=fb[~((t_[:,:,0]>CX+.006)&(t_[:,:,2]>.552)).all(1)]; t_=vh[fh]; fh=fh[~((t_[:,:,0]<CX-.004)|(t_[:,:,2]<.532)).all(1)]
    nb,nh=normals(vb,False),normals(vh,True)
    v=np.vstack([vb,vh]); n=np.vstack([nb,nh]).astype(F); f=np.vstack([fb,fh+len(vb)])
    d,W=sdf(v,True)
    # jaw/head split is by the mouth wedge, not by primitive proximity
    q=v-MC; ang=np.arctan2(q[:,2],np.maximum(q[:,0],1e-5)); mid=-.02-OPEN0/2; j,hd=BI['jaw'],BI['head']; tot=W[:,j]+W[:,hd]
    fr=np.clip((q[:,0]+.012)/.024,0,1); lower=np.where(q[:,0]>0,(ang<mid).astype(F),np.clip(.5-(q[:,2]+.012)/.05,0,1)); soft=np.clip(.5-(q[:,2]+.012)/.05,0,1)*np.clip((q[:,0]+.085)/.07,0,1); jw=lower*fr+soft*(1-fr)
    W[:,j]=tot*jw; W[:,hd]=tot*(1-jw)
    W/=np.maximum(W.sum(1,keepdims=True),1e-9); W[W<.02]=0; W/=W.sum(1,keepdims=True)
    cent=centers(v,n); col,nose,insd,lip=coat(v,n,cent); print('coat',len(cent[0]),time.time()-t)
    # ---------- fur roots ----------
    tri=v[f]; A=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)/2; fc=tri.mean(1); Lh=fc-HJ; hm=(fc[:,0]>HJ[0]-.03)&(fc[:,2]>.55)
    fn=n[f].mean(1); Lh_=Lh/HS; dens=np.where(hm,np.where((Lh_[:,0]>.085)&(Lh_[:,2]>-.04),6.5,3.4),1.0)*np.where(fc[:,2]<.13,1.5,1)
    q=fc-MC; ang=np.arctan2(q[:,2],np.maximum(q[:,0],1e-5)); bad=insd[f].any(1)|nose[f].any(1)|(hm&(q[:,0]>-.0)&(np.abs(ang+.02+OPEN0/2)<OPEN0/2+.012)&(np.hypot(q[:,0],q[:,2])<.24))
    for y_,e in zip((1,-1),EYE): bad|=(eyelens(fc,y_,e)<.0030)&(np.linalg.norm(fc-e,axis=1)<EYER*1.5)
    pr=A*dens*~bad; rng=np.random.default_rng(1); NF=420000; fi=rng.choice(len(f),NF,p=pr/pr.sum()); uv=rng.random((NF,2)); m=uv.sum(1)>1; uv[m]=1-uv[m]; w3=np.c_[1-uv.sum(1),uv].astype(F)
    rp=(tri[fi]*w3[:,:,None]).sum(1); rn=(n[f[fi]]*w3[:,:,None]).sum(1); rn/=np.linalg.norm(rn,axis=1,keepdims=True); rw=(W[f[fi]]*w3[:,:,None]).sum(1)
    rc,_,_,_=coat(rp,rn,cent); L=(rp-HJ)/HS; rh=(rp[:,0]>HJ[0]-.03)&(rp[:,2]>.55)
    ln=np.full(NF,.017,F); ln[rh]=.0085; ln[rh&(L[:,0]>.13)]=.0050; ln[rh&(L[:,0]>.19)]=.0042; ln[rp[:,2]<.35]=.011; ln[rp[:,2]<.10]=.0065; ln[(rn[:,2]<-.5)&~rh&(rp[:,2]>.3)]=.026; ln[(L[:,2]>.075)&rh]=.0065; ln[(rh)&(L[:,2]<-.04)&(L[:,0]<.10)]=.015
    for y_,e in zip((1,-1),EYE): ln=np.where(rh,np.minimum(ln,np.clip(.0016+.16*np.maximum(np.linalg.norm(rp-e,axis=1)-EYER-.002,0),.0016,.02)),ln)
    ln*=rng.uniform(.75,1.2,NF); comb=np.tile(V(-1,0,-.18),(NF,1)); comb[rp[:,2]<.38]=V(-.15,0,-1); comb[rh]=V(-1,0,.12)
    comb=comb-rn*(comb*rn).sum(1,keepdims=True); comb/=np.maximum(np.linalg.norm(comb,axis=1,keepdims=True),1e-6); comb=(comb+rng.normal(0,.16,(NF,3))).astype(F)
    np.savez(out,v=v,f=f,n=n,W=W,col=col,nose=nose,insd=insd,lip=lip,names=np.array(NAMES),par=np.array([-1 if B[x][0] is None else BI[B[x][0]] for x in NAMES]),bh=np.array([B[x][1] for x in NAMES]),bt=np.array([B[x][2] for x in NAMES]),
        rp=rp.astype(F),rn=rn.astype(F),rw=rw.astype(F),rc=rc,rl=ln,rcomb=comb,eye=np.array(EYE),eyer=EYER,HJ=HJ,MC=MC)
    print('done',time.time()-t,v.shape,f.shape)
if __name__=='__main__': main(sys.argv[1])
