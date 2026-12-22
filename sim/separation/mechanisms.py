"""Candidate separation mechanisms. Each returns the drops seen at its last edge.

A trial starts from the same kind of tangled pile. Result: a list of (time, part) in the
order parts left, plus how many never left. `run.py` turns that into singles and groups.
"""
import math

import numpy as np

from world import WIDTH, World, belt, box, carrier, walls

LATENCY = 0.06        # s from a part passing the beam to the drive stopping
PAUSE = 0.6           # s the drive stays stopped after a drop
FALL = 4.0            # mm below an edge that counts as dropped


def collect(w, edge_x, edge_z, drops):
    """Record and remove parts that have gone over the final edge."""
    p = w.pos()
    for i in np.flatnonzero(w.live & (p[:, 0] > edge_x - 2) & (p[:, 2] < edge_z - FALL)):
        drops.append((w.t, int(i)))
        w.park(i)
    for i in np.flatnonzero(w.live & (p[:, 2] < edge_z - 120)):
        w.live[i] = False       # escaped the machine: counted as not delivered


def finish(w, drops):
    return dict(drops=drops, left=w.n - len(drops), seconds=w.t, valid=w.valid())


def check_plate(x0, top, width=WIDTH):
    """Where parts land to be looked at. In the machine this is a short reversible belt."""
    return (box("plate_floor", (x0 + 28, 0, top - 1), (40, width / 2 + 2, 1), "0.95 0.95 0.92 1")
            + box("plate_lip", (x0 - 12, 0, top + 3), (1, width / 2, 4), "0.95 0.95 0.92 1")
            + box("plate_end", (x0 + 68, 0, top + 15), (1, width / 2, 16), "0.7 0.8 0.9 0.3")
            + walls(x0 - 13, x0 + 68, top - 2, top + 30, width))


class Checker:
    """The full machine: look at the plate, keep a single part, send a group back.

    Assumes the look is always right. `delivered` holds (time, checks so far) per accepted part.
    """
    SETTLE = 0.6

    def __init__(self, w, home, x0, top, check=1.5):
        self.w, self.home, self.x0, self.top, self.check = w, home, x0, top, check
        self.sizes, self.delivered, self.extra = [], [], 0.0
        self.seen, self.latest, self.back = 0, 0.0, -1e9

    def tick(self):
        """Call every step. True while the plate is occupied, so the feeder should hold."""
        w, p = self.w, self.w.pos()
        on = np.flatnonzero(w.live & (p[:, 0] > self.x0 - 13) & (p[:, 2] < self.top + 12) & (p[:, 2] > self.top - 1))
        if len(on) != self.seen:
            self.seen, self.latest = len(on), w.t
        if self.seen and w.t - self.latest > self.SETTLE:
            self.decide(on, p)
            self.seen = 0
        return self.seen > 0

    def decide(self, group, p):
        w = self.w
        self.sizes.append(len(group))
        self.extra += self.check - self.SETTLE
        if len(group) == 1:
            w.park(group[0])
            self.delivered.append((w.t + self.extra, len(self.sizes)))
            return
        # The same tangle goes back, held as it lay, and falls from just above the pile.
        rest = np.setdiff1d(np.flatnonzero(w.live), group)
        near = [i for i in rest if self.back < p[i, 0] < self.home[0] + 45]
        pile = max((w.d.geom_xpos[w.geoms[i], 2].max() for i in near), default=-1e9)
        low = min(w.d.geom_xpos[w.geoms[i], 2].min() for i in group)
        shift = np.array([self.home[0] - p[group, 0].mean(), 0, max(self.home[1], pile + 6) - low])
        for i in group:
            w.d.qpos[w.qadr[i]:w.qadr[i] + 3] += shift
            w.d.qvel[w.vadr[i]:w.vadr[i] + 6] = 0

    def result(self, start):
        lost = self.w.n - len(self.delivered) - int(self.w.live.sum())
        return dict(sizes=self.sizes, delivered=[(t - start, c) for t, c in self.delivered], lost=lost,
                    left=self.w.n - len(self.delivered), seconds=self.w.t + self.extra - start,
                    valid=self.w.valid())


