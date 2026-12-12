# Omarchy wallpapers

## Butterfly

Butterfly is the second background in each dark variant. Its 4.6-second intro plays once when selected with intros enabled. A falling spark sends rings across the pool, the wings light up, and the last frame becomes the desktop. Omarchy pairs the PNG with the same filename stem in `backgrounds/intros/`. Keeping the MP4 there also keeps it out of the background list.

| Variant | Still | Intro |
| --- | --- | --- |
| Midnight Plum | [PNG](omarchy/mahoushoujo-midnight-plum/backgrounds/2-butterfly.png) | [MP4](omarchy/mahoushoujo-midnight-plum/backgrounds/intros/2-butterfly.mp4) |
| Starlit Indigo | [PNG](omarchy/mahoushoujo-starlit-indigo/backgrounds/2-butterfly.png) | [MP4](omarchy/mahoushoujo-starlit-indigo/backgrounds/intros/2-butterfly.mp4) |
| Neon Transformation | [PNG](omarchy/mahoushoujo-neon-transformation/backgrounds/2-butterfly.png) | [MP4](omarchy/mahoushoujo-neon-transformation/backgrounds/intros/2-butterfly.mp4) |

The [source illustration](artwork/butterfly/source.png) adapts a supplied portrait using built-in image generation and [this prompt](artwork/butterfly/prompt.txt). The [renderer](artwork/butterfly/render.cpp) animates the light, particles and water at 30 fps. The PNG uses the uncompressed final frame.

To rebuild all three pairs from the current Omarchy color files, run [`artwork/butterfly/render.sh`](artwork/butterfly/render.sh) with Bash, a C++17 compiler, ImageMagick 7 and FFmpeg with libx264. The regular theme build leaves the artwork in place.

## Moonrose

[Moonrose](artwork/moonrose/README.md) adapts a supplied portrait using built-in image generation. Each dark theme pairs a 1920×1200 illustration with a silent intro that plays once and settles on the still.

| Variant | Still | Intro |
| --- | --- | --- |
| Midnight Plum | [PNG](omarchy/mahoushoujo-midnight-plum/backgrounds/3-moonrose.png) | [MP4](omarchy/mahoushoujo-midnight-plum/backgrounds/intros/3-moonrose.mp4) |
| Starlit Indigo | [PNG](omarchy/mahoushoujo-starlit-indigo/backgrounds/3-moonrose.png) | [MP4](omarchy/mahoushoujo-starlit-indigo/backgrounds/intros/3-moonrose.mp4) |
| Neon Transformation | [PNG](omarchy/mahoushoujo-neon-transformation/backgrounds/3-moonrose.png) | [MP4](omarchy/mahoushoujo-neon-transformation/backgrounds/intros/3-moonrose.mp4) |

## Photographs

Two downloaded photographs per palette variant, selected visually for their colors and mood. Each image is at least 1920×1080, at its original resolution. Light-variant wallpapers keep their original colors; dark-variant wallpapers are gradient-mapped to their palette (see below).

These assets are preserved by `scripts/build.py`; editing `palettes.toml` does not recolor them. Sources are listed for attribution and provenance; Wallhaven hosting does not establish an open license, and these photographs are not covered by the repository’s MIT license.

