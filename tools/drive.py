"""Send commands to a running headless game and collect screenshots as one PNG sheet.

python drive.py "click 320 200" "wait 1000" "shot a" ...   -> dist/shots/a.png
"""
import os
import sys
import time

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT, LOG, SHOTS = (os.path.join(ROOT, *p) for p in
                      (("tests", "live.txt"), ("dist", "qfg5_2d.log"), ("dist", "shots")))
start = os.path.getsize(LOG)
tag = "sync%d" % int(time.time() * 1000)
with open(SCRIPT, "a", newline="\n") as f:
    f.write("\n".join(sys.argv[1:]) + "\n%s\n" % tag)
end = time.time() + 50
while time.time() < end:
    with open(LOG, "rb") as f:
        f.seek(start)
        new = f.read().decode("latin-1")
    if "> " + tag in new:
        break
    if "crash at" in new or "message box: [Bad" in new:
        sys.exit("GAME CRASHED"+"\n".join([""] + new.splitlines()[-6:]))
    time.sleep(0.1)
else:
    print("TIMED OUT")
print("\n".join(l for l in new.splitlines() if tag not in l and l != "unknown command" and not l.startswith("dump")))
for a in sys.argv[1:]:
    if a.startswith("shot "):
        p = os.path.join(SHOTS, a[5:])
        if "\nshot %s at frame" % a[5:] not in new:
            sys.exit("NO PICTURE %s: the game has ended or hangs" % a[5:])
        Image.open(p + ".bmp").save(p + ".png")
names = [a[5:] for a in sys.argv[1:] if a.startswith("shot ")]
if names:
    n = len(names)
    cols = min(n, 3)
    w = Image.open(os.path.join(SHOTS, names[0] + ".png")).width
    sheet = Image.new("RGB", (w * cols, 480 * ((n + cols - 1) // cols)))
    for i, k in enumerate(names):
        sheet.paste(Image.open(os.path.join(SHOTS, k + ".png")), (w * (i % cols), 480 * (i // cols)))
    sheet.save(os.path.join(SHOTS, "sheet.png"))
