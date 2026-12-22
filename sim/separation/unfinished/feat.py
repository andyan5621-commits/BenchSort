import math,numpy as np
from PIL import Image,ImageFilter
PX=7.0; MM=2/PX   # mm per half-size pixel
NEAR=[(-1,0),(-1,1),(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1)]
def expose(m,kinds,rng,light=1.,blur=2.,noise=6.,uneven=.15,drift=.03,dark=45.):
    grey=np.full(m.shape,200.); 
    for k,kind in enumerate(kinds):
        grey[m==2*k+1]=dark; grey[m==2*k+2]=dark+65 if kind=="led" else dark
    lamp=light*(1+uneven*rng.uniform(-1,1)*np.linspace(-1,1,640))*(1+uneven*rng.uniform(-1,1)*np.linspace(-1,1,480))[:,None]
    out=[]
    for g,change in ((None,1.),(grey,1+drift*rng.uniform(-1,1)*np.linspace(.3,1,640))):
        if g is None: soft=np.full(m.shape,200.)
        else: soft=np.asarray(Image.fromarray(g.astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur)),float)
        out.append(np.clip(soft*lamp*change+rng.normal(0,noise,m.shape),0,255).round())
    return out
def outline(empty,shot,share=.33,sure=4.):
    a,b=(x.reshape(240,2,320,2).sum((1,3)) for x in (empty,shot))
    r=b/np.maximum(a,1); drop=1-r/np.median(r[::4,::4])
    noise=np.median(np.abs(drop[:,::2]-drop[:,1::2]))/.6745/2**.5
    first=drop>max(.15,sure*noise)
    first=first&(sum(v.astype(int) for v in shifted(first))>=4)
    if first.sum()<20: return first,(noise,0,1,0)
    C=np.quantile(drop[first],.9); level=max(sure*noise,share*C)
    step=np.maximum(np.abs(drop[2:,1:-1]-drop[:-2,1:-1]),np.abs(drop[1:-1,2:]-drop[1:-1,:-2]))[first[1:-1,1:-1]]
    dark=drop>level
    return dark.astype(int)+sum(v.astype(int) for v in shifted(dark))>=5,(noise,C,level,np.sort(step)[-40:].mean() if len(step)>40 else 0)
def shifted(a):
    p=np.pad(a,1); h,w=a.shape
    return [p[1+y:1+y+h,1+x:1+x+w] for y,x in NEAR]
def blobs(mask):
    left,out=set(zip(*(v.tolist() for v in np.nonzero(mask)))),[]
    while left:
        todo=[left.pop()]; got=[]
        while todo:
            y,x=todo.pop(); got.append((y,x))
            for a,b in NEAR:
                q=(y+a,x+b)
                if q in left: left.remove(q); todo.append(q)
        out.append(got)
    return out
def depth(mask):
    """steps from the edge, octagonal"""
    d=mask.astype(int); now=mask; k=0
    while now.any():
        n=shifted(now); keep=now&n[0]&n[2]&n[4]&n[6]
        if k%2: keep=keep&n[1]&n[3]&n[5]&n[7]
        now=keep; d+=now; k+=1
    return d
def grow(a,steps,first=0):
    for k in range(steps):
        n=shifted(a); g=a|n[0]|n[2]|n[4]|n[6]
        if (k+first)%2: g=g|n[1]|n[3]|n[5]|n[7]
        a=g
    return a
def holes(mask):
    p=np.pad(mask,1).astype(int)
    q=p[:-1,:-1]+p[1:,:-1]+p[:-1,1:]+p[1:,1:]
    diag=((p[:-1,:-1]==p[1:,1:])&(p[1:,:-1]==p[:-1,1:])&(q==2)).sum()
    return ((q==1).sum()-(q==3).sum()-2*diag)//4   # euler number 8-connected
