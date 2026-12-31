#!/bin/zsh
# Makes every picture of the tent again (Blender 5). About a quarter of an hour. To change the name on the tent, edit NAME in tent.py.
set -e
cd "${0:A:h}"
B=/Applications/Blender.app/Contents/MacOS/Blender
OUT=../../public/photos
q() { "$B" -b --factory-startup -P "$@" 2>&1 | grep -E "Error|Saved" || true }
mkdir -p screens
python3 club_screen.py
for g in golf cricket hockey soccer; do q screens.py -- $g 100 64; done
for m in night day; do for s in wide tall; do q tent.py -- outside $m $s 100 80 "$PWD/$OUT/tent-$m-$s.jpg"; done; done
for m in golf club cricket hockey soccer; do for s in tall wide; do q tent.py -- inside $m $s 100 72 "$PWD/$OUT/$m-$s.jpg"; done; done
# first frames for the films, see README
V=../../for-video; mkdir -p $V
for s in wide tall; do
  q tent.py -- outside flat $s 100 72 "$PWD/$V/3-start-flat-$s.jpg"
  cp $OUT/tent-day-$s.jpg $V/1-start-day-$s.jpg; cp $OUT/tent-night-$s.jpg $V/2-start-night-$s.jpg; cp $OUT/tent-day-$s.jpg $V/3-end-up-$s.jpg
done
echo ALL DONE
