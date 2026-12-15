#!/usr/bin/env bash
# SomaWave theme-set hook v1
# Run after Omarchy updates its own icon set. Never replace another provider.
python3 - "$0" "$@" <<'PY'
import os
import re
import sys
import tempfile
import tomllib
from pathlib import Path

home = Path.home()
data = Path(os.environ.get("XDG_DATA_HOME") or home / ".local/share")
if not data.is_absolute():
    data = home / ".local/share"
app = data / "somawave"
hook = home / ".config/omarchy/hooks/theme-set.d/somawave"
link = data / "icons/hicolor/scalable/apps/somawave.svg"
render = app / "radio.svg"
current = home / ".local/state/omarchy/current"
dedicated = current / "icons/somawave.svg"
source = Path(sys.argv[1])
install = source != hook
template = app / "radio-template.svg"
if not template.is_file():
    template = Path("/usr/share/somawave/radio-template.svg")

def owned():
    return link.is_symlink() and link.readlink() == render

def atomic(path, contents):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(contents)
    os.replace(tmp.name, path)

def palette():
    for var, default in (("XDG_STATE_HOME", ".local/state"), ("XDG_CONFIG_HOME", ".config")):
        for root in (Path(os.environ.get(var, "")), home / default):
            path = root / "omarchy/current/theme/colors.toml"
            if root.is_absolute() and path.is_file():
                try:
                    colors = tomllib.loads(path.read_text())
                    values = [colors[key] for key in ("background", "foreground", "accent")]
                    if all(re.fullmatch(r"#[0-9a-fA-F]{6}", c) for c in values):
                        return values
                except (OSError, ValueError, KeyError, TypeError):
                    pass
                return None

def refresh():
    if hook.is_symlink() or (hook.exists() and not hook.read_bytes().startswith(
            b"#!/usr/bin/env bash\n# SomaWave theme-set hook v1\n")):
        return
    if not template.is_file() or (install and "--remove" in sys.argv[2:]):
        if owned():
            link.unlink()
        render.unlink(missing_ok=True)
        hook.unlink(missing_ok=True)
        return
    if install and (not hook.exists() or hook.read_bytes() != source.read_bytes()):
        atomic(hook, source.read_bytes())
    if not owned() and (link.exists() or link.is_symlink()):
        return
    colors = palette()
    if dedicated.is_file() or not colors:
        if owned():
            link.unlink()
        render.unlink(missing_ok=True)
        if dedicated.is_file():
            link.parent.mkdir(parents=True, exist_ok=True)
            link.symlink_to(dedicated)
        return

    bg, fg, accent = colors
    def mix(a, b, weight):
        return "#" + "".join(f"{round(int(a[i:i+2],16)*(1-weight)+int(b[i:i+2],16)*weight):02x}"
                            for i in (1, 3, 5))

    svg = template.read_text()
    for original, replacement in {
        "#241747": mix(bg, fg, .14), "#031631": mix(bg, fg, .06), "#06112b": bg,
        "#ee60ff": fg, "#7845ff": mix(accent, fg, .42), "#0088ff": accent,
        "#00edff": mix(accent, fg, .18), "#dd38ff": fg,
        "#8277ff": mix(accent, fg, .55), "#18dfff": mix(accent, fg, .25),
        "#00fffb": accent,
    }.items():
        svg = svg.replace(original, replacement)
    if not render.is_file() or render.read_text() != svg:
        atomic(render, svg.encode())
        link.parent.mkdir(parents=True, exist_ok=True)
        os.utime(link.parent, None)
    if not owned():
        link.symlink_to(render)

try:
    refresh()
except OSError as error:
    print(f"SomaWave icon update skipped: {error}", file=sys.stderr)
PY
