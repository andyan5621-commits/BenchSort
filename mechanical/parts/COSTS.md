# What the sorter costs

**Stopped and saved on 2026-12-22, unfinished.** Nothing here has been bought, built or tested, and sizes in `NEEDS.md` are drafts. Listings opened are in `prices.csv`. **All totals below are too low:** they leave out the dump hopper Engineering added last (belt B2, one-way drive X2, two rollers), which was never priced. The China figures also still assume an ESP32-S3 camera board, not the webcam the user chose.

**How sure each price is.** **Page**: I opened the page that day. **Dated**: from `PROCUREMENT.md` (2 December 2026), not reopened because the shop blocks automated visits. **Estimate**: a search snippet or my own figure. No manufacturer was contacted.

## Start here: the cheap pour-in sorter, one box for one EE person

**One box: you pour in a handful, it sorts, and it has its own webcam (chosen by the user, 2026-12-22). On paper the parts come to about €95 for the first machine and €66 each if you make five, plus €15 of plastic.** The earlier €190 included a breadboard, clips, cables, test pieces and a camera board. Pouring and separating worked in simulation only; nothing is built. **Unfinished: without the dump hopper.**

| Machine part | First one | Each of five | Sure? |
|---|---:|---:|---|
| Electronics: one ATmega328, strip switches, motor driver, probe | €33 (ready-made boards) | €21 (one own board) | Page / estimate |
| Three SG90 servos: check plate, probe, selector | €10.50 | €10.50 | Page |
| Contact strips: silver fabric over foam | €11.00 | €4.20 | Part estimate |
| Seven exit beams | €6.30 | €6.30 | Page |
| Belt motor (TT) and speed sensor | €3.70 | €3.70 | Page |
| Backlight LEDs | €3.00 | €3.00 | Page |
| Steel rod, printed bushings, selector position sensor | €3.80 | €2.00 | Estimate |
| USB-C power input and fuse | €4.00 | on the board | Estimate |
| Screws, wire, clear lid | €5.00 | €5.00 | Estimate |
| Built-in webcam, 640 × 480 ([Trust Exis](https://www.tradeinn.com/techinn/en/trust-exis-webcam/137706923/p)) | €9.00 | €9.00 | Page |
| USB hub, so one cable goes to the computer | €6.00 | €1.50 on the board | Estimate |
| **Machine without plastic** | **about €95** | **about €66** | |
| Plastic and belt, about 550 g | €15.00 | €15.00 | Estimate |

**How it stays cheap:** the computer does the image recognition, so the machine needs only one small chip. The buyer supplies the computer and a certified 5 V, 3 A charger. An ESP32-S3 camera board instead costs about €3–6 more and means radio tests. The printer needs TPU and a 160 mm bed.

- **Prices to test: €85 as a kit, €105 with the plastic printed.** You keep about €17 or €22, before your time. The buyer pays the parcel.
- **No big batch:** the own circuit board is ordered five at a time, about €105 in total (estimate). Everything else can be bought per kit.
- **Rivals show a value but don't sort:** a [FNIRSI LCR-P1](https://botland.store/search?s=component+tester+lcr) is €29 at Botland (page). [500 new sorted resistors](https://www.kiwi-electronics.com/en/search?search=resistor%20kit) cost €5.82 (page), so sell the saved time, not the saved parts.
- **Biggest risks:** separating a real tangled handful; the webcam's focus at 10–20 cm is unknown; the probe reads only about 1 kΩ to 1 MΩ, and many common resistors are lower.
- **Room to grow, a draft for Engineering:** new part types come mainly as computer software. A spare connector on the own board, about €0.50 (estimate), leaves room for another sensor. Parts the machine isn't sure of go to the review box.
- **Selling rules:** no VAT to charge below €20,000 a year in the [Dutch small-business scheme](https://belastingdienst.nl/wps/wcm/connect/nl/btw/content/kor-voorwaarden) (page). A kit still needs CE paperwork, but the [EU guide](https://www.ibf-solutions.com/fileadmin/dateidownloads/emcd-guidelines.pdf) lets you assess the design yourself. Ask an adviser before the first sale.

**Steps:** 1. The card strip test in `STATUS.md`, nearly free. 2. One belt and motor. 3. One full machine from ready-made boards. 4. Own board and five kits, once it works.

## 1. Later: the automatic machine, made in China, selling at €70–80

**Short answer: €70–80 can work, but not with 1,000 machines.** The parts target is met there; the one-off costs are the problem. With today's design about 3,000 must sell at €75 just to earn back the one-off costs. With both new ideas, K8 and K9, it is about 2,000. **At 1,000 machines, the lowest price that loses nothing is about €102** with K8 and K9, or €111 without. For a 15% profit it is about €120 or €132. **Unfinished: without the dump hopper, so the real price is higher.**

Prices include 21% VAT, are for direct sales, and assume **the buyer pays the parcel**. Costs exclude VAT, at an assumed €0.90 per dollar. **These are planning figures, mostly estimates, and could be off by about 30%.** Fixed costs of running a business and design hours are not included.

| | 100 units | 500 units | 1,000 units |
|---|---:|---:|---:|
| Plastic made by | Printing service | Printing service | Moulds |
| **Parts only (target €26–31)** | **€70** | **€61** (€30 with moulds) | **€27** |
| Landed: parts, assembly, scrap, freight, duty | €106 | €87 | €45 |
| One-off costs in total | €12,000 | €12,000 | €42,000 |
| Landed plus one-off share | €226 | €111 | €86 |

| Machines to sell to earn back the one-off costs | €70 | €75 | €80 |
|---|---:|---:|---:|
| Today's design (€44.50 landed, €42,000) | 4,200 | 3,000 | 2,300 |
| With K8 wireless and K9 (€37.40, €42,000) | 2,400 | 2,000 | 1,700 |
| With K8 by cable, no radio, and K9 (€35.60, €36,000) | 1,900 | 1,600 | 1,300 |

Sales costs used: 5.6% of the price without VAT, for payment fees and warranty.

**K8, the buyer's phone as camera,** saves €3.60 wireless. By cable it saves €5.30 and about €6,000 of tests, but [iPhone browsers don't support it](https://github.com/mdn/browser-compat-data/blob/main/api/USB.json). **K9, one photo and probe station,** saves about €2.70 with assembly.

Checked against Engineering's assumptions: assembly is nearer €8 than €4, freight and duty €4.20 rather than €3, and 10% scrap and factory margin (€3.70) was missing. Sources: [duty 1.7%](https://tarifflow.eu/en/taric/code/8479899790), [VAT 21%](https://business.gov.nl/regulation/vat-rates-exemptions/), [payment fees](https://www.mollie.com/pricing), [parcels €5.50–7.40](https://www.webwinkelsucces.nl/vergelijking-van-nederlandse-pakketdiensten/) (pages).

### Cost per machine

| Group | 100 | 500 | 1,000 | Based on |
|---|---:|---:|---:|---|
| Plastic parts and belt, about 550 g | €40.00 | €36.00 | €4.50 (moulded) | Printing at about €0.07 a gram (estimate) |
| Assembly and test, 1.5, 1 and 0.75 hours | €16.20 | €10.80 | €8.10 | $12 an hour, my estimate; [wages are $4–8](https://www.kingfieldpcb.com/which-regions-offer-the-best-value-for-pcb-assembly-in-2026/) (page) |
| ESP32-S3, camera, ATmega328 | €8.00 | €7.50 | €7.00 | [LCSC](https://www.lcsc.com/product-detail/C2913202.html) chips (page); camera €2.40–3 (estimate) |
| Circuit board, small parts, switches | €5.10 | €4.00 | €3.50 | [JLCPCB fees](https://jlcpcb.com/help/article/pcb-assembly-price) (page), rest estimate |
| Rollers, light, screws, wire | €5.20 | €4.20 | €3.70 | Estimate |
| Contact strips and probe parts | €4.50 | €3.60 | €3.20 | Estimate |
| Three small servos | €3.60 | €3.00 | €2.70 | [€0.72–0.81 each at 100](https://www.cmxelcs.com/product/180-360-degree-sg90-servo-motor/) (page); I allow more |
| Exit beams | €1.75 | €1.40 | €1.20 | Estimate. Kept because the project rule needs them |
| Belt motor and speed sensor | €1.50 | €1.00 | €0.90 | Estimate |
| Box and manual | €2.50 | €2.00 | €1.80 | Estimate |
| Scrap and factory margin, 10% | €8.80 | €7.30 | €3.70 | Estimate; many factories ask more |
| Sea freight and customs handling | €7.00 | €5.20 | €3.50 | 25 litres each; [€68 a cubic metre](https://www.sino-shipping.com/freight-china-netherland/) (page) plus handling |
| Import duty, 1.7% | €1.60 | €1.40 | €0.70 | Estimate; the customs code must be confirmed |

### One-off costs

| Item | Planning figure | Range | Based on |
|---|---:|---:|---|
| Moulds: 2 for the frame, 3 smaller, 1 for the belt | €30,000 | €20,000–45,000 | [$2,800–6,900 simple, $7,200–22,000 housing](https://myplasticmold.com/injection-mold-cost-from-china.html) (page) |
| CE tests with radio (ESP32-S3) | €12,000 | €8,000–25,000 | Estimate. One [guide](https://www.spilma.com/en/red/tests) says €25,000–60,000 for a full campaign (page) |
| CE tests with no radio | €6,000 | €3,500–10,000 | [€3,500–7,000](https://directivebase.com/emc-directive-testing-requirements-a-practical-guide-for-manufacturers-and-importers/) if it passes first time (page) |

Not included: design hours, sample rounds, waste-recycling registration, insurance and returns. Whoever imports and sells it under their own name carries the legal responsibility for CE.

Moulds beat printing from about 950 units (range 600–1,400). Flat laser-cut panels instead of a moulded frame could cut both; not priced yet. Switching Wi-Fi off in software may not avoid radio tests; a test lab must say.

## 2. The automatic prototype, quickest source

**About €190 including VAT, plus €20–35 shipping.** Shops are Dutch unless named. The parts with a page link were in stock. Add €14 for a [USB-C charger](https://www.bitsandparts.nl/en/power-supply-adapter-5-volt-5.4a-dc-switching-pd-usb-c-goobay-p1934399) if you have no certified 5 V, 3 A one.

| Part | Price | Sure? |
|---|---:|---|
| [ESP32-S3 board with camera](https://botland.store/search?s=DFR0975), Botland (Poland). Check its free pins and focus first; a webcam and second Nano are the fallback | €20.90 | Page |
| [Nano clone](https://www.bitsandparts.nl/en/arduino-nano-v3-atmega328-5v-16-mhz-(compatible-clone)-p122093) for the probe | €8.50 | Page |
| TT 1:48 motor, TB6612 driver, speed sensor (links under K2) | €12.60 | Page |
| 3 × [SG90 servo](https://www.bitsandparts.nl/en/servo-motor-analog-micro-servo-9g-sg90-180-p1907205): plate, probe, selector | €10.50 | Page |
| 7 exit beams: [LED](https://www.bitsandparts.nl/en/led-5mm-infrared-ir-vishay-tsal7400-940nm-p1925976) and [receiver](https://www.bitsandparts.nl/en/infrared-receiver-tops-030tb2-900nm-p1927626) | €6.30 | Page |
| 10 × [white LED](https://www.bitsandparts.nl/en/super-bright-piranha-led-5mm-clear-white-p116187) and resistors, fixed below a translucent plate | €3.00 | Page |
| 4 × [bearing](https://www.bitsandparts.nl/en/ball-bearing-with-flange-f625zz-16x5x5mm-p1906746), 5 mm rod, selector shaft | €10.60 | Part estimate |
| Contact strips and four 4067 boards (links below) | €21.45 | Part estimate |
| Probe parts | €32.00 | Dated |
| Input chip, position sensor, two switches | €15.00 | Dated |
| [Breadboard](https://www.bitsandparts.nl/en/breadboard-830-pins-mb102-universal-experimenting-board-clear-p121068), jumpers | €7.20 | Page |
| USB-C socket, fuse, capacitors, wiring, cutoff switch, screws | €25.00 | Estimate |
| Plastic for school printing. The steep belt needs a 160 mm bed | €15.00 | Estimate |

The selector servo is fine now that Engineering is designing the bins for 2–3° of error. Its position check still has to be designed.

## K2: will a small geared motor do?

Needed: 67 rpm within 25%, at 28 mN·m, stopping within 0.05 s. The 28 mN·m includes my guess of 2 N for friction, made for the 44 mm belt. The 66 mm belt may pull harder, so measure it first. All results are calculated.

**Choose the [TT 1:48](https://www.bitsandparts.nl/en/motor-dc-3-6v-for-smart-cars-and-robots-p1907160), €2.75, with a speed sensor.** At 5 V it runs at 119 rpm under load, so slow it to 67 rpm at about 3.7 V. It stops in 22–43 ms, or 1–2 mm. Without speed control it would swing between 22 and 112 rpm as the load changes. The 1:120 version holds its speed but takes 67–134 ms to stop. Engineering later asked for about 100 rpm in both directions. On paper 119 rpm leaves little room, and the hopper belt adds load that was not calculated.

N20 motors are out: at 5 V under load they reach only 33 rpm (€9.95 one) or 58 rpm (Pololu 100:1).

- Based on [Adafruit's measurements](https://www.adafruit.com/product/3777) of the 1:48 motor (185 rpm at 4.5 V, 250 at 6 V, 0.8 kg·cm stall) and [Pololu's graphs](https://www.pololu.com/file/0J1487/pololu-micro-metal-gearmotors.pdf). The 1:120 row is scaled from the 1:48. Stop times assume a rotor inertia of 0.5–1 g·cm² for the TT and 0.1–0.2 for the N20, which no datasheet gives.
- **Driver:** a stalled TT motor draws 1.2–1.5 A. The €2.50 HG7881 board allows only 0.8 A, so use the [TB6612](https://www.bitsandparts.nl/en/stepper-dc-motor-driver-tb6612-1.2a-breakout-board-adafruit-2448-p1907179) board, 1.2 A and 3 A peak, €8.95 (page).

## K4: can one ESP32 board do everything?

- **The €14.95 ESP32-CAM can't.** Only about seven pins are free, and several of those affect start-up.
- **An ESP32-S3 can, just.** By my count about 13–17 pins stay free beside the camera, and the simpler machine needs about 15, with the strip switches and exit beams on shared chips.
- **Keep the ATmega328 for the probe** (€1.70 at 100). The ESP32 works at 3.3 V, while the probe uses up to 5 V and its limits are set for the Uno's readings.
- **Spotting a landing in 0.12–0.2 s looks possible, but only with JPEG pictures.** One user [measured](https://github.com/cnadler86/micropython-camera-API#benchmark) an ESP32-S3 with this camera, without calibrated equipment:

  Spotting a landing takes about two pictures plus decoding. I estimate 60–120 ms with JPEG, but 160–250 ms with plain grey. Staying at 640 × 480 JPEG and decoding it small avoids switching size for the main photo. Wi-Fi may slow it, so test over USB first.
- That test gave 25–50 JPEG pictures a second at 320 × 240, and 12.5–25 at 640 × 480. Plain grey gave 12 and 3.

## Probe contact strips (G1, G2, S2), draft

| Way | Cost for 24 strips and spares | Fit |
|---|---:|---|
| Make them: [silver-plated fabric, 20 × 20 cm](https://www.kiwi-electronics.com/en/woven-conductive-fabric-silver-20cm-square-2809), Kiwi (NL), €4.95 (page, in stock), wrapped round 5–6 mm foam draught strip, about €6 (estimate) | **€11** | Right height, but hand-cut 3 mm strips may lean or fray |

- **Datasheet figures** are from a similar gasket, [Laird 51K](https://docs.rs-online.com/53dc/A700000015873109.pdf), because Würth's site blocked me: surface under 0.07 Ω per square, and force climbs steeply past about 65% squeeze. It was tested at 8 × 10 mm. Strips must therefore be 4–5 mm high to give 2–3 mm. The Kiwi fabric is under 1 Ω over 30 cm.
- **Switches:** four [16-way 74HC4067 boards](https://www.bitsandparts.nl/en/4067-16-channel-analog-multiplexer-demultiplexer-breakout-board-p1093988), €2.25 each (page), connect any two of 24 strips. Two shift registers, about €1.50 (estimate), save controller pins.
- **Accuracy warning:** [TI's limits](https://www.ti.com/lit/ds/symlink/cd74hc4067.pdf) are 160 Ω per closed switch and 0.8 µA leakage per chip at 25 °C. At worst, two switches add 320 Ω to a 1 kΩ reading, and one chip's leakage shifts a 1 MΩ reading by about 18%. Typical parts do better. Measure shorted and open strips through the same switches and correct for them.
- **Accepted by Engineering for the prototype:** the foam sits in printed slots and the fabric ends fold under. The seller gives under 1 Ω over 30 cm, but no figure per square. Engineering will design in the open and short correction.
- **Test for about €11:** make four strips, press in ten different leads, and measure the contact resistance 100 times.

## Still open
- Not done: price B2, X2 and two rollers; Engineering's check that one chip can run everything; webcam focus at 10–20 cm; probe range below 1 kΩ; the card strip test.
