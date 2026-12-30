#!/bin/sh
# Turns the renders into the site's pictures: sh art/pictures.sh <folder with the renders>
# Needs FFmpeg. The renders come from art/scene.py, see README.md.
set -e
R=$1; O="$(dirname "$0")/../src/assets"
webp() { ffmpeg -v error -y -i "$1" ${4:+-vf "$4"} -c:v libwebp -quality "$3" -compression_level 6 "$2"; }
webp "$R/hall.png" "$O/hall.webp" 82
webp "$R/hall.png" "$O/hall-1600.webp" 82 scale=1600:-2
webp "$R/hall.png" "$O/hall-dark.webp" 80 "scale=960:-2,gblur=sigma=9,colorlevels=romax=.42:gomax=.42:bomax=.42"
for k in farpane nuprint ocb; do
  webp "$R/hover-$k.png" "$O/hover-$k.webp" 80
  webp "$(dirname "$0")/windows/$k.png" "$O/window-$k.webp" 90 # The app itself
done
# The 72 views of a weapon, 12 to a sheet, and the one it comes to rest on.
for k in farpane nuprint ocb; do
  webp "$R/spin/$k-05.png" "$O/$k.webp" 80
  ffmpeg -v error -y -i "$R/spin/$k-%02d.png" -vf tile=4x3 -c:v libwebp -quality 80 -compression_level 6 -f image2 -start_number 0 "$O/$k-%d.webp" &
done
wait
