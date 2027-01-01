# Mod menu (the mod is still called Mob Spawner: the car needs it by that name)
Ctrl + R (controller: press both sticks) opens it. W/S up and down, A/D change or next page, E do it, Space amount or bonus, Shift back.
- **Cheats**: no damage, endless stamina, weapons never wear out, endless arrows, one hit defeats enemies. All are off after starting the game.
- **Link**: fill hearts and stamina, number of hearts and stamina wheels (these go into the save), running speed, rupees.
- **Items**: 505 things in 11 pages, with amount, bonus (attack, five arrows, guard ...) or all upgrades. No finished meals: given this way they heal nothing.
- **Teleport**: 169 places, the last place, three places of your own (until the game closes). Not from inside a shrine or while riding.
- **Time and weather**, blood moon. **Monsters and vehicles**: as before.

Files: `mobs.txt` monsters, `places.json` towns, stables and other places, `lists.py` items, shrines and towers from the game's files, `source/menu.h` the pages (a new line: add it to its list, then to `value`, `change` or `act`), `source/cheats.h` what they do in the game, `source/main.c` buttons, car controls, creating monsters, `spawner_ui.blend` the artwork. After a change, close the game and run `go.cmd`. `try_all.py` tries every monster in the hidden copy. The version before the menu: `backup_before_mod_menu`.
