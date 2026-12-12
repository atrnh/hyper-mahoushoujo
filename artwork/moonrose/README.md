# Moonrose

Open [the local player](index.html) in a browser and choose **Play intro**. Switch palettes to replay, drag the timeline to inspect a frame, or choose **Portrait detail** or **Crescent close-up** to inspect the animation. The figure and moon share a vertical axis 73% of the way across the frame. The left side stays open.

## Petal Rewind

Seventeen rose petals drift in from the left and reassemble into the flower in her hand. A point of light traces the forehead crescent counterclockwise from the left tip to the right, starting one third of the way through the four-second intro and finishing at 2.9 seconds. The last petal lands at 3.6 seconds.

Each dark theme pairs `backgrounds/3-moonrose.png` with a same-named MP4 under `backgrounds/intros/`. Select the PNG in Omarchy's background picker with animations and background intros enabled. The [Omarchy manual](https://omarchy.org/manual/backgrounds/) describes when the intro plays. There is no loop.

The [renderer](render.mjs) reads each theme’s PNG and lighting colors from the repository. It outputs silent 1920×1200 H.264 video at 60 fps. The last six of 240 frames use the original still before encoding. Video color conversion and compression can cause small differences at handoff.

To regenerate the videos, use Node.js 20+ and FFmpeg with `libx264` and `zscale`. From the repository root, run `node artwork/moonrose/render.mjs` for all three themes, or append a variant such as `starlit-indigo` to render only that theme. The standard theme build leaves all PNGs and videos untouched.

## Composition

The master is centered and starless. After color mapping, shift the image 442 pixels to the right and fill the exposed strip with `darker_background`. The stars use the palette colors at levels 118 and 156 below. The pattern uses a fixed seed of 481, with fewer points near the borders and farther from the figure. Keep the moon and figure clear.

## Color mapping

The [source illustration](source.png) is 1586×992. The study scales it to 1920×1200 and maps rounded sRGB luma (0.2126 R + 0.7152 G + 0.0722 B) to these stops from the corresponding Omarchy `colors.toml`. Interpolate linearly between stops in sRGB and clamp at both ends.

| Luma | [Starlit Indigo](../../omarchy/mahoushoujo-starlit-indigo/backgrounds/3-moonrose.png) | [Midnight Plum](../../omarchy/mahoushoujo-midnight-plum/backgrounds/3-moonrose.png) | [Neon Transformation](../../omarchy/mahoushoujo-neon-transformation/backgrounds/3-moonrose.png) |
| --- | --- | --- | --- |
| 13 | `darker_background` | `darker_background` | `darker_background` |
| 22 | `dark_background` | `dark_background` | `dark_background` |
| 32 | `background` | `background` | `background` |
| 52 | `lighter_background` | `lighter_background` | `lighter_background` |
| 88 | `hyprland_active_border` | `muted` | `hyprland_active_border` |
| 118 | `magenta` | `accent` | `red` |
| 138 | `cursor` | `bright_red` | `bright_red` |
| 148 | `blue` | `bright_cyan` | `bright_cyan` |
| 156 | `bright_blue` | `bright_yellow` | `bright_green` |

Cap the artwork at 138 except for the forehead crescent (x 939–976, y 567–597, measured from the top left in the centered still). Multiply its luma by 1.25 and round to reach the last two stops. The master already contains the deeper midtones. It retains the thin finger highlights from the earlier rose study, with the palm and wrist fading into the sky color.

## Built-in image generation prompts

The initial composition used the supplied portrait. Each edit used the previous illustration as its reference.

### Final shadow pass

Perform a precise shadows and midtones adjustment on this existing illustration, keeping the same composition, framing and drawing intact. It is essential to preserve the current shape and placement of the hand holding the rose by its stem. Let this single hand dissolve into the near-black background. Remove ALL fill light and midtone shading from the palm, fingers, wrist and arm. They must be exactly as dark as the empty background. Preserve ONLY a few broken, tapered blue highlights along the very tops of the fingers holding the stem. These delicate highlights should be enough to suggest the grip in the darkness. Let the forearm and wrist disappear completely. No bright outlines tracing the hand. Keep the slender stem visible above and below the grip.

