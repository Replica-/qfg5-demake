cd /e/Development/qfg5-demake
j(){ # name image seed text
 timeout 1500 python ~/.claude/skills/comfyui/comfy.py run --workflow C:/development/ComfyUI_windows_portable/workflows_api/klein_edit.json --out build/title/klein --set 20.image=$2 --set 5.text="$4" --set 4.strength_model=0 --set 10.noise_seed=$3 --set 21.upscale_method=lanczos --set 14.filename_prefix=$1 2>&1 | tail -1; echo "DONE $1 $(date +%T)"; }
T='Keep the lettering exactly as it is: the words "QUEST for GLORY" over a large roman numeral V, and below them "DRAGON FIRE", same letter shapes, same places.'

K='Spell it exactly: "QUEST for GLORY", and below "DRAGON FIRE" (F, I, R, E). Same letters, same sizes, same places, same sunset sky behind.'
j G qfgt_crop.png 11 "Repaint this title lettering crisp and detailed: polished gold letters, V of weathered grey stone, and the small letters DRAGON FIRE in glowing gold with realistic orange flames rising from them. $K" &
j H qfgt_crop.png 11 "The small letters DRAGON FIRE are cracked black rock with glowing red molten lava inside, sparks and embers around; the V glows red hot like iron; QUEST for GLORY stays polished gold. $K" &
j I qfgt_A.png 11 "Replace the cave behind the dragon by a night sky over the sea with a burning volcano island. Keep the red dragon and all the lettering exactly as they are." &
wait
echo TITLES