def ramp(rng, limit=14, rate=4.0, **kw):
    """Validation: the card ramp from the bench trial, tilted slowly until parts slide."""
    plate = box("plate", (0, 0, -1.5), (60, WIDTH / 2, 1.5), "0.8 0.7 0.5 1")
    rails = walls(-60, 60, 0, 25)
    s = carrier("ramp", plate + rails, [("hinge", "0 1 0", "60 0 0")])
    w = World(s, (-15, 0.5), rng, **kw)
    w.drive_path("ramp_0", lambda t: (math.radians(max(0, t - 1) * rate), math.radians(rate) if t > 1 else 0))
    w.load()
    drops = []
    while w.t < limit and w.live.any():
        w.step()
        collect(w, 60, 0, drops)
    return finish(w, drops)


def shaken_tray(rng, seconds=5.0, amplitude=8.0, hz=4.0, **kw):
    """Validation: parts spread on a flat tray, then the tray is shaken sideways."""
    floor = box("floor", (0, 0, -1.5), (80, 100, 1.5), "0.92 0.92 0.88 1")
    rim = "".join(box(f"rim{i}", c, h) for i, (c, h) in enumerate(
        [((81, 0, 8), (1, 100, 8)), ((-81, 0, 8), (1, 100, 8)), ((0, 101, 8), (80, 1, 8)), ((0, -101, 8), (80, 1, 8))]))
    w = World(carrier("tray", floor + rim, [("slide", "1 0 0", "0 0 0"), ("slide", "0 1 0", "0 0 0")]), (0, 300), rng, **kw)
    for i in range(w.n):           # start from a hand-spread layer, not a pile
        q = w.qadr[i]
        w.d.qpos[q:q + 3] = rng.uniform(-60, 60), rng.uniform(-80, 80), 12
        quat = rng.normal(size=4)
        w.d.qpos[q + 3:q + 7] = quat / np.linalg.norm(quat)
    om = 2 * math.pi * hz

    def wave(phase):
        def path(t):
            s = t - 0.8
            if not 0 < s < seconds:
                return 0.0, 0.0
            return amplitude * math.sin(om * s + phase), amplitude * om * math.cos(om * s + phase)
        return path
    w.drive_path("tray_0", wave(0))
    w.drive_path("tray_1", wave(math.pi / 2))
    while w.t < 0.75:
        w.step()
    before = nearest(w)
    while w.t < seconds + 1.3:
        w.step()
    return dict(before=before, after=nearest(w), valid=w.valid())


def points(w, i):
    g = w.geoms[i]
    axis = w.d.geom_xmat[g][:, [2, 5, 8]] * w.m.geom_size[g, 1][:, None]
    return np.concatenate([w.d.geom_xpos[g] + s * axis for s in (-1, -0.5, 0, 0.5, 1)])


def nearest(w):
    """Median plan-view gap from each part to its nearest neighbour, in mm."""
    pts = [points(w, i)[:, :2] for i in range(w.n)]
    gap = np.full((w.n, w.n), np.inf)
    for i in range(w.n):
        for j in range(i):
            gap[i, j] = gap[j, i] = np.sqrt(((pts[i][:, None] - pts[j][None]) ** 2).sum(-1)).min()
    return dict(median_gap=float(np.median(gap.min(0))), isolated=float((gap.min(0) > 5).mean()))


def vibrating_channel(rng, closed=True, hz=50.0, amplitude=0.35, angle=30.0, limit=45, loop=False, **kw):
    """A straight channel vibrated along a tilted line, as in many DIY sorters."""
    s = carrier("chan", box("floor", (0, 0, -1.5), (90, WIDTH / 2, 1.5)) + walls(-90, 90, 0, 40)
                + box("back", (-91, 0, 20), (1, WIDTH / 2, 20)),
                [("slide", "1 0 0", "0 0 0"), ("slide", "0 0 1", "0 0 0")])
    if loop:
        s += check_plate(92, -24)
    w = World(s, (-55, 0.5), rng, **kw)
    on, om = [0.0], 2 * math.pi * hz
    for axis, k in ((0, math.cos(math.radians(angle))), (1, math.sin(math.radians(angle)))):
        w.drive_path(f"chan_{axis}", lambda t, k=k: (on[0] * k * amplitude * math.sin(om * t),
                                                    on[0] * k * amplitude * om * math.cos(om * t)))
    w.load()
    drops, hold = [], -1.0
    checker, start = Checker(w, (-50, 5), 92, -24) if loop else None, w.t
    busy = False
    while w.t < limit and w.live.any():
        want = 0.0 if (closed and LATENCY < w.t - hold < PAUSE + LATENCY) or (busy and w.t - checker.latest > LATENCY) else 1.0
        on[0] += np.clip(want - on[0], -0.03, 0.03)      # about 17 ms to spin up or down
        w.step()
        if checker:
            busy = checker.tick()
            continue
        n = len(drops)
        collect(w, 90, 0, drops)
        if len(drops) > n and w.t - hold > PAUSE:
            hold = w.t
    return checker.result(start) if checker else finish(w, drops)


