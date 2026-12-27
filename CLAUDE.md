# Art style for full-screen pictures

The three-doorway screen (`art/chooser.png`) is the reference: the user said it "perfectly fits the style required".
Use the same recipe for other screens made from the older games' art. It is in `tools/paintscreens.py`
(`paint()`, and the full prompts `CHOOSER` / `CHOOSER_NOT` and `SHEET` / `SHEET_NOT`).

How `art/chooser.png` was made:

- Source: QFG3 picture 140 (320x190), enlarged to 1344x768 with Lanczos. No other preparation.
- Fooocus 2.5.0 image to image, model `juggernautXL_v8Rundiffusion`, run with Fooocus's own Python.
- **Denoise 0.62, seed 6**, 30 steps (switch 30), **CFG 5.0**, sharpness 2.0, adaptive CFG 7.0, sampler `dpmpp_2m_sde_gpu`,
  scheduler `karras`, not tiled.
- Prompt:
  > gouache painting, 1990s adventure game background, ancient roman temple portico with three open rectangular doorways
  > between white marble columns with gilded corinthian capitals, carved golden eagle with spread wings and laurel wreath on
  > the entablature, crimson roman banners, through the doorways a sunny mediterranean harbour town with white walls and red
  > tiled roofs above a blue sea, stone terrace with marble steps, potted laurel and cypress leaves in the corners, visible
  > brush strokes, painterly, warm light
- Negative prompt:
  > egyptian, hieroglyphs, lion, sphinx, jungle, photo, photorealistic, 3d render, blurry, people, characters, statue in
  > doorway, text, watermark, signature, frame, border
- Then reduced to 856x489 with Lanczos and cut to 856x480 at the bottom.

For another screen keep the settings, the opening "gouache painting, 1990s adventure game background" and the closing
"visible brush strokes, painterly, warm light", and change the scene in between.

- Denoise 0.62 turns the Egyptian original Roman and keeps the layout; from 0.72 up the doorways move or disappear.
- The prompt asks for an eagle and banners, but this picture has none. The user prefers it so: do not add an eagle.
- `art/sheet.png` (page of numbers): QFG3 picture 145 with its lettering blanked, denoise 0.60, seed 5, the rest the same.
- Erasmus's hall (room picture 4200) is painted with this recipe at **denoise 0.50** (the user chose it over 0.62), from the
  extended picture `build/rooms/ext/4200.png`, through `paint()` of `tools/paintrooms.py` with `LOCK` 0.5 and 30 steps. Scene:
  "wizard's great round hall at night, deep blue ceiling with golden stars, blue marble columns with gilded capitals, dark
  green wall panels with golden scalloped trim, crimson carved wainscot, round golden astrological medallions, purple
  checkered marble floor". Running `paintrooms.py` over all rooms would replace it by its own version.
- The room backgrounds have a gentler recipe of their own, in `tools/paintrooms.py`.

# Painted sprites: model and formula

**Model, the same for every sprite**: Fooocus 2.5.0 image to image with its own Python, checkpoint `juggernautXL_v8Rundiffusion`, 30 steps
(switch 30), CFG 5.0, sharpness 2.0, adaptive CFG 7.0, sampler `dpmpp_2m_sde_gpu`, scheduler `karras`, not tiled. Outlines are held by
`control-lora-canny-rank128` (`canny_pyramid` 64,128, until 0.6). Hero's heads only: `ip-adapter-plus_sdxl_vit-h`.

**Formula**: sprite enlarged softly (bicubic, a pixel is 1.2 times as tall as wide, no sharpening) on plain green (108,132,96) -> several
figures on a sheet -> painted -> the source's colours put back (difference of two blurs) -> cut out -> head laid on -> checked by eye.

| What | Denoise | Canny | Seeds | Colours back (blur) | Size |
|---|---|---|---|---|---|
| Hero, bodies | 0.48 | 0.35 | 6 | 0.6 (14 px) | sheets about 1536x704 |
| Hero, heads | 0.46 | 0.3 | 6 | 0.6 (24 px) | 384 px cells, 8 on a sheet; IP-adapter 0.5 on `ref_q3s.png` |
| Hero, leather in battle | 0.32 | 0.2 | 6 | | the leather alone |
| Weapons | 0.55 | 0.5 | 6 | 0.6 | one sheet |
| Other people, bodies | 0.42 | 0.55 | 6, 1, 5 | 0.7 (12 px) | 3 figures (Bruno 2) on 1024x640, 8.4 px to a sprite pixel |
| QFG5's own townspeople | 0.46 to 0.54 | 0.4 | 6, 1 | 0.45 to 0.5 (24 px) | one figure on 832x1088 |
| Other people, one large head for each direction | 0.42 to 0.56 | 0.3 | 6, 1, 5, 3 | 0.5 (24 px) | cells 576x768, one alone 832x1088 |

The pictures are in `art/hero` (`<game>-<view>-<loop>-<cel>.png`; `...p.png` the same in sprite pixels). **Copy new ones to `dist/hero`.** A
frame without a picture falls back to the pixel sprite; F12 switches between the two.

# The hero ("style G")

The user's choice; use the same for any further frame. The tools are in `tools/hero`; they were run from `build/hero` (copy them there) with
the project folder as the working directory. `5-<tilt>-0-<n>.png` is the swimming stroke.

- Only frames that the game shows are painted. Not wanted: QFG4 view 22 (fencing) and 4-17-0-6.
- The far leg is darkened; in battle the trousers go on downwards, as the game itself fades them out (`fade` in `src/battle.cpp`), never the
  picture. Sparkles, dust and green flames are taken out first and drawn back afterwards from the sprite.
- **Bodies**, prompt:
  > gouache painting, 1990s adventure game character sheet, full body, several poses of the same blond hero man, short straight
  > golden hair swept to the side, square jaw, stern brow, blue eyes, clean shaven, brown leather vest over white shirt with loose
  > sleeves, black belt with gold buckle, blue grey trousers, black boots, plain olive green background, crisp clean edges, visible
  > brush strokes, painterly

  In battle: "seen from behind" and "glowing light blue sword and wooden shield" (or dagger), no boots.
