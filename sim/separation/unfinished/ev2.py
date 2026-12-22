import numpy as np,sys
from ev import load
TY=dict(axial="axial",axial_new="axial")
kn=load("k_nom_mixed"); kj=load("k_jit_mixed"); K=kn[3]
def known(which,use=None):
    P=[kn] if which=="nom" else [kn,kj]
    R=sum((p[0] for p in P),[]); X=np.concatenate([p[1] for p in P]); c=np.concatenate([p[2] for p in P])
    return R,X,c
def near(X,KX,sc,k=25):
    out=[]
    for i in range(0,len(X),400): 
        D=((X[i:i+400,None]/sc-KX[None]/sc)**2).sum(2); j=np.argpartition(D,k,1)[:,:k]
        out.append(np.take_along_axis(j,np.argsort(np.take_along_axis(D,j,1),1),1))
    return np.concatenate(out)
if __name__=="__main__":
    for which in ("nom","both"):
        KR,KX,kc=known(which); sc=KX[kc==1].std(0)+.15
        for t in "t_nom_harsh t_cor_clean t_cor_harsh t_cor_dim t_cor_bright t_cor_blurry t_cor_noisy t_cor_stray t_cor_worst".split():
            R,X,c,_=load(t); q=np.array([r["q"] for r in R]); n=near(X,KX,sc)
            s="%s %-12s noise %.3f step med %.2f p80 %.2f |"%(which,t,np.median(q[:,0]),np.median(q[:,1]),np.median(q[:,2]))
            for k in (3,5,9,15):
                y=(kc[n[:,:k]]==1).all(1); s+=" k%d %.3f %d+%d"%(k,y[c==1].mean(),y[c==2].sum(),y[c==3].sum())
            print(s)
    qk=np.array([r["q"] for r in KR]); print(np.quantile(qk,(0,.01,.05,.5,.95,1),axis=0).round(3))
