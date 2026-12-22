"""Physics scenes for testing how a loose pile of bent-lead parts can be separated.

Units: millimetre, gram, second. x is the direction of travel, z is up.
Parts are rigid chains of capsules, so hooked leads catch each other as real ones do.
Leads do not bend and nothing here is calibrated against measured friction.
"""
import math
import os

import mujoco
import numpy as np

DT = float(os.environ.get("BENCHSORT_SIM_DT", 0.001))
GRAVITY = 9810.0
WIDTH = 44.0          # clear channel width between side walls
PARK_Z = -400.0       # floor far below where finished parts are stored


# Common hobby parts, sizes from typical datasheets. Leads as bought ("new") or cut and reused.
# body: shape, half sizes (mm), density (g/mm3); leads: x offsets, radius, length as bought
RADIAL = {
    "transistor": (("box", (2.3, 1.8, 2.3), 0.0021), (-1.27, 0, 1.27), 0.23, 13.0),      # TO-92
    "ceramic": (("ellipsoid", (2.5, 1.3, 2.5), 0.0030), (-1.27, 1.27), 0.25, 25.0),
    "electrolytic": (("cylinder", (2.5, 5.5), 0.0016), (-1.0, 1.0), 0.25, 20.0),         # 5 x 11 mm
    "led": (("cylinder", (2.5, 4.3), 0.0014), (-1.27, 1.27), 0.25, 25.0),                # 5 mm
}
HOBBY = {"axial": 0.35, "axial_new": 0.15, "transistor": 0.15, "ceramic": 0.13, "electrolytic": 0.10, "led": 0.12}


def radial_xml(index, kind, rng, lead_mm):
    """A part with its leads on one side, slightly splayed. Half keep leads as bought, half are cut."""
    (shape, half, density), offsets, r, long = RADIAL[kind]
    length = long if rng.random() < 0.5 else min(long, lead_mm * rng.uniform(0.75, 1.25))
    colour = {"transistor": "0.15 0.15 0.17 1", "ceramic": "0.85 0.55 0.20 1", "electrolytic": "0.10 0.15 0.40 1",
              "led": "0.85 0.15 0.15 1"}[kind]
    out = f'<geom class="part" type="{shape}" size="{" ".join(map(str, half))}" density="{density}" rgba="{colour}"/>'
    z = -half[-1]
    lean = math.radians(rng.normal(0, 12))                # leads of one part usually bend together
    for x in offsets:
        a = lean + math.radians(rng.normal(0, 4))
        b = math.radians(rng.normal(0, 5)) + math.radians(6) * np.sign(x)
        knee = np.array([x + length * 0.6 * math.sin(b), length * 0.6 * math.sin(a), z - length * 0.6 * math.cos(a)])
        tip = knee + length * 0.4 * np.array([math.sin(b), math.sin(a * 1.8), -math.cos(a * 1.8)])
        for p, q in (((x, 0, z), knee), (knee, tip)):
            ends = " ".join(f"{v:.3f}" for v in (*p, *q))
            out += f'<geom class="part" fromto="{ends}" size="{r}" density="0.0078" rgba="0.75 0.75 0.78 1"/>'
    return f'<body name="p{index}" pos="0 0 {200 + 40 * index}"><freejoint/>{out}</body>'


