import numpy as np, json
rng=np.random.default_rng(20261225)
N=2_000_000
rf=0.04; kappa=0.10; alpha=0.99
pods={
 'A':dict(size=30,mu=0.060,b=0.35,idio=0.05,jump=-0.06,phi=0.15,h=0.00,mism=0.0,op=0.002,ops=0.003),
 'B':dict(size=30,mu=0.120,b=1.10,idio=0.09,jump=-0.22,phi=0.13,h=0.05,mism=0.3,op=0.004,ops=0.004),
 'C':dict(size=40,mu=0.090,b=0.85,idio=0.06,jump=-0.20,phi=0.12,h=0.12,mism=0.6,op=0.003,ops=0.004)}
pjump=0.05; prun=0.10
F=rng.standard_normal(N)*0.10
J=(rng.random(N)<pjump).astype(float)
R={}
for k,p in pods.items():
    R[k]=p['mu']+p['b']*F+p['idio']*rng.standard_normal(N)+p['jump']*J
def shortfall(k,r):
    p=pods[k]; D=(1-p['phi'])*(1+r); V=1+R[k]
    return np.maximum(D-V,0)*p['size']        # platform loss, currency units
# capital: ES at alpha of platform loss; Euler contributions E[S_i | L>=VaR]
def capital(rates):
    S={k:shortfall(k,rates[k]) for k in pods}
    L=sum(S.values()); m=int(N*(1-alpha))
    tail=np.argpartition(-L,m)[:m]
    Ctot=L[tail].mean()
    eul={k:S[k][tail].mean() for k in pods}
    sa={k:np.sort(S[k])[-m:].mean() for k in pods}
    EL={k:S[k].mean() for k in pods}
    return Ctot,eul,sa,EL
def bucket(S):
    # G-SIB-style surcharge buckets on systemic score (share of platform tail loss)
    for lo,add in [(0.45,0.50),(0.30,0.25),(0.15,0.10)]:
        if S>=lo: return add
    return 0.0
def fair(iters=40):
    r={k:0.08 for k in pods}
    for _ in range(iters):
        Ctot,eul,sa,EL=capital(r)
        new={};comp={}
        for k,p in pods.items():
            fund=(1-p['phi'])*p['size']
            S=eul[k]/Ctot
            el=EL[k]/fund; cap=kappa*eul[k]/fund; sysm=kappa*bucket(S)*eul[k]/fund
            div=kappa*(sa[k]-eul[k])/fund
            lam=prun*p['h']*p['mism']; psi=p['ops']; o=p['op']
            P=0.5*max(p['b']-1.0,0)*0.10
            spec=rf+el+cap+sysm+lam+psi+o
            new[k]=spec+P
            comp[k]=dict(rf=rf,EL=el,cap=cap,sys=sysm,lam=lam,psi=psi,o=o,P=P,specific=spec,final=spec+P,score=S,bucket=bucket(S),div=div)
        if max(abs(new[k]-r[k]) for k in pods)<1e-7: break
        r=new
    return r,comp,capital(r)
r,comp,(Ctot,eul,sa,EL)=fair()
def roc(rates):
    Ct,eu,s,el=capital(rates)
    inc=0; sur=0
    for k,p in pods.items():
        fund=(1-p['phi'])*p['size']
        inc+=fund*(rates[k]-rf)-el[k]-fund*(p['op']+p['ops'])-fund*prun*p['h']*p['mism']
        sur+=bucket(eu[k]/Ct)*eu[k]
    return inc/(Ct+sur), Ct+sur
flat={k:0.08 for k in pods}
roc_fair,Cf=roc(r); roc_flat,Cfl=roc(flat)
# break-even flat rate on full pool
lo,hi=0.0,0.3
for _ in range(50):
    m=(lo+hi)/2; rr,_=roc({k:m for k in pods})
    (lo:=m) if rr<kappa else (hi:=m)
be_pool=(lo+hi)/2
# pool without A
saved={k:pods[k] for k in pods}
out=dict(rates=r,comp=comp,Ctot=Ctot,eul=eul,sa=sa,EL=EL,roc_fair=roc_fair,roc_flat=roc_flat,cap_fair=Cf,cap_flat=Cfl,be_pool=be_pool)
# cross subsidy at flat 8%
fundings={k:(1-p['phi'])*p['size'] for k,p in pods.items()}
out['subsidy']={k:fundings[k]*(0.08-r[k]) for k in pods}
out['fund']=fundings
del pods['A']
lo,hi=0.0,0.4
for _ in range(50):
    m=(lo+hi)/2; rr,_=roc({k:m for k in pods})
    (lo:=m) if rr<kappa else (hi:=m)
out['be_noA']=(lo+hi)/2
json.dump(out,open('out.json','w'),indent=1,default=float)
for k in comp: print(k,{a:round(b*100,2) for a,b in comp[k].items()})
print('roc fair',roc_fair,'flat',roc_flat,'be pool',be_pool,'be noA',out['be_noA'])
print('subsidy',out['subsidy'],'Ctot',Ctot,'eul',eul,'sa',sa)
del pods['C']
lo,hi=0.0,0.5
for _ in range(50):
    m=(lo+hi)/2; rr,_=roc({k:m for k in pods})
    (lo:=m) if rr<kappa else (hi:=m)
print('be_Bonly',(lo+hi)/2)
