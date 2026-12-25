import json, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.stats import norm
plt.rcParams.update({'font.family':'serif','font.serif':['Latin Modern Roman','CMU Serif','DejaVu Serif'],'mathtext.fontset':'cm','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':0.6,'xtick.major.width':0.6,'ytick.major.width':0.6,'legend.frameon':False})
NAVY='#1f3b5c'; GREY='#8a8f98'; RED='#b5483a'; LIGHT='#c9d3df'
out=json.load(open('out.json')); D='../paper/figures/'
# Fig 1: risk shifting, Gaussian, per unit of allocation
phi=0.12; rbar=0.08; rf=0.04; kappa=0.10; a=0.99
s=np.linspace(0.02,0.30,6000)
mu=0.04+0.60*s-3.0*s**2
def put(Dface,m,sd):  # E[(D-V)^+], V=1+R ~ N(1+m, sd)
    z=(Dface-(1+m))/sd; return (Dface-(1+m))*norm.cdf(z)+sd*norm.pdf(z)
def es_short(Dface,m,sd): # exact ES_a of (D-V)^+
    mX=Dface-(1+m); q=mX+sd*norm.ppf(a)
    es=mX+sd*norm.pdf(norm.ppf(a))/(1-a)
    ePlus=mX*norm.cdf(mX/sd)+sd*norm.pdf(mX/sd)
    return np.where(q>=0,es,ePlus/(1-a))
Dflat=(1-phi)*(1+rbar)
pod_flat=(1+mu)-Dflat+put(Dflat,mu,s)
cost=(1-phi)*(1+rf)
surplus=(1+mu)-cost-kappa*es_short(cost,mu,s)
fig,ax=plt.subplots(figsize=(5.2,2.9))
ax.plot(s*100,(pod_flat-pod_flat.max())*100,color=RED,lw=1.4,label='Pod payoff, flat charge')
ax.plot(s*100,(surplus-surplus.max())*100,color=NAVY,lw=1.4,label='Pod payoff, risk-based charge')
for y,c in [(pod_flat,RED),(surplus,NAVY)]:
    i=y.argmax(); ax.axvline(s[i]*100,color=c,lw=0.7,ls=':')
ax.set_xlabel(r'Volatility chosen by the pod, $\sigma$ (%)'); ax.set_ylabel('Payoff relative to its peak\n(% of allocation)')
ax.set_ylim(-4,0.6); ax.legend(loc='lower right',fontsize=8)
i1=pod_flat.argmax(); i2=surplus.argmax()
ax.annotate(r'$\sigma^{F}$',(s[i1]*100,0.2),color=RED,ha='center',fontsize=9)
ax.annotate(r'$\sigma^{*}$',(s[i2]*100,0.2),color=NAVY,ha='center',fontsize=9)
fig.tight_layout(); fig.savefig(D+'fig1_risk_shifting.pdf'); plt.close()
print('sigma flat',s[i1],'sigma fair',s[i2])
# Fig 2: rate build-up per pod, grouped into the three pillars plus add-ons
c=out['comp']
groups=[('Funding and expected loss',lambda d:d['rf']+d['EL'],'#c9d3df'),
        ('Marginal capital',lambda d:d['cap'],'#5f7ea3'),
        ('Systemic surcharge',lambda d:d['sys'],NAVY),
        ('Other add-ons',lambda d:d['lam']+d['psi']+d['o']+d['P'],'#b9b07a')]
fig,ax=plt.subplots(figsize=(5.2,3.0)); x=np.arange(3); bottom=np.zeros(3)
for l,f,cl in groups:
    v=np.array([f(c[p])*100 for p in 'ABC']); ax.bar(x,v,0.55,bottom=bottom,color=cl,label=l,edgecolor='white',lw=0.4); bottom+=v
for i,p in enumerate('ABC'): ax.text(i,bottom[i]+0.25,f"{c[p]['final']*100:.2f}%",ha='center',fontsize=8.5)
ax.axhline(8,color=GREY,ls='--',lw=0.9); ax.text(-0.42,8.25,'flat 8%',color=GREY,fontsize=8,ha='left')
ax.set_xticks(x); ax.set_xticklabels(['Pod A\nconservative','Pod B\nlevered,\ncrowded','Pod C\nlarge,\ninterconnected'])
ax.set_ylabel('Charge on funded capital (%)'); ax.set_ylim(0,14)
ax.legend(fontsize=7.5,loc='upper left',bbox_to_anchor=(1.0,1.0))
fig.tight_layout(); fig.savefig(D+'fig2_rate_stack.pdf'); plt.close()
# Fig 3: cross-subsidy and unravelling
fig,(a1,a2)=plt.subplots(1,2,figsize=(5.6,2.6))
sub=[out['subsidy'][p] for p in 'ABC']
a1.bar(['A','B','C'],sub,color=[NAVY if v>0 else RED for v in sub],width=0.55)
a1.axhline(0,color='black',lw=0.5); a1.set_ylim(-1.35,1.15); a1.set_ylabel('Annual transfer at flat 8%\n(currency units)'); a1.set_title('(a) Cross-subsidy',fontsize=9)
for i,v in enumerate(sub): a1.text(i,v+(0.08 if v>0 else -0.18),f"{v:+.2f}",ha='center',fontsize=8)
a2.bar(['All pods','After A exits'],[out['be_pool']*100,out['be_noA']*100],color=[LIGHT,GREY],width=0.55)
for i,v in enumerate([out['be_pool']*100,out['be_noA']*100]): a2.text(i,v+0.2,f"{v:.1f}%",ha='center',fontsize=8)
a2.set_ylabel('Break-even flat charge (%)'); a2.set_ylim(0,13); a2.set_title('(b) Unravelling',fontsize=9)
fig.tight_layout(); fig.savefig(D+'fig3_subsidy_unravelling.pdf'); plt.close()
