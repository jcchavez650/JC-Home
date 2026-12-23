"""Explorer character from the CC0 MakeHuman base mesh. Output frame: x forward, y left, z up, metres, feet at z=0."""
import numpy as np, gzip, json, os, sys
from PIL import Image
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from skimage.measure import marching_cubes
F=np.float32; B='x_anny/anny/data/mpfb2/'; T=B+'targets/'
v=[];vt=[];faces=[];ftex=[];grp=[];g=None
for l in open(B+'3dobjs/base.obj'):
    if l[:2]=='v ': v.append([float(x) for x in l.split()[1:4]])
    elif l[:3]=='vt ': vt.append([float(x) for x in l.split()[1:3]])
    elif l[:2]=='g ': g=l[2:].strip()
    elif l[:2]=='f ':
        q=[x.split('/') for x in l.split()[1:]]; faces.append([int(x[0])-1 for x in q]); ftex.append([int(x[1])-1 if len(x)>1 and x[1] else 0 for x in q]); grp.append(g)
v=np.array(v); vt=np.array(vt); grp=np.array(grp); nv=len(v)
def tgt(p):
    d=np.zeros((nv,3)); o=gzip.open(p,'rt') if p.endswith('gz') else open(p)
    for l in o:
        if l[0]=='#' or not l.strip(): continue
        a=l.split(); d[int(a[0])]=[float(x) for x in a[1:4]]
    return d
def add(p,w): global v; v=v+w*tgt(T+p+'.target.gz')
add('macrodetails/caucasian-male-young',.6); add('macrodetails/african-male-young',.2); add('macrodetails/asian-male-young',.2)
add('macrodetails/universal-male-young-averagemuscle-averageweight',.7); add('macrodetails/universal-male-young-maxmuscle-averageweight',.3)
add('macrodetails/proportions/male-young-averagemuscle-averageweight-idealproportions',.5)
C=np.array([[0,0,1],[1,0,0],[0,1,0]],float)   # (x,y,z)mh -> (z,x,y)
rig=json.load(open(B+'rigs/standard/rig.default.json')); rig=rig.get('bones',rig)
gv={}
for f,gg in zip(faces,grp): gv.setdefault(gg,set()).update(f)
Vv=v@C.T*.1; bodyv=np.array(sorted(gv['body'])); z0=Vv[bodyv,2].min(); Vv[:,2]-=z0; H=Vv[bodyv,2].max(); k=1.80/H; Vv*=k; print('height',H)
def jpos(e):
    if e.get('strategy')=='CUBE' or 'cube_name' in e: return Vv[sorted(gv[e['cube_name']])].mean(0)
    if 'vertex_indices' in e: return Vv[e['vertex_indices']].mean(0)
    if 'vertex_index' in e: return Vv[e['vertex_index']]
    raise KeyError(e)
names=[];
def visit(n):
    if n in names: return
    p=rig[n].get('parent'); 
    if p: visit(p)
    names.append(n)
for n in rig: visit(n)
I={n:i for i,n in enumerate(names)}; par=np.array([I[rig[n]['parent']] if rig[n].get('parent') else -1 for n in names]); bh=np.array([jpos(rig[n]['head']) for n in names]); bt=np.array([jpos(rig[n]['tail']) for n in names])
w=json.load(open(B+'rigs/standard/weights.default.json'))['weights']; W=np.zeros((nv,len(names)),F)
for n,l in w.items():
    if n in I and l: a=np.array(l); W[a[:,0].astype(int),I[n]]=a[:,1]