- **Heads** are painted apart, on grey ground (112,122,134), prompt:
  > gouache painting, 1990s Sierra adventure game VGA portrait, heads of the same young blond hero man, thick shaggy tousled golden
  > hair, full and layered, fringe swept across the forehead, wavy locks covering the ears and the nape of the neck, strong jaw, calm
  > determined face, clean shaven, tanned skin, open white collar, warm side light, strong shadows, plain grey background, crisp
  > edges, visible brush strokes, painterly

  Negative prompts and the variants for heads from behind are in `paintg.py`. In battle he looks at the enemy: no eye towards the player.
- **Leather in battle** (`vest.py`, `paintvest.py`): the first pass invents open fronts, seams and slits which the sprites do not have.
  The leather alone is set back to the sprite's shading, the hem closed, and painted again at **denoise 0.32, canny 0.2** ("closed
  seamless plain brown leather jerkin with a straight unbroken hem"). From 0.5 up the slits come back.
- **Shields** (`shields.py`, then `DIR=w D=.32 E=.3 paintvest.py`): the painter invents bosses, crosses and other outlines. The outline is
  traced by hand from the sprite (`P`), filled with the sprite's shading and a plain gold rim, and painted once more.
- **Selection screen** (view 140): `finalg.py` lets the heads fade out at the mouth there, which left two mouths; `faces140.py` lays the whole face on down to the chin (run it after `finalg.py`,
  with the frames as that left them in `build/folk/h140`). The screen always shows the painted heroes, whatever F12 says: the pixel faces have no eyes at that size.
  The painted heads end just below the mouth (the user: "the chin looks weird"), so it draws what is there out to a rounded, shaded chin 2.25 sprite pixels below the mouth.
  Then `fighter140.py` (from copies in `build/folk/f140`): the fighter's six frames get one straight sword with a brass guard, and 1-0 is made from 1-1 (the user: "looks wrong"; it had a
  second hand below the belt).
- `mendlist.py`: small repairs frame by frame (in sprite pixels), the last step of `finalg.py`. `strike()` there: 3-26-1-3 and 3-27-1-3.
- **Other weapons** (`weapons.py`, `armposes.py`): spear, trident, axe and dagger are drawn as a plain layout and painted on one sheet
  (**denoise 0.55, canny 0.5, seed 6**, colours back by 0.6; prompt in `weapons.py`). They are not painted with him: `armposes.py`
  takes the dagger out of the finished bare-hand poses (views 24 and 27) and puts the weapon into the hand, with hand and
  sleeve in front. Only poses where the dagger does not cross his face. `6-` spear, `7-` trident, `8-` axe, `9-` staff (the spear
  without its head); `...p.png` is the same in sprite pixels, for F12. `5-<tilt>-<1 spear, 2 trident, 3 dagger>-<n>` are the thrusts of
  the swimmer, from his frames 10, 11 and 0.
- `finalg.py [sheets]` cuts out, brings all hair to one gold, sets the head on the body, mends boots, cuts off what sticks out of the
  sprite's outline and fills holes; `asmswimg.py` does the swimmer. `sheetg.py out.png height sheets...` puts frames beside their originals.
- **Look at every frame beside its original.** Typical faults: a shield or sword turned into an arm, a dog's head on the hero lying
  down (rule out "dog, animal", say "lying face down on the ground"), pouches and lettering. Other seeds are in `g/best.json`.

- **Diagonal head** (cell `0:4:0`, 70 frames): the first one was another man (long face, dark eyes). `diag.py` guide, paint: the old head softened, blue eyes drawn in, painted at take a
  with the **front head as IP-adapter picture** (224x224, or it fails); in use `tools/hero/painted/diagonal.png`. `newface.py a` lays it exactly where the plan had the old one.
  Straight from the painter it was crisper than the rest of him: `cell()` softens it (median 9, blur 2.6, shadows on the skin 0.15 flatter; the user asked for it).
- After it, in this order: `torchhand.py` (hand and torch of 4-47-4 and 4-48-4), `newface.py a`, `neckfix.py a` (necks, collars, sleeves, hands of 3-43-0-7, 3-31, 3-7-1, 4-53, 3-1-2-0, 3-1-4-0,
  3-2-4-0, 4-49-4-0). They start from untouched copies in `build/hero/before`. **`finalg.py` overwrites all this**: run them again after it.
  Last of all `chestblend.py art/hero/ .85` (copy the frames to `build/hero/before_chest` first, it starts from there): neck and open chest take the hue of his face at every brightness (the
  throat had a red band, the chest was pink or orange by turns), and the open shirts of 3-2-0-3 to 6 and 4-49-0-3 to 6 are drawn anew, where the painter had made leather of the chest. Battle
  frames are left alone: they blended already. `chests.py` and `chestpage.py` show the results beside the originals.
  Then `sidefix.py make art/hero/` (3-2-0 and 4-49-0, from copies in `build/hero/before_side`): throat and open chest drawn to the chin, vest closed up to the collar, the far hand of 3-2-0-3 and the
  torch head of 4-49-0-1 on all of them. The head there is 1.115 times as tall as
  when he walks: QFG3 gives him one row more of face when he sneaks sideways (the user: "the neck is huge, the face is smaller than the originals"). Neck and collar go behind ear and jaw, never over them.
  `headsize.py` lays the sprite over the painted heads with a ruler: chin, eyes and hair must be on the same rows. It replaces what `chestblend.py` does there. `sidepage.py` shows whole upper bodies beside the sprite. **Look at the whole figure, not only at the part
  just mended** (the user had to point out the rest).
