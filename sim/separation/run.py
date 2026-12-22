"""Run separation trials in parallel and summarise them.

  python sim/separation/run.py validate --trials 21
  python sim/separation/run.py loops --trials 21 --seed 9000
  python sim/separation/run.py screen --only ribbed_belt --trials 14
  python sim/separation/run.py sweep --only ribbed_belt --variants '[{"tilt": 50}, {"rib": 2}]'
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import os
from pathlib import Path
import sys
import time

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mechanisms as mech  # noqa: E402
from elevator import elevator  # noqa: E402

WINDOW = 0.3      # s. Parts closer than this at the last edge count as one group.

# One pass: what a pile looks like after going through once.
# Loop: feed, look at the plate, keep a single part, send a group back.
MECHANISMS = {
    "ramp": (mech.ramp, {}),
    "vibrating_channel_open": (mech.vibrating_channel, dict(closed=False)),
    "vibrating_channel_stop": (mech.vibrating_channel, {}),
    "three_belts_open": (mech.belts, dict(speeds=(12.0, 36.0, 108.0), closed=False)),
    "one_stop_belt": (mech.belts, dict(speeds=(12.0,))),
    "two_stop_belts": (mech.belts, dict(speeds=(12.0, 40.0))),
    "air_then_stop_belt": (mech.belts, dict(speeds=(12.0,), agitate="air")),
    "water_then_stop_belt": (mech.belts, dict(speeds=(12.0,), agitate="water")),
    "ledge_lift": (mech.ledge_lift, {}),
    "ribbed_belt_one_pass": (mech.ribbed_belt, dict(loop=False)),
    "ribbed_belt": (mech.ribbed_belt, {}),
    # For a poured handful. Run it alone with --parts 48 --options '{"limit": 240}'.
    "ribbed_belt_dump": (mech.ribbed_belt, dict(dump=130.0, dump_tilt=40.0, dump_rib=5.0, wait=2.5)),
    "elevator": (elevator, {}),               # the recommended machine, every path physical
    "ribbed_belt_never_stops": (mech.ribbed_belt, dict(stop=False)),
    # These three return groups for free. A real one would need an extra lift.
    "loop_one_stop_belt": (mech.belts, dict(loop=True, limit=90, speeds=(30.0,))),
    "loop_two_stop_belts": (mech.belts, dict(loop=True, limit=90, speeds=(30.0, 40.0))),
    "loop_vibrating_channel": (mech.vibrating_channel, dict(loop=True, limit=90)),
}
POURED = ("ribbed_belt_dump", "elevator")     # run these alone: they take a poured load
ONE_PASS = [n for n, (_, o) in MECHANISMS.items()
            if n not in POURED and not o.get("loop") and (n.endswith("one_pass") or not n.startswith("ribbed"))]
LOOPS = [n for n in MECHANISMS if n not in ONE_PASS and n not in POURED]


def groups(drops, window=WINDOW):
    """Split drops into groups separated by at least `window` seconds."""
    out = []
    for t, i in sorted(drops):
        if out and t - out[-1][-1][0] < window:
            out[-1].append((t, i))
        else:
            out.append([(t, i)])
    return [len(g) for g in out]


def trial(job):
    name, seed, options = job
    rng = np.random.default_rng(seed)
    # Vary what nobody has measured, so a result must hold across the plausible range.
    settings = dict(part_mu=rng.uniform(0.15, 0.40), fixed_mu=rng.uniform(0.2, 0.45),
                    belt_mu=rng.uniform(0.5, 0.9), lead_mm=rng.uniform(7, 12))
    fn, base = MECHANISMS[name] if name in MECHANISMS else (getattr(mech, name), {})
    call = {**settings, **base, **options}
    if isinstance(call.get("agitate"), str):
        call["agitate"] = getattr(mech, call["agitate"])()
    began = time.perf_counter()
    try:
        result = fn(rng, **call)
    except Exception as error:            # a failed trial is reported, never dropped
        return dict(name=name, seed=seed, valid=False, error=repr(error))
    result.update(name=name, seed=seed, wall=time.perf_counter() - began)
    if "drops" in result:
        result["groups"] = groups(result["drops"])
    return result


def free_gb():
    """Free physical memory, or None where the system does not say."""
    if os.name == "nt":
        import ctypes

        class Status(ctypes.Structure):
            _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
                (n, ctypes.c_ulonglong) for n in ("total", "free", "a", "b", "c", "d", "e")]
        status = Status(length=ctypes.sizeof(Status))
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status))
        return status.free / 2**30
    try:
        return os.sysconf("SC_AVPHYS_PAGES") * os.sysconf("SC_PAGE_SIZE") / 2**30
    except (ValueError, OSError, AttributeError):
        return None


def background():
    """Give way to whatever else the computer is doing."""
    if os.name == "nt":
        import ctypes
        kernel = ctypes.windll.kernel32
        kernel.GetCurrentProcess.restype = ctypes.c_void_p
        kernel.SetPriorityClass(ctypes.c_void_p(kernel.GetCurrentProcess()), 0x4000)
    else:
        os.nice(10)


def run(jobs, workers=None):
    workers = workers or min(7, max(1, (os.cpu_count() or 2) // 2 - 1))
    free = free_gb()
    if free is not None and free < 3:        # all workers together need about 1 GB
        sys.exit(f"Only {free:.1f} GB of memory is free. Close something and try again.")
    with ProcessPoolExecutor(workers, initializer=background) as pool:
        return list(pool.map(trial, jobs, chunksize=1))


def summarise(results, parts=12, boot=2000):
    """Share of all loaded parts that left alone, with a 95% interval over trials."""
    ok = [r for r in results if r["valid"]]
    single = np.array([sum(g == 1 for g in r["groups"]) for r in ok], float)
    events = np.array([len(r["groups"]) for r in ok], float)
    left = np.array([r["left"] for r in ok], float)
    pick = np.random.default_rng(0).integers(len(ok), size=(boot, len(ok)))
    share = single[pick].sum(1) / (parts * len(ok))
    return dict(trials=len(ok), invalid=len(results) - len(ok),
                singles=single.sum() / (parts * len(ok)),
                low=float(np.quantile(share, 0.025)), high=float(np.quantile(share, 0.975)),
                clean_drops=single.sum() / max(1, events.sum()),
                stuck=left.sum() / (parts * len(ok)),
                biggest=max((max(r["groups"], default=0) for r in ok), default=0),
                seconds=float(np.median([r["seconds"] for r in ok])),
                wall=float(np.mean([r["wall"] for r in ok])))


def summarise_loop(results, parts=12, boot=2000):
    """Whole machine with returns: single parts per minute, and how many checks each one costs."""
    ok = [r for r in results if r["valid"]]
    done = np.array([len(r["delivered"]) for r in ok], float)
    checks = np.array([len(r["sizes"]) for r in ok], float)
    pick = np.random.default_rng(0).integers(len(ok), size=(boot, len(ok)))
    single = done[pick].sum(1) / np.maximum(1, checks[pick].sum(1))
    # Time to deliver 9 of 12 parts: the last few always come slowly from a nearly empty hopper.
    need = max(1, round(parts * 0.75))
    t = [r["delivered"][need - 1][0] if len(r["delivered"]) >= need else np.inf for r in ok]
    return dict(trials=len(ok), invalid=len(results) - len(ok), delivered=done.sum() / (parts * len(ok)), lost=sum(r["lost"] for r in ok),
                single_rate=done.sum() / max(1, checks.sum()), low=float(np.quantile(single, 0.025)),
                high=float(np.quantile(single, 0.975)), biggest=max(max(r["sizes"], default=0) for r in ok),
                per_minute=60 * need / float(np.median(t)), slow=float(np.mean(np.isinf(t))),
                wall=float(np.mean([r["wall"] for r in ok])))


def show_loop(name, s):
    print(f"{name:44} delivered singly {s['delivered']:5.1%}  single when checked {s['single_rate']:4.0%} "
          f"[{s['low']:.0%}-{s['high']:.0%}]  {s['per_minute']:4.1f}/min  under 75%: {s['slow']:3.0%}  "
          f"max {s['biggest']}  lost {s['lost']}  {s['wall']:4.1f}s wall  n={s['trials']} bad={s['invalid']}", flush=True)


def show(name, s):
    print(f"{name:26} singles {s['singles']:5.0%} [{s['low']:.0%}-{s['high']:.0%}]  clean drops {s['clean_drops']:4.0%}  "
          f"stuck {s['stuck']:4.0%}  max group {s['biggest']}  {s['seconds']:5.1f}s sim  {s['wall']:4.1f}s wall  "
          f"n={s['trials']} bad={s['invalid']}", flush=True)


def report(name, results, parts):
    if any("sizes" in r for r in results):
        show_loop(name, summarise_loop(results, parts))
    else:
        show(name, summarise(results, parts))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("what", choices=["screen", "loops", "validate", "sweep"])
    parser.add_argument("--variants", type=json.loads, default=[], help="JSON list of overrides for sweep")
    parser.add_argument("--only", nargs="*", help="mechanisms to run")
    parser.add_argument("--trials", type=int, default=30)
    parser.add_argument("--parts", type=int, default=12)
    parser.add_argument("--seed", type=int, default=1000)
    parser.add_argument("--options", type=json.loads, default={}, help="JSON overrides for the mechanism")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    args.only = args.only or (LOOPS if args.what == "loops" else ONE_PASS)
    extra = {**args.options, "parts": args.parts}
    if args.what == "validate":
        ramp = run([("ramp", args.seed + i, {**extra, "parts": 5}) for i in range(args.trials)])
        tray = run([("shaken_tray", args.seed + i, extra) for i in range(args.trials)])
        g = [r["groups"] for r in ramp if r["valid"]]
        print(f"ramp, 5 parts: {np.mean([max(x, default=0) >= 2 for x in g]):.0%} of {len(g)} trials released a group; "
              f"mean largest group {np.mean([max(x, default=0) for x in g]):.1f}")
        ok = [r for r in tray if r["valid"]]
        for when in ("before", "after"):
            print(f"tray {when} shaking: median gap {np.median([r[when]['median_gap'] for r in ok]):.1f} mm, "
                  f"isolated by 5 mm {np.mean([r[when]['isolated'] for r in ok]):.0%} (n={len(ok)})")
        results = ramp + tray
    elif args.what == "sweep":
        results = run([(args.only[0], args.seed + i, {**extra, **v}) for v in args.variants for i in range(args.trials)])
        for k, v in enumerate(args.variants):
            report(" ".join(f"{a}={b}" for a, b in v.items()), results[k * args.trials:(k + 1) * args.trials], args.parts)
    else:
        results = run([(n, args.seed + i, extra) for n in args.only for i in range(args.trials)])
        for n in args.only:
            report(n, [r for r in results if r["name"] == n], args.parts)
    for r in results:
        if r.get("error"):
            print("ERROR", r["name"], r["seed"], r["error"])
            break
    if args.out:
        args.out.write_text(json.dumps(results))


if __name__ == "__main__":
    main()