def thin(mask):
    a=np.pad(mask,1)
    while True:
        changed=False
        for step in (0,1):
            n=shifted(a); s=sum(v.astype(np.int8) for v in n)
            t=sum(((~n[i])&n[(i+1)%8]).astype(np.int8) for i in range(8))
            N,E,S,W=n[0],n[2],n[4],n[6]
            c=(~(N&E&S)&~(E&S&W)) if step==0 else (~(N&E&W)&~(N&S&W))
            go=a&(s>=2)&(s<=6)&(t==1)&c
            if go.any(): a=a&~go; changed=True
        if not changed: return a[1:-1,1:-1]
def turns(a):
    n=shifted(a); return sum(((~n[i])&n[(i+1)%8]).astype(int) for i in range(8))*a
def spread(px):
    if len(px)<4: return 0.,0.
    v=np.sqrt(np.maximum(0,np.linalg.eigvalsh(np.cov(np.array(px,float).T))))*MM
    return v[1],v[0]
def prune(sk,body,short=5):
    """drop side twigs shorter than `short` px that end at a branch"""
    sk=sk.copy(); t=turns(sk); ends=list(zip(*np.nonzero(t==1)))
    for e in ends:
        path=[e]; prev={e}; hit=False
        while len(path)<=short:
            y,x=path[-1]; nx=[(y+a,x+b) for a,b in NEAR if 0<=y+a<sk.shape[0] and 0<=x+b<sk.shape[1] and sk[y+a,x+b] and (y+a,x+b) not in prev]
            if not nx: break
            if len(path)>1 and t[y,x]>=3: hit=True; break
            nx.sort(key=lambda q:abs(q[0]-y)+abs(q[1]-x)); path.append(nx[0]); prev|=set(nx)
        if hit and len(path)-1<=short:
            for q in path[:-1]: sk[q]=False
    return sk
def features(mask,full=False):
    ys,xs=np.nonzero(mask)
    if len(ys)<20: return None
    mask=mask[max(0,ys.min()-1):ys.max()+2,max(0,xs.min()-1):xs.max()+2]
    parts=[b for b in blobs(mask) if len(b)*MM*MM>.6]
    clean=np.zeros_like(mask)
    for b in parts:
        i=np.array(b); clean[i[:,0],i[:,1]]=True
    mask=clean; d=depth(mask); area=mask.sum()*MM*MM
    body=grow(d>3,4)&mask
    bodies=[b for b in blobs(body) if len(b)*MM*MM>1.5]
    fat=[b for b in blobs(d>5) if len(b)>=3]
    core=[b for b in blobs(d>4) if len(b)>=3]
    near=grow(body,1)
    sk=prune(thin(mask),near,3)
    wire=sk&~near
    t=turns(sk)
    lead=[b for b in blobs(wire) if len(b)>=3]
    ends=sum(1 for y,x in zip(*np.nonzero((t==1)&~near)))
    cross=len(blobs(grow((t>=3)&~near,1)))
    lengths=sorted((len(b)*MM for b in lead),reverse=True)+[0]*4
    big=max(bodies,key=len,default=[])
    L,S=spread(big)
    c=np.mean(big,0) if big else np.zeros(2)
    ring=grow(near,2,1)&wire; vec=[]
    for b in blobs(ring):
        v=np.mean(b,0)-c; vec.append(v/max(1e-6,np.linalg.norm(v)))
    same=np.linalg.norm(np.mean(vec,0)) if vec else 0
    fill=len(big)*MM*MM/max(1e-6,4*math.pi*L*S) if big else 0
    A,B=spread(np.argwhere(mask))
    loops=len(parts)-holes(mask)
    f=dict(parts=len(parts),loops=loops,ends=ends,cross=cross,lead=sum(lengths),pieces=len(lead),l1=lengths[0],l2=lengths[1],l3=lengths[2],
      bodies=len(bodies),core=len(core),fat=len(fat),body=len(big)*MM*MM,rest=(sum(map(len,bodies))-len(big))*MM*MM,clump=(d*(mask&~near)).max(),wide=(mask&~near).sum()/max(1,wire.sum()),L=L,S=S,depth=d.max()*MM,joins=len(vec),same=same,fill=fill,A=A,B=B,area=area)
    return (f,mask,body,sk) if full else f
