# Status

Updated 2026-12-22, after v1.0.0-prototype.4. Current state only; rewrite, don't append.

**Development is stopped (user, 2026-12-22).** The user judged it not worth pursuing. Everything is saved; start nothing new unless the user asks.

## The key fact

There are two designs, and the user's actual parts only suit the second.

- **A. Full machine** (hopper, shuttle, probe nest, chute, 7 bins). Fully drawn, firmware simulated, not built. Needs straight axial parts with 7.5–11.5 mm bodies and a 60 ±1 mm lead span.
- **B. Bent breadboard parts** (what the user has: bodies near 7 × 2 mm, curled leads, mixed beads and cans). They do not fit A's feeder. The current work is an unpowered manual bench: settle a small group, photograph, hand-lift one part, sweep the rest into a review catch.

The electrical probe and classifier can serve both once two contacts reach the leads.

## Bench evidence so far (all from design B, about 2026-12-06)

| Trial | Result | Detail |
|---|---|---|
| Tweezer lifts | 3 of 5 left neighbours undisturbed | `mechanical/intake/tray-trial.md` |
| Tapping or shaking the tray | Failed: parts slid together. Retired | same |
| One resistor down a card ramp | Cleared the lip, slid roughly 30–40 mm | `mechanical/intake/indexed-feed.md` |
| Five resistors down the ramp | Failed: groups released together. Don't repeat | same |
| Before/after photo replay | One departure found, 21 other outlines matched. Delivery not observed | `mechanical/intake/tray-trial.md` |

## Not yet done

- No probe reading on real hardware is recorded. ADC, angle and scale constants in the firmware are uncalibrated defaults.
- The review catch, loading dock and pickup tips are drawn but have no recorded test.
- Nothing separates a poured pile into single parts on the bench yet. This is the main unsolved problem.
- No way yet to put probe contacts on bent leads.

## Separation: works in simulation only

The user wanted low cost, no robot arm, and to pour a handful in. Best design: dump hopper, steep ribbed belt, tilting check plate under a camera, one belt motor. In ten simulated piles of 48 parts, 75–88% were sorted one at a time in five minutes, none left unchecked and none were lost. Piles were not shown to empty fully. Details, lessons and gaps: `sim/separation/README.md`.

## Cost: the open problem

All estimates, unfinished, and too low because the dump hopper was never priced (`mechanical/parts/COSTS.md`).

- Product made in China at a €70–80 selling price: about 3,000 sales just to earn back the one-off costs. At 1,000 machines the lowest price that loses nothing is about €111.
- The user's latest direction was smaller: one box for one electronics hobbyist, built-in webcam, no batch production. About €95 of parts for the first, €66 each for five, plus €15 of plastic.

## If work resumes

1. Price the hopper and decide whether the cost is acceptable before any more design work.
2. Simulation: faster cycle, complete emptying, uneven motor, then the camera work in `sim/separation/unfinished/`.
3. Bench, cheapest first: pull a ribbed card strip up a steep slope through a pile and count parts per rib, then the Stage 1 clip probe on USB power (`HARDWARE.md`, "Test the probe first").

## Open questions for the user

- Which Stage 1 parts have been bought?
- Unknown parts are never powered, but a poured mix would need testing. A harmless current limit was to be proposed; the rule stands.
- The Docker/WSL workspace in `README.md` is not on this PC (no WSL distribution, checked 2026-12-22). Does another machine or account hold photos or unpushed work?
