"""rooms.py [-old] room[:entrance]..: starts a hidden game, goes through the rooms and clicks at the left and right edge of each.
-old turns the fixed screens off first (F9). Says what the log had to say of each room; pictures dist/shots/t<room>a|b|c.png"""
import os, re, subprocess, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
LOG = "dist/qfg5_2d.log"
A = sys.argv[1:]
def drive(c): return subprocess.run([sys.executable, "tools/drive.py", *c], capture_output=True, text=True).stdout
def start(): subprocess.run([r"C:\Program Files\Git\bin\bash.exe", "tests/silmaria.sh", "420", "0"], env=dict(os.environ, QFG5_TRACE="1"), capture_output=True)
def begin():
    start()
    if "-old" in A: drive(["key 120", "wait 200"])
begin()
for r, way in [map(int, (a + ":0").split(":")[:2]) for a in A if a[0].isdigit()]:
    n = os.path.getsize(LOG)
    c = ["room %d %d" % (r, way), "wait 2600", "shot t%da" % r]
    if not (581 <= r <= 599 or 601 <= r <= 634): c += ["click -100 390", "wait 3500", "shot t%db" % r, "click 740 390", "wait 4500", "shot t%dc" % r]
    o = drive(c)
    log = open(LOG, "rb").read()[n:].decode("latin1")
    print(r, "|".join(x for x in log.splitlines() if re.match(r"(screen \d|room picture|crash|called|message box:)", x)), "TIMEOUT" if "TIMED" in o else "", flush=True)
    if re.search("crash|message box:", log) or "TIMED" in o: begin()
open("tests/live.txt", "a").write("quit\n")