def part_xml(index, kind, rng, lead_mm):
    """One bent axial resistor or two-lead bead, origin at the body centre."""
    if kind in RADIAL:
        return radial_xml(index, kind, rng, lead_mm)
    segments = []

    def seg(a, b, radius, density, rgba):
        ends = " ".join(f"{v:.3f}" for v in (*a, *b))
        segments.append(f'<geom class="part" fromto="{ends}" size="{radius}" '
                        f'density="{density}" rgba="{rgba}"/>')

    wire = "0.75 0.75 0.78 1"
    if kind == "axial_new":              # quarter-watt resistor, 60 mm across straight leads
        bend = [math.radians(v) for v in rng.normal(0, 5, 4)]
        seg((-2.0, 0, 0), (2.0, 0, 0), 1.15, 0.0025, "0.80 0.70 0.50 1")
        for k, side in enumerate((-1, 1)):
            knee = np.array([side * 17.0, 15 * math.sin(bend[k]), 0])
            seg((side * 2.0, 0, 0), knee, 0.28, 0.0078, wire)
            seg(knee, knee + [side * 13.0, 13 * math.sin(bend[k + 2]), 0], 0.28, 0.0078, wire)
        return f'<body name="p{index}" pos="0 0 {200 + 40 * index}"><freejoint/>{"".join(segments)}</body>'
    if kind == "axial":
        half, shoulder, body_r = 2.2, 4.6, 1.1
        colour = "0.25 0.62 0.80 1"
    else:
        half, shoulder, body_r = 0.4, 1.4, 2.0
        colour = "0.20 0.30 0.80 1"
    seg((-half, 0, 0), (half, 0, 0), body_r, 0.0025, colour)
    for side in (-1, 1):
        start = np.array([side * half, 0.0, 0.0])
        bend = np.array([side * shoulder, 0.0, 0.0])
        length = lead_mm * rng.uniform(0.75, 1.25)
        splay = math.radians(rng.normal(8, 12))
        twist = math.radians(rng.normal(0, 12))
        leg = np.array([side * math.sin(splay), math.sin(twist), -math.cos(splay)])
        leg /= np.linalg.norm(leg)
        knee = bend + leg * length * 0.75
        curl = math.radians(rng.choice([-1, 1]) * rng.uniform(10, 70))
        hook = np.array([leg[0] * math.cos(curl) - leg[2] * math.sin(curl), leg[1],
                         leg[0] * math.sin(curl) + leg[2] * math.cos(curl)])
        tip = knee + hook * length * 0.25
        seg(start, bend, 0.3, 0.0078, wire)
        seg(bend, knee, 0.3, 0.0078, wire)
        seg(knee, tip, 0.3, 0.0078, wire)
    return f'<body name="p{index}" pos="0 0 {200 + 40 * index}"><freejoint/>{"".join(segments)}</body>'


def box(name, centre, half, rgba="0.55 0.57 0.60 1", cls="fixed", euler="0 0 0"):
    p = " ".join(f"{v:.3f}" for v in centre)
    s = " ".join(f"{v:.3f}" for v in half)
    return f'<geom name="{name}" class="{cls}" type="box" pos="{p}" size="{s}" euler="{euler}" rgba="{rgba}"/>'


def carrier(name, geoms, axes):
    """A body moved by the script. Contacts feel its velocity; parts cannot push it."""
    joints = "".join(f'<joint name="{name}_{i}" type="{t}" axis="{a}" pos="{p}"/>'
                     for i, (t, a, p) in enumerate(axes))
    return (f'<body name="{name}" gravcomp="1">{joints}'
            f'<inertial pos="0 0 0" mass="1e6" diaginertia="1e9 1e9 1e9"/>{geoms}</body>')


def belt(name, x0, x1, top, width=WIDTH):
    geom = box(name + "_top", ((x0 + x1) / 2, 0, top - 1.5), ((x1 - x0) / 2, width / 2 + 2, 1.5),
               "0.16 0.17 0.19 1", "belt")
    return carrier(name, geom, [("slide", "1 0 0", "0 0 0")])


def walls(x0, x1, z0, z1, width=WIDTH):
    c, h = (x0 + x1) / 2, (x1 - x0) / 2
    clear = "0.7 0.8 0.9 0.18"
    return "".join(box(f"wall{side}_{x0:.0f}_{z0:.0f}", (c, side * (width / 2 + 1), (z0 + z1) / 2),
                       (h, 1, (z1 - z0) / 2), clear) for side in (-1, 1))


