import pickle,numpy as np,collections
def load(n):
    R=pickle.load(open(f"f_{n}.pkl","rb")); K=list(R[0]["f"])
    return R,np.array([[r["f"][k] for k in K] for r in R],float),np.array([r["count"] for r in R]),K
if __name__=="__main__":
    kn=load("k_nom_mixed"); kj=load("k_jit_mixed"); K=kn[3]
    for name in ("t_nom_harsh","t_cor_harsh","t_cor_worst"):
        R,X,c,_=load(name)
        i=K.index
        hard=(X[:,i("parts")]==1)&(X[:,i("bodies")]==1)&(X[:,i("ends")]<=3)&(X[:,i("cross")]<=1)
        print(name,"hard rule: singles %.3f, pairs %d/%d triples %d/%d"%(hard[c==1].mean(),hard[c==2].sum(),(c==2).sum(),hard[c==3].sum(),(c==3).sum()))
        for tag,(KR,KX,kc,_) in (("nom",kn),("both",(kn[0]+kj[0],np.r_[kn[1],kj[1]],np.r_[kn[2],kj[2]],K))):
            sc=KX[kc==1].std(0)+.15; 
            D=((X[:,None]/sc-KX[None]/sc)**2).sum(2) if len(X)*len(KX)<2e7 else None
            near=np.argsort(D,1)[:,:25]
            for k in (3,5,9,15,25):
                y=(kc[near[:,:k]]==1).all(1)
                h=y&hard
                print("  %s k=%d singles %.3f pairs %d triples %d | with hard %.3f %d %d"%(tag,k,y[c==1].mean(),y[c==2].sum(),y[c==3].sum(),h[c==1].mean(),h[c==2].sum(),h[c==3].sum()))
