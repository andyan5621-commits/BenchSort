"""Pour whole piles into the full machine, and trace every part that leaves unchecked or is lost.

  python sim/separation/piles.py --parts 48 --limit 300 --trials 5 --seed 15300 '[{"mix": "hobby"}, {}]'

Each variant is a set of options for `elevator`; "mix": "hobby" loads mixed parts instead of bent resistors.
"""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import json

import elevator
import run
import world


def trial(job):
    seed, options = job
    plates, track, escaped = [], {}, []
    make_plate, make_world = elevator.Plate.__init__, world.World.__init__

    def plate(self, *a, **k):
        make_plate(self, *a, **k)
        plates.append(self)

    def machine(self, *a, **k):
        make_world(self, *a, **k)
        self.recorder = watch

    def watch(w):
        if not plates or int(round(w.t / w.m.opt.timestep)) % 20:
            return
        p, at = plates[0], w.pos()
        for i in range(w.n):
            if w.live[i]:
                track.setdefault(i, []).append((round(w.t, 2), p.state, p.side, i in p.group, *(int(v) for v in at[i])))
            elif track.get(i):
                last = track.pop(i)
                if not (last[-1][1] == "tip" and last[-1][2] > 0 and last[-1][3]):
                    escaped.append((seed, w.kinds[i], last[-1], last[max(0, len(last) - 20)]))
    elevator.Plate.__init__, world.World.__init__ = plate, machine
    try:
        result = run.trial(("elevator", seed, options))
    finally:
        elevator.Plate.__init__, world.World.__init__ = make_plate, make_world
    return {**result, "escaped": escaped}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("variants", type=json.loads)
    parser.add_argument("--parts", type=int, default=48)
    parser.add_argument("--limit", type=float, default=300)
    parser.add_argument("--trials", type=int, default=5)
    parser.add_argument("--seed", type=int, default=15300)
    parser.add_argument("--workers", type=int, default=5)
    a = parser.parse_args()
    free = run.free_gb()
    if free is not None and free < 3:
        raise SystemExit(f"Only {free:.1f} GB of memory is free. Close something and try again.")
    jobs = []
    for v in a.variants:
        options = {**v, "parts": a.parts, "limit": a.limit}
        if v.get("mix") == "hobby":
            options["mix"] = world.HOBBY
        jobs += [(a.seed + i, options) for i in range(a.trials)]
    with ProcessPoolExecutor(a.workers, initializer=run.background) as pool:
        results = list(pool.map(trial, jobs))
    for k, v in enumerate(a.variants):
        rows = results[k * a.trials:(k + 1) * a.trials]
        good = [r for r in rows if r["valid"]]
        sizes = [n for r in good for n in r["sizes"]]
        sorted_ = [len(r["delivered"]) for r in good]
        print(f"{json.dumps(v)}: {len(good)} of {len(rows)} runs valid\n"
              f"  single {sizes.count(1) / max(1, len(sizes)):.0%} of {len(sizes)} drops, largest {max(sizes, default=0)}\n"
              f"  sorted {sorted_} of {a.parts}, {60 * sum(sorted_) / max(1, sum(r['seconds'] for r in good)):.1f} a minute\n"
              f"  unchecked {sum(r['unapproved'] for r in good)}, lost {sum(r['lost'] for r in good)}, "
              f"freed {sum(r['freed'] for r in good)}, still inside {dict(Counter(r['left'] for r in good))}")
        for r in rows:
            if not r["valid"]:
                print("  failed:", r["seed"], r.get("error"))
            for e in r.get("escaped", []):
                print("  escaped:", e)


if __name__ == "__main__":
    main()