def cup(x, z, radius=13.0, height=70.0):
    """Loading cup. The pile settles inside, then the cup is switched off."""
    out, n = [], 10
    for i in range(n):
        a = 2 * math.pi * i / n
        out.append(box(f"cup{i}", (x + (radius + 1) * math.cos(a), (radius + 1) * math.sin(a), z + height / 2),
                       (1, radius * math.tan(math.pi / n) + 0.8, height / 2), "0.9 0.7 0.3 0.15",
                       euler=f"0 0 {math.degrees(a):.2f}"))
    return "".join(out)


class World:
    def __init__(self, structure, cup_at, rng, parts=12, lead_mm=9.0, beads=0.2, mix=None,
                 part_mu=0.25, fixed_mu=0.30, belt_mu=0.60):
        self.rng, self.n, self.cup_at = rng, parts, cup_at
        kinds = ["bead" if rng.random() < beads else "axial" for _ in range(parts)]
        if mix:                              # {kind: share}
            kinds = [str(k) for k in rng.choice(list(mix), parts, p=np.array(list(mix.values())) / sum(mix.values()))]
        self.kinds = kinds
        # Start heights. Mixed loads hold long parts, which start upright and further apart.
        gap = [{"axial_new": 34.0}.get(k, 9.0 if not mix else 17.0) for k in kinds]
        self.start = np.concatenate([[0.0], np.cumsum(gap[:-1])])
        # A big load needs a wide cup taller than the falling column, or parts miss the machine.
        self.cup_size = (13.0, 70.0) if parts <= 12 and not mix else (20.0, 40.0 + self.start[-1] + gap[-1])
        bodies = "".join(part_xml(i, k, rng, lead_mm) for i, k in enumerate(kinds))
        xml = f"""<mujoco><compiler angle="degree" boundmass="1e-7" boundinertia="1e-7"/>
<option timestep="{DT}" gravity="0 0 -{GRAVITY}" integrator="implicitfast" cone="elliptic" impratio="3"/>
<size memory="60M"/>
<visual><global offwidth="1280" offheight="720"/><map znear="0.01" zfar="60"/><quality shadowsize="2048"/>
<headlight ambient="0.45 0.45 0.45" diffuse="0.5 0.5 0.5"/></visual>
<default><geom solref="0.002 1" solimp="0.95 0.99 0.05" condim="3"/>
<default class="part"><geom type="capsule" contype="1" conaffinity="3" friction="{part_mu} 0.01 0.001"/></default>
<default class="fixed"><geom contype="2" conaffinity="0" friction="{fixed_mu} 0.01 0.001"/></default>
<default class="belt"><geom contype="2" conaffinity="0" friction="{belt_mu} 0.01 0.001"/></default></default>
<asset><texture type="skybox" builtin="flat" rgb1="0.96 0.96 0.97" rgb2="0.96 0.96 0.97" width="32" height="192"/></asset>
<worldbody><light pos="0 -200 500" dir="0 0.3 -1"/>
<geom name="park" class="fixed" type="plane" pos="0 0 {PARK_Z}" size="2000 2000 5" rgba="1 1 1 0"/>
{structure}{cup(*cup_at[:2], *self.cup_size)}{bodies}</worldbody></mujoco>"""
        self.m = mujoco.MjModel.from_xml_string(xml)
        self.d = mujoco.MjData(self.m)
        self.body = np.array([self.m.body(f"p{i}").id for i in range(parts)])
        self.qadr = np.array([self.m.jnt_qposadr[self.m.body_jntadr[b]] for b in self.body])
        self.vadr = np.array([self.m.jnt_dofadr[self.m.body_jntadr[b]] for b in self.body])
        self.geoms = [np.flatnonzero(self.m.geom_bodyid == b) for b in self.body]
        self.live = np.ones(parts, bool)
        self.motion = {}
        self.force = None
        self.recorder = None

    def joint(self, name):
        j = self.m.joint(name)
        return j.qposadr[0], j.dofadr[0]

    def drive_velocity(self, name):
        """Belt surface: constant position, chosen surface speed."""
        q, v = self.joint(name + "_0")
        speed = [0.0]

        def apply(_):
            self.d.qpos[q], self.d.qvel[v] = 0.0, speed[0]
        self.motion[name] = apply
        return speed

    def drive_path(self, joint, path):
        """Prescribed motion: path(t) returns position and velocity."""
        q, v = self.joint(joint)

        def apply(t):
            self.d.qpos[q], self.d.qvel[v] = path(t)
        self.motion[joint] = apply

    @property
    def t(self):
        return self.d.time

    def step(self):
        for apply in self.motion.values():
            apply(self.d.time)
        if self.force:
            self.d.xfrc_applied[:] = 0
            self.force()
        mujoco.mj_step(self.m, self.d)
        if self.d.warning.number.any():      # MuJoCo would otherwise reset the clock and carry on
            raise RuntimeError(f"unstable after {self.d.time:.2f} s")
        if self.recorder:
            self.recorder(self)

    def pos(self):
        return self.d.xipos[self.body]

    def load(self, settle=0.9):
        """Drop the charge into the cup, rock it so leads interlock, then remove the cup."""
        x, z, *_ = self.cup_at
        if self.cup_size[0] > 13:
            settle += math.sqrt(2 * (self.start[-1] + 9) / GRAVITY)
        for i in range(self.n):
            q = self.qadr[i]
            r, a = 5 * math.sqrt(self.rng.random()), self.rng.uniform(0, 2 * math.pi)
            self.d.qpos[q:q + 3] = x + r * math.cos(a), r * math.sin(a), z + 12 + self.start[i]
            quat = self.rng.normal(size=4)
            if self.kinds[i] in RADIAL or self.kinds[i] == "axial_new":
                # Upright within about 15 degrees, so nothing starts through a wall.
                lean, turn = self.rng.normal(0, 0.12), self.rng.uniform(0, math.pi)
                up = math.pi / 2 if self.kinds[i] == "axial_new" else math.pi * self.rng.integers(2)
                self.d.qpos[q + 2] += 31.0 if self.kinds[i] == "axial_new" else 0.0
                quat = np.zeros(4), np.array([math.cos(turn), 0, 0, math.sin(turn)])
                mujoco.mju_mulQuat(quat[0], quat[1], np.array([math.cos((up + lean) / 2), 0, math.sin((up + lean) / 2), 0]))
                quat = quat[0]
            self.d.qpos[q + 3:q + 7] = quat / np.linalg.norm(quat)
        phase = self.rng.uniform(0, 2 * math.pi)
        while self.d.time < settle:
            rock = 0.45 * max(0.0, 1 - self.d.time / (settle * 0.75))
            w = 2 * math.pi * 5 * self.d.time + phase
            self.m.opt.gravity[:] = (GRAVITY * rock * math.sin(w), GRAVITY * rock * math.cos(0.8 * w), -GRAVITY)
            self.step()
        self.m.opt.gravity[:] = 0, 0, -GRAVITY
        for i in range(10):
            g = self.m.geom(f"cup{i}").id
            self.m.geom_contype[g] = 0
            self.m.geom_rgba[g, 3] = 0

    def park(self, i):
        q, v = self.qadr[i], self.vadr[i]
        self.d.qpos[q:q + 3] = 1200 + 60 * i, 0, PARK_Z + 20
        self.d.qvel[v:v + 6] = 0
        self.live[i] = False

    def extent_x(self, i):
        g = self.geoms[i]
        half = self.m.geom_size[g, 1] * np.abs(self.d.geom_xmat[g, 2]) + self.m.geom_size[g, 0]
        x = self.d.geom_xpos[g, 0]
        return (x - half).min(), (x + half).max()

    def valid(self):
        return bool(np.isfinite(self.d.qpos).all()) and not self.d.warning.number.any()
