cd /e/Development/qfg5-demake
until grep -qE "READY|Error" build/klein/wa2.log; do sleep 2; done
D="Make this soft painted game character a little clearer, with a detailed face, hands and leather, still softly painted, no outlines. The trousers are olive green. Keep exactly the same man, pose, outline, slim build, proportions and colors: golden blond hair, tanned skin, clean shaven. Plain green background."
for l in 4 6; do [ $l = 4 ] && Y="His head is turned three quarters to our right." || Y="Seen from behind at an angle, almost no face."
 curl -s -m 3 http://127.0.0.1:8188/queue >/dev/null && MINE=0 || MINE=1
 timeout 240 python ~/.claude/skills/comfyui/comfy.py run --workflow C:/development/ComfyUI_windows_portable/workflows_api/klein_edit.json --out build/klein/hero --set 20.image=qfghead$l.png --set 5.text="$D $Y" --set 4.strength_model=0 --set 10.noise_seed=11 --set 14.filename_prefix=hd$l 2>&1 | tail -1
 [ $MINE = 1 ] && python ~/.claude/skills/comfyui/comfy.py stop | tail -1; done
echo HEADS; C:/development/fooocus/Fooocus_win64_2-5-0/python_embeded/python.exe -s build/klein/wb2.py > build/klein/wb2.log 2>&1; grep -E "Error|READY" build/klein/wb2.log
