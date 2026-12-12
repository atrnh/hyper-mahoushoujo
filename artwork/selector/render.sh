#!/usr/bin/env bash
# Rebuild the static Omarchy picker previews from the shipped themes.
set -euo pipefail
cd "$(dirname "$0")/../.."

render() {
  local theme=$1 key eq value
  local -A colors=()
  local -a wallpaper swatches=()
  while read -r key eq value; do
    if [[ $eq == = && $value =~ ^\"(#[[:xdigit:]]{6})\"$ ]]; then
      colors[$key]=${BASH_REMATCH[1]}
    fi
  done < "$theme/colors.toml"

  if grep -qx 'mode = "dark"' "$theme/colors.toml"; then
    wallpaper=("$theme/backgrounds/2-butterfly.png")
  else
    wallpaper=("$theme"/backgrounds/1-*.jpg)
  fi

  # Keep the strip in the quiet left half of Butterfly, clear of the picker crop.
  for key in foreground red yellow green blue magenta cyan accent; do
    swatches+=("xc:${colors[$key]}")
  done
  magick "${wallpaper[@]}" -resize '1536x864^' -gravity center -extent 1536x864 \
    \( -size 54x54 "${swatches[@]}" +append -bordercolor "${colors[background]}" -border 8 \) \
    -gravity west -geometry +188+0 -composite -strip -depth 8 "PNG24:$theme/preview.png"
}

for theme in omarchy/mahoushoujo-*; do
  render "$theme"
done
