"""The recommended machine with every path physical: nothing is moved by hand between stages.

  dump hopper -> small hopper -> steep ribbed belt -> tilting plate under a camera
                      ^                                   | right: one part, on to the probe
                      +------ return chute <--------------+ left: a group, back for another try

The return chute runs under the steep belt to its lower roller, where the ribs sweep the parts
round and up again. The plate needs one hobby servo. Origin: axis of the lower roller.
Walls are modelled 6 mm thick: a thin lead can jump right through a 2 mm one in a single step.
"""
import math

import mujoco
import numpy as np

from world import World, box, carrier, walls

PITCH = 18.0
R = 2 * PITCH / math.pi              # roller radius over the belt: half a turn is two rib pitches


def smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


class Plate:
    """Tilting check plate: wait for parts to settle, look, tip one way, return."""

    def __init__(self, w, joint, spot, settle=0.6, look=0.3, swing=0.25, hold=0.55, angle=55.0):
        self.w, self.spot = w, spot
        self.q, self.v = w.joint(joint)
        self.settle, self.look, self.swing, self.hold, self.angle = settle, look, swing, hold, math.radians(angle)
        self.state, self.since, self.count, self.changed, self.side = "rest", 0.0, 0, 0.0, 0
        self.sizes, self.group, self.stuck, self.freed = [], [], False, 0
        self.freeing = False                 # tipping with the belt running to clear a wedged part
        w.motion["plate"] = self.drive

    def drive(self, t):
        a = v = 0.0
        if self.state == "tip":
            s = t - self.since
            back = self.swing + self.hold
            f = lambda s: smooth(s / self.swing) if s < back else 1 - smooth((s - back) / self.swing)
            a, v = f(s) * self.angle * self.side, (f(s + 5e-4) - f(s - 5e-4)) / 1e-3 * self.angle * self.side
        self.w.d.qpos[self.q], self.w.d.qvel[self.v] = a, v

    def on(self, p):
        x, z, half = self.spot
        return np.flatnonzero(self.w.live & (abs(p[:, 0] - x) < half) & (p[:, 2] > z - 6) & (p[:, 2] < z + 24))

    def tick(self, p):
        """True while the feeder must hold."""
        t = self.w.t
        if self.state == "tip":
            if t - self.since > 2 * self.swing + self.hold:
                self.state, self.count, self.changed = "rest", 0, t
                # A part that did not leave is wedged against the belt: next time let the belt help.
                self.stuck = any(i in self.group for i in self.on(p))
            return not self.freeing
        on = self.on(p)
        if len(on) != self.count:
            self.count, self.changed = len(on), t
        if self.count and t - self.changed > self.settle + self.look:
            self.group = [int(i) for i in on]
            self.freeing = self.stuck
            self.freed += self.stuck
            if not self.stuck:
                self.sizes.append(len(on))
            self.state, self.since, self.side = "tip", t, 1 if len(on) == 1 and not self.stuck else -1
        return self.count > 0


