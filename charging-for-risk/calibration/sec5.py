import numpy as np, json
exec(open('sim.py').read().split("r,comp,(Ctot,eul,sa,EL)=fair()")[0])
r,comp,(Ctot,eul,sa,EL)=fair()
S={k:shortfall(k,r[k]) for k in pods}; L=sum(S.values())
cov={k:np.cov(S[k],L)[0,1]/L.var() for k in pods}
expo={k:pods[k]['size']*pods[k]['b'] for k in pods}; te=sum(expo.values())
ind={k:expo[k]/te for k in pods}
# indicator share including the crowding jump channel: equal-weight two channels (factor, jump)
jexp={k:pods[k]['size']*abs(pods[k]['jump']) for k in pods}; tj=sum(jexp.values())
ind2={k:0.5*expo[k]/te+0.5*jexp[k]/tj for k in pods}
es={k:eul[k]/Ctot for k in pods}
res=dict(cov=cov,ind=ind,ind2=ind2,es=es)
for n,d in res.items(): print(n,{k:round(v*100,1) for k,v in d.items()})
# cliff: B surcharge at 50% vs 25% bucket, contribution fixed
fundB=(1-pods['B']['phi'])*pods['B']['size']
print('B surcharge 50%',kappa*0.5*eul['B']/fundB*100,'25%',kappa*0.25*eul['B']/fundB*100)
# hedge example, linear losses (Prop 5)
A1=A2=50; b1,b2=1.0,-0.4; sF=0.10; s1,s2=0.05,0.03
VarL=(A1*b1+A2*b2)**2*sF**2+A1**2*s1**2+A2**2*s2**2
c1=(A1*b1*(A1*b1+A2*b2)*sF**2+A1**2*s1**2)/VarL; c2=(A2*b2*(A1*b1+A2*b2)*sF**2+A2**2*s2**2)/VarL
absind2=abs(A2*b2)/(abs(A1*b1)+abs(A2*b2))
sd_alone=np.sqrt((A1*b1)**2*sF**2+A1**2*s1**2); sd_both=np.sqrt(VarL)
print('hedge shares',c1,c2,'clamped/abs indicator',absind2,'VarL',VarL,'sd pod1 alone',sd_alone,'sd both',sd_both)
json.dump(dict(res=res),open('sec5.json','w'),default=float)