| Variant | File | Resolution | Source |
| --- | --- | --- | --- |
| moon-prism | [1-snow-at-dawn.jpg](omarchy/mahoushoujo-moon-prism/backgrounds/1-snow-at-dawn.jpg) | 1920×1080 | [Wallhaven qdlyv5](https://wallhaven.cc/w/qdlyv5) |
| moon-prism | [2-pastel-clouds.jpg](omarchy/mahoushoujo-moon-prism/backgrounds/2-pastel-clouds.jpg) | 1920×1080 | [Wallhaven 5ym379](https://wallhaven.cc/w/5ym379) |
| sakura-morning | [1-blossoms-by-the-water.jpg](omarchy/mahoushoujo-sakura-morning/backgrounds/1-blossoms-by-the-water.jpg) | 1920×1200 | [Wallhaven 4gyqyd](https://wallhaven.cc/w/4gyqyd) |
| sakura-morning | [2-spring-garden.jpg](omarchy/mahoushoujo-sakura-morning/backgrounds/2-spring-garden.jpg) | 1920×1200 | [Wallhaven 4op1p7](https://wallhaven.cc/w/4op1p7) |
| lavender-dream | [1-lavender-haze.jpg](omarchy/mahoushoujo-lavender-dream/backgrounds/1-lavender-haze.jpg) | 1920×1080 | [Wallhaven dpdl1l](https://wallhaven.cc/w/dpdl1l) |
| lavender-dream | [2-lavender-fields.jpg](omarchy/mahoushoujo-lavender-dream/backgrounds/2-lavender-fields.jpg) | 3840×2400 | [Wallhaven vgeqmm](https://wallhaven.cc/w/vgeqmm) |
| midnight-plum | [1-fuji-at-dusk.jpg](omarchy/mahoushoujo-midnight-plum/backgrounds/1-fuji-at-dusk.jpg) | 1920×1080 | [Wallhaven eyoe5l](https://wallhaven.cc/w/eyoe5l) · [original source](https://www.flickr.com/photos/130700920@N08/26459574565) |
| midnight-plum | [2-violet-lake.jpg](omarchy/mahoushoujo-midnight-plum/backgrounds/2-violet-lake.jpg) | 1920×1080 | [Wallhaven mdpg5y](https://wallhaven.cc/w/mdpg5y) · [original source](https://www.flickr.com/people/heyitsbenrobinson) |
| starlit-indigo | [1-stars-above-the-pines.jpg](omarchy/mahoushoujo-starlit-indigo/backgrounds/1-stars-above-the-pines.jpg) | 2048×1356 | [Wallhaven 48qwlj](https://wallhaven.cc/w/48qwlj) |
| starlit-indigo | [2-forest-sky.jpg](omarchy/mahoushoujo-starlit-indigo/backgrounds/2-forest-sky.jpg) | 1920×1080 | [Wallhaven r71d7q](https://wallhaven.cc/w/r71d7q) |
| neon-transformation | [1-pink-lanterns.jpg](omarchy/mahoushoujo-neon-transformation/backgrounds/1-pink-lanterns.jpg) | 1920×1200 | [Wallhaven rqr2vj](https://wallhaven.cc/w/rqr2vj) |
| neon-transformation | [2-neon-passage.jpg](omarchy/mahoushoujo-neon-transformation/backgrounds/2-neon-passage.jpg) | 2880×1800 | [Wallhaven w8yxlr](https://wallhaven.cc/w/w8yxlr) |

## Dark-variant gradient maps

The midnight-plum, starlit-indigo and neon-transformation wallpapers were converted to grayscale, contrast-stretched (0.3% clip), and recolored with an ImageMagick `-clut` built from `palettes.toml`. Stops are weighted toward the darkest colors so the desktop stays dark (mean luminance 18–27%), and highlights end on an accent color, not the near-white foreground.

| Variant | Gradient stops (position → palette key) |
| --- | --- |
| midnight-plum | 0 `background` · .38 `black` · .62 `bright_black` · .82 `cyan` · 1 `bright_red` |
| starlit-indigo | 0 `background` · .38 `black` · .62 `bright_black` · .82 `magenta` · 1 `accent` |
| neon-transformation | 0 `background` · .36 `black` · .64 `cyan` · .86 `accent` · 1 `bright_cyan` |

These maps are baked into the JPEGs. The Neon Transformation wallpapers use the colors from [the original wallpaper release](https://github.com/atrnh/hyper-mahoushoujo/blob/9f6b156f8b0897120f76ac4ce4f8e07176eb5c21/palettes.toml). Editing `palettes.toml` does not re-run the map.

## Validation

All twelve backgrounds, including the gradient-mapped dark variants, passed the image checks in `omarchy agent look theme`; all six desktop previews were visually reviewed. Five variants passed without warnings. Moon Prism retains its existing palette contrast warnings for accent, dark_foreground, red, green, yellow, and blue against white; no palette values were changed for this wallpaper update.