def belts(rng, speeds=(12.0, 40.0), closed=True, lengths=(110, 90, 90), step=14.0, limit=70,
          agitate=None, loop=False, **kw):
    """One or more flat belts in a row, each a small step lower than the one before.

    Open loop: all belts run continuously. Closed loop: a belt stops when a part falls off
    its end, and a feeding belt waits until the landing area below it is clear.
    """
    n = len(speeds)
    edges, s, x = [], "", -60.0
    for k in range(n):
        x1 = x + lengths[k]
        s += belt(f"b{k}", x, x1, -step * k) + walls(x - 4, x1 + 4, -step * k + 0.3, 40)
        edges.append((x1, -step * k))
        x = x1 - 6                       # next belt starts slightly under this edge
    if loop:
        s += check_plate(edges[-1][0] + 2, edges[-1][1] - 24)
    s += box("back", (-61, 0, 20), (1, WIDTH / 2, 20))
    if agitate:                          # closed box while agitating, opened afterwards
        s += box("gate", (edges[0][0] - 3, 0, 60), (1, WIDTH / 2, 60), "0.7 0.8 0.9 0.3")
        s += box("lid", ((edges[0][0] - 61) / 2, 0, 62), (60, WIDTH / 2 + 2, 1), "0.7 0.8 0.9 0")
        s += "".join(box(f"tall{y}", (-5, y * (WIDTH / 2 + 1), 50), (60, 1, 12), "0.7 0.8 0.9 0") for y in (-1, 1))
    w = World(s, (-35, 0.5), rng, **kw)
    drive = [w.drive_velocity(f"b{k}") for k in range(n)]
    if agitate:
        w.m.geom_contype[w.m.geom("lid").id] = 0
    w.load()
    if agitate and (w.pos()[:, 2] < 60).all():
        w.m.geom_contype[w.m.geom("lid").id] = 2
    if agitate:
        agitate(w)
        w.m.geom_contype[w.m.geom("gate").id] = 0
        w.m.geom_rgba[w.m.geom("gate").id, 3] = 0
    start, drops = w.t, []
    checker = Checker(w, (-25, 5), edges[-1][0] + 2, edges[-1][1] - 24) if loop else None
    busy = False
    fell = [set() for _ in range(n)]
    hold = [-9.0] * n
    while w.t < start + limit and w.live.any():
        p = w.pos()
        for k in range(n):
            run = True
            if closed:
                run = not (LATENCY < w.t - hold[k] < PAUSE + LATENCY)
                if k + 1 < n and run:
                    x1, z1 = edges[k]
                    landing = w.live & (p[:, 2] < z1 - FALL) & (p[:, 0] < x1 + 24)
                    run = not landing.any() or w.t - hold[k] <= LATENCY or w.t - hold[k] > 4   # free a straddling clump
            if busy and k == n - 1 and w.t - checker.latest > LATENCY:
                run = False
            drive[k][0] = speeds[k] if run else 0.0
        w.step()
        p = w.pos()
        for k in range(n - 1):
            x1, z1 = edges[k]
            for i in np.flatnonzero(w.live & (p[:, 0] > x1 - 2) & (p[:, 2] < z1 - FALL)):
                if i not in fell[k]:
                    fell[k].add(i)
                    if w.t - hold[k] > PAUSE:
                        hold[k] = w.t
        if checker:
            busy = checker.tick()
            for k in range(n - 1):            # returned parts may fall off each edge again
                fell[k] = {i for i in fell[k] if p[i, 2] < edges[k][1] - FALL}
            continue
        before = len(drops)
        collect(w, *edges[-1], drops)
        if len(drops) > before and w.t - hold[-1] > PAUSE:
            hold[-1] = w.t
    if checker:
        return checker.result(start)
    out = finish(w, drops)
    out["seconds"] -= start
    return out


