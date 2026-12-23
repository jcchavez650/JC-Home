# Tapo C211 mount for the LG 86UN8570AUD

Sits on the top edge of the TV and clamps on. No drilling, and nothing sticks to the TV.

![Front](preview-front.png)
![Back](preview-back.png)

The dark block and white camera in the pictures are rough stand-ins, not parts to print.

## Measure this first

**How thick is the top edge of the TV, front to back?** LG only publishes the overall depth
(93.3 mm, at the thickest point), so measure the top 35 mm or so of the TV.

| Top edge | What to do |
|---|---|
| 14-70 mm | Print the files in `stl/` as they are. |
| Over 70 mm | Rebuild with your measurement (see below). |
| Close to a wall | The jaw's tail ends 78 mm behind the back of the top edge. If the wall is closer than that, rebuild with your measurement to get a shorter tail, or saw the end off. |

Also check that the jaw (50 mm wide, 35 mm tall) won't cover any vents on the back of the TV.

## Print

- `stl/platform.stl` - 74 x 99 x 20 mm
- `stl/jaw.stl` - 50 x 78 x 42 mm

PETG (the top of a TV gets warm, and PLA can sag), 0.2 mm layers, 4 walls, 30% infill,
no supports. Both files are already turned the right way up for printing.

## Hardware

- 1x M4x12 screw and nut, for the clamp
- 2x M3x12 screws and nuts, for the camera's base plate (or strong double-sided foam tape)
- 1-2 mm stick-on foam or rubber, for the two faces that touch the TV

## Put it together

1. Stick foam on the inside of the front lip and on the flat face of the jaw.
2. Fix the base plate that came with the camera to the top of the platform, using the two
   M3 screws with the nuts in the slots underneath. The slots fit holes 34-41 mm apart.
3. Slide the jaw into the channel under the platform. Put the M4 nut in the track under the jaw
   and start the M4 screw from above. Leave it loose.
4. Set it on the TV with the lip over the front bezel. Push the jaw snug against the back,
   then tighten the M4 screw. Snug is enough; don't squeeze the panel.
5. Twist the camera onto its base plate. Zip-tie the cable through the small slots at the back.

## Change it

The measurements are at the top of `build_mount.py`. Open it in Blender's Scripting tab and
press Run Script, or run it from a terminal:

```
blender -b -P build_mount.py -- --tv-thickness 48
```

With a measurement, the jaw's tail is trimmed to fit that thickness plus or minus 5 mm.
Each run replaces the files in `stl/`.

Built and tested with Blender 5.3.1. Older versions may not open the `.blend` file.
