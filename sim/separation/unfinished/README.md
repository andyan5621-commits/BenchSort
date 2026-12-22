# Unfinished: better camera check

Working scripts from a stopped experiment, saved as they were. Paths are hard-coded and nothing here is tested. The finished, simpler check is `../camera.py`.

- `gen.py` renders part maps to disk; `feat.py` turns one into outline features (lead ends, crossings, body size); `ev*.py` score them. The rendered data was not kept: `gen.py` makes it again.
- Rule tried: accept only if the 7 nearest known examples were all single parts.

Scores on simulated photos with part sizes and camera height varied. These are the photos used while developing, not a final untouched set:

| Condition | Single parts accepted | Groups let through |
|---|---|---|
| Normal, harsh light | 98% | 1 of 1,171 |
| Dim or noisy | 97% | 1 of 1,171 |
| Very blurry | 86% | 1 of 1,171 |
| Everything bad at once | 56% | 21 of 1,171 |

Still to do: refuse photos that are too blurry to judge (the last tries in `ev5.py`), recognise the part type (transistors above all), score on new seeds, and move it into `camera.py`.