def air(seconds=5.0, jet=22000.0, every=0.25, pulse=0.05):
    """Puffs from one of nine holes under the pile, picked at random. Jet speed in mm/s."""
    def agitate(w):
        holes = [(x, y) for x in (-50, -35, -20) for y in (-13, 0, 13)]
        rho = 1.2e-6
        end, state = w.t + seconds, [0.0, holes[0]]
        begin = w.t

        def force():
            s = w.t - begin
            if s >= state[0]:
                state[0], state[1] = state[0] + every, holes[w.rng.integers(9)]
            if s - (state[0] - every) > pulse:
                return
            hx, hy = state[1]
            for i in np.flatnonzero(w.live):
                g = w.geoms[i]
                c, h = w.d.geom_xpos[g], np.maximum(w.d.geom_xpos[g, 2], 0)
                spread = 1.5 + 0.1 * h                    # free-jet widening
                u = jet * 1.5 / spread * np.exp(-((c[:, 0] - hx) ** 2 + (c[:, 1] - hy) ** 2) / (2 * spread ** 2))
                area = 2 * w.m.geom_size[g, 0] * 2 * (w.m.geom_size[g, 1] + w.m.geom_size[g, 0])
                f = np.zeros((len(g), 3))
                f[:, 2] = 0.5 * rho * 1.1 * area * u ** 2
                push(w, i, c, f)
        w.force = force
        while w.t < end:
            w.step()
        settle(w, 0.5)
    return agitate


def water(seconds=6.0, rms=450.0):
    """Stirred water over the first belt, then two seconds to settle before draining."""
    def agitate(w):
        rho, begin = 1.0e-3, w.t
        k = w.rng.normal(size=(10, 3))
        k *= (2 * math.pi / w.rng.uniform(15, 50, size=10) / np.linalg.norm(k, axis=1))[:, None]
        direction = np.cross(k, w.rng.normal(size=(10, 3)))          # divergence-free modes
        direction /= np.linalg.norm(direction, axis=1)[:, None]
        phase, omega = w.rng.uniform(0, 2 * math.pi, 10), w.rng.uniform(4, 25, 10)

        def force():
            s = w.t - begin
            strength = rms * math.sqrt(6 / 10) * (1 if s < seconds else math.exp(-(s - seconds) / 0.4))
            g = np.concatenate(w.geoms)                    # all capsules of all parts at once
            part = np.repeat(np.arange(w.n), [len(x) for x in w.geoms])
            r, h = w.m.geom_size[g, 0], w.m.geom_size[g, 1]
            axis = w.d.geom_xmat[g][:, [2, 5, 8]] * h[:, None]
            rot = w.d.xmat[w.body].reshape(-1, 3, 3)
            vel = np.stack([w.d.qvel[v:v + 3] for v in w.vadr])
            spin = np.einsum("nij,nj->ni", rot, np.stack([w.d.qvel[v + 3:v + 6] for v in w.vadr]))
            for sign in (-1, 1):              # both ends, so the water also damps rotation
                c = w.d.geom_xpos[g] + sign * axis
                u = strength * np.cos(c @ k.T + omega * s + phase) @ direction
                rel = u - vel[part] - np.cross(spin[part], c - w.d.xpos[w.body][part])
                f = 0.25 * rho * 1.1 * (4 * r * (h + r))[:, None] * np.linalg.norm(rel, axis=1)[:, None] * rel
                f[:, 2] += 0.5 * rho * GRAV * math.pi * r ** 2 * (2 * h + 4 / 3 * r)
                torque = np.cross(c - w.d.xipos[w.body][part], f)
                np.add.at(w.d.xfrc_applied, w.body[part], np.hstack([f, torque]))
        w.force = force
        while w.t < begin + seconds + 2.0:
            w.step()
        settle(w, 0.3)
    return agitate


GRAV = 9810.0


def push(w, i, points_, forces):
    b = w.body[i]
    w.d.xfrc_applied[b, :3] += forces.sum(0)
    w.d.xfrc_applied[b, 3:] += np.cross(points_ - w.d.xipos[b], forces).sum(0)


def settle(w, seconds):
    w.force = None
    w.d.xfrc_applied[:] = 0
    end = w.t + seconds
    while w.t < end:
        w.step()


