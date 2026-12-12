![mahoushoujo: terminal previews of all six variants, midnight plum, starlit indigo, neon transformation, moon prism, sakura morning, and lavender dream](screenshots/splash.png)

# mahoushoujo

a bright, energetic collection of light and dark themes inspired by magical girls ✨

all targets are generated from a single canonical palette file ([`palettes.toml`](palettes.toml)).

## variants

six variants are included: three light and three dark.

### light

| variant | background | description |
| --- | --- | --- |
| `moon-prism` | `#ffffff` | the original light theme: pure white with airy pastel accents. |
| `sakura-morning` | `#fff4f8` | warm pink paper background. the original colors, deepened so they're easier to read. |
| `lavender-dream` | `#f5f2ff` | pale lavender background with a deep indigo foreground, leaning toward blue and violet. |

### dark

| variant | background | description |
| --- | --- | --- |
| `midnight-plum` | `#241b2f` | deep plum background. the light theme's saturated colors become the everyday colors, and its pastels become the bright ones. |
| `starlit-indigo` | `#1c1b3a` | deep indigo background with the light theme's pastels kept as the everyday colors. |
| `neon-transformation` | `#110d20` | hot pink, electric blue and luminous orchid on a near-black violet background. |

## supported tools

replace `<variant>` below with any variant name from the tables above (for example, `starlit-indigo` or `sakura-morning`).

### terminals

#### ghostty
copy the files in `ghostty/` into `~/.config/ghostty/themes/`, then add to `~/.config/ghostty/config`:

```ini
theme = mahoushoujo-starlit-indigo
```

or switch automatically with your system appearance:

```ini
theme = light:mahoushoujo-sakura-morning,dark:mahoushoujo-starlit-indigo
```

#### omarchy
copy or symlink any variant directory from `omarchy/` into `~/.config/omarchy/themes/`:

```sh
cp -r omarchy/mahoushoujo-starlit-indigo ~/.config/omarchy/themes/
```

then select it with `omarchy-theme-set mahoushoujo-starlit-indigo` or the omarchy theme menu. light variants declare `mode = "light"` in `colors.toml`.

each variant includes a static `preview.png` for the omarchy theme selector. dark previews use the final butterfly still and light previews use the first photo. the strip shows foreground, red, yellow, green, blue, magenta, cyan, and accent on the theme’s background color. it only appears in the selector.

keep the generated `shell.*.toml` files alongside `colors.toml` when installing. menus, the clipboard, and the emoji picker use each variant’s selection colors. popups and tooltips have a lightly tinted background and share the menu’s pink-to-violet border. controls get separate hover, focus, pressed, and selected styles.

the lock screen uses an opaque password field to keep the prompt readable over any wallpaper. the active field uses the same gradient as the menus. a failed unlock uses the palette’s warning color (`yellow`) for the border and message. light variants deepen the message color for contrast.

the dark variants use a softer omarchy accent and a deeper shade for active window borders and notification timers. neon transformation uses lavender and violet for these roles alongside its hot pink terminal accent. edit `accent` and `border` under `[variants.<variant>.omarchy]` in `palettes.toml` to tune them independently of the other targets.

each variant includes two photographic wallpapers in its `backgrounds/` directory, selected to complement its colors in `palettes.toml`; the dark variants' wallpapers are gradient-mapped to their palette. all are at least 1920×1080. copying the theme includes the wallpapers, and the build script preserves them. see [wallpaper sources](omarchy-wallpapers.md) for image credits and provenance.

the three dark variants also include [butterfly](omarchy-wallpapers.md#butterfly) and [moonrose](artwork/moonrose/README.md), two 1920×1200 illustrations with one-time intros. keep the `backgrounds/intros/` folder when copying a theme. choose a wallpaper with `omarchy background` or cycle with `omarchy theme bg next`.

#### kitty
include a theme from `kitty/` in `~/.config/kitty/kitty.conf`:

```conf
include /path/to/kitty/mahoushoujo-starlit-indigo.conf
```

#### wezterm
copy `wezterm/mahoushoujo-<variant>.toml` into `~/.config/wezterm/colors/`, then set in `~/.wezterm.lua`:

```lua
config.color_scheme = 'Mahou Shoujo Starlit Indigo'
-- or by alias:
-- config.color_scheme = 'mahoushoujo-starlit-indigo'
```

#### alacritty
import a theme from `alacritty/` in `~/.config/alacritty/alacritty.toml`:

```toml
[general]
import = ["/path/to/alacritty/mahoushoujo-starlit-indigo.toml"]
```

#### iterm2
open **settings → profiles → colors → color presets… → import…** and select `iterm2/mahoushoujo-<variant>.itermcolors`.

### terminal ecosystem & standards

#### base16
tinted theming base16 yaml schemes live in `base16/mahoushoujo-<variant>.yaml` for use with `tinty` and other base16 template builders.

#### fzf
source a script from `fzf/` in your `~/.zshrc` or `~/.bashrc` (it appends to existing `FZF_DEFAULT_OPTS`):

```sh
source /path/to/fzf/mahoushoujo-starlit-indigo.sh
```

#### starship
copy the `[palettes.mahoushoujo-<variant>]` table from `starship/mahoushoujo-<variant>.toml` into `~/.config/starship.toml` and activate it at the top of the file:

```toml
palette = "mahoushoujo-starlit-indigo"
```

#### tmux
load a theme from `tmux/` in `~/.tmux.conf` (styles colors only without overwriting your `status-left`/`status-right` layout):

```tmux
source-file /path/to/tmux/mahoushoujo-starlit-indigo.conf
```

#### zellij
copy `zellij/mahoushoujo-<variant>.kdl` into `~/.config/zellij/themes/` (requires zellij 0.42+), then set in `~/.config/zellij/config.kdl`:

```kdl
theme "mahoushoujo-starlit-indigo"
```

## development

to refresh the omarchy selector previews after changing colors or wallpapers, run [`artwork/selector/render.sh`](artwork/selector/render.sh) after the theme build. it uses bash and imagemagick 7. the regular build preserves the previews.

all generated theme files come from [`palettes.toml`](palettes.toml) via a zero-dependency python 3.11+ script. if you have [`just`](https://github.com/casey/just) installed:

```sh
# regenerate all targets (and prune stale files) after editing palettes.toml
just build

# verify generated files are in sync with palettes.toml
just check

# run the validation test suite
just test

# run build --check, tests, and any locally installed tool validators
just verify
```

or invoke python directly:

```sh
python3 scripts/build.py
python3 scripts/build.py --check
python3 -m unittest -v scripts/test_build.py
```
