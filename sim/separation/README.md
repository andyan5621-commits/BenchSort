# Separation simulator

Tests how well a mechanism can turn a tangled pile of bent-lead parts into single parts. It uses the MuJoCo physics engine on the CPU. This is a design tool: the sorter itself does not depend on it.

**Development stopped on 2026-12-22 at the user's request.** Best design so far: `elevator` in `elevator.py`. Nothing here has been built or bench tested.

- Parts are poured into a dump hopper with a slow ribbed floor belt. A steep ribbed belt (82°, 5 mm ribs every 18 mm, 80 mm/s, 66 mm wide) lifts a few at a time onto a tilting plate under a camera.
- One part: the plate tips it on to the rest of the sorter. A group: it tips back down a chute for another try.
- One motor drives both belts through one-way clutches: forward the steep belt, backward the hopper floor.

```sh
python -m venv .venv-sim
.venv-sim/Scripts/python -m pip install -r sim/separation/requirements.txt   # Linux: .venv-sim/bin/python
.venv-sim/Scripts/python sim/separation/run.py validate --trials 21          # repeats the ramp and tray bench trials
.venv-sim/Scripts/python sim/separation/run.py loops --trials 21 --seed 9000 # whole machines, about 2 minutes
.venv-sim/Scripts/python sim/separation/film.py ribbed_belt sheet.png        # pictures of one trial
.venv-sim/Scripts/python sim/separation/piles.py '[{"mix": "hobby"}, {}]'    # whole piles through the full machine, 10 to 15 minutes
.venv-sim/Scripts/python sim/separation/camera.py --samples 600              # can the camera tell one part from a group?
.venv-sim/Scripts/python sim/separation/contact.py                           # can two strip boards reach every lead?
```

Runs use at most 7 low-priority workers and about 1 GB of memory, and refuse to start with less than 3 GB free.

## Results: the full machine, whole piles

48 parts, 300 s, 5 piles of each kind, seed 15300. Every path is physical and every escape is traced.

| Load | Sorted one at a time | Drops with a single part | Per minute | Unchecked | Lost |
|---|---|---|---|---|---|
| Mixed hobby parts | 88% | 85% of 255 | 8.4 | 0 | 0 |
| Bent resistors and beads | 75% | 77% of 245 | 7.2 | 0 | 0 |

The rest were still inside when time ran out. Nobody has shown that a pile empties completely.

What was learned on the way:

- Without a dump hopper a full pile leans on the belt: 31–43% single drops, whatever the ribs, slope or knock-back flap.
- Lower ribs (5 mm, not 7) and a steeper belt gave cleaner drops. 4 mm did as well but two of ten runs went unstable.
- The plate must be one smooth piece: a lead wedges in any crack. The wall behind it must curve with its edge, or a leaning part falls through unchecked.
- Ribs must be flexible (TPU). Stiff ones squeezed parts with over 20 N. A clear lid is needed.
- If a tip does not clear the plate, tip the other way with the belt running.
- Stop delay, old version without hopper: 0.12 s costs about 1 part a minute, 0.2 s about a quarter of the speed.

Camera (`camera.py`, blurred and noisy simulated photos): lit from behind, 96–99% of 99 singles accepted and 3 of 67 pairs let through, one of them a fault in the test that has since been fixed but not scored again. Lit from above it fails. A better method is in `unfinished/`.

Probe strips (`contact.py`, shape only): two boards of soft conductive strips reach every lead for 84–100% of drops, but only 6% for transistors, which the camera would have to recognise.

Not done: faster belt and plate (about 6 s a drop now), emptying a pile completely, an uneven cheap motor, worst cases and a finer time step for this design, the probe station and the 7-way selector.

## Earlier results

These used `ribbed_belt` and `ribbed_belt_dump`, where groups went back to the hopper by magic. A real belt blocks that path, so don't build from them.

### Whole machine, 12 parts, 21 trials, seed 9000

| Mechanism | Single part per check (95% interval) | Parts per minute | Delivered singly in 90 s of running |
|---|---|---|---|
| `ribbed_belt` | 72% (67–77) | 16.9 | 97% |
| `loop_two_stop_belts` | 62% (59–65) | 12.3 | 94% |
| `ribbed_belt_never_stops` | 44% (38–51) | 8.6 | 96% |
| `loop_one_stop_belt` | 39% (35–42) | 8.9 | 96% |
| `loop_vibrating_channel` | 29% (27–33) | 6.7 | 95% |

With a 0.5 ms step (`BENCHSORT_SIM_DT=0.0005`, 14 trials) the top two tie at 65%. The ribbed belt stays faster (15.5 against 11.6 per minute) and needs no separate lift for returns.

### Poured loads, 7 trials each

| Load | Design | Sorted as singles | Single part per check | Per minute, checks included |
|---|---|---|---|---|
| 48, 240 s of running | `ribbed_belt_dump` | 99% | 64% | 11.2 |
| 48, 240 s | `ribbed_belt` | 90% | 54% | 8.6 |
| 100, 450 s | `ribbed_belt_dump` | 97% | 56% | 9.9 |
| 100, 450 s | `ribbed_belt` | 84% | 58% | 8.7 |

- Nothing was lost in any of these. Without the dump hopper some parts never come out: 95% of 48 after 600 s, and only one of seven piles finished.
- The dump hopper gives more complete sorting, not cleaner drops.
- Worst cases, 36 parts, first 60 s (56% normally): slippery 65%, grippy 51%, 16 mm leads 52%, 4 mm leads 73%, 0.3 s stop delay **33%**.
- Stop delay, 12 parts, 14 trials: 0.06 s 74%, 0.10 s 72%, 0.15 s 65%, 0.20 s 63%. Keep it under 0.1 s.

## Limits

- Leads are rigid. A 10 mm lead of 0.4 mm copper bends about 0.13 mm under the weight of 48 parts, so this only matters if a belt jams one.
- Friction and lead length are guesses varied per trial. The hobby mix is a guess too: resistors, transistors, ceramic and electrolytic capacitors, LEDs.
- The camera check is assumed perfect in the machine runs. `camera.py` tests it separately.
- Flat-belt and channel loops return groups to the start for free. A real one needs a lift.
- One air strength and one stirring speed were tried.
- Treat differences under 10 points as a tie.
- Parts must stay accounted for. If a loop delivers little despite a good hit rate, look for parts resting where the check plate cannot see them.
