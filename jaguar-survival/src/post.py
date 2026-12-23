"""Finishing pass: 720p renders -> 1080x1920 graded frames with captions, callouts, rewind, transitions.
  python post.py still OUT.png t1 t2 ...     contact sheet of finished frames (missing renders fall back to the nearest one)
  python post.py part f0 f1 OUT.mp4          encode a frame range (lossless-ish intermediate)"""
import sys,os,json,math,glob,subprocess,functools
import numpy as np, cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
cv2.setNumThreads(1); F=np.float32; W,H,FPS,NF=1080,1920,24,1440
FD='/usr/share/fonts/opentype/montserrat/'; font=functools.lru_cache(None)(lambda n,s:ImageFont.truetype(FD+f'Montserrat-{n}.otf',s))
YEL=(255,221,38); RED=(255,52,44); WHT=(255,255,255); GRN=(70,230,110); BLK=(0,0,0)
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(max((x-a)/(b-a),0),1)); lerp=lambda a,b,u:a+(b-a)*u
def back(u,s=1.9): u=min(max(u,0),1)-1; return u*u*((s+1)*u+s)+1            # ease-out with overshoot
# ---------- shot list / look ----------
Q=lambda c:round(c*24)/24                                                    # cuts land on whole frames, same rounding as film.py
CUTS=[Q(c) for c in [0,2.25,4.15,5.6,8.3,9.85,11.7,14.3,16.35,18.25,23.7,24.95,27.2,29.5,32.2,34.1,37.2,39.1,41.2,42.5,43.95,46.3,47.9,50.2,53.8,60]]
WHIP={Q(c) for c in(4.15,8.3,9.85,16.35,29.5,42.5,46.3)}                                       # cuts that arrive with a radial zoom-blur
IMPACT=[(17.07,14),(21.87,26),(45.22,10),(46.34,16),(49.45,18),(42.62,7),(41.42,6)] # camera hits: time, pixels
def shot(t): i=max(k for k,c in enumerate(CUTS[:-1]) if t>=c-1e-6); return CUTS[i],CUTS[i+1]
SRC=os.environ.get('SRC','frames'); have=None
def src_path(i):
    p=f'{SRC}/{i:05d}.png'
    if os.path.exists(p): return p
    global have
    if have is None: have=[(int(os.path.basename(q)[:5]),q) for d in('frames','pv/one','pv/chk','pv/ui') for q in glob.glob(d+'/[0-9]*.png') if 'tmp' not in q]
    a,b=[round(c*24) for c in shot(i/24)]; c=[h for h in have if a<=h[0]<b] or have
    if os.environ.get('STRICT'): raise SystemExit(f'missing frame {i}')
    return min(c,key=lambda h:abs(h[0]-i))[1]
def load(i,zoom=1.,dx=0.,dy=0.,rot=0.):
    im=cv2.imread(src_path(i)); h,w=im.shape[:2]; s=W/w*zoom; M=cv2.getRotationMatrix2D((w/2,h/2),rot,s); M[0,2]+=W/2-w/2+dx; M[1,2]+=H/2-h/2+dy
    return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT)[:,:,::-1]
# ---------- grade ----------
yy,xx=np.mgrid[0:H,0:W].astype(F); r2=((xx/W-.5)/.62)**2+((yy/H-.48)/.66)**2; VIG=(1-.34*np.clip(r2-.22,0,1)**1.25)[...,None].astype(F)
rg=np.random.default_rng(1); GR=cv2.GaussianBlur(rg.normal(0,1,(H+256,W+256)).astype(F),(0,0),.75); GR/=GR.std()
def curve(c,g=1.,lift=0.):
    x=np.linspace(0,1,256); y=x**g; y=y+c*(y-.5)*y*(1-y)*4; return np.clip(y*(1-lift)+lift,0,1).astype(F)
