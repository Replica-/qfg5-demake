#!/bin/bash
# usage: quick.sh      starts a hidden game and enters the first room (shorter than silmaria.sh)
cd "$(dirname "$0")/.."
echo quit >> tests/live.txt; sleep 1
: > tests/live.txt
(dist/qfg5-2d.exe --headless tests/live.txt &)
sleep 3
timeout 25 python tools/drive.py "wait 800" "shot menu" "click ${X:-320} 250" "wait 1000" "shot class" "click ${Y:-480} 383" "wait 1000" "shot name" "click ${X:-320} 289" "wait 2500" "shot room"
