# What each part must do

Owned by Engineering. Simulation only, nothing built. **Draft** sizes may still change; **final** ones won't without a message. Source: `sim/separation/elevator.py`.

| Id | Job | Must do | Size status |
|---|---|---|---|
| M1 | Steep belt motor | About 67 rpm on an 11.5 mm radius roller (80 mm/s). Stop within 0.1 s of a signal and hold still. Load is belt friction plus under 30 g of parts | Draft |
| M2 | Dump belt motor | 15 mm/s, on and off, lifting up to 100 g at 40°. Roller radius is free to choose | Draft |
| S1 | Check plate servo | ±55° in about 0.25 s, plate about 52 × 44 mm, under 30 g. Return to level within about 3° | Draft |
| B1 | Steep belt | Endless, about 47 cm round, 44 mm wide, bends round an 11.5 mm radius, cross ribs 7 mm high every 18 mm | Draft |
| B2 | Dump belt | Endless, about 32 cm round, 44 mm wide, cross ribs 5 mm high every 25 mm | Draft |
| D1 | Drop sensing | Light beam across the 44 mm channel, or several. Notice a 2 mm body or 0.5 mm lead falling past, within 20 ms. A reflective sensor can't see that far. The camera may replace this | Open |
| L1 | Backlight for the check plate | Even white light through a thin white plastic plate, about 52 × 44 mm. It moves with the plate, so under 10 g, with flexible wires. Low voltage | Draft |
| C1 | Camera | At least 640 × 480 over 60 × 50 mm, focus at 10–20 cm, looking straight down at the backlit plate | Draft |
| E1 | Controller | Two steppers, one servo, two sensors, USB link to the PC | Draft |
| P1 | Power supply | Closed, certified brick for E1, M1, M2 and S1. Never open mains wiring | Draft |
| R1 | Rollers, shafts, bearings | Four rollers 44 mm wide, light load, under 100 rpm | Draft |
| F1 | Frame and guides | 3D-printed or cut sheet, about 40 × 6 × 26 cm overall, smooth inner walls | Draft |
| X1 | Rest of the sorter | Probe, 7-way selector, bins. See `PROCUREMENT.md` until redesigned | Open |

## Changes

- 2026-12-22: L1 added. Lit from above, shiny leads disappear in the photo; lit from behind, every lead shows. The machine also needs a clear lid (part of F1).
- 2026-12-22: the check belt became a tilting plate (S1), so there are two belt motors, not three. Belt ribs are 7 mm, not 3.5 mm.
