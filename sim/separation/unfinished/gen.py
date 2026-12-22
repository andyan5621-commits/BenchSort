"""python gen.py name seed n nominal|jitter|corner"""
import sys,time,zlib,pickle,itertools
sys.path.insert(0,r"C:\electronic_classifier\sim\separation")
from concurrent.futures import ProcessPoolExecutor
import math,numpy as np, mujoco
import run, world, camera
import os; PAIRS=int(os.environ.get("PAIRS","0"))
CORNERS=list(itertools.product((.85,1.15),(.85,1.15),(.95,1.0,1.05)))
def scene(rng,count,thick,body):
    old=camera.World
    class W(old):
        def __init__(s,*a,**k):
            super().__init__(*a,**k)
            for g,kind in zip(s.geoms,s.kinds):
                if kind in world.RADIAL:
                    s.m.geom_pos[g[0],2]+= world.RADIAL[kind][0][1][-1]*(body-1)
                s.m.geom_sameframe[g[0]]=0; s.m.geom_size[g[0]]*=body
                s.m.geom_size[g[1:],0]*=thick
                s.m.geom_rbound[g]*=1.2; s.m.geom_aabb[g,3:]*=1.2
    camera.World=W
    try: return camera.scene(rng,count)
    finally: camera.World=old
def job(a):
    seed,mode,i=a
    count=2 if PAIRS else (1,1,2,1,2,3)[i%6]
    v=np.random.default_rng(seed+77_000_000)
    if mode=="nominal": t,b,z=1,1,1
    elif mode=="jitter": t,b,z=v.uniform(.85,1.15),v.uniform(.85,1.15),v.uniform(.95,1.05)
    else: t,b,z=CORNERS[v.integers(12)]
    rng=np.random.default_rng(seed)
    try: w=scene(rng,count,t,b)
    except RuntimeError: return None
    at=w.pos()
    g=np.concatenate(w.geoms); reach=np.where(w.m.geom_type[g]==mujoco.mjtGeom.mjGEOM_CAPSULE,w.m.geom_size[g,1],0)[:,None]*w.d.geom_xmat[g][:,[2,5]]
    far=np.abs(w.d.geom_xpos[g,:2])+np.abs(reach)
    if (at[:,2]<-5).any() or (far>np.array([camera.HALF,camera.WIDE/2])+1.5).any(): return ("out",count,w.kinds)
    w.m.vis.global_.fovy=math.degrees(2*math.atan(240/camera.PX/160))
    r=mujoco.Renderer(w.m,480,640)
    try:
        cam=mujoco.MjvCamera(); cam.lookat[:],cam.distance,cam.azimuth,cam.elevation=(0,0,0),160*z,90,-90
        r.enable_segmentation_rendering(); r.update_scene(w.d,cam); seg=r.render()[:,:,0]
    finally: r.close()
    out=np.zeros((480,640),np.uint8)
    for k,g in enumerate(w.geoms):
        out[np.isin(seg,g[1:])]=2*k+1; out[seg==g[0]]=2*k+2
    return dict(seed=seed,count=count,kinds=w.kinds,thick=t,body=b,zoom=z,map=zlib.compress(out.tobytes(),6))
if __name__=="__main__":
    name,seed,n,mode=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
    t=time.time()
    with ProcessPoolExecutor(5,initializer=run.background) as p:
        rows=[r for r in p.map(job,[(seed+i,mode,i) for i in range(n)],chunksize=8) if r]; skip=[r for r in rows if isinstance(r,tuple)]; rows=[r for r in rows if isinstance(r,dict)]; import collections; print('skipped',len(skip),collections.Counter('new' if 'axial_new' in s[2] else 'other' for s in skip))
    pickle.dump(rows,open(rf"{sys.path[0] if 0 else __file__[:-6]}{name}.pkl","wb"))
    print(name,len(rows),"of",n,time.time()-t)
