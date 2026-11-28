#!/usr/bin/env bash
# A 1280x720 thumbnail: one of your pictures with the title on top.
#   ./make-thumbnail.sh pictures/laptop.png "MAKE, NOT MOLT" out/thumbnail.jpg
# Keep the title short: it has to read at phone size.
set -euo pipefail
pic=$1; title=$2; out=${3:-out/thumbnail.jpg}
font=$(fc-match -f '%{file}' 'monospace:bold')
mkdir -p "$(dirname "$out")"
# the title goes in through a file, so quotes or colons in it can't change the ffmpeg command
mkdir -p build; printf '%s' "$title" > build/thumbnail-title.txt
ffmpeg -v error -y -i "$pic" -vf "scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,\
drawbox=x=0:y=0:w=iw:h=170:color=black@0.55:t=fill,\
drawtext=fontfile='$font':textfile=build/thumbnail-title.txt:expansion=none:fontsize=104:fontcolor=white:x=(w-tw)/2:y=36" -frames:v 1 -q:v 2 "$out"
echo "wrote $out"
