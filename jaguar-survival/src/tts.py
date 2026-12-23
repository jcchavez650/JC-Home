import numpy as np, soundfile as sf, json, sys, os
from kokoro_onnx import Kokoro
V='am_michael am_puck am_fenrir'.split()
np.savez('voices.npz',**{v:np.fromfile(f'x_kjs/package/voices/{v}.bin',dtype=np.float32).reshape(-1,1,256) for v in V})
os.replace('voices.npz','voices.bin')
k=Kokoro('kokoro.onnx','voices.bin')
L=[("1a","If you ever lock eyes with a jaguar,",.10),("1b","your first instinct will get you killed.",.28),
("2a","Because the second you run,",.08),("2b","it stops seeing a person, and starts seeing prey.",.28),
("3a","And you can't outrun it.",.08),("3b","It hits fifty miles an hour.",.25),
("4a","Climb a tree?",.12),("4b","It climbs better than you.",.25),
("5a","Jump in a river?",.12),("5b","It hunts in there. It literally eats caimans.",.28),
("6a","And while other big cats go for the throat,",.08),("6b","a jaguar bites straight through the skull.",.55),
("7a","So let's rewind,",.08),("7b","because there is a way to survive this.",.30),
("8a","Step one. Freeze.",.18),("8b","Do not run, and never turn your back,",.05),("8c","because it attacks from behind.",.30),
("9a","Step two. Keep your eyes on it,",.05),("9b","and back away slowly, so it always has a way out.",.30),
("10a","Step three. If it shows its teeth, get big!",.12),("10b","Arms up, grab a branch,",.06),("10c","and if that fails, shout!",.75),
("11a","And if it still attacks?",.18),("11b","Protect your neck, and fight back.",.10),("11c","Go for the eyes, and the nose.",.35),
("12a","The good news? Jaguars almost never attack people.",.30),
("13a","The bad news?",.15),("13b","One could be watching you right now,",.10),("13c","and you'd never even know.",.0)]
v=sys.argv[1]; sp=float(sys.argv[2])
out=[];t=0.12;seg=[];out.append(np.zeros(int(.12*24000)))
for i,x,g in L:
    a,sr=k.create(x,voice=v,speed=sp,lang='en-us')
    e=np.convolve(np.abs(a),np.ones(240)/240,'same'); idx=np.where(e>.012)[0]; a=a[max(0,idx[0]-360):idx[-1]+900]
    f=np.ones(len(a)); f[:120]=np.linspace(0,1,120); f[-480:]=np.linspace(1,0,480); a=a*f
    seg.append(dict(id=i,text=x,t0=round(t,3),t1=round(t+len(a)/sr,3))); out+= [a,np.zeros(int(g*sr))]; t+=len(a)/sr+g
sf.write(f'vo_{v}.wav',np.concatenate(out),24000); json.dump(seg,open(f'vo_{v}.json','w'),indent=0)
print(v,sp,'total',round(t,2)); 
if v=='am_michael': [print(s['id'],s['t0'],s['t1'],s['text']) for s in seg]
