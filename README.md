# QFG5 2D

A wrapper for the GOG version of Quest for Glory V that fixes the black-screen hang, scales the
picture to the monitor, draws the hero with the sprites from your own copy of Quest for Glory IV, and
fights battles on a separate screen with the battle art from your own copy of Quest for Glory III.
No game folder is modified: the launcher loads `qfg5_2d.dll` into the running game, and the art is
read straight from the `RESOURCE.MAP` and `RESOURCE.000` of QFG3 and QFG4.

The art is not included: no pictures from the games, and none of the repainted ones described below (`art`, `dist\hero`, `dist\backgrounds` and so on).
You need your own copies of the games.

## Screenshots

![The title screen, with its lettering in flames](docs/screenshots/title.jpg)

| | |
| --- | --- |
| ![Choosing a hero](docs/screenshots/choose.jpg)<br>Choosing a hero | ![The market of Silmaria](docs/screenshots/market.jpg)<br>The market of Silmaria |
| ![The harbour](docs/screenshots/harbour.jpg)<br>The harbour | ![The tavern](docs/screenshots/tavern.jpg)<br>The tavern |
| ![A room full of books](docs/screenshots/library.jpg)<br>A room full of books | ![A wizard in battle](docs/screenshots/battle.jpg)<br>A wizard against the bats of Hades |

![The map of Marete](docs/screenshots/map.jpg)

## Play

Run `dist\qfg5-2d.exe`. **F11** switches between the QFG4 sprites and the original 3D, **F12** between
the hero's original sprites and the painted ones. **F8** does the same for the hero alone (`HeroSprite` in the ini keeps the choice).
Settings are in `dist\qfg5_2d.ini` (`Enabled=0` under `[sprites]` keeps everything 3D).

## Battles

A fight begins as soon as a monster that fights hand to hand has reached the hero (`StartDelay` in `[battle]` adds seconds)
(`CloseDistance`); an archer alone does not begin one. Until then he stays in
the field, where arrows and spells from afar do hit him. Others who have noticed him, or hear the fight, come along as
they are in the field (eight at most): fighters walk up from the distance and join in, archers stop where they can shoot.
He has twice as much health there (`HeroHealth=200`), and goes back to the field with the share that is left.
Archers, and monsters with nothing but spells, stay back for as long as anybody is left who fights hand to hand. After that
the one he picks comes within reach, if there is a way to it in the field. Those there is no way to can only be hit by
spells; when nobody else is left the fight goes on until he leaves it with Escape, which then always works. The field stands still meanwhile, but those who ran up to him
fall next to him, out of sight, and lie there already when the field comes back. Winning, dying and running away are handed back
to the game, which does the loot and the death screen itself. After a victory the hero holds his sword up high, and
celebrates in the field for three seconds unless he walks off.

| Key | Action |
| --- | --- |
| 1, Space, Right | slash |
| 2, Up | thrust: hits harder, misses more |
| 3, Down | dodge |
| 4, Left, right mouse button | parry |
| 5 6 7 8 | Force Bolt, Frostbite, Flame Dart, Lightning Ball (grey if unknown or out of mana) |
| Tab | next monster |
| F, Esc | run away |

Each class keeps to the weapons that suit it (`ClassWeapons=0` in `[battle]` allows everything, as the game itself does):

| | Weapons | Shield |
|---|---|---|
| Fighter, paladin | swords, axes, spears, trident | only with a sword |
| Thief | daggers | no |
| Wizard | daggers, magic staff | no |

Spears, the trident, axes and the staff are carried without a shield: taking one up puts the shield away, and taking up the
shield puts the weapon away. Something that does not suit him stays in the pack, and the bar at the top says so. Under water
he thrusts with the spear, trident or dagger he has out.

The number pad works as in Quest for Glory 3, with or without Num Lock. Its corners are the corners of the
panel, which shows either the weapons or the spells:

| Number pad | Weapon panel | Spell panel |
| --- | --- | --- |
| 7, 9 | slash, thrust | Force Bolt, Frostbite |
| 1, 3 | dodge, parry | Flame Dart, Lightning Ball |
| 5, 0 | to the spells; run away if he knows none | back to the weapons |
| 6 | | run away |
| 8, 2 | next, previous monster (not in QFG3) | the same |