def ledge_lift(rng, depth=4.0, pitch=32.0, tilt=70.0, speed=25.0, height=75.0, pocket=WIDTH, limit=60, **kw):
    """A steep belt with small ledges lifts parts out of a hopper; extras fall back."""
    c, s_ = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    # Board surface passes through the origin, rising along (c, 0, s_); its normal points to -x.
    span, geoms = 180.0, []
    a = f"0 {-tilt:.2f} 0"
    half = span / 2
    mid = 130.0 - half
    geoms.append(box("board", (mid * c + 1.5 * s_, 0, mid * s_ - 1.5 * c), (half, WIDTH / 2, 1.5),
                     "0.16 0.17 0.19 1", "belt", a))
    k = 0
    while 130 - k * pitch > 130 - span:
        d = 130 - k * pitch
        geoms.append(box(f"ledge{k}", (d * c - depth / 2 * s_, 0, d * s_ + depth / 2 * c),
                         (0.8, pocket / 2, depth / 2), "0.85 0.45 0.2 1", "belt", a))
        k += 1
    st = carrier("lift", "".join(geoms), [("slide", f"{c:.5f} 0 {s_:.5f}", "0 0 0")])
    # Hopper: a sloping floor that meets the board. Ledges rise through it, as through a slotted wiper.
    st += box("slope", (-36, 0, 5), (42, WIDTH / 2, 1), euler="0 22 0")
    st += walls(-80, 60, -30, 130) + box("back", (-74, 0, 45), (1, WIDTH / 2, 45))
    w = World(st, (-42, 14), rng, **kw)
    w.load()
    t0 = w.t
    # The ledges repeat, so stepping back by one pitch is the same as an endless belt.
    w.drive_path("lift_0", lambda t: (speed * max(0, t - t0) % pitch, speed if t > t0 else 0))
    drops = []
    while w.t < t0 + limit and w.live.any():
        w.step()
        p = w.pos()
        for i in np.flatnonzero(w.live & (p[:, 2] < -60)):
            w.live[i] = False
        for i in np.flatnonzero(w.live & (p[:, 2] > height)):
            drops.append((w.t, int(i)))
            w.park(i)
    out = finish(w, drops)
    out["seconds"] -= t0
    return out


