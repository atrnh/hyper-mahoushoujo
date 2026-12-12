#!/usr/bin/env python3
"""Generate theme files for all supported tools from palettes.toml.

Uses only the Python 3.11+ standard library (zero external dependencies).
Run with `--check` to verify that committed theme files match `palettes.toml`.
"""

from __future__ import annotations

import argparse
import json
import plistlib
import re
import shutil
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PALETTES_PATH = ROOT / "palettes.toml"

TARGET_DIRS = [
    "alacritty",
    "base16",
    "fzf",
    "ghostty",
    "iterm2",
    "kitty",
    "omarchy",
    "starship",
    "tmux",
    "wezterm",
    "zellij",
]

ANSI_KEYS = [
    "black",
    "red",
    "green",
    "yellow",
    "blue",
    "magenta",
    "cyan",
    "white",
    "bright_black",
    "bright_red",
    "bright_green",
    "bright_yellow",
    "bright_blue",
    "bright_magenta",
    "bright_cyan",
    "bright_white",
]

HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    value = hex_color.lstrip("#")
    return int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16)


def rgb_to_hex(r: int, g: int, b: int) -> str:
    return f"#{max(0, min(255, r)):02x}{max(0, min(255, g)):02x}{max(0, min(255, b)):02x}"


def mix(start: str, end: str, amount: float) -> str:
    """Linearly interpolate two hex colors (amount=0 -> start, amount=1 -> end)."""
    r1, g1, b1 = hex_to_rgb(start)
    r2, g2, b2 = hex_to_rgb(end)
    r = round(r1 * (1.0 - amount) + r2 * amount)
    g = round(g1 * (1.0 - amount) + g2 * amount)
    b = round(b1 * (1.0 - amount) + b2 * amount)
    return rgb_to_hex(r, g, b)


def rgb_triplet(hex_color: str) -> str:
    r, g, b = hex_to_rgb(hex_color)
    return f"{r} {g} {b}"


