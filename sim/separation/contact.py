"""Can soft conductive strips touch every lead of a loose part, however it lies?

One part settles on a board of parallel strips. A second board, strips at right angles, closes on top.
The strips are conductive fabric over foam: each side gives way by `give` mm, so the body sinks in and
the leads are reached. A lead is readable when it touches a strip no other lead of the part touches.

  python sim/separation/contact.py --samples 840
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import math

import mujoco
import numpy as np

import run
from world import HOBBY, World, box, carrier, walls

LEADS = {"axial": ((1, 2, 3), (4, 5, 6)), "axial_new": ((1, 2), (3, 4)),
         "transistor": ((1, 2), (3, 4), (5, 6))}      # geoms of each lead, body is geom 0
TWO = ((1, 2), (3, 4))


def lie(seed, kind):
    """Rest one part on the board. Return points along each lead, and the body's bottom and top."""
    rng = np.random.default_rng(seed)
    st = box("board", (0, 0, -3), (60, 60, 3)) + walls(-40, 40, 0, 60, 70)
    w = World(st, (0, 5), rng, parts=1, mix={kind: 1.0}, lead_mm=rng.uniform(5, 12), part_mu=rng.uniform(0.15, 0.4))
    for i in range(10):
        w.m.geom_contype[w.m.geom(f"cup{i}").id] = 0
    quat, q = rng.normal(size=4), w.qadr[0]
    w.d.qpos[q:q + 7] = 0, 0, 33, *(quat / np.linalg.norm(quat))
    while w.t < 0.8:
        w.step()
    out, top = [], 0.0
    for g in w.geoms[0]:                     # highest point of the part, from bounding boxes
        size, turn = w.m.geom_size[g], w.d.geom_xmat[g].reshape(3, 3)
        kind_ = w.m.geom_type[g]
        if kind_ == mujoco.mjtGeom.mjGEOM_CAPSULE:
            up = abs(turn[2, 2]) * size[1] + size[0]
        elif kind_ == mujoco.mjtGeom.mjGEOM_CYLINDER:
            up = abs(turn[2, 2]) * size[1] + size[0] * math.sqrt(max(0, 1 - turn[2, 2] ** 2))
        else:
            up = float(np.linalg.norm(turn[2] * size)) if kind_ == mujoco.mjtGeom.mjGEOM_ELLIPSOID else float(abs(turn[2]) @ size)
        top = max(top, w.d.geom_xpos[g][2] + up)
    for lead in LEADS.get(kind, TWO):
        pts = []
        for g in lead:
            g = w.geoms[0][g]
            c, axis, (r, h) = w.d.geom_xpos[g], w.d.geom_xmat[g][[2, 5, 8]], w.m.geom_size[g][:2]
            pts += [(*(c + axis * h * u), r) for u in np.linspace(-1, 1, 41)]
        out.append(np.array(pts))
    return out, top


def readable(leads, top, pitch, width, give, boards):
    """True if every lead has a strip of its own on one of the boards."""
    own = [set() for _ in leads]
    for board in range(boards):
        touch = []
        for p in leads:
            near = p[:, 2] - p[:, 3] < give if board == 0 else top - p[:, 2] - p[:, 3] < give
            across = p[near, board] / pitch
            strip = np.round(across)
            touch.append(set(strip[abs(across - strip) * pitch < width / 2 + 0.2].astype(int)))
        for i, mine in enumerate(touch):
            own[i] |= {(board, k) for k in mine - set().union(*(touch[:i] + touch[i + 1:]))}
    return all(own)


def job(args):
    seed, kind = args
    try:
        return kind, lie(seed, kind)
    except RuntimeError:
        return kind, None


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--samples", type=int, default=840)
    parser.add_argument("--workers", type=int, default=7)
    args = parser.parse_args()
    kinds = list(HOBBY)
    with ProcessPoolExecutor(args.workers, initializer=run.background) as pool:
        rows = list(pool.map(job, [(70000 + i, kinds[i % len(kinds)]) for i in range(args.samples)], chunksize=8))
    print("failed drops:", sum(p is None for _, p in rows))
    print(f"{'strips, give (mm)':34}" + "".join(f"{k:>13}" for k in kinds))
    for pitch, width in ((5.0, 3.5), (4.0, 3.0), (3.0, 2.0), (2.0, 1.2)):
        for give, boards in ((3.0, 1), (2.0, 2), (3.0, 2)):
            line = f"every {pitch}, {width} wide, give {give}, x{boards}"
            line = f"{line:34}"
            for k in kinds:
                line += f"{np.mean([readable(*p, pitch, width, give, boards) for kk, p in rows if kk == k and p]):13.0%}"
            print(line)


if __name__ == "__main__":
    main()
