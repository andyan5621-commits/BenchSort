# Status

Updated 2026-12-22, from the repo at `6e5b3ec` (v1.0.0-prototype.4). Current state only; rewrite, don't append.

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
- Nothing separates a poured pile into single parts yet. This is the main unsolved problem.

## Next steps

1. Bench, no power or camera: push one bent resistor over the card tongue into the catch, and note whether it crossed, snagged or slid under. (`mechanical/intake/group-handling.md`, "First check with one bent resistor")
2. Bench, USB only: build the Stage 1 clip probe and score known parts. (`HARDWARE.md`, "Test the probe first"; `firmware/PROBE-EVALUATION.md`)
3. Then compare the two hand suction tips. (`mechanical/pickup/README.md`)

Steps 1 and 2 are independent. Don't design motors or a powered pickup before they have results.

## Open questions for the user

- Which Stage 1 parts have been bought?
- Has the catch test (step 1) been tried since 2026-12-06?
- The Docker/WSL workspace in `README.md` is not on this PC (no WSL distribution, checked 2026-12-22). Does another machine or account hold photos or unpushed work?
