# What each part must do

**Development stopped on 2026-12-22; kept as it was.** Owned by Engineering. Simulation only, nothing built. **Draft** sizes may still change; **final** ones won't without a message. Source: `sim/separation/elevator.py`.

## Cost target (user, 2026-12-22): sells for €70–80

The user plans to have the product made in China. So price two things, and never mix them:

- **Product:** parts bought and assembled in China, at 100, 500 and 1,000 units. Use LCSC and JLCPCB for electronics, and 1688, Alibaba or Made-in-China for motors, servos and moulded parts. Show moulds, assembly, sea freight, import duty and CE/EMC testing as separate lines, one-off costs apart from costs per unit. Aim for **€26–31 of parts at 1,000 units**, and say the lowest figure you can defend.
- **Prototype:** any source, quickest sensible one. It must do what the product will do; its price matters less.

How the target follows, with Engineering's assumptions: €70–80 is €58–66 without 21% VAT. Take off a 35% margin and 8% for payment fees, warranty and packing, and €33–38 is left. Assembly and testing (€4) and freight and duty (€3) leave €26–31 for parts. This is for direct sales; a shop's cut would not fit.

Ideas so far:

| Id | Cheaper idea | Replaces | Aim at 100 units |
|---|---|---|---|
| K1 | Power from the user's own USB-C charger or PC, 5 V 3 A at most | 12 V brick, mains cord, 5 V converter | €1 |
| K2 | One geared DC motor (TT or N20 type, 5 V, about 67 rpm loaded), short-circuit braking, small driver chip | NEMA 17 and A4988 for the steep belt | €4 |
| K3 | Dump hopper without its own motor: the belt motor turns backward to feed it, through two one-way clutches. **Decided**; no hopper at all failed on full piles | Second motor and driver | €2 |
| K4 | One ESP32 board with its own camera, controlling everything | Nano, Uno and webcam | €8 |
| K5 | 7-way selector turned by a hobby servo | NEMA 17, or four large servos | €2 |
| K6 | One small custom circuit board | Breadboards, jumpers, modules | €4 |
| K8 | The user's own phone as camera and screen, over the backlit plate. A cheap wireless controller and a piezo disc (landing sensor) do the rest. Price against K4; Engineering checks if it is practical | ESP32-S3 with camera | €2 |
| K9 | One station that both photographs and probes, so one servo and one plate fewer. Engineering is checking | S2 and part of F1 | −€3 |
| K7 | TPU belt and PLA frame printed on a borrowed printer for prototypes | Spools, bought belts | material only |

Safety limits still hold: a USB supply must be certified, and the machine needs its own fuse or current limit.

## Parts

| Id | Job | Must do | Size status |
|---|---|---|---|
| M1 | Steep belt motor | See K2. About 67 rpm on an 11.5 mm radius roller (80 mm/s; within 25% is fine). Stop within 0.05 s of the signal. Load is belt friction plus under 30 g of parts | Draft |
| S1 | Check plate servo | ±55° in about 0.25 s, plate about 52 × 66 mm, under 40 g. Return to level within about 3° | Draft |
| B1 | Steep belt | Endless, 468 mm round (26 ribs), 66 mm wide, bends round an 11.5 mm radius, ribs 5 mm high and 1.2 mm thick every 18 mm, slope 82°. Printed in TPU 95A | Draft |
| B2 | Hopper floor belt | Endless, about 325 mm round, 66 mm wide, ribs 5 mm high every 25 mm, 15 mm/s, slope 40°. Printed in TPU 95A | Draft |
| X2 | One-way drive | Motor forward turns B1 only, backward turns B2 only. Two one-way clutch bearings or printed ratchets | Draft |
| L1 | Backlight for the check plate | Fixed to the frame below a translucent plate, about 52 × 66 mm, even white light, low voltage | Draft |
| C1 | Camera | See K4. At least 640 × 480 over 75 × 60 mm, focus at 10–20 cm, straight down at the backlit plate. Also notices landings: small pictures at 15 or more a second | Draft |
| G1 | Probe contact strips | Conductive fabric over foam (shielding gasket), 3 mm wide, 3–5 mm high, squeezes by 2–3 mm, surface under 1 Ω, adhesive back. About 24 strips of 50 mm: 1.3 m in all, plus spares | Draft |
| G2 | Strip selector electronics | Connect any 2 of 24 strips to the probe. Leakage and on-resistance must suit 1 kΩ–1 MΩ and 47 nF–10 µF readings; state both from the datasheet | Draft |
| S2 | Probe servo | Closes the upper strip board on the part and holds it for 1 s. Force not settled; quote the same servo as S1 for now | Draft |
| E1 | Controller | One DC motor, three servos, strip selector, camera, link to a phone or PC | Draft |
| P1 | Power supply | See K1 | Draft |
| R1 | Rollers, shafts, bearings | Two rollers 66 mm wide, light load, under 100 rpm | Draft |
| F1 | Frame and guides | 3D-printed, about 26 × 8 × 28 cm overall, smooth inner walls, clear lid | Draft |
| X1 | Rest of the sorter | Probe, 7-way selector, bins. See `PROCUREMENT.md` until redesigned | Open |

## Changes

- 2026-12-22: simpler machine for the cost target. Gone: second belt motor, landing beams, check belt. The dump hopper stays but shares the belt motor. Channel widened from 44 to 66 mm so uncut resistors can lie across it.
- 2026-12-22: G1, G2 and S2 added: soft strips above and below the part replace spring pins, because loose leads lie at any angle (`sim/separation/contact.py`).
