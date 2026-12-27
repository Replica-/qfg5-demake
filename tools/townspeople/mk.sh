# the last six monsters through klein: mk.sh [models]  (sheets of monster.py and field.py -> build/folk/rest/m<view><model>_*.png)
cd /e/Development/qfg5-demake; IN=/c/development/ComfyUI_windows_portable/ComfyUI/input
P="Repaint this low polygon 3D game monster as a hand painted gouache creature from a 1990s Sierra VGA adventure game. Exactly the same pose, same outline, same place, same colours, plain flat olive green background without any shadow on the ground. Natural anatomy, warm side light from the left, visible brush strokes, no outlines."
declare -A W
W[77]="Hydra: one coiled brown and olive scaled serpent body with three long necks and three dragon heads, a wide spiny fan of pale skin behind each head, ivory jaws with sharp teeth."
W[95]="Black winged demon, muscular night black skin, large black leathery bat wings, long curved silver horns, glowing red eyes, white tusks, clawed hands and feet."
W[96]="Dark brown giant bat demon in flight, wide leathery wings with finger bones, pointed ears, glowing red eyes, small fangs, furry body, clawed feet."
W[97]="Horned brute monster, tan hairless muscular shoulders and arms, bull like head with dark red curved horns, small red eyes, grinning white fangs, black fur down the chest and belly, dark brown shaggy fur on hips and legs, hooves."
W[100]="Red dragon, crimson scales, pale ribbed throat and belly, red leathery wings hanging half folded, long neck, two pale horns, long tail, four clawed legs."
W[114]="Blue dragon, deep blue scales, pale ribbed throat and belly, turquoise leathery wings hanging half folded, long neck, two pale horns, long tail, four clawed legs."
for m in ${*:-77 95 96 97 100 114}; do for v in s face side back; do cp build/folk/foe/$v$m.png "$IN/mon_$v$m.png"
 case $v in back) s=" Seen from behind, no face.";; face) s=" Seen straight from the front.";; side) s=" Seen exactly from the side.";; *) s="";; esac
 bash build/folk/kl.sh m$v$m mon_$v$m.png 6 "$P ${W[$m]}$s" & done; wait; done; echo DONE
