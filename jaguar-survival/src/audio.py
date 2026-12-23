"""Full sound design, synthesised from scratch around the narration. -> mix.wav (48k stereo, 60 s)"""
import numpy as np, soundfile as sf, json, sys
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
SR=48000; T=60.0; N=int(SR*T); rng=np.random.default_rng(4); TAU=2*np.pi
def tt(d): return np.arange(int(d*SR))/SR
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo/(SR/2),min(hi,SR/2*.98)/(SR/2)],'band',output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),'low',output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),'high',output='sos'),x)
def noise(d): return rng.normal(0,1,int(d*SR))
def env(d,a,r,c=2.): t=tt(d); return np.minimum(1,t/max(a,1e-4))*np.exp(-np.maximum(t-a,0)/max(r,1e-4)*c)
def nrm(x,p=1.): return x/max(np.abs(x).max(),1e-9)*p
bus={k:np.zeros((N,2)) for k in('amb','mus','sfx','voc')}
def put(b,x,t,g=1.,pan=0.):
    i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,N-i)]; l,r=np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)
    if x.ndim==1: bus[b][i:i+len(x),0]+=x*g*l*1.2; bus[b][i:i+len(x),1]+=x*g*r*1.2
    else: bus[b][i:i+len(x)]+=x*g
def rev(x,d=1.6,wet=.3,pre=.02): ir=noise(d)*np.exp(-tt(d)*5/d); ir=lp(ir,5200); ir/=np.sqrt((ir**2).sum()); w=fftconvolve(x,ir); y=np.zeros(len(w)+int(pre*SR)); y[:len(x)]+=x; y[int(pre*SR):]+=w*wet; return y
# ---------- instruments
def boom(d=1.8,f0=95,f1=32): t=tt(d); f=f1+(f0-f1)*np.exp(-t*14); return nrm(np.tanh(2.2*np.sin(TAU*np.cumsum(f)/SR))*np.exp(-t*2.6)+.35*lp(noise(d),900)*np.exp(-t*22))
def taiko(p=1.): d=.7; t=tt(d); f=62*p+70*p*np.exp(-t*30); return nrm(np.sin(TAU*np.cumsum(f)/SR)*np.exp(-t*8)+.25*bp(noise(d),200,1800)*np.exp(-t*45))
def tick(f=3200,d=.05): return nrm(hp(noise(d),f)*np.exp(-tt(d)*110))
def whoosh(d=.5,lo=300,hi=3800,peak=.55): n=noise(d); t=tt(d)/d; e=np.where(t<peak,(t/peak)**2.2,((1-t)/(1-peak))**1.6); o=np.zeros_like(n); k=10
    # moving band
    
def whoosh(d=.5,lo=300,hi=3800,peak=.55):
    n=noise(d); t=np.linspace(0,1,len(n)); e=np.where(t<peak,(t/peak)**2.2,((1-t)/(1-peak))**1.6); a=bp(n,lo,lo*3); b=bp(n,hi*.5,hi*1.6); return nrm((a*(1-t)+b*t*.9)*e)
def riser(d=1.2): t=tt(d); f=120*2**(t/d*3.2); return nrm((np.sin(TAU*np.cumsum(f)/SR)*.4+bp(noise(d),900,7000)*.6)*(t/d)**2.4)
def heart(): t=tt(.55); a=np.sin(TAU*(48*t+9*(1-np.exp(-t*30))))*np.exp(-t*17); b=np.zeros_like(a); k=int(.17*SR); b[k:]=a[:-k]*.7; return nrm(lp(a+b,240))
def crunch(): 
    x=np.zeros(int(.9*SR))
    for i in range(46): s=int(abs(rng.normal(0,.075))*SR); d=rng.uniform(.004,.03); g=bp(noise(d+.02),rng.uniform(500,1500),rng.uniform(3000,8500))*np.exp(-tt(d+.02)*rng.uniform(90,260)); x[s:s+len(g)]+=g*rng.uniform(.3,1.)
    return nrm(np.tanh(x*2.4))
