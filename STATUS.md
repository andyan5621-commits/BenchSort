# Status

Updated 2026-12-22, after v1.0.0-prototype.4. Current state only; rewrite, don't append.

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

## Separation: recommended in simulation, not bench tested

The user's constraint: low cost, reliable, robust, no robot arm. Simulation recommends a steep ribbed belt that stops on each drop, with a camera check belt that returns groups to the hopper: about 65-72% single parts per check, about EUR 71 in parts plus a camera. The user wants a handful poured in, not 12 at a time: a dump hopper with a slow ribbed floor belt (about EUR 23 more) sorted 99% of 48 parts and 97% of 100 in simulation. Awaiting the user's decision. Details and limits: `sim/separation/README.md`.

## Next steps

No parts or bench are available for now (user, 2026-12-22), so the simulator does as much as it can first.

1. Simulation: mixed part shapes (transistors, capacitors, LEDs), then a realistic camera (blur, shadow, glare). Known weak point: the belt must stop within 0.1 s of a drop.
2. When a bench is available, card only: slide a ribbed card strip up a 60 degree slope through 12 tangled parts and count parts per loaded rib. 15 or more singles in 30 loaded ribs: go ahead. 8 or fewer: rethink.
3. Bench, USB only: build the Stage 1 clip probe and score known parts. (`HARDWARE.md`, "Test the probe first"; `firmware/PROBE-EVALUATION.md`)
4. If step 2 passes: motorise the belt, then design contacts for bent leads.

Don't buy motors before step 2. The manual catch and suction-tip tests are on hold unless step 2 fails.

## Open questions for the user

- Which Stage 1 parts have been bought?
- Does the user accept the ribbed belt recommendation?
- The Docker/WSL workspace in `README.md` is not on this PC (no WSL distribution, checked 2026-12-22). Does another machine or account hold photos or unpushed work?