Or click the panel (its middle switches between weapons and spells); clicking a monster picks it and slashes. One of the monsters that fight hand to hand stands
within reach of him and stays there, and only from there can it strike; between two blows it may change places with one
that waits. When you pick another it comes to the front. Hand weapons reach nobody farther off: a slash ordered too early
waits until they stand face to face. Spells and shots work from afar. Archers stay back and shoot; parry or dodge in the last half second before the arrow (or
spell) arrives, not earlier, to stop it.
The hero draws his best weapon by himself. Damage and armour come from the game's own code, spell damage
does not. `[battle]` in `dist\qfg5_2d.ini` turns the screen off, or leaves chosen monsters to the
original live fighting (by default the hydra and the dragon).

The hero and the monster he fights stand where QFG3 has them. The sky is a painting from QFG3 in the two colours that
stand out most in the place the fight started in.

Swings, bow shots, cries and blows are QFG5's own sounds; what a blow sounds like depends on the weapon and on what it
hits, by the game's own table; a parry rings like steel on steel. The spells sound as in QFG3. The music is
QFG5's: one of its five combat tunes, and the ending that belongs to it after a victory. The volumes follow the game's
settings; `Sound=0` in `[battle]` turns the sounds of the battle screen off, not the music.

## The map of Marete

Painted anew over the game's own (`art\map.jpg`, `tools\paintmap.py`), as wide as the screen. The hero is three pixels there and leaves
a trail of red dots, as in QFG3. Click anywhere: he finds the way round coasts and mountains, or goes as near as he can. F12
gives the original map; `[map]` in `dist\qfg5_2d.ini` turns each of these off.

## Fixed screens

In the rooms listed in `Rooms` under `[screens]` (so far 220, the gardens and the arena of Silmaria) the view does not turn with
the hero. It stands still, and when he comes to its edge the next screen appears, as in the older games. F9 switches it off and on.

## New game

A new game begins as in QFG3: three doorways, here Roman ones above the bay of Silmaria, with a fighter, a wizard and a thief
in QFG3's own poses. Click one, or use the arrow keys, 1 to 3 and Enter. His page follows, laid out like QFG3's with QFG5's
numbers: click one and use + and - to spend the points, type the name, Back or Escape returns to the doorways. The game's
own page is still there unseen and does the work, importing a hero too. `Enabled=0` under `[chooser]` brings it back; a screen
narrower than 16:9 shows it after the doorways. The pictures, `chooser.png` and `sheet.png` beside the DLL, are made
by `tools\paintscreens.py`; `CLAUDE.md` has the settings.

## Icon bar

Touch the top edge of the screen and an icon bar like that of QFG3 and QFG4 drops down: walk, look, use, talk, sneak,
inventory, spells, hero, options. QFG5 has only two cursors, so walk, use and talk all pick the hand,
which does whatever fits the thing clicked. Things you put in the game's quick slots
hang under the bar at the left (a click uses them, as do the keys 1 to 9); the time and the day are at the right.
The sneak icon opens a choice of Walk, Run and Sneak: how the hero moves after a single click or with the arrow keys, until you choose again.
A double click makes him run once whatever is chosen; afterwards he goes back to it. The game's sneak key (K) still works
and changes the choice too. Every start of the game begins with Walk.
`[topbar]` in the ini: `Style=1` is the Roman one (marble, gold and red), `Style=4`
has the stone icons of QFG4, `Style=3` the wooden ones of QFG3; `Enabled=0` removes the bar. The panel
icons press the game's default keys (I, S, C, Esc); they do nothing useful if you reassigned those.

## Widescreen

On a wide monitor every room, and the battle screen, shows more at both sides (856x480 on a 16:9 screen, at most
1120 wide). Nothing is stretched: the rooms are panoramas and the original 640 columns were a window onto them.
Panels and texts stay in the middle; menus and films have black sides.
`Widescreen=0` under `[display]` brings the 4:3 picture back.