def relative_luminance(hex_color: str) -> float:
    def channel(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = hex_to_rgb(hex_color)
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast_ratio(c1: str, c2: str) -> float:
    l1 = relative_luminance(c1)
    l2 = relative_luminance(c2)
    lighter, darker = (l1, l2) if l1 >= l2 else (l2, l1)
    return (lighter + 0.05) / (darker + 0.05)


def pick_readable_fg(bg: str, dark_candidate: str, light_candidate: str) -> str:
    """Choose whichever foreground candidate has higher WCAG contrast on `bg`."""
    if contrast_ratio(bg, dark_candidate) >= contrast_ratio(bg, light_candidate):
        return dark_candidate
    return light_candidate


def validate_palette_data(data: dict) -> None:
    if "meta" not in data or "variants" not in data:
        raise ValueError("palettes.toml must contain [meta] and [variants]")

    required_top = [
        "name",
        "mode",
        "description",
        "foreground",
        "background",
        "cursor",
        "cursor_text",
        "selection_background",
        "selection_foreground",
        "accent",
    ]

    for vid, v in data["variants"].items():
        for field in required_top:
            if field not in v:
                raise ValueError(f"Variant '{vid}' missing required field '{field}'")
        if v["mode"] not in {"light", "dark"}:
            raise ValueError(f"Variant '{vid}' mode must be 'light' or 'dark'")
        for color_field in [
            "foreground",
            "background",
            "cursor",
            "cursor_text",
            "selection_background",
            "selection_foreground",
            "accent",
        ]:
            if not HEX_RE.match(v[color_field]):
                raise ValueError(
                    f"Variant '{vid}' field '{color_field}' is not a valid #rrggbb hex color: {v[color_field]}"
                )
        if "omarchy" in v:
            for key in ("accent", "border"):
                value = v["omarchy"].get(key)
                if not isinstance(value, str) or not HEX_RE.fullmatch(value):
                    raise ValueError(f"Variant '{vid}' needs a valid #rrggbb color for omarchy.{key}")
        colors = v.get("colors", {})
        for key in ANSI_KEYS:
            if key not in colors:
                raise ValueError(f"Variant '{vid}' missing color '{key}'")
            if not HEX_RE.match(colors[key]):
                raise ValueError(
                    f"Variant '{vid}' color '{key}' is not a valid #rrggbb hex color: {colors[key]}"
                )


def derived_surface_colors(v: dict) -> dict[str, str]:
    """Compute harmonious surface shades for UI/desktop targets."""
    bg = v["background"]
    sel = v["selection_background"]
    fg = v["foreground"]
    c = v["colors"]

    if v["mode"] == "light":
        # Tint darker surfaces toward the palette's selection tint instead of muddy black.
        surface = mix(bg, sel, 0.45)
        dark_bg = surface
        darker_bg = mix(bg, sel, 0.85)
        lighter_bg = sel
        orange = c["bright_yellow"]
        brown = mix(orange, fg, 0.45)
    else:
        surface = c["black"]
        dark_bg = mix(bg, "#000000", 0.25)
        darker_bg = mix(bg, "#000000", 0.45)
        lighter_bg = surface
        orange = c["yellow"]
        brown = mix(orange, bg, 0.50)

    return {
        "surface": surface,
        "dark_background": dark_bg,
        "darker_background": darker_bg,
        "lighter_background": lighter_bg,
        "muted": c["bright_black"],
        "orange": orange,
        "brown": brown,
    }


def render_ghostty(meta: dict, vid: str, v: dict) -> str:
    c = v["colors"]
    lines = [
        f"# {v['name']} for Ghostty",
        f"# {v['description']}",
        f"# Generated from palettes.toml ({meta['url']})",
        "",
        f"background = {v['background']}",
        f"foreground = {v['foreground']}",
        f"cursor-color = {v['cursor']}",
        f"cursor-text = {v['cursor_text']}",
        f"selection-background = {v['selection_background']}",
        f"selection-foreground = {v['selection_foreground']}",
        "",
    ]
    for idx, key in enumerate(ANSI_KEYS):
        lines.append(f"palette = {idx}={c[key]}")
    return "\n".join(lines) + "\n"


def render_omarchy(meta: dict, vid: str, v: dict) -> str:
    c = v["colors"]
    s = derived_surface_colors(v)
    ui = v.get("omarchy")
    lines = [
        f"# {v['name']} for Omarchy",
        f"# {v['description']}",
        f"# Generated from palettes.toml ({meta['url']})",
        "",
        f'mode = "{v["mode"]}"',
        "",
        f'accent = "{ui["accent"] if ui else v["accent"]}"',
    ]
    if ui:
        lines.append(f'hyprland_active_border = "{ui["border"]}"')
    lines += [
        f'selection = "{v["selection_background"]}"',
        f'selection_background = "{v["selection_background"]}"',
        f'selection_foreground = "{v["selection_foreground"]}"',
        f'cursor = "{v["cursor"]}"',
        f'muted = "{s["muted"]}"',
        "",
        f'background = "{v["background"]}"',
        f'dark_background = "{s["dark_background"]}"',
        f'darker_background = "{s["darker_background"]}"',
        f'lighter_background = "{s["lighter_background"]}"',
        "",
        f'foreground = "{v["foreground"]}"',
        f'dark_foreground = "{c["bright_black"]}"',
        f'light_foreground = "{c["white"]}"',
        f'bright_foreground = "{c["bright_white"]}"',
        "",
        f'red = "{c["red"]}"',
        f'yellow = "{c["yellow"]}"',
        f'orange = "{s["orange"]}"',
        f'green = "{c["green"]}"',
        f'cyan = "{c["cyan"]}"',
        f'blue = "{c["blue"]}"',
        f'magenta = "{c["magenta"]}"',
        f'brown = "{s["brown"]}"',
        "",
        f'bright_red = "{c["bright_red"]}"',
        f'bright_yellow = "{c["bright_yellow"]}"',
        f'bright_green = "{c["bright_green"]}"',
        f'bright_cyan = "{c["bright_cyan"]}"',
        f'bright_blue = "{c["bright_blue"]}"',
        f'bright_magenta = "{c["bright_magenta"]}"',
    ]
    return "\n".join(lines) + "\n"


def render_omarchy_shell(v: dict) -> dict[str, str]:
    """Omarchy replaces entire shell sections, so include each section's defaults."""
    bg, fg = v["background"], v["foreground"]
    selection = v["selection_background"]
    raised = mix(bg, selection, 0.23)
    ui = v.get("omarchy")
    border = ui["border"] if ui else v["accent"]
    colors = v["colors"]
    pink, violet = colors["bright_red"], colors["bright_magenta"]
    dark = v["mode"] == "dark"
    focus, hover = (pink, violet) if dark else (violet, pink)
    focus_edge = mix(border, focus, 0.54)
    hover_edge = mix(border, hover, 0.62)
    start, end = (focus_edge, hover_edge) if dark else (hover_edge, focus_edge)
    gradient = f"{start} {end} 32deg"

    def readable_tint(color: str, fill_alpha: float = 0.0, *other_fills: str) -> str:
        # Some controls use the tint for both the label and its translucent fill.
        for step in range(21):
            ink = mix(color, fg, step / 20)
            fills = (mix(raised, ink, fill_alpha), *other_fills)
            if all(contrast_ratio(ink, fill) >= 4.6 for fill in fills):
                return ink
        return fg

    # A selected button keeps its label color while pressed.
    pressed_alpha = 0.31
    pressed = mix(raised, hover, pressed_alpha)
    hover_alpha, selected_alpha = 0.14, 0.25
    warning = colors["yellow"]
    menu = {
        "background": bg,
        "background-alpha": 1.0,
        "text": fg,
        "border": gradient,
        "border-alpha": 1.0,
        "scrim": bg,
        "scrim-alpha": 0.19,
        "selected-background": selection,
        "selected-background-alpha": 1.0,
        "selected-text": v["selection_foreground"],
        "selected-border": mix(selection, focus_edge, 0.8),
        "selected-border-alpha": 1.0,
        "selected-border-width": 1,
    }
    popup = {
        "background": raised,
        "background-alpha": 1.0,
        "text": fg,
        "border": gradient,
        "border-alpha": 1.0,
    }
    sections = {
        "menu": menu,
        "launcher": menu,
        "popups": popup,
        "tooltip": popup,
        "controls": {
            "normal-color": fg,
            "normal-fill-alpha": 0.04,
            "normal-border": focus_edge,
            "normal-border-width": 1,
            "normal-border-alpha": 0.53,
            "hover-cursor-color": readable_tint(hover, hover_alpha),
            "hover-cursor-fill-alpha": hover_alpha,
            "hover-cursor-border": hover_edge,
            "hover-cursor-border-width": 1,
            "hover-cursor-border-alpha": 1.0,
            "focus-color": focus,
            "focus-fill-alpha": 0.12,
            "focus-border": focus,
            "focus-border-width": 2,
            "focus-border-alpha": 1.0,
            "selected-color": readable_tint(focus, selected_alpha, pressed),
            "selected-fill-alpha": selected_alpha,
            "selected-border": focus_edge,
            "selected-border-width": 1,
            "selected-border-alpha": 0.53,
            "pressed-color": hover,
            "pressed-fill-alpha": pressed_alpha,
            "selection-color": focus,
            "selection-fill-alpha": 0.25,
        },
        "lock": {
            **popup,
            "border": focus_edge,
            "border-active": gradient,
            "border-error": warning,
            "placeholder": mix(fg, raised, 0.24),
            "text-error": readable_tint(warning),
            "selection": selection,
            "selection-alpha": 1.0,
        },
    }
    if ui:
        sections["hyprland"] = {
            "active-border": border,
            "active-border-foreground": fg,
        }
        sections["notifications"] = {
            "background": bg,
            "background-alpha": 1.0,
            "text": fg,
            "border": "hyprland.active-border",
            "border-alpha": 1.0,
            "countdown": border,
        }
        sections["image-picker"] = {
            "text": fg,
            "selected-border": border,
            "selected-border-alpha": 1.0,
            "unselected-border": fg,
            "unselected-border-alpha": 0.28,
        }

    # JSON strings and numbers are also valid TOML scalar literals.
    return {
        f"shell.{name}.toml": f"[{name}]\n" + "".join(
            f"{key} = {json.dumps(value)}\n" for key, value in fields.items()
        )
        for name, fields in sections.items()
    }


def render_kitty(meta: dict, vid: str, v: dict) -> str:
    c = v["colors"]
    s = derived_surface_colors(v)
    active_tab_fg = pick_readable_fg(v["accent"], v["foreground"], v["background"])
    lines = [
        "# vim:ft=kitty",
        "",
        f"## name:     {v['name']}",
        f"## author:   {meta['author']}",
        f"## license:  {meta['license']}",
        f"## upstream: {meta['url']}",
        f"## blurb:    {v['description']}",
        "",
        "# Basic colors",
        f"foreground              {v['foreground']}",
        f"background              {v['background']}",
        f"selection_foreground    {v['selection_foreground']}",
        f"selection_background    {v['selection_background']}",
        "",
        "# Cursor colors",
        f"cursor                  {v['cursor']}",
        f"cursor_text_color       {v['cursor_text']}",
        "",
        "# URL underline color when hovering with mouse",
        f"url_color               {v['accent']}",
        "",
        "# Window border colors",
        f"active_border_color     {v['accent']}",
        f"inactive_border_color   {s['muted']}",
        f"bell_border_color       {c['yellow']}",
        "",
        "# Tab bar colors",
        f"active_tab_foreground   {active_tab_fg}",
        f"active_tab_background   {v['accent']}",
        f"inactive_tab_foreground {v['foreground']}",
        f"inactive_tab_background {s['surface']}",
        f"tab_bar_background      {s['darker_background']}",
        "",
        "# The 16 terminal colors",
    ]
    for idx, key in enumerate(ANSI_KEYS):
        lines.append(f"color{idx:<2}                 {c[key]}")
    return "\n".join(lines) + "\n"


def render_wezterm(meta: dict, vid: str, v: dict) -> str:
    c = v["colors"]
    slug = f"{meta['slug']}-{vid}"
    ansi = [c[k] for k in ANSI_KEYS[:8]]
    brights = [c[k] for k in ANSI_KEYS[8:]]

    def fmt_list(items: list[str]) -> str:
        inner = ",\n".join(f'  "{item}"' for item in items)
        return f"[\n{inner},\n]"

    lines = [
        f"# {v['name']} for WezTerm",
        f"# {v['description']}",
        f"# Generated from palettes.toml ({meta['url']})",
        "",
        "[metadata]",
        f'name = "{v["name"]}"',
        f'author = "{meta["author"]}"',
        f'origin_url = "{meta["url"]}"',
        f'aliases = ["{slug}"]',
        "",
        "[colors]",
        f'foreground = "{v["foreground"]}"',
        f'background = "{v["background"]}"',
        f'cursor_bg = "{v["cursor"]}"',
        f'cursor_border = "{v["cursor"]}"',
        f'cursor_fg = "{v["cursor_text"]}"',
        f'selection_bg = "{v["selection_background"]}"',
        f'selection_fg = "{v["selection_foreground"]}"',
        f'split = "{c["bright_black"]}"',
        f'compose_cursor = "{v["accent"]}"',
        "",
        f"ansi = {fmt_list(ansi)}",
        "",
        f"brights = {fmt_list(brights)}",
    ]
    return "\n".join(lines) + "\n"


def render_alacritty(meta: dict, vid: str, v: dict) -> str:
    c = v["colors"]
    lines = [
        f"# {v['name']} for Alacritty",
        f"# {v['description']}",
        f"# Generated from palettes.toml ({meta['url']})",
        "",
        "[colors.primary]",
        f'background = "{v["background"]}"',
        f'foreground = "{v["foreground"]}"',
        "",
        "[colors.cursor]",
        f'text = "{v["cursor_text"]}"',
        f'cursor = "{v["cursor"]}"',
        "",
        "[colors.selection]",
        f'text = "{v["selection_foreground"]}"',
        f'background = "{v["selection_background"]}"',
        "",
        "[colors.normal]",
        f'black = "{c["black"]}"',
        f'red = "{c["red"]}"',
        f'green = "{c["green"]}"',
        f'yellow = "{c["yellow"]}"',
        f'blue = "{c["blue"]}"',
        f'magenta = "{c["magenta"]}"',
        f'cyan = "{c["cyan"]}"',
        f'white = "{c["white"]}"',
        "",
        "[colors.bright]",
        f'black = "{c["bright_black"]}"',
        f'red = "{c["bright_red"]}"',
        f'green = "{c["bright_green"]}"',
        f'yellow = "{c["bright_yellow"]}"',
        f'blue = "{c["bright_blue"]}"',
        f'magenta = "{c["bright_magenta"]}"',
        f'cyan = "{c["bright_cyan"]}"',
        f'white = "{c["bright_white"]}"',
    ]
    return "\n".join(lines) + "\n"


def render_iterm2(meta: dict, vid: str, v: dict) -> bytes:
    c = v["colors"]

    def color_dict(hex_color: str) -> dict:
        r, g, b = hex_to_rgb(hex_color)
        return {
            "Alpha Component": 1.0,
            "Blue Component": round(b / 255.0, 6),
            "Color Space": "sRGB",
            "Green Component": round(g / 255.0, 6),
            "Red Component": round(r / 255.0, 6),
        }

    plist: dict[str, dict] = {}
    for idx, key in enumerate(ANSI_KEYS):
        plist[f"Ansi {idx} Color"] = color_dict(c[key])

    plist["Background Color"] = color_dict(v["background"])
    plist["Bold Color"] = color_dict(c["bright_white"])
    plist["Cursor Color"] = color_dict(v["cursor"])
    plist["Cursor Text Color"] = color_dict(v["cursor_text"])
    plist["Foreground Color"] = color_dict(v["foreground"])
    plist["Link Color"] = color_dict(v["accent"])
    plist["Selected Text Color"] = color_dict(v["selection_foreground"])
    plist["Selection Color"] = color_dict(v["selection_background"])

    return plistlib.dumps(plist, fmt=plistlib.FMT_XML, sort_keys=True)


def render_base16(meta: dict, vid: str, v: dict) -> str:
    c = v["colors"]
    s = derived_surface_colors(v)
    bg = v["background"]
    fg = v["foreground"]

    # Base16 v0.11 slots:
    # base00: default background
    # base01: lighter background (status bars, line numbers)
    # base02: selection background
    # base03: comments, invisibles
    # base04: dark foreground (status bars)
    # base05: default foreground
    # base06: light foreground
    # base07: lightest background / highlight foreground
    # base08..base0F: red, orange, yellow, green, cyan, blue, magenta, accent/deprecated
    base01 = s["surface"] if v["mode"] == "light" else mix(bg, v["selection_background"], 0.5)

    palette = {
        "base00": bg,
        "base01": base01,
        "base02": v["selection_background"],
        "base03": c["bright_black"],
        "base04": c["white"],
        "base05": fg,
        "base06": mix(fg, c["bright_white"], 0.5),
        "base07": c["bright_white"],
        "base08": c["red"],
        "base09": s["orange"],
        "base0A": c["yellow"],
        "base0B": c["green"],
        "base0C": c["cyan"],
        "base0D": c["blue"],
        "base0E": c["magenta"],
        "base0F": c["bright_cyan"],
    }

    lines = [
        f"# {v['name']} (Base16)",
        f"# {v['description']}",
        f"# Generated from palettes.toml ({meta['url']})",
        'system: "base16"',
        f'name: "{v["name"]}"',
        f'author: "{meta["author"]}"',
        f'variant: "{v["mode"]}"',
        "palette:",
    ]
    for slot, color in palette.items():
        lines.append(f'  {slot}: "{color}"')
    return "\n".join(lines) + "\n"


def render_fzf(meta: dict, vid: str, v: dict) -> str:
    c = v["colors"]
    s = derived_surface_colors(v)
    hl = c["bright_red"] if v["mode"] == "light" else c["red"]
    lines = [
        f"# {v['name']} for fzf",
        f"# {v['description']}",
        f"# Generated from palettes.toml ({meta['url']})",
        "# Source this file from your ~/.zshrc or ~/.bashrc.",
        "",
        'export FZF_DEFAULT_OPTS="${FZF_DEFAULT_OPTS:+$FZF_DEFAULT_OPTS }\\',
        f"--color=bg:{v['background']},bg+:{v['selection_background']},fg:{v['foreground']},fg+:{v['selection_foreground']} \\",
        f"--color=hl:{hl},hl+:{v['accent']},header:{c['magenta']},info:{c['blue']} \\",
        f"--color=pointer:{v['accent']},marker:{c['green']},prompt:{c['magenta']},spinner:{c['cyan']} \\",
        f'--color=border:{s["muted"]},label:{v["foreground"]}"',
    ]
    return "\n".join(lines) + "\n"


def render_starship(meta: dict, vid: str, v: dict) -> str:
    c = v["colors"]
    s = derived_surface_colors(v)
    palette_name = f"{meta['slug']}-{vid}"
    lines = [
        f"# {v['name']} palette for Starship",
        f"# {v['description']}",
        f"# Generated from palettes.toml ({meta['url']})",
        "#",
        f'# Add `palette = "{palette_name}"` at the top of ~/.config/starship.toml',
        "# and paste the table below into it.",
        "",
        f"[palettes.{palette_name}]",
        f'background = "{v["background"]}"',
        f'surface = "{s["surface"]}"',
        f'selection = "{v["selection_background"]}"',
        f'muted = "{s["muted"]}"',
        f'foreground = "{v["foreground"]}"',
        f'accent = "{v["accent"]}"',
        f'cursor = "{v["cursor"]}"',
        "",
    ]
    for key in ANSI_KEYS:
        lines.append(f'{key} = "{c[key]}"')
    return "\n".join(lines) + "\n"


def render_tmux(meta: dict, vid: str, v: dict) -> str:
    c = v["colors"]
    s = derived_surface_colors(v)
    active_fg = pick_readable_fg(v["accent"], v["foreground"], v["background"])
    bell_fg = pick_readable_fg(c["yellow"], v["foreground"], v["background"])
    lines = [
        f"# {v['name']} for tmux",
        f"# {v['description']}",
        f"# Generated from palettes.toml ({meta['url']})",
        "# Load from ~/.tmux.conf with:",
        f"#   source-file /path/to/tmux/{meta['slug']}-{vid}.conf",
        "",
        "# Status bar",
        f'set -g status-style "bg={s["surface"]},fg={v["foreground"]}"',
        f'set -g window-status-style "bg={s["surface"]},fg={s["muted"]}"',
        f'set -g window-status-current-style "bg={v["accent"]},fg={active_fg},bold"',
        f'set -g window-status-activity-style "bg={s["surface"]},fg={c["magenta"]}"',
        f'set -g window-status-bell-style "bg={c["yellow"]},fg={bell_fg},bold"',
        "",
        "# Pane borders",
        f'set -g pane-border-style "fg={s["muted"]}"',
        f'set -g pane-active-border-style "fg={v["accent"]}"',
        f'set -g display-panes-colour "{s["muted"]}"',
        f'set -g display-panes-active-colour "{v["accent"]}"',
        "",
        "# Messages and copy mode",
        f'set -g message-style "bg={v["selection_background"]},fg={v["selection_foreground"]}"',
        f'set -g message-command-style "bg={s["surface"]},fg={v["accent"]}"',
        f'set -g mode-style "bg={v["selection_background"]},fg={v["selection_foreground"]}"',
        "",
        "# Clock",
        f'set -g clock-mode-colour "{v["accent"]}"',
    ]
    return "\n".join(lines) + "\n"


def render_zellij(meta: dict, vid: str, v: dict) -> str:
    c = v["colors"]
    s = derived_surface_colors(v)
    theme_name = f"{meta['slug']}-{vid}"

    panel_bg = s["surface"]
    selected_bg = v["selection_background"]
    fg = v["foreground"]
    muted = s["muted"]
    accent = v["accent"]

    # High-contrast ribbon foregrounds on both light and dark variants.
    ribbon_sel_bg = accent
    ribbon_sel_fg = pick_readable_fg(ribbon_sel_bg, fg, v["background"])
    ribbon_unsel_bg = selected_bg
    ribbon_unsel_fg = fg

    # Emphasis colors used by Zellij for keybinding hints and accents.
    e0 = c["bright_red"] if v["mode"] == "light" else c["yellow"]
    e1 = c["bright_blue"] if v["mode"] == "light" else c["cyan"]
    e2 = c["bright_green"] if v["mode"] == "light" else c["green"]
    e3 = c["bright_magenta"] if v["mode"] == "light" else c["magenta"]

    # Emphasis colors inside ribbons (must stay legible against ribbon backgrounds).
    rs_e0 = pick_readable_fg(ribbon_sel_bg, c["bright_white"], v["background"])
    rs_e1 = pick_readable_fg(ribbon_sel_bg, fg, v["background"])
    rs_e2 = rs_e0
    rs_e3 = rs_e1

    def component(
        name: str,
        base: str,
        background: str | None,
        em0: str,
        em1: str,
        em2: str,
        em3: str,
    ) -> list[str]:
        bg_val = "0" if background is None else rgb_triplet(background)
        return [
            f"        {name} {{",
            f"            base {rgb_triplet(base)}",
            f"            background {bg_val}",
            f"            emphasis_0 {rgb_triplet(em0)}",
            f"            emphasis_1 {rgb_triplet(em1)}",
            f"            emphasis_2 {rgb_triplet(em2)}",
            f"            emphasis_3 {rgb_triplet(em3)}",
            "        }",
        ]

    lines = [
        f"// {v['name']} for Zellij (0.42+)",
        f"// {v['description']}",
        f"// Generated from palettes.toml ({meta['url']})",
        "themes {",
        f"    {theme_name} {{",
    ]
    lines += component("text_unselected", fg, panel_bg, e0, e1, e2, e3)
    lines += component("text_selected", v["selection_foreground"], selected_bg, e0, e1, e2, e3)
    lines += component("ribbon_selected", ribbon_sel_fg, ribbon_sel_bg, rs_e0, rs_e1, rs_e2, rs_e3)
    lines += component("ribbon_unselected", ribbon_unsel_fg, ribbon_unsel_bg, e0, e1, e2, e3)
    lines += component("table_title", accent, panel_bg, e0, e1, e2, e3)
    lines += component("table_cell_selected", v["selection_foreground"], selected_bg, e0, e1, e2, e3)
    lines += component("table_cell_unselected", fg, panel_bg, e0, e1, e2, e3)
    lines += component("list_selected", v["selection_foreground"], selected_bg, e0, e1, e2, e3)
    lines += component("list_unselected", fg, panel_bg, e0, e1, e2, e3)
    lines += component("frame_selected", accent, None, e0, e1, e2, e3)
    lines += component("frame_highlight", c["magenta"], None, e0, e1, e2, e3)
    lines += component("frame_unselected", muted, None, e0, e1, e2, e3)
    lines += component("exit_code_success", c["green"], None, e1, panel_bg, e3, e2)
    lines += component("exit_code_error", c["red"], None, e0, e1, e3, e2)
    lines += [
        "        multiplayer_user_colors {",
        f"            player_1 {rgb_triplet(c['magenta'])}",
        f"            player_2 {rgb_triplet(c['blue'])}",
        f"            player_3 {rgb_triplet(c['green'])}",
        f"            player_4 {rgb_triplet(c['yellow'])}",
        f"            player_5 {rgb_triplet(c['cyan'])}",
        f"            player_6 {rgb_triplet(c['red'])}",
        f"            player_7 {rgb_triplet(c['bright_magenta'])}",
        f"            player_8 {rgb_triplet(c['bright_blue'])}",
        f"            player_9 {rgb_triplet(c['bright_green'])}",
        f"            player_10 {rgb_triplet(c['bright_red'])}",
        "        }",
        "    }",
        "}",
    ]
    return "\n".join(lines) + "\n"


def build_all(data: dict) -> dict[Path, bytes]:
    meta = data["meta"]
    slug = meta["slug"]
    outputs: dict[Path, bytes] = {}

    for vid, variant in data["variants"].items():
        name = f"{slug}-{vid}"
        outputs[ROOT / "ghostty" / name] = render_ghostty(meta, vid, variant).encode("utf-8")
        omarchy = ROOT / "omarchy" / name
        outputs[omarchy / "colors.toml"] = render_omarchy(meta, vid, variant).encode("utf-8")
        for filename, content in render_omarchy_shell(variant).items():
            outputs[omarchy / filename] = content.encode("utf-8")
        outputs[ROOT / "kitty" / f"{name}.conf"] = render_kitty(meta, vid, variant).encode("utf-8")
        outputs[ROOT / "wezterm" / f"{name}.toml"] = render_wezterm(meta, vid, variant).encode("utf-8")
        outputs[ROOT / "alacritty" / f"{name}.toml"] = render_alacritty(meta, vid, variant).encode("utf-8")
        outputs[ROOT / "iterm2" / f"{name}.itermcolors"] = render_iterm2(meta, vid, variant)
        outputs[ROOT / "base16" / f"{name}.yaml"] = render_base16(meta, vid, variant).encode("utf-8")
        outputs[ROOT / "fzf" / f"{name}.sh"] = render_fzf(meta, vid, variant).encode("utf-8")
        outputs[ROOT / "starship" / f"{name}.toml"] = render_starship(meta, vid, variant).encode("utf-8")
        outputs[ROOT / "tmux" / f"{name}.conf"] = render_tmux(meta, vid, variant).encode("utf-8")
        outputs[ROOT / "zellij" / f"{name}.kdl"] = render_zellij(meta, vid, variant).encode("utf-8")

    return outputs


def find_unexpected_files(expected: set[Path]) -> list[Path]:
    unexpected: list[Path] = []
    for dirname in TARGET_DIRS:
        target_dir = ROOT / dirname
        if not target_dir.exists():
            continue
        for path in sorted(target_dir.rglob("*")):
            # The theme picker preview and wallpapers are maintained separately.
            relative = path.relative_to(target_dir)
            if dirname == "omarchy" and (
                (len(relative.parts) == 2 and path.name == "preview.png")
                or (len(relative.parts) >= 3 and relative.parts[1] == "backgrounds")
            ):
                continue
            if path.is_file() and path not in expected:
                unexpected.append(path)
    return unexpected


def prune_stale_files(expected: set[Path]) -> list[Path]:
    removed: list[Path] = []
    for path in find_unexpected_files(expected):
        path.unlink()
        removed.append(path)
    for dirname in TARGET_DIRS:
        target_dir = ROOT / dirname
        if not target_dir.exists():
            continue
        for subdir in sorted(target_dir.rglob("*"), reverse=True):
            if subdir.is_dir() and not any(subdir.iterdir()):
                shutil.rmtree(subdir)
    return removed


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Mahou Shoujo theme files from palettes.toml.")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify that all generated files are up to date without writing.",
    )
    args = parser.parse_args()

    with PALETTES_PATH.open("rb") as f:
        data = tomllib.load(f)

    validate_palette_data(data)
    outputs = build_all(data)
    expected_paths = set(outputs.keys())

    if args.check:
        stale: list[str] = []
        for path, expected in sorted(outputs.items()):
            rel = str(path.relative_to(ROOT))
            if not path.exists() or path.read_bytes() != expected:
                stale.append(rel)
        extra = [str(p.relative_to(ROOT)) for p in find_unexpected_files(expected_paths)]
        if stale or extra:
            if stale:
                print("Out-of-date or missing generated files:", file=sys.stderr)
                for rel in stale:
                    print(f"  - {rel}", file=sys.stderr)
            if extra:
                print("Unexpected stale files in target directories:", file=sys.stderr)
                for rel in extra:
                    print(f"  - {rel}", file=sys.stderr)
            print("Run `just build` (or `python3 scripts/build.py`) to regenerate.", file=sys.stderr)
            return 1
        print(f"All {len(outputs)} generated theme files are up to date.")
        return 0

    removed = prune_stale_files(expected_paths)
    for path, content in sorted(outputs.items()):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)

    msg = f"Generated {len(outputs)} theme files across {len(TARGET_DIRS)} targets."
    if removed:
        msg += f" Removed {len(removed)} stale file(s)."
    print(msg)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
