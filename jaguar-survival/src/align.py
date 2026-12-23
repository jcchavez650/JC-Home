import json,re,numpy as np,soundfile as sf
from scipy.signal import resample_poly
from pocketsphinx import Decoder
seg=json.load(open('vo_am_michael.json')); tl={s['id']:s for s in json.load(open('vo_timeline.json'))}; vo,sr=sf.read('vo_am_michael.wav'); d=Decoder(samprate=16000,loglevel='FATAL',bestpath=False); out=[]; bad=[]
free=Decoder(samprate=16000,loglevel='FATAL')
d.add_word('caimans','K EY M AH N Z',True); free.add_word('caimans','K EY M AH N Z',True)
for s in seg:
    x=resample_poly(vo[int(s['t0']*sr):int(s['t1']*sr)],2,3); x=np.r_[np.zeros(1600),x,np.zeros(1600)]; pcm=(x/np.abs(x).max()*26000).astype(np.int16).tobytes(); ws=re.findall(r"[A-Za-z']+",s['text']); t0=tl[s['id']]['t0']
    d.set_align_text(' '.join(w.lower() for w in ws)); d.start_utt(); d.process_raw(pcm,full_utt=True); d.end_utt(); w=[(q.word,q.start_frame/100-.1,(q.end_frame+1)/100-.1) for q in (d.seg() or []) if not q.word.startswith('<') and q.word not in('(NULL)','<sil>') and '[' not in q.word]
    free.start_utt(); free.process_raw(pcm,full_utt=True); free.end_utt(); hyp=free.hyp().hypstr if free.hyp() else ''
    if len(w)!=len(ws):
        bad.append(s['id']); L=np.array([len(q)+1.5 for q in ws]); c=np.r_[0,np.cumsum(L)]/L.sum()*(s['t1']-s['t0']); w=[(q,c[i],c[i+1]) for i,q in enumerate(ws)]
    toks=s['text'].split(); assert len(toks)==len(ws),(toks,ws)
    out+=[dict(w=tk,t0=round(t0+a,3),t1=round(t0+b,3),seg=s['id']) for tk,(_,a,b) in zip(toks,w)]; print(s['id'],'|',s['text'],'|',hyp)
json.dump(out,open('words.json','w'),indent=0); print('fallback',bad)
