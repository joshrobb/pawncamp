# Pawncamp 3D Printed Parts

Parametric OpenSCAD files for the enclosure, camera mount, and nozzle mount.

## Files

| File | Description |
|------|-------------|
| `enclosure.scad` | Two-piece snap-fit box for Pi 5 + relay module. Cutouts for USB-C, barrel jack, ribbon cable, and solenoid wiring. Ventilation slots, mounting tabs. |
| `camera_mount.scad` | Adjustable tilt bracket for OV5647 or Pi Camera Module. Pivots on M5 bolt for angle adjustment. |
| `nozzle_mount.scad` | Clamp for 13mm poly tube with pivot base. Aims the spray nozzle at the food bowl. |

## How to Use

1. Install [OpenSCAD](https://openscad.org/) (free)
2. Open the `.scad` file
3. Tweak the parameters in the Customizer panel (right side) to match your components
4. Set `assembled = false` for print layout
5. Render (F6) then export as STL (F7)
6. Import STL into Bambu Studio and slice

## Print Settings

| Setting | Recommendation |
|---------|---------------|
| Material | PETG or ASA (water/UV resistant -- don't use PLA outdoors) |
| Walls | 3+ |
| Infill | 30-40% |
| Layer height | 0.2mm |
| Supports | Minimal -- parts are designed to print flat |

## Tips

- **Enclosure**: Add a strip of silicone gasket tape on the lid seam if it's near the spray zone. The snap clips should be tight -- sand lightly if too snug.
- **Camera mount**: Use an M5 x 16mm bolt + nyloc nut for the pivot. Tighten just enough for friction -- you want to be able to adjust the angle by hand.
- **Nozzle mount**: Use an M3 x 20mm bolt + nut for the tube clamp, M4 x 25mm bolt + nyloc nut for the pivot. Point the nozzle at the centre of the food bowl from about 30-50cm away.
- **Test fit**: Print the enclosure first and test-fit the Pi before printing the other parts.

## Hardware Needed

| Part | Quantity | Used for |
|------|----------|----------|
| M2 x 6mm screw + nut | 4 | Pi 5 board to standoffs |
| M2 x 6mm screw + nut | 2 | Camera PCB to tilt arm |
| M3 x 16mm bolt + nut | 2 | Base plate to enclosure lid |
| M3 x 20mm bolt + nut | 1 | Nozzle tube clamp |
| M4 x 25mm bolt + nyloc nut | 2 | Nozzle mount to wall / Nozzle pivot |
| M5 x 16mm bolt + nyloc nut | 1 | Camera tilt pivot |
