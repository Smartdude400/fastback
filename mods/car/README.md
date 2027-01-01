# Fastback Car
A car Link can drive. Create it with the Mob Spawner: Ctrl + R (controller: press both sticks), last page "Vehicles", or call it with the rune from the Fastback Shrine (`car_shrine`).

**Driving** (keyboard, controller in brackets): walk to the driver's door, E (A) says "Get in". W (stick forward) speeds up, S (stick back) brakes and then reverses, A / D steer. Standing still, Left Shift (B) gets out; with a bow in hand the first press only puts it away. Aim the bow (ZR) to lean out of the window: no steering while aiming. E and Space do nothing in the car. These controls come from Mob Spawner, so keep it on.

**Changing it** (then close the game and run `go.cmd`)
- How it drives: `drive.txt`. The program for it: `source/drive.h`.
- The moves: `motions.py` makes them; `car_animation.blend` shows them (it is made new every time, so changes by hand in it are lost).
- The car: `car_build.py` (from `car_original.blend`, which is made from the file in `download`), colours in `atlas.py`. The program: `source/main.c`.

It is a vehicle of its own, made from the game's ridable one, which stays unchanged. It needs Mob Spawner; Mod Studio switches both together.
Car model: see ../../CREDITS.md (CC BY-NC-SA, not for commercial use). `car_animation.blend` has Link from your game in it: never pass it on.

**The speed display**: `strip_build.py` makes `speed_strip.blend` and `strip_shapes.png`; after a change by hand render the .blend to `strip_shapes.png`. Then run `strip_glow.py` (adds the light) and `go.cmd` in `mob_spawner`. One bar is 3 km/h; orange starts at 55.
