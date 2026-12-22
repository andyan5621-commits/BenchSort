"""Can a cheap camera tell one part from a group on the check plate?

Drops one, two or three hobby parts close together on the plate, photographs them from above with
blur, noise and uneven light, and judges from the difference with an empty plate.
A part is accepted only if every one of its nearest known examples was a single part.

  python sim/separation/camera.py --samples 2100
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import math

import mujoco
import numpy as np
from PIL import Image, ImageFilter

import run
from world import HOBBY, World, box, walls

PX = 7.0                            # pixels per mm: 640 x 480 over about 91 x 69 mm
HALF = 26.0
WIDE = 66.0                         # plate size across the belt


def scene(rng, count):
    dish = 8.0
    k, h = math.cos(math.radians(dish)), math.sin(math.radians(dish))
    st = "".join(box(f"plate{i}", (i * HALF / 2 * k, 0, HALF / 2 * h - 1), (HALF / 2, WIDE / 2, 1),
                     "0.97 0.97 0.95 1", euler=f"0 {-i * dish} 0") for i in (-1, 1))
    st += walls(-HALF, HALF, -2, 60, WIDE) + box("end0", (-HALF - 1, 0, 30), (1, WIDE / 2, 30), "1 1 1 0") + box("end1", (HALF + 1, 0, 30), (1, WIDE / 2, 30), "1 1 1 0")
    w = World(st, (0, 5), rng, parts=count, mix=HOBBY, lead_mm=rng.uniform(5, 12), part_mu=rng.uniform(0.15, 0.4))
    for i in range(10):
        g = w.m.geom(f"cup{i}").id
        w.m.geom_contype[g], w.m.geom_rgba[g, 3] = 0, 0
    for g in range(w.m.ngeom):
        if w.m.geom(g).name.startswith("wall"):
            w.m.geom_rgba[g, 3] = 0
    for i, q in enumerate(w.qadr):           # fall close together, as a clump leaving the belt would
        quat = rng.normal(size=4)
        w.d.qpos[q:q + 3] = rng.normal(0, 4), rng.normal(0, 4), 28 + 9 * i
        w.d.qpos[q + 3:q + 7] = quat / np.linalg.norm(quat)
    while w.t < 0.9:
        w.step()
    return w


def photo(w, renderer, rng, harsh, backlit=True):
    """True where the picture differs from an empty plate, as a cheap camera would see it."""
    cam = mujoco.MjvCamera()
    cam.lookat[:], cam.distance, cam.azimuth, cam.elevation = (0, 0, 0), 160, 90, -90
    alpha, shots = w.m.geom_rgba[:, 3].copy(), []
    tilt = 1 + 0.15 * harsh * rng.uniform(-1, 1) * np.linspace(-1, 1, 640)      # the lamp is never even
    for empty in (True, False):
        if backlit:                          # light comes through the plate: parts are dark, LEDs glow a little
            grey = np.full((480, 640), 200.0)
            if not empty:
                renderer.enable_segmentation_rendering()
                renderer.update_scene(w.d, cam)
                seg = renderer.render()[:, :, 0]
                renderer.disable_segmentation_rendering()
                for i, kind in enumerate(w.kinds):
                    grey[np.isin(seg, w.geoms[i][1:])] = 45
                    grey[seg == w.geoms[i][0]] = 110 if kind == "led" else 45
        else:
            w.m.geom_rgba[:, 3] = alpha
            if empty:
                w.m.geom_rgba[np.concatenate(w.geoms), 3] = 0
            renderer.update_scene(w.d, cam)
            grey = np.asarray(Image.fromarray(renderer.render()).convert("L"), float)
        soft = Image.fromarray(np.clip(grey, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8 + 1.2 * harsh))
        drift = 1 + 0.03 * harsh * rng.uniform(-1, 1)
        shots.append(np.asarray(soft, float) * tilt * drift + rng.normal(0, 2 + 4 * harsh, (480, 640)))
    diff = Image.fromarray(np.clip(np.abs(shots[1] - shots[0]), 0, 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3))
    return np.asarray(diff) > 28


def blobs(mask):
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


def features(mask):
    small = mask[: mask.shape[0] // 3 * 3, : mask.shape[1] // 3 * 3].reshape(mask.shape[0] // 3, 3, -1, 3).max((1, 3))
    mm2 = (3 / PX) ** 2
    parts = [s * mm2 for s in blobs(small) if s * mm2 > 1.0]
    holes = [s * mm2 for s in blobs(~small) if s * mm2 > 0.4]
    image, out = Image.fromarray((mask * 255).astype(np.uint8)), []
    for width in (9, 13, 21):                # what survives removing anything thinner than 1.3, 1.9, 3 mm
        thick = np.asarray(image.filter(ImageFilter.MinFilter(width)).filter(ImageFilter.MaxFilter(width))) > 0
        thick = thick[1::3, 1::3]
        sizes = [s * mm2 for s in blobs(thick) if s * mm2 > 1.0]
        spread = np.zeros(2)
        if thick.sum() > 3:
            spread = np.sqrt(np.maximum(0, np.linalg.eigvalsh(np.cov(np.array(np.nonzero(thick), float))))) * 3 / PX
        out += [3 * len(sizes), sum(sizes) / 6, *spread]
    span = np.zeros(2)
    if small.sum() > 3:
        span = np.sqrt(np.maximum(0, np.linalg.eigvalsh(np.cov(np.array(np.nonzero(small), float))))) * 3 / PX
    return [3 * len(parts), sum(parts) / 8, 2 * len(holes), *(span / 2), *out]


def job(args):
    seed, count, harsh, backlit = args
    rng = np.random.default_rng(seed)
    try:
        w = scene(rng, count)
    except RuntimeError:
        return None
    at = w.pos()                             # a part started through a side and left: not a fair example
    if (at[:, 2] < -5).any():
        return None
    w.m.vis.global_.fovy = math.degrees(2 * math.atan(240 / PX / 160))
    renderer = mujoco.Renderer(w.m, 480, 640)
    try:
        mask = photo(w, renderer, rng, harsh, backlit)
    finally:
        renderer.close()
    return count, features(mask), w.kinds


def judge(known, labels, rows, need):
    """True where all `need` nearest known examples are single parts."""
    out = []
    for row in rows:
        near = np.argsort(((known - row) ** 2).sum(1))[:need]
        out.append(bool((labels[near] == 1).all()))
    return np.array(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--samples", type=int, default=2100)
    parser.add_argument("--workers", type=int, default=7)
    parser.add_argument("--seed", type=int, default=50000)
    parser.add_argument("--harsh", type=float, default=1.0, help="0 good light, 1 blur, noise and uneven light")
    parser.add_argument("--top-light", action="store_true", help="light from above instead of through the plate")
    args = parser.parse_args()
    jobs = [(args.seed + i, (1, 1, 2, 1, 2, 3)[i % 6], args.harsh, not args.top_light) for i in range(args.samples)]
    with ProcessPoolExecutor(args.workers, initializer=run.background) as pool:
        rows = [r for r in pool.map(job, jobs, chunksize=8) if r]
    count, x = np.array([r[0] for r in rows]), np.array([r[1] for r in rows], float)
    cut = len(rows) * 2 // 3
    print(f"{len(rows)} photos, harsh {args.harsh}; {cut} known examples, the rest unseen")
    for need in (1, 3, 5, 9):
        yes = judge(x[:cut], count[:cut], x[cut:], need)
        c = count[cut:]
        print(f"  {need} nearest must agree: singles accepted {yes[c == 1].mean():.1%} of {(c == 1).sum()}, "
              f"pairs let through {yes[c == 2].sum()}/{(c == 2).sum()}, triples {yes[c == 3].sum()}/{(c == 3).sum()}")
    return rows


if __name__ == "__main__":
    main()
