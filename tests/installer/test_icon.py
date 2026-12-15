"""Use disposable Omarchy profiles and the installed native renderer."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/icons.py"
TEMPLATE = ROOT / "assets/somawave.svg.tpl"
RENDER = shutil.which("omarchy-theme-set-icons")


class IconTest(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.data = self.home / "user data"
        self.app = self.data / "somawave"
        self.current = self.home / ".local/state/omarchy/current"
        self.colors = self.current / "theme/colors.toml"
        self.colors.parent.mkdir(parents=True)
        self.link = self.data / "icons/hicolor/scalable/apps/somawave.svg"
        self.config = self.home / ".config/omarchy"
        self.stock = self.home / "stock"
        self.env = dict(HOME=str(self.home), XDG_DATA_HOME=str(self.data),
                        OMARCHY_PATH=str(self.stock), PATH=os.environ["PATH"])

    def run_icons(self, action):
        subprocess.run([sys.executable, "-I", SCRIPT, action], check=True, env=self.env)

    def test_radio_shape(self):
        original = (ROOT / "assets/somawave.svg").read_text()
        def shape(svg):
            return re.sub(r"#[0-9a-fA-F]{6}|{{ icon_\w+ }}", "color", svg)
        self.assertEqual(shape(original), shape(TEMPLATE.read_text()))

    def test_plain_install_and_custom_files(self):
        self.env["PATH"] = str(self.home)
        hook = self.config / "hooks/theme-set.d/somawave"
        hook.parent.mkdir(parents=True)
        hook.write_text("#!/usr/bin/env bash\n# SomaWave theme-set hook v1\n# customized")
        self.link.parent.mkdir(parents=True)
        self.link.write_text("private")
        self.run_icons("install")
        self.assertFalse((self.config / "icons").exists())
        self.run_icons("remove")
        self.assertTrue(hook.read_text().endswith("customized"))
        self.assertEqual(self.link.read_text(), "private")

    def test_skip_overrides_and_cloned_sets(self):
        icons = self.config / "icons"
        override = icons / "arcade/somawave.svg"
        override.parent.mkdir(parents=True)
        override.write_text("custom")
        (icons / "papercraft/.git").mkdir(parents=True)
        self.run_icons("install")
        self.assertFalse(list(icons.glob("*/somawave.svg.tpl")))
        self.run_icons("remove")
        self.assertEqual(override.read_text(), "custom")

    @unittest.skipUnless(RENDER and shutil.which("omarchy-theme-icon-palette"), "Omarchy required")
    def test_native_user_override(self):
        stock = self.stock / "icons/arcade/somawave.svg.tpl"
        stock.parent.mkdir(parents=True)
        shutil.copyfile(TEMPLATE, stock)
        override = self.config / "icons/arcade/somawave.svg"
        override.parent.mkdir(parents=True)
        override.write_text('<svg xmlns="http://www.w3.org/2000/svg"><title>Local</title></svg>')
        self.colors.write_text('background="#121212"\nforeground="#eeeeee"\naccent="#ff4488"\n')
        (self.current / "icons.name").write_text("arcade")
        self.run_icons("native")
        self.assertEqual(self.link.read_bytes(), override.read_bytes())
        override.unlink()
        self.select("arcade")
        self.assertIn("linearGradient", self.link.read_text())
        stock.unlink()
        self.select("arcade")
        self.assertFalse(self.link.is_symlink())

    @unittest.skipUnless(RENDER and shutil.which("omarchy-theme-icon-palette"), "Omarchy required")
    def test_refresh_switch_fallback_and_remove(self):
        self.run_icons("install")
        self.assertFalse(self.link.is_symlink())
        for name, mode, color in (("arcade", "dark", "#ef5922"), ("arcade", "light", "#1188cc"),
                                  ("papercraft", "dark", "#66cc88")):
            self.colors.write_text(f'mode="{mode}"\nbackground="#222222"\nforeground="#ffffff"\n'
                                   f'accent="{color}"\nicon_main="{color}"\n')
            self.select(name)
            self.assertEqual(self.link.readlink(), self.current / "icons/somawave.svg")
            ElementTree.parse(self.link)
            self.assertIn(color, self.link.read_text())
            self.assertNotIn("{{", self.link.read_text())
        self.select("original")
        self.assertFalse(self.link.is_symlink())
        self.select("arcade")
        self.colors.write_text("invalid")
        self.select("arcade")
        self.assertFalse(self.link.is_symlink())
        self.colors.write_text('background="#222222"\nforeground="#eeeeee"\naccent="#ff5588"\n')
        self.select("papercraft")
        self.assertTrue(self.link.is_file())
        self.run_icons("remove")
        self.assertFalse(self.link.is_symlink())
        self.assertFalse(list((self.config / "icons").glob("*/somawave*")))

    def select(self, name):
        (self.current / "icons.name").write_text(name)
        revision = self.current / "icons.revision"
        before = revision.read_bytes()
        subprocess.run([RENDER], env=self.env, check=True)
        self.assertNotEqual(revision.read_bytes(), before)
