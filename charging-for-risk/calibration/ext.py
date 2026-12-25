import numpy as np, copy, json
base_pods={
 'A':dict(size=30,mu=0.060,b=0.35,idio=0.05,jump=-0.06,phi=0.15,h=0.00,mism=0.0,op=0.002,ops=0.003),
 'B':dict(size=30,mu=0.120,b=1.10,idio=0.09,jump=-0.22,phi=0.13,h=0.05,mism=0.3,op=0.004,ops=0.004),
 'C':dict(size=40,mu=0.090,b=0.85,idio=0.06,jump=-0.20,phi=0.12,h=0.12,mism=0.6,op=0.003,ops=0.004)}
N=2_000_000; rf=0.04; alpha=0.99; prun=0.10
rng=np.random.default_rng(20261225)
Zf=rng.standard_normal(N); U=rng.random(N); E={k:rng.standard_normal(N) for k in 'ABC'}
def bucket(S):
    for lo,add in [(0.45,0.50),(0.30,0.25),(0.15,0.10)]:
        if S>=lo: return add
    return 0.0
def run(pods,kappa=0.10,fvol=0.10,pjump=0.05,fixed=None):
    J=(U<pjump).astype(float); F=Zf*fvol
    R={k:p['mu']+p['b']*F+p['idio']*E[k]+p['jump']*J for k,p in pods.items()}
    m=int(N*(1-alpha))
    def cap(rates):
        S={k:np.maximum((1-p['phi'])*(1+rates[k])-(1+R[k]),0)*p['size'] for k,p in pods.items()}
        L=sum(S.values()); t=np.argpartition(-L,m)[:m]; C=L[t].mean()
        return C,{k:S[k][t].mean() for k in pods},{k:S[k].mean() for k in pods}
    def charges(r):
        C,eul,EL=cap(r); out={}
        for k,p in pods.items():
            f=(1-p['phi'])*p['size']; S=eul[k]/C
            out[k]=rf+EL[k]/f+kappa*eul[k]/f+kappa*bucket(S)*eul[k]/f+prun*p['h']*p['mism']+p['ops']+p['op']+0.05*max(p['b']-1,0)
        return out
    r={k:0.08 for k in pods}; it=0
    for it in range(1,60):
        new=charges(r); d=max(abs(new[k]-r[k]) for k in pods); r=new
        if d<1e-7: break
    def roc(rates):
        C,eul,EL=cap(rates); inc=0; sur=0
        for k,p in pods.items():
            f=(1-p['phi'])*p['size']
            inc+=f*(rates[k]-rf)-EL[k]-f*(p['op']+p['ops']+prun*p['h']*p['mism']); sur+=bucket(eul[k]/C)*eul[k]
        return inc/(C+sur)
    res=dict(rates=r,iters=it,roc_fair=roc(r),roc_flat=roc({k:0.08 for k in pods}))
    if fixed: res['roc_fixed']=roc(fixed)
    return res
out={}
b=run(copy.deepcopy(base_pods)); out['base']=b
for kap in (0.08,0.12): out[f'kappa{kap}']=run(copy.deepcopy(base_pods),kappa=kap)
for dphi in (-0.02,0.02):
    p=copy.deepcopy(base_pods)
    for k in p: p[k]['phi']+=dphi
    out[f'phi{dphi:+}']=run(p)
out['calm']=run(copy.deepcopy(base_pods),fvol=0.08,pjump=0.02,fixed=b['rates'])
out['stress']=run(copy.deepcopy(base_pods),fvol=0.15,pjump=0.15,fixed=b['rates'])
for k,v in out.items():
    print(k,{p:round(x*100,2) for p,x in v['rates'].items()},'it',v['iters'],'rocfair',round(v['roc_fair']*100,1),'rocflat',round(v['roc_flat']*100,1),'rocfixed',round(v.get('roc_fixed',np.nan)*100,1))
json.dump(out,open('ext.json','w'),default=float,indent=1)
