#!/usr/bin/env python3
"""Verification tests for palettes.toml and all generated theme files."""

from __future__ import annotations

import plistlib
import re
import subprocess
import sys
import tomllib
import unittest
import tempfile
from unittest.mock import patch
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build  # noqa: E402

EXPECTED_VARIANTS = [
    "moon-prism",
    "sakura-morning",
    "lavender-dream",
    "midnight-plum",
    "starlit-indigo",
    "neon-transformation",
]

HEX_RE = re.compile(r"^#[0-9a-f]{6}$")


class TestMahouShoujoThemes(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        with (ROOT / "palettes.toml").open("rb") as f:
            cls.data = tomllib.load(f)
        cls.meta = cls.data["meta"]
        cls.slug = cls.meta["slug"]
        cls.variants = cls.data["variants"]

    def test_hyper_files_removed(self) -> None:
        self.assertFalse((ROOT / "index.js").exists())
        self.assertFalse((ROOT / "package.json").exists())
        self.assertFalse((ROOT / "screenshots" / "hyperterm.png").exists())
        self.assertFalse((ROOT / "screenshots" / "vim.png").exists())
        self.assertTrue((ROOT / "screenshots" / "themecolors.png").exists())

    def test_palettes_schema_and_variants(self) -> None:
        build.validate_palette_data(self.data)
        self.assertEqual(list(self.variants.keys()), EXPECTED_VARIANTS)

    def test_build_check_passes(self) -> None:
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "build.py"), "--check"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr or result.stdout)

    def test_pruning_preserves_omarchy_artwork(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            theme = root / "omarchy" / "example"
            backgrounds = theme / "backgrounds"
            backgrounds.mkdir(parents=True)
            wallpaper = backgrounds / "wallpaper.png"
            wallpaper.write_bytes(b"original image asset")
            preview = theme / "preview.png"
            preview.write_bytes(b"theme selector preview")
            stale = theme / "stale.toml"
            stale.write_text("stale")
            with patch.object(build, "ROOT", root):
                self.assertEqual(build.prune_stale_files(set()), [stale])
            self.assertEqual(wallpaper.read_bytes(), b"original image asset")
            self.assertEqual(preview.read_bytes(), b"theme selector preview")
            self.assertFalse(stale.exists())

    def test_ghostty_themes(self) -> None:
        for vid, v in self.variants.items():
            path = ROOT / "ghostty" / f"{self.slug}-{vid}"
            text = path.read_text(encoding="utf-8")
            self.assertIn(f"background = {v['background']}", text)
            self.assertIn(f"foreground = {v['foreground']}", text)
            self.assertIn(f"cursor-color = {v['cursor']}", text)
            self.assertIn(f"cursor-text = {v['cursor_text']}", text)
            self.assertIn(f"selection-background = {v['selection_background']}", text)
            self.assertIn(f"selection-foreground = {v['selection_foreground']}", text)
            for idx, key in enumerate(build.ANSI_KEYS):
                self.assertIn(f"palette = {idx}={v['colors'][key]}", text)

    def test_omarchy_themes(self) -> None:
        required_keys = [
            "mode",
            "accent",
            "selection",
            "selection_background",
            "selection_foreground",
            "cursor",
            "muted",
            "background",
            "dark_background",
            "darker_background",
            "lighter_background",
            "foreground",
            "dark_foreground",
            "light_foreground",
            "bright_foreground",
            "red",
            "yellow",
            "orange",
            "green",
            "cyan",
            "blue",
            "magenta",
            "brown",
            "bright_red",
            "bright_yellow",
            "bright_green",
            "bright_cyan",
            "bright_blue",
            "bright_magenta",
        ]
        for vid, v in self.variants.items():
            path = ROOT / "omarchy" / f"{self.slug}-{vid}" / "colors.toml"
            with path.with_name("preview.png").open("rb") as preview:
                self.assertEqual(preview.read(8), b"\x89PNG\r\n\x1a\n", msg=vid)
            with path.open("rb") as f:
                parsed = tomllib.load(f)
            self.assertEqual(parsed["mode"], v["mode"])
            for key in required_keys:
                self.assertIn(key, parsed, msg=f"{path} missing {key}")
                if key != "mode":
                    self.assertRegex(parsed[key], HEX_RE, msg=f"{path} invalid hex for {key}")

    def test_omarchy_accent_roles(self) -> None:
        for vid, v in self.variants.items():
            with self.subTest(variant=vid):
                theme = ROOT / "omarchy" / f"{self.slug}-{vid}"
                colors = tomllib.loads((theme / "colors.toml").read_text())
                sections = {}
                for path in theme.glob("shell.*.toml"):
                    sections.update(tomllib.loads(path.read_text()))

                if v["mode"] == "light":
                    self.assertEqual(colors["accent"], v["accent"])
                    self.assertNotIn("hyprland_active_border", colors)
                    self.assertFalse(sections)
                    continue

                ui = v["omarchy"]
                self.assertEqual(colors["accent"], ui["accent"])
                self.assertEqual(colors["hyprland_active_border"], ui["border"])
                self.assertEqual(sections["hyprland"]["active-border"], ui["border"])
                self.assertEqual(sections["hyprland"]["active-border-foreground"], v["foreground"])
                self.assertEqual(sections["notifications"]["border"], "hyprland.active-border")
                self.assertEqual(sections["notifications"]["countdown"], ui["border"])
                self.assertEqual(sections["image-picker"]["selected-border"], ui["border"])

                # Omarchy tints the selected menu row with 8% foreground.
                row = build.mix(v["background"], v["foreground"], 0.08)
                self.assertGreaterEqual(build.contrast_ratio(ui["accent"], row), 4.5)
                self.assertGreaterEqual(build.contrast_ratio(ui["border"], v["background"]), 3)
                self.assertLess(build.relative_luminance(ui["border"]), build.relative_luminance(ui["accent"]))

    def test_kitty_themes(self) -> None:
        for vid, v in self.variants.items():
            path = ROOT / "kitty" / f"{self.slug}-{vid}.conf"
            text = path.read_text(encoding="utf-8")
            self.assertIn(f"foreground              {v['foreground']}", text)
            self.assertIn(f"background              {v['background']}", text)
            self.assertIn(f"cursor                  {v['cursor']}", text)
            for idx, key in enumerate(build.ANSI_KEYS):
                self.assertRegex(text, rf"(?m)^color{idx}\s+{re.escape(v['colors'][key])}$")

    def test_wezterm_themes(self) -> None:
        for vid, v in self.variants.items():
            path = ROOT / "wezterm" / f"{self.slug}-{vid}.toml"
            with path.open("rb") as f:
                parsed = tomllib.load(f)
            self.assertEqual(parsed["metadata"]["name"], v["name"])
            self.assertIn(f"{self.slug}-{vid}", parsed["metadata"]["aliases"])
            colors = parsed["colors"]
            self.assertEqual(colors["background"], v["background"])
            self.assertEqual(colors["foreground"], v["foreground"])
            self.assertEqual(len(colors["ansi"]), 8)
            self.assertEqual(len(colors["brights"]), 8)
            self.assertEqual(colors["ansi"], [v["colors"][k] for k in build.ANSI_KEYS[:8]])
            self.assertEqual(colors["brights"], [v["colors"][k] for k in build.ANSI_KEYS[8:]])

    def test_alacritty_themes(self) -> None:
        for vid, v in self.variants.items():
            path = ROOT / "alacritty" / f"{self.slug}-{vid}.toml"
            with path.open("rb") as f:
                parsed = tomllib.load(f)
            colors = parsed["colors"]
            self.assertEqual(colors["primary"]["background"], v["background"])
            self.assertEqual(colors["primary"]["foreground"], v["foreground"])
            self.assertEqual(colors["cursor"]["cursor"], v["cursor"])
            self.assertEqual(colors["selection"]["background"], v["selection_background"])
            for name in ["black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"]:
                self.assertEqual(colors["normal"][name], v["colors"][name])
                self.assertEqual(colors["bright"][name], v["colors"][f"bright_{name}"])

    def test_iterm2_themes(self) -> None:
        for vid, v in self.variants.items():
            path = ROOT / "iterm2" / f"{self.slug}-{vid}.itermcolors"
            with path.open("rb") as f:
                plist = plistlib.load(f)
            expected_keys = [f"Ansi {i} Color" for i in range(16)] + [
                "Background Color",
                "Bold Color",
                "Cursor Color",
                "Cursor Text Color",
                "Foreground Color",
                "Link Color",
                "Selected Text Color",
                "Selection Color",
            ]
            self.assertEqual(sorted(plist.keys()), sorted(expected_keys))
            for key, entry in plist.items():
                self.assertEqual(entry["Color Space"], "sRGB")
                for channel in ("Red Component", "Green Component", "Blue Component", "Alpha Component"):
                    self.assertGreaterEqual(entry[channel], 0.0, msg=f"{path} {key} {channel}")
                    self.assertLessEqual(entry[channel], 1.0, msg=f"{path} {key} {channel}")

    def test_base16_themes(self) -> None:
        slots = [f"base{i:02X}" for i in range(16)]
        for vid, v in self.variants.items():
            path = ROOT / "base16" / f"{self.slug}-{vid}.yaml"
            text = path.read_text(encoding="utf-8")
            self.assertIn('system: "base16"', text)
            self.assertIn(f'name: "{v["name"]}"', text)
            self.assertIn(f'variant: "{v["mode"]}"', text)
            for slot in slots:
                self.assertRegex(text, rf'(?m)^  {slot}: "#[0-9a-f]{{6}}"$')

    def test_fzf_themes(self) -> None:
        for vid, v in self.variants.items():
            path = ROOT / "fzf" / f"{self.slug}-{vid}.sh"
            syntax = subprocess.run(["sh", "-n", str(path)], capture_output=True, text=True, check=False)
            self.assertEqual(syntax.returncode, 0, msg=syntax.stderr)
            sourced = subprocess.run(
                [
                    "sh",
                    "-c",
                    f'FZF_DEFAULT_OPTS="--height=40%" . "{path}" && printf "%s" "$FZF_DEFAULT_OPTS"',
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(sourced.returncode, 0, msg=sourced.stderr)
            self.assertIn("--height=40%", sourced.stdout)
            self.assertIn(f"bg:{v['background']}", sourced.stdout)
            self.assertIn(f"fg:{v['foreground']}", sourced.stdout)

    def test_starship_themes(self) -> None:
        for vid, v in self.variants.items():
            path = ROOT / "starship" / f"{self.slug}-{vid}.toml"
            with path.open("rb") as f:
                parsed = tomllib.load(f)
            table = parsed["palettes"][f"{self.slug}-{vid}"]
            self.assertEqual(table["background"], v["background"])
            self.assertEqual(table["foreground"], v["foreground"])
            self.assertEqual(table["accent"], v["accent"])
            for key in build.ANSI_KEYS:
                self.assertEqual(table[key], v["colors"][key])

    def test_tmux_themes(self) -> None:
        for vid, v in self.variants.items():
            path = ROOT / "tmux" / f"{self.slug}-{vid}.conf"
            text = path.read_text(encoding="utf-8")
            self.assertIn("set -g status-style", text)
            self.assertIn("set -g window-status-current-style", text)
            self.assertIn("set -g pane-active-border-style", text)
            self.assertIn(v["accent"], text)

    def test_zellij_themes(self) -> None:
        required_blocks = [
            "text_unselected",
            "text_selected",
            "ribbon_selected",
            "ribbon_unselected",
            "table_title",
            "table_cell_selected",
            "table_cell_unselected",
            "list_selected",
            "list_unselected",
            "frame_selected",
            "frame_highlight",
            "frame_unselected",
            "exit_code_success",
            "exit_code_error",
            "multiplayer_user_colors",
        ]
        for vid in self.variants:
            path = ROOT / "zellij" / f"{self.slug}-{vid}.kdl"
            text = path.read_text(encoding="utf-8")
            self.assertEqual(text.count("{"), text.count("}"), msg=f"Unbalanced braces in {path}")
            self.assertIn(f"    {self.slug}-{vid} {{", text)
            for block in required_blocks:
                self.assertIn(f"        {block} {{", text, msg=f"{path} missing {block}")
            for match in re.finditer(r"^\s+(?:base|background|emphasis_\d|player_\d+)\s+(.+)$", text, re.M):
                nums = [int(n) for n in match.group(1).split()]
                self.assertIn(len(nums), (1, 3), msg=f"Invalid color value in {path}: {match.group(0)}")
                for n in nums:
                    self.assertGreaterEqual(n, 0)
                    self.assertLessEqual(n, 255)


if __name__ == "__main__":
    unittest.main()
