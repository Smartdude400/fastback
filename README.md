![Fastback](docs/images/banner.jpg)

*I promise it looks better in game. I just don’t want Nintendo coming after me*

Three mods for *Breath of the Wild* 1.9.0 in **Savage Wind**, a PC recompilation.

> [!IMPORTANT]
> **This project was made with AI.** The code, the text and the pictures were made with Claude, an AI, under my direction. I know that and want to be open about it.

There are no game files in here. You need your own copy of the game. The installer builds the mods from it on your computer.

## The mods

**Fastback Car.** A car Link can drive. He opens the door, gets in, steers, and leans out of the window to shoot his bow.

**Fastback Shrine.** A new shrine in Hyrule Field. It gives you a rune that calls the car, and then a driving test over a pit.

![Plan of the course](docs/images/course.jpg)

*The course, drawn with plain blocks. Red blocks move. Park on the green field to finish.*

**Mod menu.** Cheats, flying and noclip, items, teleport, time and weather, monsters and vehicles. It can also unlock shrines, towers, abilities and quests. That goes into your save for good, so keep a save of your own first. The car needs it. It shows up in the mod list as "Mob Spawner".

## Install

You need Windows, [Python](https://www.python.org) 3.12 or newer, [Blender](https://www.blender.org) 5.2, and Savage Wind with your own game unpacked by it.

1. Download this repository.
2. Open a terminal in its folder: `python -m pip install numpy scipy pillow capstone`
3. Close the game and double-click `Install Fastback mods.cmd`. It takes a few minutes the first time.

It fetches the [toolkit](https://github.com/Smartdude400/savage-wind-mod-toolkit) by itself. If it can't find Savage Wind, it asks where it is. Your save is backed up first.

The shrine is south-east of Hyrule Castle. The mod menu can take you there: Teleport, Other places.

## Keys

| Key | Controller | |
|---|---|---|
| E | A | get in, at the driver's door |
| W | stick forward | drive |
| S | stick back | brake, then reverse |
| A, D | stick | steer |
| Left Shift | B | get out, once the car stands still |
| Ctrl + R | both sticks | mod menu |

Each folder in `mods` has its own README that says how to change things.

---

Car model: ["2022 Shotgun '67 Mustang Fastback Weaver Customs"](https://sketchfab.com/3d-models/2022-shotgun-67-mustang-fastback-weaver-customs-ee5465ab99074eaeb3e1fa9930e93ebe) by [Ddiaz Design](https://sketchfab.com/ddiaz-design), [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), changed. Not for commercial use. More in [CREDITS.md](CREDITS.md).

A fan project, not connected to Nintendo or Ford. *The Legend of Zelda* and *Breath of the Wild* belong to Nintendo.
