#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ "$EUID" != 0 || "${1:-}" != --install ]]; then
    echo 'For a dedicated Debian 13 cabinet only. Run as root with --install.' >&2
    exit 1
fi
. /etc/os-release
[[ "$ID" == debian && "$VERSION_ID" == 13 && "$(dpkg --print-architecture)" == amd64 ]] || {
    echo 'This package targets Debian 13 amd64.' >&2
    exit 1
}
if [[ -e /etc/systemd/system/display-manager.service ]]; then
    echo 'A desktop login manager already owns the display. Use a minimal cabinet installation.' >&2
    exit 1
fi
base=/opt/neon-nibblers
data=/var/lib/neon-nibblers
if id nnarcade &>/dev/null; then
    [[ "$(getent passwd nnarcade | cut -d: -f6,7)" == "$data:/usr/sbin/nologin" &&
       "$(id -gn nnarcade)" == nnarcade ]] || { echo 'Account nnarcade is already in use.' >&2; exit 1; }
fi
apt-get update
DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
    python3-venv ca-certificates sway dbus-user-session dbus-bin libpam-systemd udev \
    libgl1 libglx-mesa0 libgl1-mesa-dri libegl1 libegl-mesa0 libgles2 libwayland-egl1 libdecor-0-0 libxkbcommon0 \
    libasound2t64 libpulse0 pipewire-audio fonts-dejavu-core
if apt-cache policy firmware-amd-graphics | grep -Eq 'Candidate: [0-9]'; then
    apt-get install -y --no-install-recommends firmware-amd-graphics
elif grep -qs '^0x1002$' /sys/class/drm/card*/device/vendor; then
    echo 'Enable Debian non-free-firmware for this AMD GPU and run the installer again.' >&2
    exit 1
fi
if ! id nnarcade &>/dev/null; then
    useradd --create-home --home-dir "$data" --user-group --shell /usr/sbin/nologin nnarcade
fi
install -d -o nnarcade -g nnarcade -m 0750 "$data"
install -d -m 0755 "$base"
python3 -m venv "$base/venv"
"$base/venv/bin/pip" install --disable-pip-version-check --only-binary=:all: -r requirements.txt pyserial==3.5
install -m 0644 arcade_ai.py arcade_art.py arcade_audio.py cabinet.py cabinet_flow.py controller_mapping.py corridor_motion.py display_output.py effect_paths.py game.py gameplay_tuning.py gate_art.py map_library.py maze_transition.py player_contacts.py presentation.py score_ledger.py stations.py four_player.py maps.json tuning.keyboard-playtest.json requirements.txt "$base/"
install -m 0644 cabinet-linux/sway.conf "$base/"
install -m 0644 cabinet_lights.py cabinet-linux/wled.example.json "$base/"
install -m 0755 cabinet-linux/play.sh "$base/"
install -m 0644 cabinet-linux/neon-nibblers.service /etc/systemd/system/
# Provide access to joystick input without granting all keyboard/input devices.
echo 'SUBSYSTEM=="input", KERNEL=="event*", ENV{ID_INPUT_JOYSTICK}=="1", GROUP="nnarcade", MODE="0660"' > /etc/udev/rules.d/72-neon-joysticks.rules
systemd-analyze verify /etc/systemd/system/neon-nibblers.service
if [[ -d /run/systemd/system ]]; then
    systemctl daemon-reload
fi
systemctl mask getty@tty1.service
systemctl enable neon-nibblers.service
systemctl set-default graphical.target
echo 'Installed. Reboot to enter the four-player lobby.'