def growl(d,f0=62,f1=48,rough=27,open_=.4,air=.35,att=.12,rel=.35,drive=3.2):
    """big-cat voice: jittery glottal pulse train -> formants -> saturation + breath"""
    t=tt(d); u=t/d; jit=np.cumsum(rng.normal(0,1,len(t)))/SR; jit=lp(rng.normal(0,1,len(t)),14)*22; f=np.interp(u,[0,.18,.6,1],[f0*.75,f0*1.25,f0,f1])*(1+.05*jit); ph=np.cumsum(f)/SR; src=((ph%1)**3.2-.2)+.55*(((ph*.5)%1)**5-.15); am=1-.62*(.5+.5*np.sin(TAU*np.cumsum(rough*(1+.25*jit))/SR))**1.6; br=noise(d)*(.25+.75*(ph%1<.38))
    x=src*am+air*br*am; o=np.interp(u,[0,.2,.75,1],[.3,1,.8,.2])*open_; y=0
    for fc,bw,g in((230+420*open_,150,1.),(720+650*open_,240,.85),(1750+700*open_,420,.42),(3100,800,.20)): y=y+bp(x,max(60,fc-bw),fc+bw)*g
    y=y+lp(x,170)*.9; y=np.tanh(nrm(y)*drive); e=np.minimum(1,t/att)*np.minimum(1,(d-t)/rel); return nrm(y*e)
def roar(d=1.4): a=growl(d,92,58,31,1.,.6,.09,.5,4.2); b=growl(d,61,40,23,.7,.3,.12,.5,3.); return nrm(rev(a+.7*b,1.8,.35))
def hiss(d=.6): t=tt(d); return nrm(bp(noise(d),1800,8500)*np.minimum(1,t/.03)*np.exp(-t*4)+.5*growl(d,120,85,40,.8,.6,.02,.3))
def splash(d=1.1,b=1.): t=tt(d); x=bp(noise(d),350,5200)*np.exp(-t*5.5/b)+.8*lp(noise(d),420)*np.exp(-t*11); 
def splash(d=1.1,b=1.):
    t=tt(d); x=bp(noise(d),350,5200)*np.exp(-t*5.5/b)+.8*lp(noise(d),420)*np.exp(-t*11)
    for i in range(int(26*b)): s=rng.uniform(.05,d*.8); f=rng.uniform(500,1700); q=tt(.05); g=np.sin(TAU*(f*q+f*4*q*q))*np.exp(-q*70); i0=int(s*SR); g=g[:len(x)-i0]; x[i0:i0+len(g)]+=g*.35*np.exp(-s*2)
    return nrm(x)
def step(leaf=1.): d=.16; t=tt(d); return nrm(lp(noise(d),240)*np.exp(-t*45)+leaf*.35*hp(noise(d),1900)*np.exp(-t*38)*(rng.random(len(t))>.4))
def saw(f,d,det=.006): t=tt(d); return sum(((f*(1+k*det)*t+rng.random())%1)*2-1 for k in(-1,0,1))/3
def pad(fs,d,cut=900,a=.4,r=.6): t=tt(d); x=sum(saw(f,d) for f in fs); x=lp(x,cut); return nrm(x*np.minimum(1,t/a)*np.minimum(1,(d-t)/r))
def pluck(f,d=.32): t=tt(d); return nrm(lp(saw(f,d),1700)*np.exp(-t*13))
def bell(f,d=1.4): t=tt(d); return nrm(sum(np.sin(TAU*f*m*t)*np.exp(-t*k)*g for m,k,g in((1,3,1),(2.01,4.5,.5),(2.99,6,.3),(4.2,9,.2))))
# ---------- ambience
n=noise(T); amb=lp(n,520)*.5; cr=np.zeros(N); t=tt(T)
for f,r,g in((4150,17.,.5),(4680,23.,.35),(3560,11.,.4)): cr+=np.sin(TAU*f*t)*(np.maximum(0,np.sin(TAU*r*t))**3)*(.5+.5*np.sin(TAU*.13*t+f))*g
put('amb',nrm(amb),0,.30); put('amb',nrm(cr),0,.055,-.3); put('amb',np.roll(nrm(cr),9000),0,.045,.4)
for i in range(46):
    s=rng.uniform(0,53); f=rng.uniform(1500,3600); d=rng.uniform(.08,.3); q=tt(d); k=rng.integers(1,4); w=np.sin(TAU*np.cumsum(f*(1+.22*np.sin(TAU*q/d*k)))/SR)*np.sin(np.pi*q/d)**1.5; put('amb',rev(w,1.4,.8),s,rng.uniform(.02,.06),rng.uniform(-.9,.9))
