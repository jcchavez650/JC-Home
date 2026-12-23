import numpy as np, sys
sys.argv=['x']; import jaguar_build as J
J.P.clear(); V=J.V; e=lambda c,r,k=.05:J.P.append(('ell',0,k,(V(*c),V(*r),None))); c=lambda a,b,r1,r2,k=.04,sq=None:J.P.append(('cone',0,k,(V(*a),V(*b),r1,r2,sq)))
e((0,0,.0),(.42,.15,.095)); e((.33,0,.01),(.2,.105,.08)); c((-.3,0,0),(-.75,0,.0),.115,.062,.06,(1,.9,1)); c((-.75,0,0),(-1.25,0,.0),.062,.014,.04,(1,.6,1.2))
e((.58,0,.025),(.125,.085,.058),.03); c((.62,0,.005),(.90,0,-.003),.050,.036,.03,(1,1.15,.62)); e((.905,0,.004),(.032,.040,.024),.02)
for y in(1,-1): e((.575,.042*y,.072),(.032,.020,.020),.012); e((.918,.014*y,.022),(.012,.010,.010),.008); c((.25,.12*y,-.01),(.22,.24*y,-.07),.042,.028,.03); c((.22,.24*y,-.07),(.30,.28*y,-.10),.028,.022,.02); c((-.28,.11*y,-.01),(-.25,.24*y,-.06),.05,.032,.03); c((-.25,.24*y,-.06),(-.34,.28*y,-.10),.03,.022,.02)
base=J.sdf
def sdf(p,head=False):
    d=base(p); x,y,z=p.T; up=np.clip(z/.05,0,1); body=(x<.45); row=np.maximum(np.cos(y*115),0)**2; r=np.maximum(np.cos(x*105),0)**2; d=d-.011*row*r*up*body*(np.abs(y)<.12); cr=np.exp(-((np.abs(y)-.018*(x>-.8))/.009)**2)*np.maximum(np.cos(x*88),0)*(x<-.35)*up; d=d-.022*cr
    slit=np.maximum(np.abs(z+.006+.006*np.sin(x*40))-.0022,-(x-.56)); return np.maximum(d,-slit)
J.sdf=sdf; v,f,_=(*J.grid_mesh((-1.3,-.32,-.15),(.97,.32,.16),.0062,False),0); x,y,z=v.T
n=J.normals(v,False); rng=J.noise3(v,22,4); g=np.clip((n[:,2]+.35)/.7,0,1)[:,None]; band=np.clip(np.sin(x*17+J.noise3(v,9,2)*1.5)*1.5,0,1)[:,None]; col=np.array([.30,.27,.15])*(1-g)+(np.array([.060,.062,.032])*(1-.55*band))*g; col*=(1+.25*rng)[:,None]
for s in(1,-1): col[np.linalg.norm(v-V(.592,.050*s,.080),axis=1)<.0125]=(.45,.33,.04)
np.savez('caiman.npz',v=v,f=f,col=np.clip(col,.003,1)); print(v.shape)
