![mahoushoujo: terminal previews of all six variants, Midnight Plum, Starlit Indigo, Neon Transformation, Moon Prism, Sakura Morning, and Lavender Dream](screenshots/splash.png)

# mahoushoujo

A bright, energetic collection of light and dark themes inspired by magical girls ✨

All targets are generated from a single canonical palette file ([`palettes.toml`](palettes.toml)).

## Variants

Six variants are included: three light and three dark.

### Light

| variant | background | description |
| --- | --- | --- |
| `moon-prism` | `#ffffff` | The original light theme: pure white with airy pastel accents. |
| `sakura-morning` | `#fff4f8` | Warm pink paper background. The original colors, deepened so they're easier to read. |
| `lavender-dream` | `#f5f2ff` | Pale lavender background with a deep indigo foreground, leaning toward blue and violet. |

### Dark

| variant | background | description |
| --- | --- | --- |
| `midnight-plum` | `#241b2f` | Deep plum background. The light theme's saturated colors become the everyday colors, and its pastels become the bright ones. |
| `starlit-indigo` | `#1c1b3a` | Deep indigo background with the light theme's pastels kept as the everyday colors. |
| `neon-transformation` | `#141016` | Near-black background with saturated, glowing colors. |

## Supported tools

Replace `<variant>` below with any variant name from the tables above (for example, `starlit-indigo` or `sakura-morning`).

### Terminals

#### Ghostty
Copy the files in `ghostty/` into `~/.config/ghostty/themes/`, then add to `~/.config/ghostty/config`:

```ini
theme = mahoushoujo-starlit-indigo
```

Or switch automatically with your system appearance:

```ini
theme = light:mahoushoujo-sakura-morning,dark:mahoushoujo-starlit-indigo
```

#### Omarchy
Copy or symlink any variant directory from `omarchy/` into `~/.config/omarchy/themes/`:

```sh
cp -r omarchy/mahoushoujo-starlit-indigo ~/.config/omarchy/themes/
```

Then select it with `omarchy-theme-set mahoushoujo-starlit-indigo` or the Omarchy theme menu. Light variants declare `mode = "light"` in `colors.toml`.

#### Kitty
Include a theme from `kitty/` in `~/.config/kitty/kitty.conf`:

```conf
include /path/to/kitty/mahoushoujo-starlit-indigo.conf
```

#### WezTerm
Copy `wezterm/mahoushoujo-<variant>.toml` into `~/.config/wezterm/colors/`, then set in `~/.wezterm.lua`:

```lua
config.color_scheme = 'Mahou Shoujo Starlit Indigo'
-- or by alias:
-- config.color_scheme = 'mahoushoujo-starlit-indigo'
```

#### Alacritty
Import a theme from `alacritty/` in `~/.config/alacritty/alacritty.toml`:

```toml
[general]
import = ["/path/to/alacritty/mahoushoujo-starlit-indigo.toml"]
```

#### iTerm2
Open **Settings → Profiles → Colors → Color Presets… → Import…** and select `iterm2/mahoushoujo-<variant>.itermcolors`.

### Terminal ecosystem & standards

#### Base16
Tinted Theming Base16 YAML schemes live in `base16/mahoushoujo-<variant>.yaml` for use with `tinty` and other Base16 template builders.

#### fzf
Source a script from `fzf/` in your `~/.zshrc` or `~/.bashrc` (it appends to existing `FZF_DEFAULT_OPTS`):

```sh
source /path/to/fzf/mahoushoujo-starlit-indigo.sh
```

#### Starship
Copy the `[palettes.mahoushoujo-<variant>]` table from `starship/mahoushoujo-<variant>.toml` into `~/.config/starship.toml` and activate it at the top of the file:

```toml
palette = "mahoushoujo-starlit-indigo"
```

#### tmux
Load a theme from `tmux/` in `~/.tmux.conf` (styles colors only without overwriting your `status-left`/`status-right` layout):

```tmux
source-file /path/to/tmux/mahoushoujo-starlit-indigo.conf
```

#### Zellij
Copy `zellij/mahoushoujo-<variant>.kdl` into `~/.config/zellij/themes/` (requires Zellij 0.42+), then set in `~/.config/zellij/config.kdl`:

```kdl
theme "mahoushoujo-starlit-indigo"
```

## Development

All generated theme files come from [`palettes.toml`](palettes.toml) via a zero-dependency Python 3.11+ script. If you have [`just`](https://github.com/casey/just) installed:

```sh
# Regenerate all targets (and prune stale files) after editing palettes.toml
just build

# Verify generated files are in sync with palettes.toml
just check

# Run the validation test suite
just test

# Run build --check, tests, and any locally installed tool validators
just verify
```

Or invoke Python directly:

```sh
python3 scripts/build.py
python3 scripts/build.py --check
python3 -m unittest -v scripts/test_build.py
```
