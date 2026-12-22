# Separation simulator

Tests how well a mechanism can turn a tangled pile of bent-lead parts into single parts. It uses the MuJoCo physics engine on the CPU. This is a design tool: the sorter itself does not depend on it.

**Result so far (2026-12-22):** build the ribbed belt (60° slope, 3.5 mm ribs every 18 mm, 50 mm/s, stops on each drop) with a check plate that returns groups to the hopper. Put a dump hopper with a slow ribbed floor belt behind it, so a handful can be poured in (`ribbed_belt_dump`). No bench test yet.

```sh
python -m venv .venv-sim
.venv-sim/Scripts/python -m pip install -r sim/separation/requirements.txt   # Linux: .venv-sim/bin/python
.venv-sim/Scripts/python sim/separation/run.py validate --trials 21          # repeats the ramp and tray bench trials
.venv-sim/Scripts/python sim/separation/run.py loops --trials 21 --seed 9000 # whole machines, about 2 minutes
.venv-sim/Scripts/python sim/separation/film.py ribbed_belt sheet.png        # pictures of one trial
```

Runs use at most 7 low-priority workers and about 1 GB of memory, and refuse to start with less than 3 GB free.

## Results: whole machine, 12 parts, 21 trials, seed 9000

| Mechanism | Single part per check (95% interval) | Parts per minute | Delivered singly in 90 s of running |
|---|---|---|---|
| `ribbed_belt` | 72% (67–77) | 16.9 | 97% |
| `loop_two_stop_belts` | 62% (59–65) | 12.3 | 94% |
| `ribbed_belt_never_stops` | 44% (38–51) | 8.6 | 96% |
| `loop_one_stop_belt` | 39% (35–42) | 8.9 | 96% |
| `loop_vibrating_channel` | 29% (27–33) | 6.7 | 95% |

With a 0.5 ms step (`BENCHSORT_SIM_DT=0.0005`, 14 trials) the top two tie at 65%. The ribbed belt stays faster (15.5 against 11.6 per minute) and needs no separate lift for returns.

## Results: poured loads, 7 trials each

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
- `camera.py`, judging by outline on ideal images: 82 of 82 singles accepted, 0 of 36 groups mistaken for one.

## Limits

- Leads are rigid. A 10 mm lead of 0.4 mm copper bends about 0.13 mm under the weight of 48 parts, so this only matters if a belt jams one.
- Friction and lead length are guesses varied per trial. Only resistor-like parts and beads are modelled.
- The check is assumed perfect in the loops, and `camera.py` has no blur, shadow or glare.
- Flat-belt and channel loops return groups to the start for free. A real one needs a lift.
- One air strength and one stirring speed were tried.
- Treat differences under 10 points as a tie.
- Parts must stay accounted for. If a loop delivers little despite a good hit rate, look for parts resting where the check plate cannot see them.
