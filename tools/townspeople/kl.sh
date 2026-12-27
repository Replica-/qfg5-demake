# kl.sh <out name> <input picture> <seed> <words>
cd /e/Development/qfg5-demake
python ~/.claude/skills/comfyui/comfy.py run --workflow C:/development/ComfyUI_windows_portable/workflows_api/klein_edit.json --out build/folk/rest --set 20.image=$2 --set "5.text=$4" --set 4.strength_model=0 --set 10.noise_seed=$3 --set 21.upscale_method=lanczos --set 14.filename_prefix=$1 | tail -1