W[W.sum(1)==0,I['head']]=1; W/=W.sum(1,keepdims=True)
# expressions
ex={}
FU='x_anny/anny/data/faceunits01/targets/faceunits/'
for n in 'browDownLeft browDownRight browInnerUp browOuterUpLeft browOuterUpRight eyeBlinkLeft eyeBlinkRight eyeWideLeft eyeWideRight jawOpen mouthFrownLeft mouthFrownRight mouthStretchLeft mouthStretchRight mouthFunnel mouthUpperUpLeft mouthUpperUpRight mouthLowerDownLeft mouthLowerDownRight noseSneerLeft noseSneerRight mouthSmileLeft mouthSmileRight'.split(): ex[n]=(tgt(FU+n+'.target')@C.T*.1*k).astype(F)
# uv masks
uvv=np.zeros((nv,2)); 
for f,t in zip(faces,ftex): uvv[f]=vt[t]
def mask(n): im=np.asarray(Image.open(B+f'textures/mpfb_{n}.jpg').convert('L'),F)/255; h,w_=im.shape; return im[np.clip(((1-uvv[:,1])*h).astype(int),0,h-1),np.clip((uvv[:,0]*w_).astype(int),0,w_-1)]
M={n:mask(n) for n in('lips','ears','eyelids','fingernails','inside-mouth','face')}
for n in M: print(n,M[n][bodyv].min().round(2),M[n][bodyv].max().round(2),M[n][bodyv].mean().round(3))
quads=np.array([f if len(f)==4 else f+[f[-1]] for f in faces]); body=quads[grp=='body']
def vnorm(p,q): n=np.zeros_like(p); fn=np.cross(p[q[:,2]]-p[q[:,0]],p[q[:,3]]-p[q[:,1]]); [np.add.at(n,q[:,i],fn) for i in range(4)]; return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
nrm=vnorm(Vv,body)
wsum=lambda keys:sum(W[:,I[n]] for n in names if any(n.startswith(x) for x in keys))
head=bh[I['head']]; neckz=bh[I['neck01']][2]; ank=bh[I['foot.L']]
def cloth(sel,off,it,name):
    q=body[sel[body].all(1)]; ids=np.unique(q); mp=-np.ones(nv,int); mp[ids]=np.arange(len(ids)); q=mp[q]; p=Vv[ids]+nrm[ids]*off[ids][:,None]; p0=p.copy()
    e=np.vstack([q[:,[0,1]],q[:,[1,2]],q[:,[2,3]],q[:,[3,0]]]); A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(ids),)*2).tocsr(); A=((A+A.T)>0).astype(float); deg=np.asarray(A.sum(1)).ravel()
    es=np.sort(e,1); u,c=np.unique(es,axis=0,return_counts=True); bd=np.zeros(len(ids),bool); bd[u[c==1].ravel()]=True
    for _ in range(it): s=(A@p)/deg[:,None]; p=np.where(bd[:,None],p*.7+s*.3,p*.35+s*.65); d=((p-Vv[ids])*nrm[ids]).sum(1); p+=nrm[ids]*np.maximum(.55*off[ids]-d,0)[:,None]
    if name=='shirt':      # the base mesh packs tiny quads on the chest: refill those patches as a taut membrane
        L=np.linalg.norm(p[e[:,0]]-p[e[:,1]],axis=1); ml=np.bincount(np.r_[e[:,0],e[:,1]],np.r_[L,L],len(ids))/np.bincount(np.r_[e[:,0],e[:,1]],minlength=len(ids)); X=Vv[ids]; ch=(X[:,2]>bh[I['spine02']][2]-.10)&(X[:,2]<neckz-.09)&(np.abs(X[:,1])>.03)&(np.abs(X[:,1])<.17)&(nrm[ids][:,0]>.25)
        pk=ch&(ml<.62*np.median(ml[ch])); print('chest',ch.sum(),'dense',pk.sum(),X[pk].mean(0) if pk.any() else '')
        for sg in(1,-1):
            m=pk&(X[:,1]*sg>0)
            if m.any(): cc=X[m].mean(0); pt=np.linalg.norm(X-cc,axis=1)<np.linalg.norm(X[m]-cc,axis=1).max()+.030
            else: continue
            for _ in range(1500): p[pt]=((A@p)/deg[:,None])[pt]
            print('patch',cc,pt.sum())
    # hem: thickness ring
    es_=np.sort(e,1); key=lambda a:a[:,0]*100000+a[:,1]; be=e[np.isin(key(es_),key(u[c==1]))]
    n0=len(p); bi=np.where(bd)[0]; mp2=-np.ones(n0,int); mp2[bi]=n0+np.arange(len(bi)); inner=Vv[ids][bi]+nrm[ids][bi]*.001; hem=np.stack([be[:,1],be[:,0],mp2[be[:,0]],mp2[be[:,1]]],1); P_=np.vstack([p,inner]); Q_=np.vstack([q,hem]); W_=W[np.r_[ids,ids[bi]]]; print(name,len(P_)); return P_.astype(F),Q_,W_,ids[~bd]
