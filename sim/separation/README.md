# Separation simulator

Tests how well a mechanism can turn a tangled pile of bent-lead parts into single parts. It uses the MuJoCo physics engine on the CPU. This is a design tool: the sorter itself does not depend on it.

**Result so far (2026-12-22):** build the ribbed belt (60° slope, 3.5 mm ribs every 18 mm, 50 mm/s, stops on each drop) with a check plate that returns groups to the hopper. No bench test yet.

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

## Limits

- Leads are rigid, friction and lead length are guesses varied per trial, and the check is assumed perfect.
- Flat-belt and channel loops return groups to the start for free. A real one needs a lift.
- One air strength and one stirring speed were tried.
- Treat differences under 10 points as a tie.
- Parts must stay accounted for. If a loop delivers little despite a good hit rate, look for parts resting where the check plate cannot see them.
