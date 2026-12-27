cd /e/Development/qfg5-demake
j(){ # name image seed text
 timeout 1500 python ~/.claude/skills/comfyui/comfy.py run --workflow C:/development/ComfyUI_windows_portable/workflows_api/klein_edit.json --out build/title/klein --set 20.image=$2 --set 5.text="$4" --set 4.strength_model=0 --set 10.noise_seed=$3 --set 21.upscale_method=lanczos --set 14.filename_prefix=$1 2>&1 | tail -1; echo "DONE $1 $(date +%T)"; }
T='Keep the lettering exactly as it is: the words "QUEST for GLORY" over a large roman numeral V, and below them "DRAGON FIRE", same letter shapes, same places.'
j A qfgt_movie.png 11 "Repaint this picture as a 1990s adventure game gouache painting with visible brush strokes, crisp and clear. A red dragon in a dark cave. $T Golden letters lit by fire."
j B qfgt_movie.png 11 "Repaint this picture as a detailed fantasy painting: the red dragon breathes a stream of fire, and the letters of DRAGON FIRE are burning with bright orange flames. $T"
j C qfgt_menu.png 11 "Make the lettering crisp and beautifully painted: polished gold letters, the V of old weathered stone. The words DRAGON FIRE burn with realistic orange and yellow flames rising from each letter. $T Leave the painted sunset landscape unchanged."
j D qfgt_menu.png 11 "The words DRAGON FIRE become glowing molten lava with cracks, sparks and embers, the V glows red hot. $T Leave the painted sunset landscape unchanged."
j E qfgt_menu.png 11 "The black dragon at the left becomes a large red dragon flying and breathing a long stream of fire along the words DRAGON FIRE, setting them in flames. $T Same painted sunset landscape, gouache painting."
j F qfgt_movie.png 23 "Replace the cave by a night sky over a burning volcano island and the sea. The red dragon stays in front. The letters of DRAGON FIRE are made of flames. $T Gouache painting, 1990s adventure game art."
echo TITLES