The rooms also fill the whole height, without the game's bar at the bottom: only the hero's face and his health,
stamina and mana stay, over the picture. In the inventory and among the spells the quick slots appear below, to drag things to.
A room is enlarged by 15% for that, unless it has a higher repainted picture (below).
`FullHeight=0` under `[display]`, or turning the icon bar off, brings the original bar back.

## Repainted rooms

A picture in `dist\backgrounds` named after a room's picture number replaces that room's background, in full
colour. It must have the size of the original (`tools\img.py` writes those; the log names each room's
number), or be higher by as much at the top as at the bottom: 528 rows instead of 400 fill the screen without enlarging. `Enabled=0` under `[backgrounds]` brings the original rooms back.
All 155 rooms are painted over lightly, in the manner of QFG3's gouache backgrounds, and 528 rows high. `tools\paintrooms.py`
does that with a local Fooocus: `export` the game's pictures, `extend` them above and below, `paint` them; the top of the file
says how. Rooms with figures, signs or furniture are painted more gently, so that those stay what they are. 2000, 2200, 2300,
2800 and 3200 were painted earlier with `tools\repaint.py` and `tools\keep.py`. Copies are in `art`, with the parts of the Roman
bar (`tools\romanbar.py` generates those, `tools\barsheet.py` assembles them).

## Choosing sprites

`dist\sprites.txt` says which QFG4 view replaces which QFG5 model and animation; the format is
explained at the top of the file. Listed are the hero (model 10) and eight characters who return from the older
games: Rakeesh and Salim (QFG3), Erasmus, Toro and Bruno (QFG1 VGA), Ugarte and Nawar (QFG2 VGA remake) and
Katrina (QFG4). Like the hero they are painted anew (`art\hero`, made with `tools\people.py`). The townspeople of Quest for Glory V itself, from Ferrari to the Sibyl, are paintings only
(`f:` in the list, `tools\townspeople`), one pose each. Anything not listed stays 3D. `Characters=0` under `[sprites]` makes them 3D again; a game that is
not installed only leaves its own characters in 3D.

Walking, running and sneaking frames follow the distance covered, as in the old games, so feet do not slide; `step=` in
`sprites.txt` sets how far one frame goes.

Swimming, and floating in at Erasmus's house, is a painted breaststroke after that of QFG5's own hero, seen from the side,
with the head to the side he is going (`swim` in `sprites.txt`) and his face upright; to the left is the mirror image. When floating he is raised by 25 degrees (`tilt=`). `flat`, `clean`, `up=`, `room=` and `sit` are
explained there too; Erasmus sits in his chair that way, also while it moves.

## The painted hero

`dist\hero` has a picture in full colour for every sprite of the hero, named `<game>-<view>-<loop>-<cel>.png`, which the game
draws instead of the sprite: in the rooms, in battle and in the doorways of a new game. Each covers its sprite and three of
its pixels more on every side, at any size. A picture that is not there leaves the sprite as it was, so taking the folder
away brings the old hero back. F12 does the same while playing, or
`HdSprites=0` under `[sprites]`.
How the pictures were painted is in `CLAUDE.md` ("Painted hero sprites"), the tools are in `tools\hero`.
In a battle his legs end in the dark; the game does that as it draws him, the pictures have them whole.
With `Filter=1` he is drawn in the monitor's own pixels, finer than the 480 rows of the game's picture.

## Faces and running

While somebody speaks, these show their face from an older game, with moving mouths: Erasmus, Fenrus, Katrina and Erana
(QFG4), Rakeesh and Salim (QFG3), Ferrari and Ugarte (QFG2), Elsa and Bruno (QFG1).
The hero has a painted face, `portrait.png`, there and in the round frame of the bar; without that file it is his face from
QFG2. His mouth does not move, QFG5 has one picture of him. `dist\portraits.txt` is the list;
`Portraits=0` under `[sprites]` brings the QFG5 faces back.

Message boxes, the main menu and their buttons are drawn in marble and gold (`boxes.png`); `Boxes=0` under `[sprites]` brings QFG5's back.

