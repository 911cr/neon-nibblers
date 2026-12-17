#!/bin/sh
set -eu
cd /opt/neon-nibblers
# The service owns restarts. A launcher loop could outlive its Wayland socket
# and compete with the next session for the score file.
trap 'swaymsg -q exit || true' EXIT
./venv/bin/python -u four_player.py --data-dir /var/lib/neon-nibblers
