# Pawncamp

AI-powered cat recognition + water spray deterrent for Raspberry Pi.

Other cats (mainly Rewi, the neighbour's tabby Maine Coon) keep sneaking in through the cat flap and eating Migloo's food. Pawncamp sits by the food bowl, uses a Pi camera and a MobileNetV2 classifier to recognise Migloo, and triggers a water spray on any cat that isn't him.

## How It Works

1. **Motion detection** (cheap frame differencing) gates expensive ML inference
2. **MobileNetV2 TFLite classifier** distinguishes three classes: `migloo` (allowed) / `intruder` / `no_cat`
3. **Solenoid spray** fires only when the classifier is confident it's NOT Migloo (default threshold: 85%)

Fail-safe philosophy: when in doubt, do NOT spray. The `no_cat` class reduces false sprays from non-cat motion events, and there's a cooldown between sprays, a hard max spray duration, and a `--dry-run` mode. Only a confident non-Migloo classification triggers the deterrent.

## Hardware

- Raspberry Pi 4 or 5
- Pi Camera Module
- 12V solenoid valve + relay module on GPIO (default: pin 17)
- 12V power supply for solenoid
- 3D-printed enclosure + camera mount (parametric OpenSCAD files in [`cad/`](cad/) -- export to STL and slice in Bambu Studio)

See [Hardware Guide](#hardware-guide) below for a full NZ shopping list with prices and sourcing tips.

## Quick Start

```bash
# Install (on Pi)
pip install -e ".[pi]"

# Copy and edit config
cp config.example.yaml config.yaml

# Collect training images (point camera at food bowl, run for a few days)
python tools/collect_images.py

# Label images (m=migloo, r=intruder, n=no_cat, s=skip, q=quit)
python tools/label_images.py

# Train model (on laptop with GPU)
pip install -e ".[training]"
python training/train.py
python training/export_tflite.py
python training/evaluate.py

# Copy model to Pi, then run
python -m pawncamp --dry-run          # test without spraying
python -m pawncamp                     # live mode
```

## Project Structure

```
pawncamp/
├── pawncamp/           # Main package
│   ├── __main__.py     # CLI entry point (--dry-run, --config)
│   ├── config.py       # YAML config → dataclasses
│   ├── camera.py       # picamera2 / OpenCV abstraction
│   ├── motion.py       # Frame-differencing motion detection
│   ├── classifier.py   # TFLite MobileNetV2 inference
│   ├── deterrent.py    # GPIO solenoid control + safety limits
│   ├── notifier.py     # Pushover notifications
│   └── detector.py     # Main orchestration loop
├── training/           # Model training pipeline
│   ├── train.py        # MobileNetV2 transfer learning
│   ├── export_tflite.py# Convert to TFLite
│   └── evaluate.py     # Confusion matrix
├── tools/              # Utilities
│   ├── collect_images.py
│   ├── label_images.py
│   └── test_spray.py
├── systemd/            # Auto-start service
├── tests/              # Unit + integration tests
├── models/             # .tflite files (gitignored)
└── data/               # Training images (gitignored)
```

## Configuration

See [`config.example.yaml`](config.example.yaml) for all options. Key settings:

| Setting | Default | Description |
|---------|---------|-------------|
| `classifier.confidence_threshold` | 0.85 | Minimum confidence to trigger spray |
| `deterrent.spray_duration` | 0.5s | How long the solenoid fires |
| `deterrent.max_spray_duration` | 2.0s | Hard cap on spray time |
| `deterrent.cooldown` | 10s | Minimum gap between sprays |
| `deterrent.enabled` | true | Master kill switch |

## Running as a Service

```bash
sudo cp systemd/pawncamp.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now pawncamp

# Monitor
journalctl -u pawncamp -f
```

## Development

```bash
pip install -e ".[dev]"
pytest
```

## Safety

- High confidence threshold prevents false positives
- `no_cat` class catches non-cat motion (humans, shadows, etc.)
- Secondary safety timer thread forces solenoid off even if main thread hangs
- `emergency_stop()` on SIGTERM/SIGINT
- `--dry-run` mode for testing without water
- Cooldown prevents rapid-fire spraying

## Hardware Guide

Everything below is easy to source in New Zealand. Budget is roughly **$220-270 NZD** depending on how much you 3D print vs buy.

### Bill of Materials

| Component | Suggested source | Approx NZD |
|-----------|-----------------|------------|
| Raspberry Pi 5 (4GB) | [PBTech](https://www.pbtech.co.nz) | $135 |
| 27W USB-C PSU (AU plug) | PBTech (buy with the Pi) | $23 |
| Camera module | AliExpress OV5647 clone, or Pi Camera Module 3 from PBTech ($52) | $10-52 |
| 12V solenoid valve 1/2" | [The Green Shed](https://thegreenshed.co.nz) | $10 |
| 1-channel relay module | [Jaycar XC4419](https://www.jaycar.co.nz) or [ePartners](https://epartners.co.nz) | $4-10 |
| 12V 2.5A DC power supply | Jaycar MP3490 | $28 |
| 13mm poly tube + barb fittings + nozzle | Bunnings irrigation aisle | $15-20 |
| Jumper wires (M-F pack) | Jaycar WC6028 | $13 |
| 2.1mm DC plug w/ screw terminals | Jaycar PA3711 | $6 |
| Enclosure + camera mount | 3D printed (see below) | ~$5 filament |
| **Total** | | **$220-270** |

### Where to Buy What

**PBTech** -- Raspberry Pi boards and official camera modules. Usually cheapest, with click-and-collect nationwide.

**Jaycar** -- Electronic components: relay modules, connectors, jumper wires, hookup wire. Staff are helpful for hobby projects. Stores everywhere.

**Bunnings** -- All the plumbing and garden bits: poly irrigation tube, barbed fittings, hose clamps, adjustable nozzles, tap connectors.

**The Green Shed** (`thegreenshed.co.nz`) -- Great for cheap solenoid valves. Their 12V DC 1/2" normally-closed valve at $9.90 is perfect. Ships from NZ in a couple of days.

**ePartners** (`epartners.co.nz`) -- Cheap relay modules and breakout boards, NZ-based.

**AliExpress** -- Camera module (OV5647 clone ~$10), relay modules (~$3), jumper wires (~$2). Free shipping to NZ, but allow 2-4 weeks. Good for non-urgent parts where local markup is silly.

**TradeMe** -- Worth checking for secondhand Pi 4 boards. People often sell complete kits after finishing a project, typically $80-100 for a Pi 4 4GB.

### Component Notes

**Camera**: An OV5647 clone from AliExpress (~$10) is perfectly fine for cat detection -- no autofocus but the food bowl isn't moving. The official Pi Camera Module 3 from PBTech ($52) is nicer but overkill for this. If you want to run at night, get a NoIR (no infrared filter) version and add a cheap IR LED ring.

**Solenoid valve**: Get a **12V DC normally-closed** valve. The Green Shed one at $9.90 is ideal. Avoid Bunnings irrigation solenoids -- most are 24V AC (designed for irrigation controllers, not microcontrollers).

**Relay module**: The Jaycar XC4419 ($9.50) or ePartners 1-channel module ($4) both work. These have a built-in driver transistor and optocoupler, so you wire the Pi's 3.3V GPIO pin straight to the signal input -- no extra components. Don't bother with a bare MOSFET unless you specifically want one; the relay module is simpler to wire.

**12V power supply**: The solenoid draws 300-800mA, so a 2A+ supply has plenty of headroom. The Jaycar MP3490 ($28) comes with multiple DC plug tips. You need **two** power supplies total: USB-C for the Pi, 12V DC for the solenoid. They share a common ground.

**Plumbing**: The solenoid has 1/2" BSP threads. Get a **1/2" BSP to 13mm barb adapter** from the Bunnings plumbing aisle (~$3-5) to connect to poly tube. A short run of 13mm poly tube to an adjustable nozzle pointed at the food bowl does the job. Hose clamps on every barb fitting.

### 3D Printed Parts

With a Bambu Lab printer you can print everything you'd otherwise buy as an enclosure. Print in PETG or ASA for water/UV resistance (PLA will warp outdoors).

**Enclosure** -- A two-piece snap-fit box sized for the Pi 5 + relay module, with:
- Cutouts for USB-C power, 12V barrel jack, and camera ribbon cable
- Cable gland holes for the solenoid wiring
- Mounting tabs or screw holes for wall/shelf mounting near the food bowl
- Ventilation slots (the Pi runs warm under continuous inference)

**Camera mount** -- A small adjustable bracket that clips onto the enclosure lid or mounts separately, angled down at the food bowl. The OV5647 module is a 25x24mm board with two M2 mounting holes.

**Nozzle mount** -- A bracket to aim the spray nozzle at the bowl area. Can be a simple tube clamp with a pivot.

**Tip**: Print the enclosure with 3+ walls and 30%+ infill for rigidity. Add a silicone gasket strip on the lid seam if this is anywhere near the spray zone. The camera lens opening should be recessed slightly to avoid water droplets.

### Wiring

```
Pi GPIO 17 ──────── IN  ┌──────────┐
Pi 5V ───────────── VCC │  Relay   │ NO ──── Solenoid + terminal
Pi GND ──────────── GND │  Module  │ COM ─── 12V PSU +
                        └──────────┘
                                      Solenoid - terminal ──── 12V PSU -
                                      12V PSU - ──── Pi GND (common ground)
```

1. **Relay signal**: GPIO 17 → relay IN. Pi 5V → relay VCC. Pi GND → relay GND.
2. **Solenoid circuit**: 12V PSU positive → relay COM. Relay NO → solenoid positive terminal. Solenoid negative terminal → 12V PSU negative.
3. **Common ground**: Connect the 12V PSU negative to the Pi's GND. This is essential for the relay module to switch reliably.

The relay's normally-open (NO) contact means the solenoid is off by default and only fires when GPIO 17 goes high. If power fails, the valve stays closed.

### Assembly

Here's how all the pieces fit together, from water supply through to food bowl.

**Water path:**
```
Garden tap
  → tap connector (Bunnings snap-on fitting)
    → 13mm poly tube (short run from tap to solenoid)
      → 1/2" BSP barb adapter
        → solenoid valve (12V DC, normally closed)
          → 1/2" BSP barb adapter
            → 13mm poly tube (short run from solenoid to nozzle)
              → adjustable nozzle (aimed at food bowl)
```

Hose clamp every barb connection. The solenoid sits inline -- when the valve is closed (default), no water flows. When GPIO fires the relay, the valve opens and water sprays through the nozzle.

**Electronics enclosure (3D printed):**
```
┌─────────────────────────────────────────────────┐
│  ┌────────────────┐   ┌──────────────────────┐  │
│  │                │   │                      │  │
│  │  Relay module  │   │   Raspberry Pi 5     │  │
│  │   (on left)    │   │   (on right,         │  │
│  │                │   │    M2 screws into     │  │
│  │                │   │    printed standoffs) │  │
│  └────────────────┘   └──────────────────────┘  │
│                                                  │
│  ◯ barrel jack    [ribbon slot]   [USB-C cutout] │
└──────────────────────────────────────────────────┘
  ↑ mounting tabs (screw to wall/shelf near food bowl)
```

The Pi and relay sit side by side in the bottom half of the enclosure. Three cables run out through the cutouts: USB-C power in, 12V barrel jack in (to relay + solenoid), and the camera ribbon cable out through the back wall. Two wires run from the relay's NO/COM terminals out through a grommet hole to the solenoid valve.

**Camera mount (3D printed):**
```
        [camera PCB in cradle]
               │
          [tilt arm]  ← angle adjustable via M5 pivot
               │
          [base plate] ← screwed to enclosure lid or nearby wall
```

The camera points down at the food bowl from above. Mount it 30-50cm above the bowl, angled so the full bowl area is in frame. The tilt arm pivots on an M5 bolt -- tighten the nyloc nut just enough that it holds position but you can adjust by hand.

**Nozzle mount (3D printed):**
```
        [13mm poly tube in clamp jaws]
               │
          [pivot joint]  ← aim adjustment
               │
          [base plate]   ← screwed to wall/shelf
```

Mount the nozzle 30-50cm from the bowl, off to one side so it doesn't block the camera's view. Angle the spray across the bowl area -- you want an intruder cat to catch a short burst from the side, not a stream aimed where Migloo eats.

**Physical layout near the food bowl:**
```
        wall / shelf
     ┌──────────────────┐
     │  [enclosure]     │  ← Pi + relay, mounted high
     │  [camera mount]  │  ← looks down at bowl
     │                  │
     │  [nozzle mount]  │  ← off to one side, aimed across bowl
     │        \         │
     │         \  spray │
     │    ┌─────→───┐   │
     │    │  food   │   │
     │    │  bowl   │   │
     │    └─────────┘   │
     │                  │
     └──────────────────┘

     [solenoid valve]  ← inline in the poly tube, can be
                         mounted on the wall or just left
                         on the ground behind the setup

     [garden tap] ← poly tube runs back to water supply
```

**Step-by-step assembly:**

1. **Print the parts** -- enclosure, lid, camera mount, nozzle mount in PETG/ASA (see [`cad/README.md`](cad/README.md) for print settings)
2. **Mount the Pi** -- M2 screws through the board into the enclosure standoffs. Connect the camera ribbon cable before closing the lid.
3. **Mount the relay** -- sit it next to the Pi (friction fit or double-sided tape). Wire GPIO 17, 5V, GND with jumper wires.
4. **Wire the solenoid circuit** -- 12V PSU → barrel jack → relay COM, relay NO → solenoid +, solenoid - → PSU -. Run the solenoid wires out through the grommet hole.
5. **Plumb the water** -- tap connector → poly tube → barb adapter → solenoid → barb adapter → poly tube → nozzle. Hose clamp all barb fittings.
6. **Mount everything** -- screw the enclosure to the wall/shelf above the food bowl. Attach the camera mount, point it down at the bowl. Mount the nozzle off to one side, aimed across the bowl.
7. **Test** -- turn on the tap, run `python tools/test_spray.py` to verify the solenoid fires and water hits the bowl area. Adjust nozzle aim.
8. **Collect training data** -- run `python tools/collect_images.py` for a few days to gather images of Migloo and any intruders eating.
9. **Train and deploy** -- label images, train the model, copy `.tflite` to the Pi, run `python -m pawncamp --dry-run` to verify classifications, then go live.