A double click makes the hero run even if the mouse moves a little between the clicks or he is already on his way.
`EasyRun=0` under `[controls]` brings back the game's own handling. `WalkSpeed=121`, `RunSpeed=157` and `RunStamina=150` make him walk 21% and run 57%
faster and use half as much stamina again per second; 100 is the original for both.

- `python tools\sci.py "D:\Games\Quest for Glory 4" views sheets` draws every QFG4 view as a picture.
- `Trace=1` in the ini logs the hero's animation numbers to `dist\qfg5_2d.log` while you play.

## Headless mode

    dist\qfg5-2d.exe --headless tests\live.txt

Runs with no window and no sound, following a script. The file is watched, so commands can be added
while the game runs; `python tools\drive.py "click 320 250" "wait 1000" "shot menu"` does that and
collects the pictures in `dist\shots`. Coordinates are those of the 640x480 interface; a wide picture goes on to
both sides, from below 0 to beyond 640.
`bash tests/silmaria.sh` plays from the menu to Silmaria; `bash tests/silmaria.sh 320` to a fight;
`bash tests/quick.sh` only to the first room. `bash tests/tour.sh name 200 210 791:1` then visits rooms (`:1` is the
entrance, 0 if left out) and puts them on one sheet.

Commands: `wait ms`, `move x y`, `click x y`, `rclick x y`, `key vk`, `type text`, `shot name`,
`bigshot name`, `2d 0|1`, `room number entrance`, `as model` (draws the hero with a character's sprites, 10 = himself),
`foe model` (shows every monster in the room as that one, 0 = themselves),
`screens 0` / `screens 1` (as F9), `map x y` (on the map of the island he goes to that place of it, `map 0 0` logs which places he could walk to, `map 0 1` keeps ambushes away),
`dclick x y gap apart` (two clicks, ms and pixels apart), `pace ms` (logs whether he stands, turns, walks, sneaks (n) or Runs),
`easyrun 0|1`, `quit`. Set `QFG5_TESTSIZE=2560x1440` to exercise the monitor scaling as
well (off-screen), and capture it with `bigshot`.

Headless runs keep their saved games in `dist\test-saves`, away from your own.
`bash tests/silmaria.sh 320 1` starts the fight as a wizard. `QFG5_TRACE=1` logs every blow, and
`QFG5_MIGHT=5` makes the hero hit five times as hard, and `QFG5_EVERYONE=1` brings every monster in the
room to the battle. `QFG5_NOWAY=1` leaves archers out of reach.

## Build

`build.bat` (Visual Studio 2022 Build Tools, 32-bit C++). It does not overwrite the ini,
`sprites.txt` or `portraits.txt` in `dist`; copy them from `src` after changing them there.

- `src\qfg5_2d.cpp`: hooks into the game, picks and draws sprites
- `src\battle.cpp`: the battle screen
- `src\weapons.cpp`: which weapons suit whom, and the hero's poses with spear, trident, axe and staff
- `src\sound.cpp`: its sounds, and the game's combat music
- `src\topbar.cpp`: the icon bar
- `src\portraits.cpp`: faces from the older games
- `src\run.cpp`: double click to run; walking, running or sneaking by default
- `src\backgrounds.cpp`: repainted rooms
- `src\qfg4.cpp`: reads QFG1, QFG3 and QFG4 views, pictures and palettes, and QFG2 sprites
- `src\display.cpp`: DirectDraw replacement, scaling, wide and full-height picture, movies, headless mode
- `src\launcher.cpp`: starts the game and loads the DLL
- `tools\`: `spk.py` (QFG5 archives), `sci.py` (QFG1 VGA, QFG3 and QFG4 sprites), `probe.py`, `watch.py`, `where.py`,
  `peek.py`, `fight.py`, `fakeanim.py`, `disasm.py` (looking inside the running game), `monsters.py`
  (animation names), `img.py` (QFG5 backdrops), `gra.py` (QFG5 faces and items), `paintrooms.py` (paints all rooms
  with Fooocus), `repaint.py` (the first five)

`samples\backgrounds` has the first samples of the repainted rooms, in two strengths.
