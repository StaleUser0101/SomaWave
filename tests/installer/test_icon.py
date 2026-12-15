"""Exercise the theme hook without touching the desktop."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/theme-icon.sh"


class IconTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.home = Path(directory.name)
        self.data = self.home / "user data"
        self.app = self.data / "somawave"
        self.app.mkdir(parents=True)
        self.template = self.app / "radio-template.svg"
        self.template.write_bytes((ROOT / "assets/somawave.svg").read_bytes())
        self.current = self.home / ".local/state/omarchy/current"
        self.colors = self.current / "theme/colors.toml"
        self.colors.parent.mkdir(parents=True)
        self.colors.write_text('background="#111111"\nforeground="#ffffff"\naccent="#12abcd"')
        self.link = self.data / "icons/hicolor/scalable/apps/somawave.svg"
        self.hook = self.home / ".config/omarchy/hooks/theme-set.d/somawave"

    def invoke(self, *args):
        subprocess.run(["bash", *args], check=True,
                       env={"HOME": str(self.home), "XDG_DATA_HOME": str(self.data),
                            "PATH": os.environ["PATH"]})

    def test_switch_fallback_and_cleanup(self):
        self.invoke(SCRIPT)
        ET.parse(self.link)
        self.assertIn("#12abcd", self.link.read_text())
        self.colors.write_text('background="#ffffff"\nforeground="#111111"\naccent="#ab1256"')
        self.invoke(self.hook, "light")
        self.assertIn("#ab1256", self.link.read_text())
        self.colors.write_text("invalid")
        self.invoke(self.hook, "broken")
        self.assertFalse(self.link.is_symlink())
        self.invoke(SCRIPT, "--remove")
        self.assertFalse(self.hook.exists())

    def test_override(self):
        self.invoke(SCRIPT)
        dedicated = self.current / "icons/somawave.svg"
        dedicated.parent.mkdir()
        dedicated.write_text("custom")
        self.invoke(self.hook)
        self.assertEqual(self.link.readlink(), dedicated)
        self.invoke(SCRIPT, "--remove")
        self.assertEqual(self.link.read_text(), "custom")

    def test_existing_file(self):
        self.link.parent.mkdir(parents=True)
        self.link.write_text("private")
        self.invoke(SCRIPT)
        self.invoke(SCRIPT, "--remove")
        self.assertEqual(self.link.read_text(), "private")
