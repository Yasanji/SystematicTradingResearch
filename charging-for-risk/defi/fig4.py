import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'serif','font.serif':['Latin Modern Roman','CMU Serif','DejaVu Serif'],'mathtext.fontset':'cm','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':0.6,'legend.frameon':False})
r=pd.read_pickle('res2.pkl'); df=r['df']; g=r['g']
col={'BTC':'#1f3b5c','ETH':'#b5483a','Yield':'#b9b07a'}
fig,(a1,a2)=plt.subplots(1,2,figsize=(6.4,2.8),gridspec_kw={'width_ratios':[1.15,1]})
for ch,d in df.groupby('chan'):
    a1.scatter(d.spread,d.apy,s=12+np.sqrt(d.borrow)*6,color=col[ch],alpha=0.85,label={'BTC':'BTC collateral','ETH':'ETH collateral','Yield':'Yield-bearing collateral'}[ch],edgecolor='white',lw=0.5)
a1.set_xlabel('Ex-ante risk-based spread (%)'); a1.set_ylabel('Realised borrow rate (%)'); a1.set_xlim(-1,15.5); a1.set_ylim(3.5,9)
a1.legend(fontsize=7,loc='upper right'); a1.set_title('(a) Rates against ex-ante risk',fontsize=9)
cats=['borrow_sh','rev_sh','loss_sh','score']; labels=['Borrowing','Interest paid','Realised\ngap loss','Ex-ante\ntail share']
x=np.arange(len(cats)); bottom=np.zeros(len(cats))
for ch in ['BTC','ETH','Yield']:
    v=np.array([g.loc[ch,c] for c in cats]); a2.bar(x,v,0.6,bottom=bottom,color=col[ch],edgecolor='white',lw=0.4); 
    for i,(b,vv) in enumerate(zip(bottom,v)):
        if vv>6: a2.text(i,b+vv/2,f"{vv:.0f}",ha='center',va='center',fontsize=7,color='white' if ch!='Yield' else 'black')
    bottom+=v
a2.set_xticks(x); a2.set_xticklabels(labels,fontsize=7.5); a2.set_ylabel('Share of total (%)'); a2.set_ylim(0,100); a2.set_title('(b) Shares by collateral type',fontsize=9)
fig.tight_layout(); fig.savefig('../paper/figures/fig4_defi.pdf'); fig.savefig('fig4.png',dpi=110)
