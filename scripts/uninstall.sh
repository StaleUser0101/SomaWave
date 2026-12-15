#!/usr/bin/env bash
set -euo pipefail

data_home="${XDG_DATA_HOME:-$HOME/.local/share}"
[[ "$data_home" = /* ]] || data_home="$HOME/.local/share"
# Only remove the original standalone waveform, never an icon set's link.
waveform=131992e1045593554054caa414b29be4e51e5f2c8510e2a2c8f87b66b366c6dd
icon="$data_home/icons/hicolor/scalable/apps/somawave.svg"
if [[ -f $icon && ! -L $icon ]] && [[ $(sha256sum < "$icon") == "$waveform  -" ]]; then
    rm -f -- "$icon"
fi
radio=a53826e796b70569869b79fe05cb41d447d046614f46c0d685426d172bca192b
icon="$data_home/icons/hicolor/512x512/apps/somawave.png"
if [[ -f $icon && ! -L $icon ]] && [[ $(sha256sum < "$icon") == "$radio  -" ]]; then
    rm -f -- "$icon"
fi
if [[ -f $data_home/somawave/radio-template.svg ]]; then
    bash "$(dirname -- "$0")/theme-icon.sh" --remove || :
    rm -f -- "$data_home/somawave/radio-template.svg"
fi
rm -f -- "$HOME/.local/bin/somawave" \
    "$data_home/applications/somawave.desktop"
rm -rf -- "$data_home/somawave/venv"
rmdir -- "$data_home/somawave" 2>/dev/null || true
printf 'Removed SomaWave. Preferences, station cache, and source files were preserved.\n'
