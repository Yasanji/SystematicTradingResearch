
import numpy as np, pandas as pd
from scipy.stats import spearmanr, rankdata
import statsmodels.api as sm
C=pd.read_parquet('charges_monthly.parquet'); S=pd.read_csv('markets_sample.csv').set_index('k')
C=C[(C['apy']<=100)&C['apy'].notna()]
def mean_monthly_rho(a,b):
    v=[]
    for _,g in C[[a,b,'month']].dropna().groupby('month'):
        if g[a].nunique()>2 and g[b].nunique()>2:
            x,y=rankdata(g[a]),rankdata(g[b]); v.append(np.corrcoef(x,y)[0,1])
    v=np.array(v); return v.mean(), v.mean()/(v.std(ddof=1)/np.sqrt(len(v))), len(v)
print('recheck charge vs real_3m: rho %.3f t %.2f months %d'%mean_monthly_rho('charge','real_3m'))
print('recheck apy vs charge:     rho %.3f t %.2f months %d'%mean_monthly_rho('apy','charge'))
# elasticity: rebuild tail measure independently with an explicit loop
H=pd.read_parquet('clean_panel.parquet'); G=pd.read_parquet('borrower_buffers_monthly.parquet')
R=H.pivot_table(index='date',columns='market',values='r3')
cls=S['cls']
rows=[]
for mo in sorted(C.month.unique()):
    past=R.loc[R.index<mo]
    for m in C.loc[C.month==mo,'market']:
        x=past[m].dropna() if m in past else pd.Series(dtype=float)
        if len(x)>=90: q=x.quantile(0.01)
        else:
            peers=[c for c in past.columns if cls.get(c)==cls[m]]; q=np.nanquantile(past[peers].values,0.01)
        rows.append((m,mo,100*(1-q)))
T=pd.DataFrame(rows,columns=['market','month','tl'])
X=C.merge(T,on=['market','month']).merge(G,on=['market','month'])
X=X[(X.hf_med_w>=1)&(X.tl>0.05)]
X['lc']=np.log(100*(1-1/X.hf_med_w)); X['lt']=np.log(X.tl)
# within month x loan-group x class x chain demeaning approximates the fixed effects; pooled OLS on demeaned data
X['cell']=X.month.astype(str)+X.loan_group+X.cls+X.chain
d=X[['lc','lt','apy','util']]-X.groupby('cell')[['lc','lt','apy','util']].transform('mean')
b=sm.OLS(d.lc,d[['lt','apy','util']]).fit()
print('recheck cushion elasticity (cell-demeaned, equal weight): %.3f  n %d'%(b.params['lt'],len(d)))
