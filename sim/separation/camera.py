"""Can a cheap camera tell one part from a group on the check plate?

Photographs the simulated plate from above at every check and judges from the outline alone.
Limits are set on one set of piles and scored on another.

  python sim/separation/camera.py --trials 14
"""
import argparse
import math
from concurrent.futures import ProcessPoolExecutor

import mujoco
import numpy as np
from PIL import Image, ImageFilter

import mechanisms as mech
import run

PX_MM = 6.0                         # about a 640 x 480 webcam over the plate


def blobs(mask):
    """Sizes in pixels of the connected areas in a boolean image."""
    left, sizes = set(zip(*np.nonzero(mask))), []
    while left:
        todo, n = [left.pop()], 0
        while todo:
            y, x = todo.pop()
            n += 1
            for q in ((y + a, x + b) for a in (-1, 0, 1) for b in (-1, 0, 1)):
                if q in left:
                    left.remove(q)
                    todo.append(q)
        sizes.append(n)
    return sizes


def look(w, group, renderer):
    """Outline features: separate blobs, total area, thick (body) blobs, thick area. In mm2."""
    p = w.pos()[group]
    cam = mujoco.MjvCamera()
    cam.lookat[:] = p[:, 0].mean(), 0, p[:, 2].min()
    cam.distance, cam.azimuth, cam.elevation = 160, 90, -90
    renderer.update_scene(w.d, cam)
    seg = renderer.render()[:, :, 0]
    mask = np.isin(seg, np.concatenate([w.geoms[i] for i in group]))
    thick = Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(7)).filter(ImageFilter.MaxFilter(7))
    thick = np.array(thick) > 0
    a = PX_MM ** 2
    big = [s for s in blobs(thick) if s > 1.0 * a]
    return len([s for s in blobs(mask) if s > 0.5 * a]), mask.sum() / a, len(big), sum(big) / a


def job(seed):
    rows, holder = [], {}
    decide = mech.Checker.decide

    def spy(self, group, p):
        w = self.w
        if "r" not in holder:
            w.m.vis.global_.fovy = math.degrees(2 * math.atan(240 / PX_MM / 160))
            part = set(np.concatenate(w.geoms).tolist())
            for g in range(w.m.ngeom):       # the check belt carries parts clear of the machine first
                if g not in part:
                    w.m.geom_rgba[g, 3] = 0
            holder["r"] = mujoco.Renderer(w.m, 480, 640)
            holder["r"].enable_segmentation_rendering()
        rows.append((len(group), *look(w, group, holder["r"])))
        decide(self, group, p)
    mech.Checker.decide = spy
    try:
        result = run.trial(("ribbed_belt", seed, {}))
    finally:
        mech.Checker.decide = decide
        if "r" in holder:
            holder["r"].close()
    return result["valid"], rows


def accept(rows, limits):
    return (rows[:, 1] == 1) & (rows[:, 2] <= limits[0]) & (rows[:, 3] <= 1) & (rows[:, 4] <= limits[1])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--trials", type=int, default=14)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--seed", type=int, default=12000)
    args = parser.parse_args()
    with ProcessPoolExecutor(args.workers, initializer=run.background) as pool:
        out = list(pool.map(job, range(args.seed, args.seed + args.trials)))
    print("failed trials:", sum(not ok for ok, _ in out))
    half = args.trials // 2
    fit, test = (np.array([r for _, rows in part for r in rows], float) for part in (out[:half], out[half:]))
    one = fit[fit[:, 0] == 1]
    limits = one[:, 2].max() * 1.05, one[:, 4].max() * 1.05
    print(f"limits from {len(one)} singles: outline {limits[0]:.0f} mm2, body {limits[1]:.0f} mm2")
    for name, rows in (("fitting piles", fit), ("new piles", test)):
        single, ok = rows[:, 0] == 1, accept(rows, limits)
        print(f"{name}: {len(rows)} checks. Singles accepted {(ok & single).sum()}/{single.sum()}. "
              f"Groups wrongly accepted {(ok & ~single).sum()}/{(~single).sum()}, sizes {rows[ok & ~single, 0].astype(int).tolist()}")


if __name__ == "__main__":
    main()