def ribbed_belt(rng, tilt=60.0, rib=3.5, pitch=18.0, speed=50.0, floor=40.0, length=110.0, roller=8.0, width=WIDTH,
                latency=LATENCY, check=1.5, limit=90, loop=True, stop=True,
                dump=0.0, dump_tilt=40.0, dump_speed=15.0, dump_rib=5.0, wait=2.5, **kw):
    """One belt climbs out of the hopper and stops each time something drops off its top.

    The check position sits below the top roller but above the hopper, so a rejected group
    can fall back without being lifted. `rib` is the height of the ribs across the belt.

    `dump` adds a bulk hopper of that length behind, whose floor is a slow belt rising at
    `dump_tilt`. It creeps only after the ribbed belt has run `wait` s with nothing to show, and
    stops as soon as something falls off its end, so the big pile never leans on the ribbed belt.
    """
    c, s_ = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    rot = f"0 {-tilt:.2f} 0"
    low = -45.0

    def on_belt(d, up):                      # d along the belt, up along its normal
        return d * c - up * s_, 0, d * s_ + up * c
    st = carrier("face", box("face_top", on_belt((low + length) / 2, -1.5), ((length - low) / 2, width / 2 + 2, 1.5),
                             "0.16 0.17 0.19 1", "belt", rot), [("slide", f"{c:.5f} 0 {s_:.5f}", "0 0 0")])
    cx, _, cz = on_belt(length, -roller)
    st += carrier("roll", f'<geom class="belt" type="cylinder" fromto="{cx} {-width / 2 - 2} {cz} {cx} {width / 2 + 2} {cz}" '
                  f'size="{roller}" rgba="0.3 0.31 0.34 1"/>', [("hinge", "0 1 0", f"{cx} 0 {cz}")])
    ribs = []
    if rib > 0:
        count = int((length - low) / pitch)
        ribs = [length - pitch * (k + 1) for k in range(count)]
        st += carrier("ribs", "".join(box(f"rib{k}", on_belt(d, rib / 2), (0.6, width / 2, rib / 2),
                                          "0.85 0.45 0.2 1", "belt", rot) for k, d in enumerate(ribs)),
                      [("slide", f"{c:.5f} 0 {s_:.5f}", "0 0 0")])
    x0, top = cx + 1, cz - 26             # check plate, well above the hopper floor
    if loop:
        st += check_plate(x0, top, width)
    # Hopper floor slopes down to meet the belt near d = 0; walls close the sides.
    # The floor must be steeper than the friction angle of the parts, or they never reach the belt.
    fc, fs = math.cos(math.radians(floor)), math.sin(math.radians(floor))
    st += box("slope", (-41 * fc - fs, 0, 41 * fs - fc), (45, width / 2, 1), euler=f"0 {floor} 0")
    back = -84 * fc
    st += walls(back, cx + 30, -40, cz + 50, width)
    home = -45 * fc
    cup_at = (home, 45 * fs + 13 * fs / fc + 1)
    edge = 84 * fs + 12
    if dump:
        tc, ts = math.cos(math.radians(dump_tilt)), math.sin(math.radians(dump_tilt))

        def on_dump(d, up):                  # d back from the edge, up along the belt normal
            return back - d * tc - up * ts, 0, edge - d * ts + up * tc
        tilted, axis = f"0 {-dump_tilt:.2f} 0", [("slide", f"{tc:.5f} 0 {ts:.5f}", "0 0 0")]
        st += carrier("dump", box("dump_top", on_dump(dump / 2, -1.5), (dump / 2, width / 2 + 2, 1.5),
                                  "0.16 0.17 0.19 1", "belt", tilted), axis)
        dump_pitch = 25.0
        if dump_rib:
            st += carrier("dump_ribs", "".join(
                box(f"dump_rib{k}", on_dump(dump_pitch * (k + 1), dump_rib / 2), (0.6, width / 2, dump_rib / 2),
                    "0.85 0.45 0.2 1", "belt", tilted) for k in range(int(dump / dump_pitch))), axis)
        rear = back - dump * tc
        st += box("back", (back - 1, 0, edge - 14), (1, width / 2, 10)) + walls(rear, back, edge - dump * ts - 6, edge + 110, width)
        st += box("rear", (rear, 0, edge + 50 - dump * ts / 2), (1, width / 2, 60 + dump * ts / 2))
        cup_at = on_dump(dump * 0.62, 0)[0], on_dump(dump * 0.62, 0)[2] + 1
    else:
        st += box("back", (back, 0, 84 * fs + 30), (1, width / 2, 45))
    w = World(st, cup_at, rng, **kw)
    move, travel = [0.0], [0.0]
    q, v = w.joint("face_0")
    rq, rv = w.joint("roll_0")
    bq = w.joint("ribs_0") if ribs else None

    creep, bulk, idle, fell_at = [0.0, 0.0], np.full(w.n, bool(dump)), 0.0, -9.0
    creep_at = w.joint("dump_0") if dump else None
    ribs_at = w.joint("dump_ribs_0") if dump and dump_rib else None

    def apply(_):
        w.d.qpos[q], w.d.qvel[v] = 0.0, move[0]
        w.d.qpos[rq], w.d.qvel[rv] = 0.0, move[0] / roller
        if bq:
            travel[0] = (travel[0] + move[0] * w.m.opt.timestep) % pitch
            w.d.qpos[bq[0]], w.d.qvel[bq[1]] = travel[0], move[0]
        if dump:
            w.d.qpos[creep_at[0]], w.d.qvel[creep_at[1]] = 0.0, creep[0]
            if dump_rib:
                creep[1] = (creep[1] + creep[0] * w.m.opt.timestep) % dump_pitch
                w.d.qpos[ribs_at[0]], w.d.qvel[ribs_at[1]] = creep[1], creep[0]
    w.motion["belt"] = apply
    w.load()
    start, drops, hold = w.t, [], -9.0
    checker, busy = Checker(w, (home, 45 * fs + 25), x0, top, check) if loop else None, False
    if checker and dump:
        checker.back = back
    while w.t < start + limit and w.live.any():
        halted = stop and (latency < w.t - hold < PAUSE + latency or busy and w.t - checker.latest > latency)
        move[0] = 0.0 if halted else speed
        if dump:                             # idle counts belt running time since anything arrived
            idle = 0.0 if busy else idle + (not halted) * w.m.opt.timestep
            creep[0] = dump_speed if idle > wait or w.t - fell_at < latency else 0.0
        w.step()
        p, n = w.pos(), len(drops)
        fell = bulk & (p[:, 0] > back) & (p[:, 2] < edge - FALL)
        if fell.any():
            bulk &= ~fell
            idle, fell_at = 0.0, w.t
        for i in np.flatnonzero(w.live & (p[:, 2] < -80)):
            w.live[i] = False
        if checker:
            busy = checker.tick()
            continue
        for i in np.flatnonzero(w.live & (p[:, 0] > cx) & (p[:, 2] < cz - 4)):
            drops.append((w.t, int(i)))
            w.park(i)
        if len(drops) > n and w.t - hold > PAUSE:
            hold = w.t
    if checker:
        return checker.result(start)
    out = finish(w, drops)
    out["seconds"] -= start
    return out
