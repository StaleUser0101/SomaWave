"""Install Omarchy icon overlays and migrate the original 1.0.3 candidate."""
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

HOME = Path.home()
DATA = Path(os.environ.get("XDG_DATA_HOME", ""))
if not DATA.is_absolute():
    DATA = HOME / ".local/share"
APP = DATA / "somawave"
OMARCHY = HOME / ".config/omarchy"
TEMPLATE = "somawave.svg.tpl"


def matches(path, digest, *, ignore_colors=False):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 8192:
        return False
    content = path.read_bytes()
    if ignore_colors:
        content = re.sub(rb"#[0-9a-fA-F]{6}", b"#", content)
    return hashlib.sha256(content).hexdigest() == digest


def migrate():
    # Only remove known candidate files, never edited hooks or custom icons.
    hook = OMARCHY / "hooks/theme-set.d/somawave"
    if matches(hook, "84331c1016a5501dc4f5ee01954bcaff81e66809c3dcf6041b66d889c1a7c627"):
        hook.unlink()
    old = APP / "radio-template.svg"
    if matches(old, "8700b7b6d3aa5d856443176cdd9e20cafe2fafc116d29aa60513d250c4fd149b"):
        old.unlink()
    render = APP / "radio.svg"
    link = DATA / "icons/hicolor/scalable/apps/somawave.svg"
    if matches(render, "a7dad79d7b183b436a1c0cab9c938f53a27e44cec44ac996eb7d1c6c202213e5",
               ignore_colors=True):
        if link.is_symlink() and link.readlink() == render:
            link.unlink()
        render.unlink()


def overlays(install):
    target = APP / "venv/share" / TEMPLATE
    available = install and shutil.which("omarchy-theme-icon-palette")
    if target.is_symlink():
        return False
    if available:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(Path(__file__).resolve().parents[1] / "assets" / TEMPLATE, target)
    changed = False
    for name in ("arcade", "papercraft"):
        directory = OMARCHY / "icons" / name
        path = directory / TEMPLATE
        if directory.parent.is_symlink() or directory.is_symlink() or os.path.lexists(directory / ".git"):
            continue
        if path.is_symlink() and path.readlink() == target:
            if not available or os.path.lexists(directory / "somawave.svg"):
                path.unlink()
            changed = True
        elif available and not os.path.lexists(path) and not os.path.lexists(directory / "somawave.svg"):
            directory.mkdir(parents=True, exist_ok=True)
            path.symlink_to(target)
            changed = True
    return changed


def refresh():
    if shutil.which("omarchy-theme-set-icons"):
        env = os.environ.copy()
        env.setdefault("OMARCHY_PATH", "/usr/share/omarchy")
        try:
            subprocess.run(["omarchy-theme-set-icons"], env=env, check=True)
        except (OSError, subprocess.CalledProcessError):
            print("SomaWave icon refresh deferred until the next theme change.", file=sys.stderr)


if __name__ == "__main__":
    action = sys.argv[1]
    migrate()
    if action == "native" or overlays(action == "install"):
        refresh()
