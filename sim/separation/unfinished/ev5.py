import ev4; from ev4 import *
for n in ("t_cor_worst","t_two_worst","t_two_blurry"): P[n]=load(n)
KR,KX,kc=join("k_nom_mixed","k_jit_mixed","k_two_mixed"); M=metric("white",KR,KX,kc)
for t in ("t_cor_harsh","t_cor_dim","t_cor_noisy","t_cor_blurry","t_two_blurry","t_cor_worst","t_two_worst"):
    R,X,c,_=P[t]; n=near(X@M,KX@M,1.,7); y=(kc[n]==1).all(1); q=np.array([r["q"] for r in R])
    print(t,"singles %.3f groups %d/%d"%(y[c==1].mean() if (c==1).any() else 0,y[c>1].sum(),(c>1).sum()),"noise,C,level,step",np.median(q,0).round(3))
    for a in (.8,1.0):
      for b in (0,.5,1):
        g=y&(a*.65*q[:,3]-q[:,2]-b*q[:,0]>0); print("   a%.2f b%.1f %.3f %d"%(a,b,g[c==1].mean() if (c==1).any() else 0,g[c>1].sum()),end="")
    print()
    s=q[:,3]/q[:,2]
    for v in (1.4,1.5,1.6,1.8): g=y&(s>v); print("   step/level>%.1f %.3f %d"%(v,g[c==1].mean() if (c==1).any() else 0,g[c>1].sum()),end="")
    print()