- `pages.py` and `necks.py` show all frames, or all heads and necks, beside the originals. Never name a tool like a library (`torch.py` broke the painter).
- Only go back over frames that the game uses (the user).
- **The swimmer** (`5-<tilt>-0-<n>`, also flying): the twelve breaststroke poses of QFG5's own hero are the right ones (the user: "these are the correct
  frames for swimming"; a crawl assembled from QFG4's levitating sprite, `swimg.py`, was tried and dropped). They looked like a copy of the 3D model, so
  each figure of the first painting (`build/hero/g/swim<p>_model.png`) is stood upright, enlarged 1.5 times and painted once more, three on a sheet of
  1152x1024: `swimup.py guide` (leather as dark and brown as when he walks), `SWIM=up swimgpaint.py` (bodies' prompt with "side view", **denoise 0.50,
  canny 0.4, seed 6**, colours back by 0.6), `swimup.py join 50` (the painter puts something black into the raised hands: skin instead; never recolour yellow there, it turns the hands white), then `asmswimg.py` (cuts out, lays his side head on; no gilding, loose pieces of the neighbouring figure dropped) and
  `armposes.py swim` for the thrusts.
  The head in `asmswimg.py`: kept down to the whole chin and a short neck (it was cut at the mouth; the user: "the chin looks wrong"), set back onto the
  shoulders with a neck drawn behind jaw and collar, and the head is taken straight from the finished walking frame 3-0-0-0 (`walking()`; the user compared the two and wanted them alike). The "hollow eyes" were a hole: the shadow round his eye has the ground's grey and was cut out with it, so holes in the cut-out are filled. `eye()`, which drew an eye over it, is no longer used. `facecmp.py` shows both faces. **Check the swimmer on magenta** (`swimwhole.py`; `swimclose.py [25]` the heads large): on a blue page nobody saw that a fifth of his trousers was cut away, their blue-grey being the old ground's grey. What lies between sure pieces of leg stays; frame 2's boot, cut off by its cell, gets a rounded end (`cap()`); small "skin" specks inside the leather stay (`notleather()`); a red spot at the collar and loose flecks go. Frames 6 to 8 (arms held back), `seat()`: the painter lets the trousers swell up to the far fist and makes trousers of the tunic's skirt; they get a straight upper edge from boot tops to waist and the skirt is painted leather past the belt, as on QFG5's figure (the user: "part of the tunic that's been cut off"). Compare with the layout `build/hero/sheets/swim<p>.png`. His head is tipped 18 degrees down (`NOD`), in the flying frames too: on QFG5's figure he looks down more still (the user: "the face is angled slightly more down"). Clip before
  writing bytes there: the leather's tint overflowed on white sleeves and came out as yellow strips. `swimheads.py` shows all twelve heads close up.

- **Belt, vest and shoulders**, after everything above: `vestall.py` (27 s; starts from the copies in `build/hero/before_gap`, `before_vest`, `before_buckle`). In it: `unbuckle.py` clears the painter's
  gold (it was another thing in each frame) and draws one buckle on the painted belt, tilted along the belt, narrower on the diagonals; `brass.py` is that buckle: old brass, round corners, soft edge (the first, bright
  and square, was "sticking out", the user). `vestsmooth.py` takes the leather without pits from `build/hero/cu/out` and rounds the pointed shoulders of the front walking frames.
  `neckgap.py` closes the gaps between shoulder and neck of the sneaking frames (3-2-*, 4-49-*). Check on magenta: `gappage.py out.png keys..`, `necksheet.py` (all 143 frames).
