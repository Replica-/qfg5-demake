#!/bin/bash
# usage: silmaria.sh [420|320] [class]   320 = danger room; class: 0 fighter, 1 wizard, 2 thief
# Build must be done first. Starts a hidden game and plays from the menu to the Silmaria gardens.
cd "$(dirname "$0")/.."
echo quit >> tests/live.txt; sleep 1  # a test game left running would keep this one from starting
: > tests/live.txt
(dist/qfg5-2d.exe --headless tests/live.txt &)
sleep 4
D=(90 316 544)  # the three doorways
S='click 320 30'; W='wait 300'
python tools/drive.py "wait 3000" "click 320 250" "wait 4500" "click ${D[${2:-0}]} 250" "wait 2300" "shot class" "click 326 437" "wait 1000" "click 320 289" "wait 3500" "shot intro1" \
  "$S" "$W" "$S" "$W" "shot intro2" "$S" "$W" "$S" "$W" "$S" "$W" "$S" "$W" "$S" "$W" "$S" "$W" "$S" "$W" "$S" "$W" "$S" "$W" "$S" "$W" "$S" "$W" "$S" "$W" "$S" "$W" "$S" "$W" "$S" "$W" "$S" \
  "wait 800" "click ${1:-420} 289" "wait 5500" "shot arrive"