LOOK=dict(day=dict(lut=curve(.38,.85),sat=1.14,warm=.024,gain=1.02),heat=dict(lut=curve(.30,.95),sat=1.12,warm=0,gain=1.05),xray=dict(lut=curve(.35,.95),sat=1.10,warm=0,gain=1.04),night=dict(lut=curve(.28,.80),sat=1.12,warm=-.01,gain=1.10))
def look_at(t): return 'heat' if 6.96<=t<Q(8.3) else 'xray' if 18.25<=t<Q(23.7) else 'night' if t>=Q(53.8) else 'day'
EXPO={Q(11.7):.88,Q(32.2):.93}
def grade(im,t,i):
    L=LOOK[look_at(t)]; x=L['lut'][im]*(L['gain']*EXPO.get(shot(t)[0],1.)*(lerp(1.30,1.,ss(57.3,58.9,t)) if t>=Q(53.8) else 1.)); bl=cv2.GaussianBlur(cv2.resize(x,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),1.); base=cv2.resize(cv2.GaussianBlur(cv2.resize(x,(W//2,H//2),interpolation=cv2.INTER_AREA),(0,0),.9),(W,H),interpolation=cv2.INTER_LINEAR); x=x+.30*(x-base)
    hi=np.clip(bl-.74,0,None); hi=cv2.GaussianBlur(hi,(0,0),9); x=x+.62*cv2.resize(hi,(W,H),interpolation=cv2.INTER_LINEAR)
    lum=(x@np.array([.25,.65,.10],F))[...,None]; x=lum+(x-lum)*L['sat']; w=L['warm']; x=x+(np.clip(lum,0,1)-.38)*np.array([w,w*.25,-w],F)*1.6; x*=VIG
    a,b=(i*97)%256,(i*57)%256; x=x+GR[a:a+H,b:b+W][...,None]*(.007+.005*(1-np.clip(lum,0,1))); return x
# ---------- sprites ----------
def sprite(w,h): return Image.new('RGBA',(w,h),(0,0,0,0))
def prem(im): a=np.asarray(im,F)/255; a=a.copy(); a[...,:3]*=a[...,3:]; return a
def shadow(im,r=9,o=(0,7),k=.55):
    a=im.getchannel('A').filter(ImageFilter.GaussianBlur(r)).point(lambda v:int(v*k)); s=Image.new('RGBA',im.size,(0,0,0,0)); s.paste(Image.new('RGBA',im.size,(0,0,0,255)),o,a); return Image.alpha_composite(s,im)
def put(x,sp,cx,cy,scale=1.,alpha=1.,rot=0.):
    h,w=sp.shape[:2]; R=int(math.hypot(w,h)*max(scale,.01)/2)+3; x0,y0,x1,y1=max(0,int(cx)-R),max(0,int(cy)-R),min(W,int(cx)+R),min(H,int(cy)+R)
    if x1<=x0 or y1<=y0 or alpha<=0 or scale<=0: return
    M=cv2.getRotationMatrix2D((w/2,h/2),rot,scale); M[0,2]+=cx-w/2-x0; M[1,2]+=cy-h/2-y0; s=cv2.warpAffine(sp,M,(x1-x0,y1-y0),flags=cv2.INTER_AREA if scale<.7 else cv2.INTER_LINEAR)*alpha; r=x[y0:y1,x0:x1]; r[:]=r*(1-s[...,3:])+s[...,:3]
@functools.lru_cache(256)
def text(items,size=104,stroke=13,fn='Black',sp=.24,shadowk=.55):
    """items: ((word,colour),...) on one line"""
    f=font(fn,size); gap=size*sp; ws=[f.getlength(w) for w,_ in items]; tw=sum(ws)+gap*(len(ws)-1); im=sprite(int(tw+stroke*2+50),int(size*1.55+stroke*2)); d=ImageDraw.Draw(im); x=(im.width-tw)/2; y=im.height/2
    for (w,c),l in zip(items,ws): d.text((x,y),w,font=f,fill=BLK,anchor='lm',stroke_width=stroke,stroke_fill=BLK); x+=l+gap
    x=(im.width-tw)/2
    for (w,c),l in zip(items,ws): d.text((x,y),w,font=f,fill=c,anchor='lm'); x+=l+gap
    return prem(shadow(im,k=shadowk))
# ---------- captions ----------
KEY={k:YEL for k in 'jaguar jaguars instinct run fifty miles climbs hunts caimans throat bites straight skull survive freeze behind eyes slowly teeth big arms branch shout attacks protect neck nose almost never watching rewind fight'.split()}; KEY.update({k:RED for k in 'killed prey skull attacks bad'.split()})
WEAK=set('a an the to your its and will you it is that so has if for i in been'.split())
def chunks():
    """split each spoken phrase into 1-3 word captions: fits the width, breaks at punctuation, avoids orphans and dangling function words"""
    ws=json.load(open('words.json')); norm=lambda w:''.join(c for c in w['w'].lower() if c.isalpha()); wid=lambda c:font('Black',104).getlength(' '.join(w['w'].upper().strip('.,') for w in c)); ph=[]
    for w in ws:
        if not ph or w['seg']!=ph[-1][-1]['seg'] or ph[-1][-1]['w'][-1] in '.,?!': ph.append([])
        ph[-1].append(w)
    out=[]
    for p in ph:
        n=len(p); best=[0]+[1e9]*n; prv=[0]*(n+1)
        for j in range(1,n+1):
            for i in range(max(0,j-3),j):
                c=p[i:j]; wd=wid(c)
                if wd>1010 and j-i>1: continue
                cost=1.+max(0,wd-900)/250+(2.2 if j<n and norm(c[-1]) in WEAK else 0)+(1.6 if j-i==1 and n>1 and norm(c[0]) not in KEY else 0)+(.5 if j-i==1 else 0)
                if best[i]+cost<best[j]: best[j]=best[i]+cost; prv[j]=i
        k=n; r=[]
        while k: r.append(p[prv[k]:k]); k=prv[k]
        out+=r[::-1]
    return out
CH=chunks(); CAPY={Q(k):v for k,v in {11.7:1500,16.35:1430,34.1:885,37.2:1500,47.9:1500}.items()}
CT=[(c[0]['t0']-.03,(CH[i+1][0]['t0']-.03 if i+1<len(CH) else 99)) for i,c in enumerate(CH)]
def captions(x,t):
    for c,(a,b) in zip(CH,CT):
        b=min([b,c[-1]['t1']+.42]+[k_ for k_ in CUTS if k_>c[-1]['t1']-.10 and k_>a+.3])
        if not a<=t<b: continue
        k=sum(w['t0']-.03<=t for w in c)-1; items=[]
        for j,w in enumerate(c):
            u=w['w'].upper().strip('.,'); key=''.join(ch for ch in w['w'].lower() if ch.isalpha()); col=WHT
            if key in KEY and j<=k: col=KEY[key]
            items.append((u,col))
        size=104; tw=font('Black',104).getlength(' '.join(u for u,_ in items)); size=int(min(104,104*930/tw)); y=CAPY.get(shot(t)[0],1400)
        s=lerp(.72,1.,back((t-a)/.17)); act=c[k]; s*=1+.045*max(0,1-(t-act['t0']+.03)/.10)*(k>0)
        if any(cc==RED for _,cc in items): s*=1.10
        put(x,text(tuple(items),size),W/2,y,s,min(1,(t-a)/.06+.45)*(1-ss(b-.06,b,t)*(b-c[-1]['t1']>.40 and b not in CUTS)),1.2*math.sin(a*37))
# ---------- callouts ----------
@functools.lru_cache(None)
def badge(num,label,col):
    f=font('Black',76); lw=f.getlength(label); h=132
    if lw>640: f=font('Black',int(76*640/lw)); lw=f.getlength(label)
    w=int(lw+h+92); im=sprite(w+40,h+44); d=ImageDraw.Draw(im); d.rounded_rectangle((20,18,20+w,18+h),h//2,fill=(12,14,16,232),outline=col,width=6); d.ellipse((32,30,32+h-24,30+h-24),fill=col); d.text((32+(h-24)/2,30+(h-24)/2),num,font=font('Black',78),fill=(10,10,10),anchor='mm'); d.text((h+44,18+h/2),label,font=f,fill=WHT,anchor='lm'); return prem(shadow(im,8,(0,6)))
def show(t,a,b,din=.22,dout=.14): return (back((t-a)/din),1-ss(b-dout,b,t)) if a<=t<b else (0,0)
BADGE=[(27.62,32.12,'1','FREEZE',YEL),(32.62,35.72,'2','BACK AWAY SLOWLY',YEL),(37.72,43.90,'3','GET BIG',YEL),(46.42,50.10,'!','FIGHT BACK',RED)]
@functools.lru_cache(None)
def reticle(R,col=RED):
    n=2*R+60; S=2; im=sprite(n*S,n*S); d=ImageDraw.Draw(im); c=n*S/2
    for w,cc in((38,(0,0,0,190)),(22,col+(255,))):
        d.ellipse((c-R*S,c-R*S,c+R*S,c+R*S),outline=cc,width=w)
        for k in range(4): a=k*math.pi/2; d.line((c+math.cos(a)*(R-16)*S,c+math.sin(a)*(R-16)*S,c+math.cos(a)*(R+22)*S,c+math.sin(a)*(R+22)*S),fill=cc,width=w)
    d.ellipse((c-14,c-14,c+14,c+14),fill=col+(255,)); return prem(im.resize((n,n),Image.LANCZOS))
@functools.lru_cache(None)
def cross(R=190):
    im=sprite(2*R+80,2*R+80); d=ImageDraw.Draw(im); c=im.width/2; r=R*.72
    for w,cc in((74,(0,0,0,255)),(50,RED+(255,))):
        e=0 if w==50 else 8
        for a,b in((-1,1),(1,1)): d.line((c-a*(r+e),c-b*(r+e),c+a*(r+e),c+b*(r+e)),fill=cc,width=w)
    return prem(shadow(im,10))
def brackets(x,cx,cy,hw,hh,col,al,th=9):
    L=78; o=np.zeros((H,W,4),np.uint8) if 0 else None; lay=x.copy()
    for sx in(-1,1):
        for sy in(-1,1):
            p=(int(cx+sx*hw),int(cy+sy*hh)); q=(int(p[0]-sx*L),p[1]); r=(p[0],int(p[1]-sy*L))
            for w,c in((th+9,(0,0,0)),(th,tuple(v/255 for v in col))): cv2.line(lay,p,q,c,w,cv2.LINE_AA); cv2.line(lay,p,r,c,w,cv2.LINE_AA)
    x[:]=x*(1-al)+lay*al
def to_px(p): return p[0]*W,(1-p[1])*H
def overlays(x,t,i):
    # predator view lock-on
    if 6.96<=t<Q(8.3):
        u=ss(6.98,7.30,t); z=ss(7.0,8.25,t); hw=lerp(.44,lerp(.23,.31,z),u)*W; hh=lerp(.46,lerp(.31,.41,z),u)*H; bl=1 if t>7.55 or int(t*16)%2 else .45; brackets(x,.505*W,lerp(.555,.60,z)*H,hw,hh,RED if t>7.30 else WHT,.95*bl); x*=(1-.10*((yy.astype(int)//4)%2))[...,None]
        s,a=show(t,7.62,8.3); put(x,text((('PREY LOCKED',RED),),84,11),W/2,250,s,a)
    # speed counter
    s,a=show(t,9.98,11.68)
    if a: v=int(round(50*ss(9.98,10.72,t)**.8)); j=4*math.sin(t*70)*(t<10.75); put(x,text(((str(v),YEL),),300,22),W/2-120+j,370,s,a); put(x,text((('MPH',WHT),),120,14),W/2+225+j,410,s,a); put(x,text(((f'{int(round(v*1.609/5)*5)} KM/H',WHT),),58,9,'ExtraBold'),W/2,560,s,a*.95)
    # title
    s,a=show(t,25.05,27.18,.26)
    if a: put(x,text((('HOW TO',WHT),),112,14),W/2,275,s,a); s2,_=show(t,25.20,27.18,.26); put(x,text((('SURVIVE',YEL),),190,20),W/2,425,s2,a)
    for a0,b0,n,l,c in BADGE:
        s,a=show(t,a0,b0,.24)
        if a: put(x,badge(n,l,c),W/2,250,s*(1+.06*math.exp(-(t-a0)*9)*math.sin((t-a0)*40)),a)
    # don't-run cross on the ghost runner
    s,a=show(t,28.86,29.42,.16,.10)
    if a: put(x,cross(150),max(.17,np.interp(t,[28.75,29.17,29.42],[.36,.11,0]))*W,.40*H,s,a)
    # x-ray targets: other cats -> throat, jaguar -> skull
    for a0,b0,R,kx in((19.55,20.62,112,[(19.5,.482,.535),(20.62,.488,.548)]),(20.86,21.80,165,[(20.6,.476,.392),(20.96,.512,.452),(21.375,.562,.503),(21.6,.633,.526),(21.8,.640,.530)])):
        s,a=show(t,a0,b0,.18,.08)
        if a: k=np.array(kx); put(x,reticle(R),np.interp(t,k[:,0],k[:,1])*W,np.interp(t,k[:,0],k[:,2])*H,s*(1.8-.8*ss(a0,a0+.18,t)),a,90*(1-ss(a0,a0+.22,t)))
    # strike targets (projected from the 3D scene)
    if 48.30<=t<50.2:
        js=None
        for k in range(i,1148,-1):
            p=f'{SRC}/{k:05d}.json'
            if os.path.exists(p): js=json.load(open(p)); break
        if js is None: q=sorted(glob.glob('pv/*/011[5-9]*.json')); js=json.load(open(q[-1])) if q else None
        if js:
            for (a0,b0),pts in(((48.36,49.10),js[:2]),((49.10,49.50),js[2:3])):
                s,a=show(t,a0,b0,.16,.08)
                if a:
                    for p in pts: put(x,reticle(74 if len(pts)==2 else 96),*to_px(p),s*(1.9-.9*ss(a0,a0+.16,t)),a,90*(1-ss(a0,a0+.2,t)))
    s,a=show(t,51.55,53.55,.24); 
    if a: put(x,text((('ATTACKS ARE',WHT),),84,11),W/2,235,s,a); put(x,text((('EXTREMELY RARE',GRN),),92,12),W/2,345,s,a)
def zblur(im,k,n=28):
    o=np.zeros_like(im,F); s=0
    for j in range(n): z=1+k*j/(n-1); M=np.array([[z,0,W/2*(1-z)],[0,z,H*.46*(1-z)]],F); w=1-.6*j/(n-1); o+=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)*w; s+=w
    return o/s
# ---------- rewind ----------
def rewind_frame(t):
    u=(t-23.7)/1.25; e=u*u*(3-2*u)*.6+u*.4; return int(round(lerp(23.6,2.3,e)*24))
def vhs(x,t,i):
    rn=np.random.default_rng(i); g=x@np.array([.3,.59,.11],F); x=.45*x+.55*(g[...,None]*np.array([.82,.95,1.12],F)); y=np.arange(H); sh=(8*np.sin(y*.011+t*40)+3*np.sin(y*.05-t*90)); 
    for _ in range(3): c=rn.integers(0,H); h=rn.integers(40,170); sh[c:c+h]+=rn.uniform(-120,120)
    mx=(xx+sh[:,None].astype(F)); r=cv2.remap(x,mx+9,yy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); b=cv2.remap(x,mx-9,yy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); m=cv2.remap(x,mx,yy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); x=np.stack([r[...,0],m[...,1],b[...,2]],-1)
    x=x*(.86+.14*((yy.astype(int)//3)%2))[...,None]; c=int((t*2.7%1)*H); band=np.exp(-((yy-c)/70)**2)[...,None]; x=x*(1-.35*band)+band*.42*rn.random((H//4,W//8,1)).astype(F).repeat(4,0).repeat(8,1); return x+rn.normal(0,.035,(H,W,1)).astype(F)
@functools.lru_cache(None)
def rew_icon():
    im=sprite(330,220); d=ImageDraw.Draw(im)
    for o in(0,130):
        p=[(20+o,110),(150+o,30),(150+o,190)]; d.polygon(p,fill=WHT+(255,)); d.line(p+[p[0],p[1]],fill=BLK+(255,),width=10)
    return prem(shadow(im))
# ---------- frame ----------
def frame(i):
    t=i/FPS+1e-6
    if 23.7<=t<24.95-1e-3:
        x=grade(load(rewind_frame(t),1.03),rewind_frame(t)/24,i); x=vhs(x,t,i); s,a=show(t,23.74,24.93,.14,.05); bl=1 if int(t*7)%3 else .35; put(x,rew_icon(),W/2,560,s*1.15,a*bl); put(x,text((('REWIND',WHT),),150,18),W/2,740,s,a); captions(x,t); return np.clip(x,0,1)
    a,b=shot(t); u=t-a; z=1.012+.055*math.exp(-u*9)*(a>0)+.012*min(u,4); dx=dy=rot=0.
    for h,p in IMPACT:
        q=t-h
        if 0<=q<.5: e=p*math.exp(-q*9); dx+=e*math.sin(q*95+h); dy+=e*math.cos(q*83+h*2); rot+=.045*e*math.sin(q*70); z+=.0022*e
    im=load(i,z,dx,dy,rot); x=grade(im,t,i)
    if a in WHIP and u<.13: x=zblur(x,.22*(1-u/.13))
    for h,p in IMPACT:                                                         # chromatic split + flash
        q=t-h
        if 0<=q<.22 and p>=10: k=1+.0011*p*(1-q/.22); M=lambda s:np.array([[s,0,W/2*(1-s)],[0,s,H/2*(1-s)]],F); x=np.dstack([cv2.warpAffine(x[...,0],M(k),(W,H),borderMode=cv2.BORDER_REFLECT),x[...,1],cv2.warpAffine(x[...,2],M(2-k),(W,H),borderMode=cv2.BORDER_REFLECT)])
        if 0<=q<.17 and p>=16: x=x+(1-q/.17)**2*(np.array([1.,.93,.86],F)*(.95 if p>20 else .45))
    if 6.96<=t<7.10: x=x+(1-(t-6.96)/.14)*np.array([.9,.35,.15],F)
    overlays(x,t,i); captions(x,t)
    if t>59.62: x=x                                                            # ends inside the eye: loops straight into frame 0
    return np.clip(x,0,1)
def u8(x): return (x*255+.5+ (np.random.default_rng(0).random(x.shape[:2])[...,None]-.5)*.0).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='still':
        fs=[frame(int(round(float(a)*24))) for a in sys.argv[3:]]; n=int(os.environ.get('COLS','6')); s=float(os.environ.get('SC','.36')); th=[cv2.resize(u8(f),None,fx=s,fy=s,interpolation=cv2.INTER_AREA) for f in fs]
        while len(th)%n: th.append(np.zeros_like(th[0]))
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(th[k:k+n]) for k in range(0,len(th),n)])[:,:,::-1])
    else:
        f0,f1=int(sys.argv[2]),int(sys.argv[3]); os.environ['STRICT']=os.environ.get('STRICT','1')
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-preset','veryfast','-crf','8','-pix_fmt','yuv444p',sys.argv[4]],stdin=subprocess.PIPE)
        for i in range(f0,f1): p.stdin.write(u8(frame(i)).tobytes())
        p.stdin.close(); sys.exit(p.wait())