- The chest is **not solved**: the user wants straight pecs, even on both sides, painted by Stable Diffusion ("stop painting things manually"; round looked "like breasts"). `chestsd.py` and `chestfrom.py` are tries that were turned down. The frames in use are those in `build/front_before`: running `vestall.py` loses the shading of 3-5-2-0, copy that folder back after it.
- **Standing, facing us (3-5-2-0)**: vest, collar and open chest are those of the walking frame 3-0-2-6 (the user picked it; 7 was tried first), bent to the standing outline (the user: "use these 3 frames to correct the standing"): `standvest.py 6 install`, from the copy in
  `build/hero/before_standvest`. Head, neck, sleeves, belt and legs stay. Everything from neck to belt is stretched evenly (`T6`, `S6`): stretching only the belly lost the V and the straight shadow (the user: "look at the differences"). Then `pecs.py install C` (the painted shadows under the chest deeper, the user's choice of three strengths) and
  `throat.py 5 7` (the user cut out the throat and said "this here": face 5 pixels to the left, the markings of the throat 7, lifted off the skin and set down unbent; **collar, open chest and vest stay where they are**. `headmove.py`, which moved the collar along, was "the wrong thing"; `headpos.py` measures where they lie in the sprite); each starts from its copy in `before_standvest` (`vest.png`, `pecs.png`). The user likes the chest of 3-0-2-5 to 7: carry it over to other front frames the same way instead of painting a new one. The result is in `build/front_before` too.
- **Traces of the old buckle** (thin gold slivers beside and under the new one, the user saw them): `beltclean.py out_folder keys..|all`, after everything above, from copies in `build/hero/before_beltclean` (after a new
  painting of a frame remove its copy there first; `throat.py` needs it run again for 3-5-2-0). Frames seen from the front (`FULL`): belt and leather filled through from the clean columns, then the same buckle again. From the side that eats
  sleeves and tilts the belt: there `slivers()` takes away the gold pieces only. `beltpage.py` shows before and after, `beltzoom.py` one belt large and brightened. Not used on 3-15-0-7 and most of the selection screen (sparkles).
- The swimmer's head is 84 pixels high (`C` in `asmswimg.py`): larger looked too big (the user).

# The hero, style D

The user wanted him closer to the sprite: soft, no outlines, the vest's breast plate kept, a flat male chest ("14 is good but the hero now has breasts"), QFG3's green trousers. Chosen from samples: "D looks good".
**The user: green trousers "are the winner", replace all blue ones.** So `art/hero/d` (copy to `dist/hero/d`) is the only painted set of the hero, 623 frames plus the choosing screen (3-140) and the `...p.png` with other weapons;
`art/hero` keeps the blue ones as the source for the scripts, the game shows them only if a green one is missing. The pixel sprites are green too (`greenTrousers()` in `src/qfg4.cpp` for QFG4's views). **F8**: painted or his own sprite (`HeroSprite` in the ini).
Scripts in `tools/hero/styled` (copy to `build/klein`, run from the project folder; Fooocus's Python for wa2, wa3, wb2, wb3):
- `wa1.py <loop> <n>` (walk) or `wb1.py` (run, stand): the sprite traced into smooth areas, the current picture in the sprite's colours, and the guide (.55 and .45 of them).
- `wa2.py`, `wb2.py`: painted with Fooocus, denoise .45, canny .5, seed 6, three to a sheet, then the sprite's light and shadow put back (.8, 9 px).
- `chain.sh`: the diagonals' heads by FLUX.2 klein, with a **short prompt**; long ones invent beards and jackets.
- `wa3.py`, `wb3.py <loop>`: chest shadow, clean edge, one head for each direction, then half and half with the current picture (moved onto each other first), one buckle. "Muscular" in the prompt gives breasts.
- `export.py <loops>`: cut out, into both folders.

- All other room poses (`poses.txt`, 290 frames): `wc1.py <loops>` guides, each frame on its own canvas, `wc2.py` paints (start it with `polite.sh`: it gives way when ComfyUI has work, both do not fit on the card), `wc3.py <loops>` finishes and
  lays sparkles, flames and blades back on, `wc4.py <out> <frames>` clears the scraps of ground beside the hair (from `build/hero/after_wc3`; the earlier head on the frames in `OLD`, 4-53-0-5 is the earlier picture altogether); all 290 are done, `allheads.py` shows every head. Until a frame is painted `meanwhile.py` gives the old picture in the sprite's colours. `posepage.py` shows sprite, old and new.
- Battle, other weapons, swimmer: not repainted, `tint.py <loops>` (trousers, leather, a little softer). Choosing screen: `tint140.py`.
- **Leather in battle, backs and sides** (36 frames; the sword's own swing and thrust are view 23, `backs.txt`): the user kept the pictures ("current is good") but not the pink and tan patches on the vest. Only the leather is new: `g1.py <frames>` (its place, and the sprite's own light and dark in it; shields cut out by hand, `CUT`), `g2.py` (Fooocus, denoise .45, canny .45, seed 6, colours back .7 at 12 px), `g3.py out` (lays it on), `g4.py` (page), `g5.py` (the same leather on spear, trident, axe and staff; the shaft is found by comparing with the axe frame). Copies from before: `build/hero/before_leather`. A whole new painting of the battle frames, and klein (beards, neckerchiefs), were turned down; so were a new wizard for the choosing screen and its blend with the old one.
- **Look at them on magenta** (`magenta.py`): on green nobody saw the scraps of ground round the collar, which `ground.py` clears.

# Rooms seen from further back

Where he may walk up to the camera his feet left the screen. `tools/walkable.py` works out from the game's floor polygons (RGD) and camera (NOD) how much of the floor lies below the screen (`build/walkable.txt`).
`tools/widenrooms.py n..` (Fooocus's Python) paints 56 more rows above and 56 below (528 -> 640; the old rows are not touched), `tools/seams.py n..` evens out the join (`build/rooms/wide_done`), `tools/hdwide.py n..`
makes the double-size picture (1280 rows) for `dist/backgrounds/hd`, keeping the old one in the middle. `src/backgrounds.cpp` sees from the picture's height how far to stand back (640 rows: 1.21 times). Some places
have two pictures in memory at once (2100 and 2101), so everything about a room is kept for each (`Kept`, `use()`). The pictures from before are in `build/rooms/before_wide`.

# The map of Marete

`tools/paintmap.py` (its head lists the steps: `guide`, `paint m1`, `again m1`, `rocks m12`, `places m12r`, `save m12r_full`; Fooocus's Python for all but the first and last; about 25 minutes) paints IMG/9000 (2304x1600) twice as large
into `art/map.jpg` (copy to `dist`). Tiles of 1024: woods, coast and sea at denoise 0.42, canny 0.6; rocks 0.34 and 0.8; seed 6, QFG3's travel maps as IP-adapter 0.2; then once over at 0.2.
What the user asked for:
- **Palm woods, not grass plains**, in the dark olive green of the original (mean 57,69,17: measure it), and a deep dark sea. Nothing faded.
- **Each rock formation is specific**: its shape and bands stay. The large tiles made blotches of them; `rocks` paints each from the game's own pixels, four times as large, at 0.36 and canny 0.8. From 0.4 up they
  become plain boulders.
- **All roads and points of interest** stay. Roads are listed by hand (`ROADS`): with "dirt roads" in the prompt the painter invents more.
- `PATHS`: paths which the painter invented in this painting, covered with palms from beside them (`nopaths()`). After another painting look for them anew. The map in use had this done afterwards.
- City, canal, round ruin, terraced mounds and so on are only a few pixels large: `PLACES` paints each from close by (0.36 to 0.46). The city first, the rocks over its edge, or they turn into houses.
- **QFG3's red dotted trail and tiny hero** (its script 50 and view 151): he is 1x3 pixels in four frames, and at every second step one pixel (255,75,67) stays behind. Ours are three times as large
  (`PIXEL`), drawn over the painting by `drawTrail()` and `hookWho()`. The trail goes when he leaves the map, as there.

`src/overland.cpp` draws it over the whole wide screen, finds the way round coasts by the game's own question where he may stand (0x481020), and gives the old map on F12. `[map]` in the ini: `Painted`, `Trail`,
`FindWay`. Test commands: `map x y` sends him to a place of the map, `map 0 0` logs which icons he can reach (all on Marete itself; the other islands need a ship). `map 0 1` keeps ambushes away and ends the one-time meeting
(room 767, no icon, at 1408,1220 on the coast path to 1467,1281: the game's own, it is not avoided). A place opens as soon as he sets foot on it: `placesBetween()` leads the way round the other shown places,
and `leaving()` keeps the place he just left from taking him back at its slanted edge.

# Main menu

`art/title.png` (copy to `dist`): the painted sunset with new lettering (the user chose "1"). FLUX.2 klein misspells letters as small as DRAGON FIRE ("FIIRE"), so only the enlarged logo was repainted (`build/title/klein/G`) and laid back on: `tools/title/logo.py`. The one before is `art/title_before.png`.
The fire moves: `tools/title/fire.py` cuts the ten painted flames out (G against N1, the same picture painted without flames), every letter plays through six of them, some mirrored, swaying upwards; 60 frames, 40 ms each, in `art/title_fire.png` (copy to `dist`), drawn by `src/title.cpp`.
Flames painted anew came out too tall and were cut by the big letters.

# Fixed screens

`src/screens.cpp`, tried in room 220 at the user's wish ("edges of the screen cause the game to transition to another screen like in the originals"). The game turns the view only at 0x41B9B0 (panorama column in 16.16);
there the nearest of a few fixed middles is given instead, once he is within 7% (`EDGE`) of an edge. Neighbours share at least 18%, always more than twice `EDGE`, or he flips to and fro. The zoom is held at 1.03, or the picture creeps.
Test clicks in rooms count from the game's own 640 columns: the left edge is -108.

# Speech

`src/talk.cpp`: the speaker's face (object of kind 0x50AC58 in the state's slots at +0x8C, position at +0x38 and +0x3C) is put against the left of the
box with his words, and one edge drawn round both. The game's panel is 118 high with 30 empty rows below the name: seven "add register, 118" are patched
to 88, so the box ends under the name plate (the user: "a lot of empty space"). `[talk] OneBox=0` turns it off. `QFG5_PICS=1` logs every picture loaded.

# Message boxes

`src/boxes.cpp` gives the game other pictures as it loads them, from `boxes.png` (`tools/boxes.py` guide, paint, `make a`): prompt 120042, main menu 120015, buttons 120000 and 120001 (three states:
rest, lit, pressed or not available). Marble, gold and crimson like `art/sheet.png`, painted at denoise 0.45, seed 6. The first number of a picture is its drawing mode; ours are 0, a byte for each
pixel. The game blends the two panels with the scene by itself, whatever the mode.

# The other people who return from the older games

Rakeesh, Erasmus, Toro, Bruno, Ugarte, Nawar, Salim and Katrina (88 frames in all; QFG5's own people have a section below). `tools/people.py`
does it all, in `build/people`, from the frames in `src/sprites.txt`.

The user chose this way ("put face on is good"): **the head is painted once, large, and put on every frame**, so that eyes and face are the
same everywhere. Painted straight from the sprite a head is ten pixels wide, and Bruno was another man in every pose.

1. **Heads**: `heads [name]` (Fooocus's Python), then `keep <name> <way>`. All directions of one person in one picture, enlarged from an
   earlier painting in `art/hero`. Ways (`HEADWAYS`): a denoise .42 seed 6, b .46 seed 1, c .5 seed 5, d .56 seed 3. In use: Erasmus, Ugarte,
   Bruno, Nawar c; Rakeesh, Toro b; Salim d. Prompt (`PORTRAIT`, `HEAD`):
   > gouache painting, 1990s Sierra adventure game VGA portrait, <who, from the front and in profile>, plain olive green background, simple
   > soft shading, visible brush strokes, painterly

   They are in `tools/heads`. `FACES` says in which frame each was measured and what part of the sprite it covers. The older games use the
   same head in all frames of a loop, so `shift()` finds its place by itself; a hand or mug before the face stays in front.
2. **Layout**: `sheets [name]`: the sprite enlarged, the head laid on. Mend the sprite first (`bare`): stray specks, holes, a sleeve with the
   colour of the bodice. What is unclear there comes out as a wrong elbow.
3. **Bodies**: `paint [name|sheet]`, "simple soft shading, broad loose brush strokes, painterly" (`STYLE`). At denoise 0.46 and canny 0.35 feet
   and elbows leave the outline. `ways out.png height name` shows the three takes, which only differ in their mistakes; the best goes into `BEST`.
4. **Cut**: `cut [name|sheet]` cuts out and lays the head on once more, made **as plain as the hero's** (`calm()`; the user found the faces too
   detailed before). Flat strokes by a Kuwahara filter (0.6 sprite pixel), and of the lashes, wrinkles and shine only so much back that the
   fine detail (deviation of the brightness from its 2-pixel blur, on the head alone) is 5.0, but at least 0.42 of it. The hero has 4.6 to
   5.1; Bruno had 8.3, Ugarte and Salim 10. Do not simply blur down to that number: the eyes go. Painting the heads again with "plain" words
   or the hero's face as a guide did not help either, they stayed like photos.
5. **Check every frame** beside its original with the sprite's outline over it, then beside the hero at the same scale: eyes, elbows, hands,
   feet on the outline and pointing the right way. Faults that came up:
   - From behind the painter turns the head round to a face: say "seen from behind, no face to be seen" (`OTHER`).
   - Black beside a hand (Bruno's belt) becomes a glove: give the hand more pixels in `bare`.
   - What is unclear in the sprite (Erasmus's mug at his mouth, Nawar's raised arm) starts from an earlier painting: `tools/heads/start`.
   - Grey cloth and brown hair are close to the green ground: the cut-out in `face()` goes by how green a pixel is.
   - Pale eyes look blank at this size: dark iris, black pupil, a small light at the upper left.

- Each person has a description of what the sprite really wears (`PEOPLE`); a word such as "mug" or "stars" soon shows up in the picture.
- Loose things (Bruno's daggers, Rakeesh's sword, Nawar's veil) are taken out before painting (`bare`) and laid back on afterwards (`cut`).
- Toro has no sling: he only wore it in QFG1 because the hero had hurt him.
- `as <model>` in the test script draws the hero with somebody else's sprites, to see anyone in any room.

**Katrina** is the human, not the vampire in red (739, 742), and without her hood (the user's choice): QFG4 view 602 from the side, and 292
from the front with the hood taken off (`bare`). Steps 2 to 5 are the same; only her head was made differently (`tools/katrina/khead.py`, it
needs `build/people/kv_B2.png`, an earlier painting of her): front and profile side by side, denoise 0.42, canny 0.3, seed 6. Prompt:
> gouache painting, 1990s Sierra adventure game VGA portrait, the same noble grown woman from the front and in profile, slim calm
> serious face, even dark eyes, straight nose, red lips, big bushy wavy reddish dark brown hair with a fringe, falling on her bare
> shoulders, white ruffled neckline, purple corset with white lacing, red sleeves, plain olive green background, simple soft shading,
> visible brush strokes, painterly

In use: `tools/katrina/katrina_front.png` and `katrina_side.png` (33.6 x 40.32 pixels to a sprite pixel), the irises darkened by hand
(`eyes.py`). `bust()` lays on the head, from the front the bodice too, and brings the front hair to the brown of the side. No straps, choker,
shoes or trousers.

# QFG5's own townspeople

Ferrari, the four guards, Marrak, Sarra, Arestes, Ann, Julanar, the head of FACS, the banker, Gort, Minos, Kokeeno, the townsman, the Sibyl, the
mermaid queen and Fenris. One standing pose each: only what the game shows. **Never paint them from the 3D model** (the user: "they still look
3D"). What they wear, their skin and hair, how they hold their arms and what they carry must still be **as on QFG5's own figure**: look at it
beside the picture every time (`versus.py`). Faults the user found: Gort in coat and boots, guards without swords, arms folded or behind the back.

**The angle must match too**: `angles.py` draws everybody's QFG5 figure at the angle at which the game shows him, beside ours (0 = facing us, -90 = in
profile to our left). The townsman (-89), Kokeeno (-72) and two guards (43 and 44, +81) are seen from the side, Arestes and the head of FACS (-37, -39)
turned to our left, Gort (+24) to our right, the banker faces us.

Best way first:

1. **On the hero's own painted frame** (`fromhero.py`, the user's idea): Arestes on `3-5-4-0`, the townsman on `3-5-0-0` (both
   mirrored), Gort on `3-5-4-0` made 1.36 times as broad, with his own head. His clothes, hair and boots are dyed by region, a moustache or stripes drawn on, then painted: denoise 0.46 or 0.54, canny 0.4,
   seeds 6 and 1, colours back by 0.5 (24 px). Pose, light and style are then the hero's by themselves. Use this for anybody of ordinary build.
2. **From an old sprite of the same build** (`cast.py guide`, `castpaint.py`): Ferrari, Minos, the queen, Fenris. What is unclear in the guide comes out wrong: draw both shoes, both hands.
3. **By hand** where neither fits (`feet.py`, `right.py`, `mend.py`, `mend2.py`; `turned.py`: the banker, the head of FACS;
   `shield.py`: Kokeeno's shield, which hides his hand). Drawn shapes stay flat and look like a cartoon beside the hero, however
   gently they are painted over. They need `model.py`: `guide` puts light and shadow on every coloured area, `paint` paints it large and strongly
   (**denoise 0.52, canny 0.4, seed 6**, colours back by 0.45, 24 px), with folds, creases and muscles named in the prompt. At 0.64 clothes and things
   change (the three of `turned.py` took 0.60 and 0.70). `join.py name:take` puts the earlier head on it and brings the ground back to the plain green. Gort's head: `gorthead.py`.

Prompt of `model.py` and `fromhero.py`:
> gouache painting, 1990s Sierra adventure game VGA character art, realistic full body figure, <who, clothes with their folds>, realistic anatomy,
> dramatic warm side light from the left, strong deep shadows, rich cloth texture, plain olive green background, crisp edges, visible brush strokes,
> painterly

Negative: cartoon, comic, caricature, anime, vector art, flat colours, flat shading, cel shading, line art, outlines, toy, 3d render, plastic, ...

Tools in `tools/townspeople`; copy them and `painted/*.png` (the final paintings) to `build/folk` and run them from the project folder; `join.py` from
`build/folk`. Then `castcut.py save [names]` cuts out, makes them as plain as the hero (`plain()`: fine detail 6.3 on the head, 5.0 on the body, by
`calm()` of `people.py`, but at least 0.5 and 0.3 of what was there, or the eyes go) and writes `art/hero/10-<model>-0-0.png` and `...p.png`. `USE` says
which painting; the height comes from the model against the hero's. The guards are dyed from their two pictures (`SAME`). `f:<model>` in
`src/sprites.txt` shows them ("0m" is the mirror image). Copy pictures and `sprites.txt` to `dist`, then look at each in his room.

- Painting everybody together on one sheet does not help: from denoise 0.34 up the faces become other people.
- **Ferrari** (the user's choice): body from a QFG2 sprite, face from his QFG2 portrait (picture 7351), short blue fez with yellow lining, dark
  shadows round the eyes, no moustache. Made by `port2.py`.
- The four guards are one man (`guards.py`: small bald head, short fez, moustache): `guardturn` turned 26 degrees (45 to our right, 42 its mirror image)
  and `guardside` in profile (43, 44), denoise 0.56, seed 6. The user found the earlier heads too big and the angles off,
  then the belly too fat and the trousers too low: `slim.py` (`warp`, `paint`, `raise`) draws the body in, paints it once more (0.42 seed 6 turned, 0.50 seed 1 in
  profile) under the same head, and lifts sash and trousers to the waist. Keep them stocky, not fat. `stubble()` there gives them the grey stubble of QFG5.
- Marrak and Sarra (`kattas.py`, `model.py`, then `pipes.py` guide, paint) were traced from QFG5's poses with their earlier cat heads: he stands with legs apart and
  a bunch of bananas (denoise 0.60, seed 3), she plays the pan pipes on her stump, one leg drawn up (0.60, seed 1). `castcut.py` knows where the game's own
  point is in lopsided pictures (`mid`).
  **Kattas are people, not cats** (the user found the first heads too much like cats, and QFG3's portrait "really good for a katta"): the heads are painted from
  **QFG3 view 253, loop 1** (saved as `build/folk/katta_q3.png`): human brow and eyes, long nose with a black tip, thick neck, plain fur without stripes.
  `kattaq3.py` guide, paint: Marrak denoise 0.48, seed 1; Sarra is his third take (0.54, seed 3) in brown under her striped headdress, painted again at 0.42, seed 1 (straight
  from the portrait she became a bear or a woman with cat's ears). `kattabody.py` guide, paint, join: arms without stripes, head on, upper body once
  more at 0.36, seed 6, eyes drawn clearer, Marrak's muzzle and chin cream as in QFG5.
  `feathers.py` guide, paint, join l: his necklace is **feathers** on a brown fur cord (the user saw it; not claws), his chest bare tan fur, both fronts
  of the waistcoat even and up to the neck (denoise 0.50, seed 3).
  `kattaarms.py` guide, paint, join marrak:k sarra:j: smooth arms in one colour look like shirt sleeves (the user), so muscles, a little fur, arm straps and studded
  bracers are drawn first, then painted (Marrak denoise 0.44, seed 1; Sarra 0.36, seed 6), and tinted to the colour of the face.
  `kattamatch.py`: the arms get the widths **measured on QFG5's model** (`armwidth.py`; narrow elbow 55, forearm 67 to 72, bracer a cone down to 45 at the wrist, on the 1088 canvas; judged by eye they were
  wrong twice), and the fur in the colours measured on
  QFG5's own figures (Marrak pale tan 180,135,86; Sarra brown 142,99,53); her muzzle cream, her eyes dark rimmed. `kattapage.py` shows both beside the originals.
  `kattatrim.py` guide, paint, join marrak:j sarra:j: every feather drawn by itself (own length, bend, barbs, shadow; seven copies of one shape fanned out "look cheap",
  the user) and her black kohl with winged corners; painted over at 0.30 and 0.24, seed 6. `FINE` in `castcut.py` keeps such small things from being softened away.
  `sarraface.py` guide, `use C`: light and shadow in her face (the user chose C, medium, not painted over). Then `sarrapipes.py` guide, paint, join j: her pan pipes lean 8 degrees,
  bottom to our right, the tubes longer to that side, a second red band aslant, as `flute.py` measures on QFG5's model (denoise 0.30, seed 6).
  `sarraclothes.py` guide, paint, join k: her clothes as in QFG5, open collar with yellow trim over a dark green piece, short bodice, bare waist, purple band with yellow
  trim instead of the belt (denoise 0.40, seed 1).
  `sarralegs.py` guide, paint, join k: QFG5's trousers, two plain close legs with the purple piece running down between them, no gathers, no beads (denoise 0.44, seed 1; the
  purple piece is left as drawn), and her kohl softened to brown at its edge (the user found the black too hard).
  `sarratiara.py` guide, paint, join k: gold tiara with a point between the brows and a pink stone, black nose, ears dark inside, as on QFG5's model (denoise 0.35, seed 1).
  `sarrastump.py`: a stump that is **no longer shown**. QFG5's own 'chair' part is an invisible placeholder: she sits on the marble bench of the background (room 200). Never draw a seat.
  `marrakmarks.py` guide, paint, join B, use B: Marrak's markings as in QFG5, but gentle (the user chose B): orange patch and brows, short stripes at the temple, whiter muzzle
  with whisker spots, darker trousers, the tip of his tail (denoise 0.30, seed 6). Use the same for any other katta. QFG1 (views 1301, 1302) and QFG2 (picture 1392) have katta portraits too.
- **The kattas move** (the user: "he is juggling bananas, check each frame", "shes playing an instrument every so often"). Nothing is painted frame by frame: the
  approved painting is taken apart and its parts follow QFG5's joints, so face and clothes stay the same everywhere. In `build/folk`:
  `frames.py` draws QFG5's own frames; `joints.py` finds shoulder, elbow and wrist (where two parts of the model turn about each other) on our 832x1088 canvas;
  `plates.py` guide, paint: the figure without arms, what they hid drawn in, one level arm with open hand (denoise 0.54, seed 3) and one banana (0.52, seed 1), only the hidden
  places taken from the painted version, never the face; `puppet.py parts`, then `puppet.py draw <name> <animation> [every nth]`; `putin.py` writes `10-<model>-<loop>-<cel>.png`
  with the game's own ground point (do not run `castcut.py save marrak` or `sarra` any more, it would bring back the old single picture).
  Marrak: 3702 juggles (3700 is the same frames, QFG5 plays them backwards to begin), 3701 folds his arms (backwards: unfolds). Sarra: 3800 plays, 3801 lowers the pipes to her lap,
  3802 and 3803 fidget, 3805 and 3806 thank; 3804 (alarm) uses the playing frames.
  In `sprites.txt` such lines need `every=n` (n of QFG5's frames to a picture): somebody who stays where he is has no running clock, only the frame number at skeleton + 0x74.
- Gnome Ann (`ann.py`, denoise 0.56, seed 1, then `annfix.py`: ears, eyes, skirt, bodice; `anntray.py`: guide, paint,
  `join r`) is a grown barmaid of about fifty in an open, scooped blouse as in QFG5. The earlier one had a buttoned collar and
  a girl's face: say her age in the prompt. She holds the tray upright on her left hand as in animation 5203 (in 5204 QFG5 lets it hang upside down), so she
  is never mirrored.
- **Julanar** (`julanar2.py` guide, paint, join j; denoise .40, seed 6): green bodice with a round neckline and bare waist, yellow trim and belt, red choker, as on QFG5's figure (the user: "yours is
  different"). The folds of white sleeves take the ground's green: `source()` in `castcut.py` paints them grey before the cut.
- **Sizes**: `fit <model> <size %> <up>` in `src/sprites.txt`, measured on the pixels of QFG5's own figure in the room (`noteFit()`, only while tracing). After a new painting compare again with the 2D/3D key.
- Gort must not become the Hulk: flat black hair, dull skin, sad face (`join.py` puts them back).
- A pasted head needs the body's skin colour and a neck that fades out (`tone`, `fade`), or it looks stuck on.
- Skin or cloth near the ground's green (the queen, a dark green sleeve, shaded white silk) is lost in the cut: change its colour first.
- **People who come later** (35, 36, 39 to 41, 48, 56, 59 to 61, 65, 67, 70, 71, 73, 103 to 105): painted by FLUX.2 klein straight from QFG5's figure, which keeps pose, clothes and outline by itself. `rest1.py`
  (guides), `kl.sh` (paint, LoRA 0), `rest2.py save` (colours back 0.5, cut by the model's own outline, plain as the hero). Look for forgotten things (the barmaid's bikini top, the user). The katta shopkeeper has Sarra's face (`rest3.py`).
- **Walking townspeople** (70, 71, 73, 103 to 105): loops 1 side, 2 front, 3 back, eight frames from contact to contact. `walk1.py` (guides, four to a sheet), `walk2.sh`, `walk3.py save`. The ground is bright green, blue for who wears
  bright green (`BLUE`): on olive the cut-out has holes. Klein raises and lowers heads by turns: `HEADOF` lays one good head on all frames of a direction. **Never edit a shell script while it runs**, bash reads on in it.
- Model 113 (SPOOF3, the hero's face on a dancer's body) is left as it is: nothing in the game was found to use it (the user: no such thing in the game). Do not make up a story for a model; look whether the game uses it.
- Not done yet, still 3D: other animations of those people (they show their one pose).

# Monsters in battle

`tools/townspeople/foe.py` (run from `build/folk`; `foes.py` shows them all). The battle shows a monster at one fixed angle (turn -29, 8 degrees from above), so it is
**painted once** in its ready pose and the painting laid on QFG5's own model: every frame of its animations is the model drawn with that paint, part by part
(what a part hides of another is filled in from that part's own paint). `sheet` (body without shield, shield beside it), `paint` (Fooocus's Python; prompt of
`model.py`, canny 0.4, colours back 0.45; **take a: denoise 0.52, seed 6** keeps armour and helmet, from 0.58 up he turns to leather and fur), `try a`,
`frames a` writes `art/hero/11-<model>-<animation>-<frame>.png` and `11-<model>.txt` (ground point of each). `foeArt()` in `src/painted.cpp`, drawn in
`drawFoe()` of `src/battle.cpp`; F12 gives the 3D model back. The invader (74) has a second painting, his sword arm stretched out (`SRC`), which the ready pose hides; take `f,e`; colours back 0.6.
`monster.py` does the same for any other (`C`: animations as in `g_moves`, and who it is): `sheet`, `paint`, `page`, `frames <model> e`, `versus <model>`;
13 frames of an animation at most, a ready figure 480 pixels tall. All 21 kinds are done with take e (denoise 0.52, seed 6); the paintings are in
`tools/townspeople/painted/foe<model>.png`. The user: "these are pretty good". The invader's archer is `1074` (the same model with bow and quiver, `HIDE`; take f, seed 1): the battle asks for model + 1000 when he holds a bow. The danger room sometimes has archers only, and then no fight starts: run the test again.
The game keeps the pictures of four kinds in memory (`art()` in `src/painted.cpp`).
The painter makes a blot of the boar on his shield: it is drawn back from the model's own.

## The battle's panels

The user wanted "pillars not tribal pattern": marble and fluted columns on the two status panels instead of QFG3's carving. The weapon box has marble and gold but **no temple or pillars in its middle** ("get rid of the pillars near the center"): only the sword, full size, on plain crimson. **The icons in the corners and the sword are QFG3's own pixels** ("revert the icons and the sword";
klein's warriors and sword were turned down). Scripts in `tools/pillars` (copy to `build/pillars`, run from the project folder): `panels.py` (QFG3's pieces of views 550 to 553), `guide.py` (layout), `paint.sh` (FLUX.2 klein, seed 6 in use; it waits
for the graphics card), `clean.py` (stray warriors off), `box.png` (the box emptied by klein: only the crimson wall and the frame are used), then `pieces.py`: every piece with its lit and pressed states, the spell panel too, into `art/hero/3-55x-*.png`
(copy to `dist/hero`). Lettering is Palatino bold, never klein's. F12 gives QFG3's panels back.

## Monsters in the rooms

`tools/townspeople/field.py` (copy to `build/folk`, run from the project folder; the battle's paintings must be in `build/folk/foe` as `p<model>_e.png`). As in battle the painting is laid on QFG5's own
model, but from four sides: face (0), front (-29, the battle's painting; new for `FRONTS`), side (-90), back (-155). `sheet`, `paint [models] [views]` (Fooocus's Python; denoise 0.52,
canny 0.4, seed 6, colours back 0.6 at 24 px; `again` = 0.44), `page`, `frames [models]`, `versus <model>` (QFG5's figure above, ours below: look at it every time).
- Output `art/hero/12-<model>-<loop>-<cel>.png` and `12-<model>.txt` (scale, animations, ground points). Five directions, the right side is the mirror image. About 220 MB: copy to `dist/hero`.
  The final paintings are `tools/townspeople/painted/field_<view><model>.png` (back in `build/folk/foe` they are `<view><model>_e.png`).
- Drawn by `placeFoe()` in `src/qfg5_2d.cpp`, loaded by `fieldArt()` in `src/painted.cpp`; F12 gives the 3D model back. Test command `foe <model>` shows every room monster as that one, 0 = themselves.
- **Who falls becomes another model, 136 (DEAD1)**, one lying pose, which can be searched. It has its own paintings (denoise 0.44).
- 76 is a centaur, 79 has a fish's tail, 83 no legs: say so in `WHO`, or the painter makes trousers. From behind say no face (`NOT`). Shield emblems of 85 are the model's own.
- **The last six** (77 hydra, 95 demon, 96 bat, 97 horned brute, 100 and 114 dragons) are painted by klein: `mk.sh`, `mon_in.py` (the model's colours back by 0.6), then `field.py frames` as for the others. Their animations have no
  telling names: `ONLY` in `field.py` says which are drawn and which borrow another's pictures (12 at most), `anims.py` shows them all. 95 to 97 also have battle pictures; the hydra and the dragons are fought in the room.
  Demon and bats live in room 730. Not more than two `field.py frames` at once beside ComfyUI: 4.4 GB of memory each for a dragon.

# Going through the rooms

`python tests/rooms.py [-old] room[:entrance]..` visits rooms in a hidden game and says what the log had to say. The crashes of rooms 420 and 460 were the test jump's: it left the number of the room's picture (engine + 0xD4) from the
room before. `room` sets it now. 420 straight after 415 still crashes, but there is no such door: from 410 and 220 it is fine. 598, 629 and 631 do not exist.