night=np.zeros(N); 
for f,r in((2350,2.3),(5200,31.)): night+=np.sin(TAU*f*t)*(np.maximum(0,np.sin(TAU*r*t))**4)
g=np.interp(t,[0,53.6,54.2,60],[0,0,1,1]); put('amb',nrm(night)*g,0,.075,.2)
void=np.interp(t,[18.1,18.3,23.65,23.75],[1,.05,.05,1]); bus['amb']*=void[:,None]
# ---------- music
D=36.71; notes=lambda *s:[D*2**(k/12) for k in s]
put('mus',pad(notes(0,12,13),4.4,420,.3,.4),0,.34); put('mus',bell(D*2**(49/12),2.2),.0,.10,.3)
for k in range(5): put('mus',heart(),.35+k*.78,.62)
put('sfx',riser(.9),3.3,.30)
def beat(t0,t1,bpm,g=.5,dens=1):
    b=60/bpm/2; k=0; s=t0
    while s<t1-.05:
        m=k%8; 
        if m in(0,3,6): put('mus',taiko(1. if m==0 else 1.25),s,g*(1. if m==0 else .72),rng.uniform(-.2,.2))
        if dens and m%2==1: put('mus',tick(),s,g*.24,.3)
        if dens>1: put('mus',tick(5200,.03),s+b/2,g*.13,-.3)
        s+=b; k+=1
