from ev import load
from ev2 import near
import numpy as np
T=lambda r:"group" if r["count"]>1 else r["kinds"][0].replace("_new","")
P={n:load(n) for n in "k_nom_mixed k_jit_mixed k_two_mixed t_nom_harsh t_cor_harsh t_two_harsh t_two_mixed t_cor_stray t_cor_dim t_cor_noisy t_cor_blurry".split()}
K=P["k_nom_mixed"][3]
def margin(R): q=np.array([r["q"] for r in R]); return .65*q[:,3]-q[:,2]-2*q[:,0]
def join(*n): return sum((P[a][0] for a in n),[]),np.concatenate([P[a][1] for a in n]),np.concatenate([P[a][2] for a in n])
def metric(kind,KR,KX,kc):
    ty=np.array([T(r) for r in KR]); one=kc==1
    if kind=="total": return np.diag(1/(KX[one].std(0)+.15))
    Z=np.concatenate([KX[ty==t]-KX[ty==t].mean(0) for t in set(ty[one])])
    if kind=="within": return np.diag(1/(Z.std(0)+.1))
    s=1/(Z.std(0)+.1); C=np.cov((Z*s).T)+.1*np.eye(len(s)); w,v=np.linalg.eigh(C)
    return np.diag(s)@v@np.diag(w**-.5)
if __name__=="__main__":
    print(len(K),K)
    for t in P: m=margin(P[t][0]); print(t,np.quantile(m,(.01,.1,.5)).round(3),"bad photo %.3f"%(m<0).mean())
    for kn in (("k_nom_mixed",),("k_nom_mixed","k_jit_mixed"),("k_nom_mixed","k_jit_mixed","k_two_mixed")):
        KR,KX,kc=join(*kn); ty=np.array([T(r) for r in KR])
        for mk in ("total","within","white"):
            M=metric(mk,KR,KX,kc); s=f"{len(KX)} {mk:6}"
            for t in ("t_nom_harsh","t_cor_harsh","t_two_harsh","t_two_mixed","t_cor_stray","t_cor_noisy"):
                R,X,c,_=P[t]; n=near(X@M,KX@M,1.,15); s+=" | "+t[2:]
                for k in (3,7,12):
                    y=(kc[n[:,:k]]==1).all(1); s+=" %.3f/%d"%(y[c==1].mean() if (c==1).any() else 0,y[c>1].sum())
            print(s,flush=True)
