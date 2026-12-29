#!/bin/bash
set -eu
frames="${1:-frames}"
python3 viewer.py "$frames"
ffmpeg -v error -y -framerate 10 -i "$frames/%03d.png" -frames:v 72 -c:v libx264 -pix_fmt yuv420p -crf 16 -movflags +faststart "Yeti V4 360.mp4"
ffmpeg -v error -y -framerate 10 -i "$frames/%03d.png" -filter_complex 'scale=400:500:flags=lanczos,split[a][b];[a]palettegen=stats_mode=full[p];[b][p]paletteuse=dither=bayer:bayer_scale=3' -frames:v 72 -loop 0 "Yeti V4 360.gif"
