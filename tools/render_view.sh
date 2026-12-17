#!/bin/bash
# Uso: tools/render_view.sh <modelos separados por vírgula> <vista> <saida.png> [extra args godot] 
cd "$(dirname "$0")/.."
models=$1; view=$2; out=$3; shift 3
tmp=$(mktemp -d)
export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
godot --headless --path . --import >/dev/null 2>&1
timeout 900 xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver vulkan \
  --write-movie $tmp/f.png --fixed-fps 30 --quit-after 4 res://lab/viewer.tscn -- --model=$models --view=$view "$@" > $tmp/log.txt 2>&1
if grep -qE "SCRIPT ERROR|^ERROR" $tmp/log.txt; then grep -E "SCRIPT ERROR|^ERROR|at:" $tmp/log.txt | head -8; fi
cp $tmp/f00000003.png "$out" && echo "ok $out"
rm -rf $tmp