Darken the midtones throughout the whole piece while maintaining the original deep midnight-blue palette and bright accents. Keep those precious touches of rim light on the rose petals and bangs, the tiny luminous crescent, and the lower rim of the moon. Keep the inky crater detail on the moon and the negative space exactly as in the input. Preserve the centered subject for this source layer. Keep both sides completely empty near-black as in the original, no stars, no text, no new objects or details. Do not change the pose or add a bow.

### Earlier rose study

Edit the supplied landscape illustration directly. This is a precise correction to the lower center of the image plus removing the stars. Keep the exact same 16:10 wide frame, moon crop, pose, overall scale, huge empty margins, cel-painted midnight-blue palette, delicate hair shapes, crescent mark, and shadowed face. Do not zoom in. Preserve the existing picture as much as possible.

1. The magical girl is HOLDING THE ROSE BY ITS STEM. Make that gesture beautifully clear. Keep a single detailed, neatly furled blue rose exactly in front of her lips. Draw a slender continuous, gently sloping blue stem from the underside of the bloom all the way down past her hand. Show a good length of exposed stem between flower and fingers. One elegant, anatomically correct hand rises diagonally from the lower right of the image toward the middle of her chest to delicately hold this stem between thumb and bent index finger. The three other fingers curl naturally together below in a relaxed stagger. Show the stem emerging again below the fingers. It should clearly look like she is actually holding a long-stemmed flower. Minimal cel-shaded, cleanly drawn blue moonlight along the top edges of the fingers, knuckles and wrist, deep shadow in the palm and forearm, just enough definition to read at a glance. The rose is brighter than the hand. No other hand. No jewelry on hands, no floating petals, no leaves or ribbons.
2. Erase ALL dots, glitter, stars, flares, and sparkles everywhere including on the hair, sky and bodice. The sky should be solid, uninterrupted and starless. Her entire dress from the neck and shoulders down should be a completely featureless, unlit, opaque dark silhouette, identical in color to the near-black background. Only the stem, hand and long hair are visible against it. No neckline decoration, chest detail, or fabric highlights.
3. Keep all the quiet space and the cropped painterly moon exactly as in the source. Pay particular attention to beautiful, economical, hand-inked anime linework with clean cel shadows. No text.

### Initial composition

Adapt the attached portrait illustration into a very wide 16:10 landscape desktop wallpaper. Image 1 is the source illustration. Preserve the emotional restraint, midnight-blue-on-ink tonality and unmistakable composition of the supplied artwork, faithfully redrawing the details at high resolution like a beautiful lost hand-painted 90s magical girl anime cel. Keep the image extraordinarily dark, elegant, lyrical and spare.

Outpaint to either side with extremely deep uniform midnight indigo (#0f0f20). A narrow vertical composition runs down the EXACT CENTER of the wide canvas. The left 33% and the right 33% are each completely empty dark solid negative space, no texture, no gradients, no glow there. The center contains, from top to bottom:
• A deep, dim periwinkle blue full moon with painterly, inky watercolor craters, cropped by the TOP edge so only its lower two thirds show, slightly luminous at the bottom rim. Diameter about 20% of canvas width. Its bottom is at 20% of canvas height.
• A deliberate quiet gap of empty sky with just a couple of tiny star glints.
• Starting 37% down the canvas, the small front-facing shadowed magical girl from the reference, centered below the moon. Twin hair buns, delicate fine tapered long twin tails falling like ink ribbons toward the bottom corners of her silhouette. The entire figure including hair occupies just the middle 28% of canvas width. The shoulders and hair run off the bottom edge. Her face is swallowed in deepest shadow, suggestion of closed eyelashes and a single tiny glint on her nose, a very small brilliant upturned cyan crescent on her forehead. A single exquisitely drawn open blue rose immediately in front of her lips. Her dress and shoulders dissolve into the same midnight as the sky. Very selective, sharp shards of blue cel painted rim light across the bangs, hair and rose petals, fine hand-inked strands. A dusting of fine irregular sparkling flecks on the silhouette and a few pinprick four pointed stars close around her. Keep the eyes in darkness. The tiny crescent is the brightest mark.
Use only a very narrow range of Starlit Indigo hues: near-black #0f0f20, #1c1b3a, #2e2c5c, shaded blue violet with touches of #8995be, sparse periwinkle highlights #abc8ff and a single ice blue #93e0ff glint. No white, no warm tones. No scenery, horizon, clouds, star field across the sides, light beams, typography, graphics, borders, text, watermarks or UI. Pure edge-to-edge illustration. Keep the dark spaces truly empty.
