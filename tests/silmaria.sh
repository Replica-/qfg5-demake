#!/bin/bash
# usage: silmaria.sh [420|320] [class]   320 = danger room; class: 0 fighter, 1-3 = clicks on the class arrow
# Build must be done first. Starts a hidden game and plays from the menu to the Silmaria gardens.
cd "$(dirname "$0")/.."
echo quit >> tests/live.txt; sleep 1  # a test game left running would keep this one from starting
: > tests/live.txt
(dist/qfg5-2d.exe --headless tests/live.txt &)
sleep 4
K=(); for i in $(seq 1 ${2:-0}); do K+=("click 213 302" "wait 300"); done; K+=("shot class")
S='click 320 30'; W='wait 300'
python tools/drive.py "wait 800" "click 320 250" "wait 1000" "${K[@]}" "click 480 383" "wait 1000" "click 320 289" "wait 3500" "shot intro1" \
  "$S" "$W" "$S" "$W" "shot intro2" "$S" "$W" "$S" "$W" "$S" "$W" "$S" "$W" "$S" "$W" "$S" "$W" "$S" "$W" "$S" "$W" "$S" "$W" "$S" \
  "wait 800" "click ${1:-420} 289" "wait 5500" "shot arrive"