x,y,z=Vv.T; isb=np.zeros(nv,bool); isb[bodyv]=True
armw=wsum(['upperarm','lowerarm','wrist','finger','metacarpal']); low=wsum(['lowerarm','wrist','finger','metacarpal']); headw=wsum(['head','neck02','neck03','jaw','special','oris','levator','temporalis','risorius','orbicularis','oculi','eye','tongue'])
hipz=bh[I['upperleg01.L']][2]; print('hipz',hipz,'neck',neckz,'head',head,'ank',ank)
W0=W.copy(); lg=[I[n] for n in names if n.startswith(('upperleg','lowerleg','pelvis'))]; mv=W0[:,lg].sum(1)*.80; shirt=isb&(low<.35)&(headw<.45)&(z>hipz-.045)&(wsum(['lowerleg'])<.1)&~((z>neckz+.035))
pants=isb&(armw<.05)&(z<hipz+.075)&(z>ank[2]+.03)
off=np.full(nv,.012); off+=.008*np.clip((bh[I['spine02']][2]+.0-z)/.2,0,1)
Wk=W; W=W0.copy(); W[:,lg]*=.20; W[:,I['root']]+=mv; S=cloth(shirt,off+.004,34,'shirt'); W=Wk; PT=cloth(pants,np.interp(z,[.25,.55,hipz-.05,hipz+.01],[.018,.010,.010,.0025]),8,'pants')
hide=np.zeros(nv,bool); hide[S[3]]=True; hide[PT[3]]=True; hide|=(z<ank[2]+.035)&isb
bq=body[~hide[body].all(1)]; bids=np.unique(bq); mp=-np.ones(nv,int); mp[bids]=np.arange(len(bids)); bq=mp[bq]
# skin colour
L=Vv-head
base=np.array([.56,.315,.205]); col=np.tile(base,(nv,1)); lip=M['lips'][:,None]; col=col*(1-lip)+np.array([.44,.165,.13])*lip
stub=np.clip(M['face'],0,1)*np.exp(-((L[:,2]-(-.012))/.045)**2)*np.clip((L[:,0]-.02)/.05,0,1)*(1-M['lips']); 
eyeL=bh[I['eye.L']]; print('eye',eyeL-head); cheeks=np.exp(-(((np.abs(y)-.042)/.02)**2+((z-(eyeL[2]-.042))/.018)**2))*np.clip((L[:,0]-.04)/.04,0,1)
col=col*(1-.0*stub[:,None]); col*=1+cheeks[:,None]*np.array([.10,-.16,-.16]); ear=M['ears'][:,None]; col*=1+ear*np.array([.08,-.10,-.10]); im=M['inside-mouth'][:,None]; col=col*(1-im)+np.array([.28,.05,.045])*im; nl=M['fingernails'][:,None]; col=col*(1-nl)+np.array([.66,.42,.33])*nl
# hair roots
tri=np.vstack([body[:,[0,1,2]],body[:,[0,2,3]]]); fc=Vv[tri].mean(1); e_=eyeL; X=fc[:,0]-head[0]; Z=fc[:,2]-e_[2]; Y=np.abs(fc[:,1]); front=e_[0]
hl=np.where(fc[:,0]>front-.062,.063+(-.010)*np.clip((Y-.03)/.04,0,1),np.where(fc[:,0]>front-.098,.012,np.where(fc[:,0]>front-.125,.018,-.075))); hm=(Z>hl)&(M['ears'][tri].max(1)<.3)&(fc[:,2]>head[2]-.05)
A=np.linalg.norm(np.cross(Vv[tri[:,1]]-Vv[tri[:,0]],Vv[tri[:,2]]-Vv[tri[:,0]]),axis=1); rng=np.random.default_rng(2)
def samp(pr,n): fi=rng.choice(len(tri),n,p=pr/pr.sum()); uv=rng.random((n,2)); m=uv.sum(1)>1; uv[m]=1-uv[m]; w3=np.c_[1-uv.sum(1),uv]; t=tri[fi]; return (Vv[t]*w3[:,:,None]).sum(1),(nrm[t]*w3[:,:,None]).sum(1),np.einsum('nkb,nk->nb',W[t],w3),t,w3
hr,hn,hw,ht,hw3=samp(A*hm,45000); hl_=np.interp(hr[:,2]-e_[2],[-.07,0,.05,.10],[.010,.014,.026,.036])*rng.uniform(.75,1.1,len(hr)); clump=np.floor(hr/.016); hsh=np.sin(clump@np.array([12.9,78.2,37.7]))*43758.5; hsh=hsh-np.floor(hsh)
up_=np.clip((hr[:,2]-e_[2]-.045)/.05,0,1); fr_=np.clip((hr[:,0]-(front-.115))/.05,0,1)
comb=np.c_[-.6+.75*fr_*up_,.40*np.cos(hsh*6.28)+.55*up_,-.85+.95*up_]+rng.normal(0,.13,(len(hr),3)); comb-=hn*(comb*hn).sum(1,keepdims=True); hd=hn*(.30+.25*up_*fr_)[:,None]+comb*.75; hd/=np.linalg.norm(hd,axis=1,keepdims=True)
# eyebrows
bz=e_[2]+.0205; bm=(np.abs(fc[:,2]-(bz+.0035-((Y-.036)/.02)**2*.0042))<np.interp(Y,[.012,.02,.05,.056],[.0048,.0052,.003,.0015]))&(Y>.0125)&(Y<.056)&(fc[:,0]>front-.028)
br,bn,bw,bt3,bw3=samp(np.where(cKDTree(fc[bm]).query(fc)[0]<.004,A,0) if bm.any() else A,9000); Yb=np.abs(br[:,1]); kp=(np.abs(br[:,2]-(bz+.0035-((Yb-.036)/.02)**2*.0042))<np.interp(Yb,[.012,.02,.05,.056],[.0036,.0042,.0026,.0008]))&(Yb>.0125)&(Yb<.056)&(br[:,0]>front-.03)
kp&=rng.random(len(br))<np.interp(Yb,[.012,.020,.044,.056],[.35,1.,.85,.25]); br,bn,bw,bt3,bw3=[a[kp][:1150] for a in(br,bn,bw,bt3,bw3)]; bd_=bn*.35+np.c_[-.25*np.ones(len(br)),np.sign(br[:,1])*.85,np.interp(Yb[kp][:1150],[.012,.025,.055],[.75,.30,-.12])]+rng.normal(0,.09,(len(br),3)); bd_/=np.linalg.norm(bd_,axis=1,keepdims=True); print('brow',len(br))
# lashes: skip; boots as SDF
def smin(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
toe=bh[I['toe2-1.L']]; hl0=np.array([Vv[bodyv][(Vv[bodyv,2]<.05)][:,0].min(),0,0]); tipx=Vv[bodyv][(Vv[bodyv,2]<.08)][:,0].max(); heelx=hl0[0]; cy=(ank[1]+toe[1])/2+.004; print('foot',heelx,tipx,ank,toe)
def boot():
    h=.0045; lo=np.array([heelx-.05,cy-.085,-.03]); hi=np.array([tipx+.05,cy+.085,ank[2]+.16]); ax=[np.arange(a,b,h) for a,b in zip(lo,hi)]; X,Y_,Z_=np.meshgrid(*ax,indexing='ij'); 
    def cone(a,b,r1,r2,sy=1.): a=np.array(a);b=np.array(b); d=b-a; qx,qy,qz=X-a[0],(Y_-a[1])/sy,Z_-a[2]; d1=d*[1,1/sy,1]; t=np.clip((qx*d1[0]+qy*d1[1]+qz*d1[2])/(d1@d1),0,1); return np.sqrt((qx-t*d1[0])**2+(qy-t*d1[1])**2+(qz-t*d1[2])**2)-(r1+(r2-r1)*t)
    c=cy; s=cone((ank[0],ank[1],ank[2]+.14),(ank[0]-.008,ank[1],ank[2]+.0),.064,.053); s=smin(s,cone((heelx+.045,c-.002,.045),(ank[0]+.05,c,.060),.044,.050),.03); s=smin(s,cone((ank[0]+.05,c,.062),(tipx-.042,c+.006,.046),.050,.043,1.08),.04)
    s=np.maximum(s,.012-Z_); s=np.maximum(s,Z_-(ank[2]+.115))
    zz=np.hypot(np.maximum(np.abs(Z_-.012)-.012,0),0); fx=np.clip((X-heelx)/(tipx-heelx),0,1); hw_=.036+.016*np.sin(np.clip(fx*1.15,0,1)*np.pi*.62); ex=np.maximum(np.maximum(heelx+.022-X,X-(tipx-.030)),0); so=np.hypot(ex,np.maximum(np.abs(Y_-c-.004*fx)-hw_+.018,0))-.022; so=np.maximum(so,np.abs(Z_-.011)-.013); s2=np.minimum(s,so)
    vv,ff,_,_=marching_cubes(s2,0,spacing=(h,)*3); vv=vv+lo; sole=(vv[:,2]<.0255); return vv,ff[:,::-1],sole
bv,bf,sole=boot(); bw_=np.zeros((len(bv),len(names)),F); t=np.clip((bv[:,0]-(toe[0]-.01))/.04,0,1); up=np.clip((bv[:,2]-ank[2]+.0)/.09,0,1)
bw_[:,I['foot.L']]=(1-t)*(1-up); bw_[:,I['toe2-1.L']]=t*(1-up); bw_[:,I['lowerleg02.L']]=up
bvR=bv*[1,-1,1]; bwR=np.zeros_like(bw_); 
for a in('foot','toe2-1','lowerleg02'): bwR[:,I[a+'.R']]=bw_[:,I[a+'.L']]
# skull (for x-ray) in head frame, metres
def skull():
    h=.0022; o=np.array([head[0],0,eyeL[2]]); lo=np.array([-.115,-.088,-.135]); hi=np.array([.125,.088,.125]); ax=[np.arange(a,b,h) for a,b in zip(lo,hi)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1); ex_=eyeL[0]-head[0]
    def ell(c,r): q=G-c; a=np.sqrt(((q/r)**2).sum(-1)); b=np.sqrt(((q/np.square(r))**2).sum(-1)); return a*(a-1)/np.maximum(b,1e-6)
    def cone(a,b,r1,r2): a=np.array(a);b=np.array(b); d=b-a; q=G-a; t=np.clip((q@d)/(d@d),0,1); return np.sqrt(((q-t[...,None]*d)**2).sum(-1))-(r1+(r2-r1)*t)
    f=ex_; s=ell(np.array([f-.078,0,.040]),np.array([.092,.070,.070])); s=smin(s,ell(np.array([f-.03,0,.03]),np.array([.045,.052,.045])),.03); s=smin(s,ell(np.array([f-.012,0,-.045]),np.array([.032,.030,.032])),.02)
    for y in(1,-1):
        s=smin(s,cone((f-.004,.012*y,.022),(f-.012,.046*y,.020),.0085,.0075),.012); s=smin(s,cone((f-.012,.040*y,-.022),(f-.075,.064*y,-.018),.0085,.005),.012); s=smin(s,cone((f-.016,.048*y,.018),(f-.014,.043*y,-.020),.0065,.007),.008)
        s=-smin(-s,ell(np.array([f+.006,.030*y,-.002]),np.array([.034,.0195,.0175])),.006)
    nq=ell(np.array([f+.018,0,-.030]),np.array([.022,.0115,.018])); s=-smin(-s,nq,.004)
    m=cone((f+.004,0,-.098),(f+.004,.014,-.097),.012,.012); 
    for y in(1,-1): m=smin(m,cone((f+.004,.010*y,-.097),(f-.055,.046*y,-.078),.0125,.012),.012); m=smin(m,cone((f-.055,.046*y,-.078),(f-.068,.052*y,-.028),.011,.008),.012)
    for y in np.linspace(-1,1,14):
        an=y*1.25; tx=f+.006-.030*(1-np.cos(an)); ty=.026*np.sin(an)*1.1; 
        s=np.minimum(s,ell(np.array([tx+.006,ty,-.0665]),np.array([.0042,.0036,.0078]))); m=np.minimum(m,ell(np.array([tx+.005,ty*.96,-.0815]),np.array([.004,.0034,.0078])))
    out=[]
    for d in(s,m): vv,ff,_,_=marching_cubes(d,0,spacing=(h,)*3); out+=[(vv+lo+o).astype(F),ff[:,::-1]]
    return out
sk=skull()
def grpmesh(n): q=quads[grp==n]; ids=np.unique(q); mp=-np.ones(nv,int); mp[ids]=np.arange(len(ids)); return ids,mp[q]
ut,utq=grpmesh('helper-upper-teeth'); lt,ltq=grpmesh('helper-lower-teeth'); tg,tgq=grpmesh('helper-tongue'); ei,_=grpmesh('helper-l-eye'); er=(Vv[ei].max(0)-Vv[ei].min(0))/2; print('eye r',er,'c',Vv[ei].mean(0)-eyeL)
np.savez('human.npz',names=np.array(names),par=par,bh=bh,bt=bt,v=Vv[bids].astype(F),q=bq,W=W[bids],col=col[bids],lip=M['lips'][bids],
 ex_names=np.array(list(ex)),ex=np.stack([ex[n][bids] for n in ex]),ex_all=np.stack([ex[n] for n in ex]).astype(F),
 sv=S[0],sq=S[1],sW=S[2],pv=PT[0],pq=PT[1],pW=PT[2],bootv=np.vstack([bv,bvR]).astype(F),bootf=np.vstack([bf,bf[:,::-1]+len(bv)]),bootW=np.vstack([bw_,bwR]),sole=np.r_[sole,sole],
 hr=hr.astype(F),hd=hd.astype(F),hw=hw.astype(F),hl=hl_.astype(F),br=br.astype(F),bd=bd_.astype(F),bw=bw.astype(F),bt3=bt3,bw3=bw3.astype(F),eye=np.array([bh[I['eye.L']],bh[I['eye.R']]]),eyer=er.mean(),
 utv=Vv[ut].astype(F),utq=utq,uti=ut,ltv=Vv[lt].astype(F),ltq=ltq,lti=lt,tgv=Vv[tg].astype(F),tgq=tgq,tgi=tg,headj=head,sk1=sk[0],skf1=sk[1],sk2=sk[2],skf2=sk[3])