def elevator(rng, span=11, tilt=82.0, rib=5.0, finger=0.0, comb=11.0, speed=80.0, floor=40.0, boot=6.6, chute=44.0, width=66.0, stop_delay=0.12,
             dump=130.0, dump_tilt=40.0, dump_speed=15.0, dump_rib=5.0, wait=3.0, shared=True, plate_drop=36.0, plate_half=26.0,
             gate=0.0, gate_at=0.6, settle=0.6, look=0.3, hold=0.55, limit=120.0, **kw):
    """`span` is the distance between rollers in rib pitches, `boot` the gap round the lower roller.

    `shared` drives both belts from one motor through one-way clutches: the steep belt stands still while the
    hopper floor creeps. `wait` is how long nothing may land before the hopper feeds.
    `gate` hangs a flexible flap that far off the belt, `gate_at` of the way up, to knock extra parts back.
    `finger` adds narrow teeth of that height on each rib, `comb` mm apart, to sweep the trough.
    """
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    long = span * PITCH
    lean = f"0 {-tilt:.3f} 0"
    rib_look, dark = "0.85 0.45 0.2 1", "0.16 0.17 0.19 1"

    def at(d, up):                           # along the belt from the lower axis, out from the axis line
        return d * c - up * s, 0, d * s + up * c

    along = f"{c:.6f} 0 {s:.6f}"
    def teeth(name, place, angle):           # place(up) gives a point on the rib that far out
        out = box(name, place(rib / 2), (0.6, width / 2, rib / 2), rib_look, "belt", angle)
        if finger > rib:
            n = int((width - 4) / comb)
            for i in range(n + 1):
                x, _, z = place((rib + finger) / 2)
                out += box(f"{name}_t{i}", (x, (i - n / 2) * comb, z), (0.6, 0.8, (finger - rib) / 2), rib_look, "belt", angle)
        # Printed TPU, 1.2 mm thick and 5 to 7 mm tall, folds at roughly 300 N/m or more where a part pushes on it.
        return out.replace("<geom ", '<geom priority="1" solref="0.006 1" solimp="0.9 0.9 0.01" ')

    st = carrier("front", box("front_top", at(long / 2, R - 1.5), (long / 2, width / 2 + 2, 1.5), dark, "belt", lean),
                 [("slide", along, "0 0 0")])
    st += carrier("rear", box("rear_top", at(long / 2, -R + 1.5), (long / 2, width / 2 + 2, 1.5), dark, "belt", lean),
                  [("slide", along, "0 0 0")])
    for name, side in (("front_ribs", 1), ("rear_ribs", -1)):
        st += carrier(name, "".join(
            teeth(f"{name}{k}", lambda up: at(PITCH * k if side > 0 else long - PITCH * k, side * (R + up)), lean)
            for k in range(span)), [("slide", along, "0 0 0")])
    for name, d in (("low", 0.0), ("top", long)):
        x, _, z = at(d, 0)
        g = (f'<geom class="belt" type="cylinder" fromto="{x} {-width / 2 - 2} {z} {x} {width / 2 + 2} {z}" '
             f'size="{R - 0.05}" rgba="0.3 0.31 0.34 1"/>')
        for k in range(4):                   # ribs passing round the roller
            a = math.radians(90 * k + tilt)  # 0 is the front tangent point
            ux, uz = -math.sin(a), math.cos(a)
            g += teeth(f"{name}_rib{k}", lambda up: (x + ux * (R + up), 0, z + uz * (R + up)), f"0 {-math.degrees(a):.3f} 0")
        st += carrier(name, g, [("hinge", "0 1 0", f"{x} 0 {z}")])
    tx, _, tz = at(long, 0)
    if gate:
        st += box("gate", at(long * gate_at, R + gate + 12), (0.8, width / 2, 12), "0.3 0.7 0.4 0.6", euler=lean).replace(
            "<geom ", '<geom priority="1" solref="0.006 1" solimp="0.9 0.9 0.01" ')

    # Trough round the lower roller, hopper floor in front, return chute behind.
    gap = R + boot
    a0, a1 = math.radians(floor), -math.radians(chute)
    n = 8
    for k in range(n):
        a = a0 + (a1 - a0) * (k + 0.5) / n
        half = gap * abs(a1 - a0) / n / 2 + 0.6
        st += box(f"boot{k}", (-(gap + 3) * math.sin(a), 0, -(gap + 3) * math.cos(a)), (half + 1, width / 2, 3),
                  euler=f"0 {math.degrees(a):.3f} 0")

    def slab(name, a, start, length, sign):  # plane tangent to the trough, rising away from it
        ux, uz = sign * math.cos(a), math.sin(a)
        nx, nz = -sign * math.sin(a), math.cos(a)
        px, pz = -gap * nx, -gap * nz
        m = start + length / 2
        end = px + ux * (start + length), pz + uz * (start + length)
        return box(name, (px + ux * m - 3 * nx, 0, pz + uz * m - 3 * nz), (length / 2, width / 2, 3),
                   euler=f"0 {-sign * math.degrees(a):.3f} 0"), end
    g, (hx, hz) = slab("hopper", math.radians(floor), 0, 84.0, -1)
    st += g
    px, pz = tx + R + 2 + plate_half, tz - plate_drop
    g, (cx, cz) = slab("chute", math.radians(chute), 0, (px + 10 - gap * math.sin(math.radians(chute))) / math.cos(math.radians(chute)), 1)
    st += g

    # Check plate, dished toward the pivot so parts do not roll off at rest. The halves overlap: make it in
    # one smooth piece, because a lead wedges in any crack along the middle.
    dish = 8.0
    k, h = math.cos(math.radians(dish)), math.sin(math.radians(dish))
    st += carrier("plate", "".join(
        box(f"plate{i}", (px + i * (plate_half / 2 * k + 3 * h), 0, pz + plate_half / 2 * h - 3 * k), (plate_half / 2 + 0.6, width / 2 - 0.2, 3),
            "0.95 0.95 0.92 1", euler=f"0 {-i * dish} 0") for i in (-1, 1)), [("hinge", "0 1 0", f"{px} 0 {pz}")])
    # Guard between the chute and the accept side: a flicked part must not leave without being checked.
    st += box("guard", (cx + 1, 0, (cz + pz - 26) / 2), (1, width / 2, (pz - 26 - cz) / 2 + 1))
    # End wall curved round the pivot: it follows the plate edge up, so a part leaning on it cannot drop
    # through behind a plate that tips the other way.
    glass, bend, n = "0.7 0.8 0.9 0.3", plate_half + 1.5, 6
    for i in range(n):
        a = math.radians(4 + 48 * (i + 0.5) / n)
        st += box(f"stopper{i}", (px + (bend + 3) * math.cos(a), 0, pz + (bend + 3) * math.sin(a)),
                  (3, width / 2, bend * math.radians(48 / n) / 2 + 0.6), glass, euler=f"0 {-math.degrees(a):.2f} 0")
    x, z = px + bend * math.cos(math.radians(52)), pz + bend * math.sin(math.radians(52))
    st += box("stopper", (x + 3, 0, (z + tz + 45) / 2), (3, width / 2, (tz + 45 - z) / 2), glass)
    st += walls(hx, px + plate_half + 40, -gap - 4, tz + 45, width)

    # Dump hopper with a creeping ribbed floor. Without it the load goes straight into the small hopper.
    dp = 25.0
    if dump:
        edge = hz + 12
        dc, ds = math.cos(math.radians(dump_tilt)), math.sin(math.radians(dump_tilt))

        def on_dump(d, up):
            return hx - d * dc - up * ds, 0, edge - d * ds + up * dc
        lay, axis = f"0 {-dump_tilt:.2f} 0", [("slide", f"{dc:.5f} 0 {ds:.5f}", "0 0 0")]
        st += carrier("dump", box("dump_top", on_dump(dump / 2, -1.5), (dump / 2, width / 2 + 2, 1.5), dark, "belt", lay), axis)
        st += carrier("dump_ribs", "".join(box(f"dump_rib{i}", on_dump(dp * (i + 1), dump_rib / 2), (0.6, width / 2, dump_rib / 2),
                                               rib_look, "belt", lay) for i in range(int(dump / dp))), axis)
        back = hx - dump * dc
        st += box("back", (hx - 1, 0, edge - 14), (1, width / 2, 10)) + walls(back, hx, edge - dump * ds - 6, tz + 45, width)
        foot = edge - dump * ds - 10
        x, _, z = on_dump(dump * 0.62, 0)
    else:
        back, foot = hx, -gap
        x, z = hx + 21, hz - 21 * math.tan(math.radians(floor)) + 18
    st += box("tail", (back, 0, (foot + tz + 45) / 2), (1, width / 2, (tz + 45 - foot) / 2))
    # A clear lid: ribs and the plate can flick a part. Closed once the load is in.
    st += box("lid", ((back + px + plate_half + 5) / 2, 0, tz + 47), ((px + plate_half + 5 - back) / 2, width / 2 + 2, 2),
              "0.7 0.8 0.9 0.1")
    w = World(st, (x, z + 1), rng, **kw)

    move, creep, travel = [0.0], [0.0], [0.0, 0.0]
    j = {k: w.joint(k + "_0") for k in ("front", "rear", "front_ribs", "rear_ribs", "low", "top", *(("dump", "dump_ribs") if dump else ()))}

    def put(name, q, v):
        w.d.qpos[j[name][0]], w.d.qvel[j[name][1]] = q, v

    def apply(_):
        dt = w.m.opt.timestep
        travel[0] = (travel[0] + move[0] * dt) % PITCH
        travel[1] = (travel[1] + creep[0] * dt) % dp
        put("front", 0, move[0]), put("rear", 0, -move[0])
        put("front_ribs", travel[0], move[0]), put("rear_ribs", -travel[0], -move[0])
        put("low", travel[0] / R, move[0] / R), put("top", travel[0] / R, move[0] / R)
        if dump:
            put("dump", 0, creep[0]), put("dump_ribs", travel[1], creep[0])
    w.motion["belt"] = apply
    plate = Plate(w, "plate_0", (px, pz, plate_half + 1), settle, look, hold=hold)
    lid = w.m.geom("lid").id
    w.m.geom_contype[lid] = 0
    w.load()
    until = w.t + 0.6                        # let the pile spread before the lid closes on it
    while w.t < until:
        w.step()
    w.m.geom_contype[lid] = 2

    start, bulk, idle, fell_at = w.t, np.full(w.n, bool(dump)), 0.0, -9.0
    out, missed, wrong, held = [], 0, 0, -9.0
    moving = {g for g in range(w.m.ngeom) if w.m.geom_bodyid[g] in {w.m.body(b).id for b in ("low", "front_ribs", "rear_ribs", "top")}}
    pinch, force = [], np.zeros(6)           # hardest squeeze on the belt in each 0.1 s, in newtons
    while w.t < start + limit and w.live.any():
        p = w.pos()
        busy = plate.tick(p)
        if not busy:
            held = w.t                       # last moment the plate was clear
        halted = busy and w.t - held > stop_delay
        move[0] = 0.0 if halted else speed
        idle = 0.0 if busy else idle + w.m.opt.timestep
        creep[0] = dump_speed if dump and bulk.any() and (idle > wait or w.t - fell_at < stop_delay) else 0.0
        if shared and creep[0]:
            move[0] = 0.0
        w.step()
        if int(round(w.t / w.m.opt.timestep)) % 10 == 0:
            hard = 0.0
            for i in range(w.d.ncon):
                if move[0] and (w.d.contact.geom1[i] in moving or w.d.contact.geom2[i] in moving):
                    mujoco.mj_contactForce(w.m, w.d, i, force)
                    hard = max(hard, force[0] * 1e-6)
            slot = int((w.t - start) * 10)
            pinch += [0.0] * (slot + 1 - len(pinch))
            pinch[slot] = max(pinch[slot], hard)
        p = w.pos()
        fell = bulk & (p[:, 0] > hx) & (p[:, 2] < hz + 9)
        if fell.any():
            bulk &= ~fell
            idle, fell_at = 0.0, w.t
        for i in np.flatnonzero(w.live & (p[:, 0] > cx + 2) & (p[:, 2] < pz - 32)):
            i = int(i)                       # left by the accept side
            if plate.state == "tip" and plate.side > 0 and i in plate.group:
                out.append((w.t - start, i))
            else:
                wrong += 1                   # nobody approved this one
            w.park(i)
        for i in np.flatnonzero(w.live & (p[:, 2] < -gap - 20)):
            missed += 1
            w.live[i] = False
    return dict(sizes=plate.sizes, delivered=[(t, k + 1) for k, (t, _) in enumerate(out)], lost=missed, unapproved=wrong, freed=plate.freed, pinch=pinch,
                left=int(w.live.sum()), seconds=w.t - start, valid=w.valid())
