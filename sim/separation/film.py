"""Save a contact sheet of one trial, to see what a mechanism is doing.

  python sim/separation/film.py two_stop_belts sheet.png --seed 1000
"""
import argparse
import json
from pathlib import Path
import sys

import mujoco
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run  # noqa: E402
import world  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mechanism", choices=list(run.MECHANISMS))
    parser.add_argument("out", type=Path)
    parser.add_argument("--seed", type=int, default=1000)
    parser.add_argument("--start", type=float, default=0.8)
    parser.add_argument("--every", type=float, default=2.0)
    parser.add_argument("--frames", type=int, default=12)
    parser.add_argument("--look", type=float, nargs=3, default=(45, 0, 0))
    parser.add_argument("--distance", type=float, default=300)
    parser.add_argument("--view", type=float, nargs=2, default=(90, -35), help="azimuth and elevation, degrees")
    parser.add_argument("--options", type=json.loads, default={}, help="JSON overrides")
    args = parser.parse_args()
    shots, state = [], {}

    def record(w):
        if len(shots) >= args.frames or w.t < args.start + args.every * len(shots):
            return
        if "r" not in state:
            state["r"] = mujoco.Renderer(w.m, 300, 480)
            state["cam"] = cam = mujoco.MjvCamera()
            cam.lookat[:] = args.look
            cam.distance, cam.azimuth, cam.elevation = args.distance, *args.view
        state["r"].update_scene(w.d, state["cam"])
        shots.append(state["r"].render().copy())

    init = world.World.__init__

    def patched(self, *a, **k):
        init(self, *a, **k)
        self.recorder = record
    world.World.__init__ = patched
    result = run.trial((args.mechanism, args.seed, args.options))
    while len(shots) % 3:
        shots.append(np.full_like(shots[0], 255))
    rows = [np.hstack(shots[i:i + 3]) for i in range(0, len(shots), 3)]
    Image.fromarray(np.vstack(rows)).save(args.out)
    print({k: v for k, v in result.items() if k != "drops"})


if __name__ == "__main__":
    main()