def bass(t0,t1,bpm,seq,g=.3):
    b=60/bpm/2; k=0; s=t0
    while s<t1-.05: f=D*2*2**(seq[(k//8)%len(seq)]/12); put('mus',pluck(f*(2 if k%4==2 else 1),b*1.6),s,g*(1 if k%2==0 else .62)); s+=b; k+=1
beat(4.15,18.2,152,.50,2); bass(4.15,18.2,152,[0,0,1,-2],.30); put('mus',pad(notes(12,24,27),4.1,700,.05,.3),4.15,.15); put('mus',pad(notes(13,25,28),3.4,800,.1,.3),8.3,.15); put('mus',pad(notes(10,22,25),6.5,800,.1,.3),11.7,.15)
put('mus',pad(notes(0,1,12),5.4,300,.2,.2),18.25,.40)
for k in range(5): put('mus',heart(),18.4+k*.62,.55)
put('sfx',riser(1.7),20.15,.34)
beat(24.95,41.1,112,.40,1); bass(24.95,41.1,112,[0,0,3,-2],.25); 
for k,(a,c) in enumerate(((24.95,(12,19,24,27)),(29.5,(13,20,25,28)),(32.2,(12,19,24,27)),(37.2,(10,17,22,26)))): put('mus',pad(notes(*c),(29.5,32.2,37.2,41.2)[k]-a+.2,760,.25,.3),a,.13)
put('mus',pad(notes(0,1,13),1.4,500,.05,.2),43.9,.30); put('sfx',riser(1.05),43.95,.34)
beat(46.3,50.1,160,.52,2); bass(46.3,50.1,160,[0,1],.32)
put('mus',pad(notes(12,24,28,31,36),4.4,1500,.5,.9),50.0,.26)
for k,s in enumerate((24,28,31,36,40,36,31,28)): put('mus',rev(pluck(D*2*2**(s/12),.6),1.5,.6),50.25+k*.42,.12,(-1)**k*.4)
put('mus',pad(notes(0,1,12),6.6,330,.5,.35),53.7,.42); 
for k,s in enumerate((49,48,49,43)): put('mus',rev(bell(D*2**(s/12),1.8),2.,.7),54.3+k*1.35,.07,(-1)**k*.5)
for k in range(5): put('mus',heart(),55.2+k*(.95-.08*k),.35+.08*k)
put('sfx',riser(1.5),58.4,.42)
# ---------- effects, locked to picture
put('sfx',growl(1.9,44,38,22,.25,.25,.3,.6),.25,.34); put('sfx',boom(),.0,.50)
for a in(2.25,5.6,8.3,9.85,11.7,14.3,29.5,32.2,34.1,37.2,39.1,41.2,46.3,47.9): put('sfx',whoosh(.42),a-.26,.24,rng.uniform(-.4,.4))
put('sfx',boom(1.2),4.15,.5)
for s in np.arange(4.2,9.8,.29): put('sfx',step(),s,.26,rng.uniform(-.15,.15))
for s in np.arange(4.4,9.8,.42):
    for o in(0,.05,.20,.26): put('sfx',step(.6),s+o,.20,-.4)
for s in np.arange(9.88,11.65,.33):
    for o in(0,.035,.16,.20): put('sfx',lp(step(.7),900),s+o,.46,rng.uniform(-.3,.3))
put('sfx',growl(1.1,70,55,28,.5,.5),4.5,.24,-.4); put('sfx',boom(1.5),6.96,.55); put('sfx',nrm(np.sin(TAU*np.cumsum(np.linspace(900,180,int(.35*SR)))/SR)*np.exp(-tt(.35)*7)),6.96,.16)
for k in range(5): put('sfx',heart(),7.1+k*.24,.42)
put('sfx',whoosh(1.5,180,2600,.75),9.85,.34)
for s in np.arange(11.85,14.2,.21): put('sfx',bp(noise(.12),900,4200)*env(.12,.004,.05),s,.10,.2)       # claws on bark
put('sfx',growl(1.3,66,50,26,.5,.4),12.5,.30)
for s in(14.32,14.64,14.97,15.29,15.62,15.94,16.2): put('sfx',splash(.7,.7),s,.24,rng.uniform(-.4,.4))
put('sfx',roar(.8),16.75,.34,.2); put('sfx',splash(1.6,2.),17.07,.62); put('sfx',boom(1.),17.07,.45); put('sfx',crunch(),17.12,.20)
for s in(17.4,17.62,17.85): put('sfx',splash(.6,.8),s,.26)
for s in(18.45,19.0,19.7,20.3): put('sfx',nrm(np.sin(TAU*1250*tt(.07))*np.exp(-tt(.07)*50)),s,.07)      # scanner blips
put('sfx',growl(1.6,58,72,25,.7,.4,.5,.1),20.25,.34); put('sfx',boom(2.6,120,26),21.87,.95); put('sfx',crunch(),21.86,.80); put('sfx',nrm(np.sin(TAU*6100*tt(1.8))*np.exp(-tt(1.8)*2.2)),21.95,.035)
d=1.25; q=tt(d); rw=nrm(sum(np.sin(TAU*np.cumsum(f*(1+1.3*q/d)*(1+.10*np.sign(np.sin(TAU*19*q))))/SR) for f in(620,933,1410))*.35+bp(noise(d),1500,6500)*.5*(.6+.4*np.sin(TAU*24*q)))*np.minimum(1,np.minimum(q/.03,(d-q)/.08)); put('sfx',rw,23.7,.24)
put('sfx',boom(1.6),24.95,.62)
for s,p in((27.35,0),(32.37,2),(37.42,4)): put('sfx',boom(1.1),s,.55); put('sfx',rev(bell(D*2**((36+p)/12),1.),1.2,.4),s,.16)
put('sfx',hp(noise(.5),4200)*env(.5,.002,.12),28.15,.10)                                      # freeze crackle
put('sfx',nrm(saw(105,.32)*np.exp(-tt(.32)*5)),28.72,.20)                                     # wrong-answer buzz
for s in np.arange(29.6,31.2,.40): put('sfx',lp(step(1.),2500),s,.10,.5)
put('sfx',growl(1.,75,60,28,.8,.5,.1,.2),31.2,.42,.3); put('sfx',boom(.9),32.15,.4)
for s in np.arange(34.3,37.,.62): put('sfx',step(1.),s,.15,-.2)
for k in range(6): put('sfx',nrm(np.sin(TAU*(880+110*k)*tt(.09))*np.exp(-tt(.09)*35)),35.70+k*.09,.07)
put('sfx',growl(1.35,68,56,27,.6,.55,.25,.3),37.75,.46); put('sfx',whoosh(.4),39.15,.40); put('sfx',boom(1.),39.42,.5); put('sfx',bp(noise(.5),1500,7000)*env(.5,.05,.2),39.85,.12)
put('sfx',roar(1.55),42.48,.95); put('sfx',boom(1.8,80,30),42.55,.5)
put('sfx',growl(.95,50,54,24,.35,.3,.3,.1),43.98,.40); put('sfx',whoosh(1.1,140,2400,.8),44.9,.50); put('sfx',lp(roar(1.45),3200),45.0,.72); put('sfx',boom(1.5),46.28,.70)
put('sfx',growl(1.4,80,66,30,.8,.5,.05,.3),46.4,.34,.3)
for s in(46.5,46.85,47.3): put('sfx',lp(noise(.12),500)*env(.12,.003,.05),s,.18)
for s in(48.42,48.60,49.18): put('sfx',nrm(np.sin(TAU*1900*tt(.06))*np.exp(-tt(.06)*40)),s,.13)
put('sfx',growl(1.4,64,58,28,.6,.5,.1,.1),47.95,.26); put('sfx',taiko(.8),49.45,.9); put('sfx',crunch()*np.exp(-tt(.9)*22),49.45,.35); put('sfx',boom(1.),49.45,.6); put('sfx',hiss(.65),49.55,.42)
for s in np.arange(50.8,53.6,.36): put('sfx',lp(step(1.),2600),s,.09,.2)
for s in np.arange(53.9,57.4,.53): put('sfx',step(1.),s,.13,rng.uniform(-.2,.2))
put('sfx',nrm(np.sin(TAU*np.cumsum(np.linspace(196,185,int(1.6*SR)))/SR)*np.sin(TAU*np.cumsum(np.linspace(277,294,int(1.6*SR)))/SR)*env(1.6,.02,.8)),55.10,.16); put('sfx',boom(1.4,70,28),55.10,.42)
put('sfx',growl(2.6,42,37,21,.25,.25,.6,.4),57.35,.46)
# ---------- narration
seg=json.load(open('vo_am_michael.json')); vo,sr=sf.read('vo_am_michael.wav'); vo=resample_poly(vo,2,1); SH=dict(zip('1 2 3 4 5 6 7 8 9 10 11a 11 12 13'.split(),(.13,.13,.48,.73,.93,1.13,2.03,2.03,2.23,2.43,3.43,4.43,4.93,5.23))); v=np.zeros(N); out=[]
for s in seg:
    k=s['id'] if s['id'] in SH else s['id'][:-1]; a,b=int(s['t0']*SR),int(s['t1']*SR); i=a+int(SH[k]*SR); x=vo[a:b]; v[i:i+len(x)]+=x; out.append(dict(id=s['id'],text=s['text'],t0=s['t0']+SH[k],t1=s['t1']+SH[k]))
json.dump(out,open('vo_timeline.json','w'),indent=0); v=hp(v,85); v=v+.35*bp(v,2600,6500)+.18*bp(v,110,240); e=np.sqrt(lp(v**2,18,1).clip(1e-9)); v=v*np.minimum(1,(.075/np.maximum(e,1e-4))**.45*1.0+0.0*e); v=nrm(np.tanh(nrm(v)*1.7)); rv=rev(v,.5,.05)[:N]; bus['voc'][:,0]=bus['voc'][:,1]=rv
act=lp((np.abs(v)>.02).astype(float),5,1).clip(0,1); act=np.maximum(act,np.roll(act,-int(.06*SR))); duck=lambda a:(1-a*act)[:,None]
# arrangement: pull the bed out right before the big moments so they land
KM=[(0,1),(2.1,1),(4.0,.55),(4.15,1.15),(13.9,1.15),(14.3,.95),(18.2,.95),(18.4,.70),(20.9,.75),(21.45,.10),(21.86,.04),(21.88,1.1),(23.2,.75),(23.7,.12),(24.9,.12),(24.95,.95),(27.9,.85),(28.10,.05),(28.62,.05),(28.75,.70),(31.9,.80),(32.2,.65),(37.1,.60),(37.3,.90),(42.4,1.05),(43.85,1.0),(43.98,.08),(44.80,.08),(45.0,1.2),(49.9,1.2),(50.3,.70),(53.6,.55),(53.85,.10),(55.05,.10),(55.12,.75),(58.2,.70),(59.6,.35),(60,.2)]
KA=[(0,1),(21.3,1),(21.6,.2),(21.9,.8),(23.7,.1),(24.95,1),(28.05,1),(28.12,.25),(28.62,.25),(28.9,1),(43.9,1),(44.0,.45),(44.85,.35),(45.1,1),(53.7,1),(54,1.5),(60,1.3)]
au=lambda K:np.interp(np.arange(N)/SR,*zip(*K))[:,None]
mix=bus['voc']*.80+bus['amb']*duck(.3)*.46*au(KA)+bus['mus']*duck(.50)*.60*au(KM)+bus['sfx']*duck(.36)*.80
f=np.ones(N); f[:480]=np.linspace(0,1,480); f[-2400:]=np.linspace(1,0,2400); mix*=f[:,None]; mix=np.where(np.abs(mix)<.7,mix,np.sign(mix)*(.7+.3*np.tanh((np.abs(mix)-.7)/.3))); mix/=np.abs(mix).max()/.95; sf.write('mix_raw.wav',mix,SR)
L=lambda x,a,b:20*np.log10(np.sqrt((x[int(a*SR):int(b*SR)]**2).mean())+1e-9)
print('sec  voc   mus   sfx   amb   (dB rms)'); [print(a,*(round(L(bus[k]*g,a,a+4),1) for k,g in(('voc',.8),('mus',.66),('sfx',.74),('amb',.5)))) for a in range(0,60,4)]
