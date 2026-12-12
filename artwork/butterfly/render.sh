#!/usr/bin/env bash
# Rebuild only the Butterfly artwork. The normal theme build preserves these assets.
set -euo pipefail
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

c++ -std=c++17 -Ofast -march=native artwork/butterfly/render.cpp -o "$tmp/render"
magick artwork/butterfly/source.png -resize '1776x1110!' -depth 8 "rgb:$tmp/source"

render() {
  local theme=$1 dir="omarchy/mahoushoujo-$1" key eq value
  shift
  local -A colors=()
  local -a stops=()
  while read -r key eq value; do
    if [[ $eq == = && $value =~ ^\"#([[:xdigit:]]{6})\"$ ]]; then
      colors[$key]=${BASH_REMATCH[1]}
    fi
  done < "$dir/colors.toml"
  while (( $# )); do
    stops+=("$1" "${colors[$2]}")
    shift 2
  done

  echo "Rendering Butterfly for $theme"
  "$tmp/render" "$tmp/still" "${stops[@]}" < "$tmp/source" |
    ffmpeg -y -loglevel error -f rawvideo -pixel_format rgb24 -video_size 1920x1200 -framerate 30 -i - \
      -an -vf 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p' \
      -c:v libx264 -preset fast -crf 13 -color_range tv -colorspace bt709 -color_primaries bt709 \
      -color_trc bt709 -movflags +faststart "$tmp/intro.mp4"
  magick -size 1920x1200 -depth 8 "rgb:$tmp/still" -strip -define png:compression-level=9 "PNG24:$tmp/still.png"
  mkdir -p "$dir/backgrounds/intros"
  mv "$tmp/intro.mp4" "$dir/backgrounds/intros/2-butterfly.mp4"
  mv "$tmp/still.png" "$dir/backgrounds/2-butterfly.png"
}

base=(0 darker_background 14 dark_background 27 background)
render midnight-plum "${base[@]}" 55 lighter_background 93 muted 144 magenta \
  193 bright_magenta 241 foreground 255 bright_foreground
render starlit-indigo "${base[@]}" 54 lighter_background 99 muted 145 magenta \
  182 bright_magenta 223 foreground 255 bright_foreground
# Neon's ANSI red, cyan and green slots hold hot pink, orchid and sky blue.
render neon-transformation 0 background 50 lighter_background 90 hyprland_active_border \
  132 red 168 cyan 195 accent 225 green 242 bright_green 255 foreground
