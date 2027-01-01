# Fastback Shrine
**Drah Vin Shrine, "Hold the Road"**, stands in Hyrule Field (x 185, z 30, south-east of the castle). Inside: a rune stand on the left gives the rune **Fastback**, then a driving test without rails through two narrow lanes over a pit: a crooked road, a block that rises out of the road, pieces of road that sink, two slopes round a tight corner, a jump through a window, 3 m wide beams. The clock starts at the first door; the last door is open only until the time is up. Fall, or walk anywhere on foot except in the first room, beside the car or at the goal with the car in the bay, and you start again at the lift (`rules` in `car/source/main.c`). Park in front of the gate to the monk and it opens; it stays open while the car stands there. In the shrine the car can only be called in the arrival room.

**The rune**: D-pad up, choose the car, L, then E (A) where the ring is blue. Call it again and it comes back to you.

The moving blocks give tyres no grip and the game's gravity is too strong for the ramps: the car's program helps on both (`hill` in `car/drive.txt`, `plate` in its `main.c`).

**Changing it** (then close the game and run `go.cmd`)
- The room: `room.blend`; `remake.cmd` makes it the first time. Every object is one of the game's own shrine blocks (collection `blocks`): move, copy, delete or turn by right angles, never stretch. What is solid follows by itself. `only to look` shows lift, lamps and stage.
- **Harder or easier**, in `plan.py`: `TIME` (seconds), `BEAT` (how long the blocks stay up or down), `SINK_SPEED`, `PRESS_SPEED` (metres per 1/30 s: .05 to .15). Then only `go.cmd`.
- Lamps, lift, rune stand, moving blocks, gate, parking bay, monk: `plan.py`. The build stops with a message if there is a hole under the way (`WAY`).
- **Always look at it afterwards**: `python mods/build.py look` searches for gaps and takes 71 pictures at Link's height along the whole way: `pictures/walk_sheet_0.jpg` to `_5.jpg`. Pink = nothing there.
- Start the arrangement again from `plan.py` and `room_layout.py`: `remake.cmd` (replaces `room.blend`, keeps the last one as `room_before.blend`).
- Outside: `apron.blend`. Names: `NAME, MONK, TITLE` in `build.py`. Place in Hyrule: `PLACE, FACE` in `shrine.py`. Rune picture: `rune_icon.py`.

Needs Fastback Car; Mod Studio switches both together. Blocks and pictures come from the game's own shrines: made on your computer from your own copy, not to be passed on. Only the arrangement (`data/room.json`: names and places) is in the repository.
