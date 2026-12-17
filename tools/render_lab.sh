#!/bin/bash
# Uso: tools/render_lab.sh <estilo a|b|c> <jogo|heroi> [largura altura]
set -e
cd "$(dirname "$0")/.."
st=$1; sh=$2; W=${3:-1280}; H=${4:-720}
out=shots/$st-$sh; rm -rf $out; mkdir -p $out
export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
timeout 1200 xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver vulkan \
  --resolution ${W}x${H} --write-movie $out/f.png --fixed-fps 30 --quit-after 8 \
  res://lab/style_lab.tscn -- --style=$st --shot=$sh > $out/log.txt 2>&1
grep -E "SCRIPT ERROR|^ERROR" $out/log.txt && exit 1
cp $out/f00000007.png shots/$st-$sh.png; echo "ok shots/$st-$sh.png"
