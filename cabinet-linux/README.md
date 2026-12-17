# Neon Nibblers • Four-player cabinet

For a dedicated x86-64 mini PC, one 3840 × 2160 HDMI or DisplayPort screen and four USB arcade encoders. This is an installer for Debian 13 amd64, not a disk image. It does not run on ARM boards. A minimal Sway session runs only the game. SDL scales the existing 1280 × 720 game canvas threefold for 4K output. The display must advertise 4K at 60 Hz. Actual frame rate depends on the PC, graphics driver and screen.

## One-time installation

1. Install Debian 13 amd64 with standard system utilities and SSH server, no desktop or display manager. For a Radeon mini PC enable the Debian `non-free-firmware` component. Use a wired connection for setup. Confirm you can administer it over SSH before installing. Use a dedicated cabinet PC since the installer replaces the normal login on tty1. Keep an administrator account for servicing.
2. Enable **Power On after AC Loss** in the PC firmware if the cabinet uses a master power switch. Set the display to return to the PC input on power-up. Enable its 4K60 or enhanced HDMI setting and Game Mode. Use a suitable 4K60 port and cable.
3. Connect the hub's own adapter and upstream data cable to the PC. Connect the four encoders to four fixed data ports. Use one joystick and one momentary Start button per board. Wire Start to the first ordinary action input reported as button 0. Do not use Mode, Auto, Clear or Turbo as Start.
4. Copy `NeonNibblers-Linux-Cabinet.tar.gz` to the PC. In its containing directory, run the following from an administrator shell over SSH. Use a root shell without `sudo` if Debian was installed without sudo.

```sh
mkdir -p neon-cabinet
tar -xzf NeonNibblers-Linux-Cabinet.tar.gz -C neon-cabinet
cd neon-cabinet
sudo bash cabinet-linux/install.sh --install
sudo systemctl reboot
```

The installer needs internet access for Debian packages and the pinned pygame-ce wheel. Subsequent launches work offline. It creates the unprivileged account `nnarcade`, installs under `/opt/neon-nibblers`, gives the account access to joystick events, masks the tty1 getty and enables a systemd service at graphical boot. Scores and mappings stay in `/var/lib/neon-nibblers`. To update, stop the service over SSH, install from a freshly extracted package and reboot. The installer preserves that data directory.

## Playing without a keyboard or mouse

- Wait for four boards. Fixed USB socket paths determine the station order when available. Label the cables after checking the colors. If the game cannot identify ports, press the requested station's Start button in sequence. Reconnect a missing board to its original socket to resume a paused game.
- Any Start begins free play with exactly four humans. No bots or countdown timer. P1 and P2 push up from the lower bays. P3 and P4 push down from the upper bays. Press your own Start to find your character or accept a continue when offered.
- For initials, move left or right to select a letter and up or down to change it. Press the indicated station's Start to save. After 15 seconds of inactivity the remaining initials are skipped and the scores stay saved. Press any Start at results to replay or wait 12 seconds for the lobby.
- To abandon a match, hold P1 and P2 Start together for three seconds. An unfinished match does not post a score. Use a short press of the PC power button for normal shutdown after verifying that it powers down Debian. Wait for shutdown before removing AC power.

## Cabinet acceptance and recovery

Before closing the case, check two cold starts with the hub switch on, one with the screen slow to wake. Verify the hub restores power without another button press. Confirm all four stations and Start buttons, simultaneous turns, unplug and replug, sound from the selected output, a rematch and saved scores after reboot. Use the display information panel to verify 3840 × 2160 at 60 Hz and play an extended session to check heat and latency.

```sh
systemctl status neon-nibblers.service
sudo journalctl -b -u neon-nibblers.service -n 80
sudo -u nnarcade sh -c 'SWAYSOCK=$(echo /run/user/$(id -u)/sway-ipc.*.sock) swaymsg -t get_outputs'
sudo systemctl restart neon-nibblers.service
```

If the detected axes or button differ, copy `controller-mapping.example.json` to `/var/lib/neon-nibblers/controller-mapping.json`, edit the zero-based defaults or station entries and restart the service. The included controller guide describes mapping fields. Desktop keyboard shortcuts do not apply to this edition.

To restore console boot without deleting scores, run these commands over SSH on the dedicated PC.

```sh
sudo systemctl disable --now neon-nibblers.service
sudo systemctl unmask getty@tty1.service
sudo systemctl set-default multi-user.target
sudo systemctl reboot
```

## Verification scope

Debian 13 amd64 in a container, a headless 4K60 Sway output, dummy audio and SDL virtual joysticks exercise the software path. Run the included regression from the extracted directory on an isolated test machine with `/opt/neon-nibblers/venv/bin/python -m unittest test_four_player -v`. A real systemd boot, the physical USB boards and hub, HDMI wake and audio, shutdown, input latency and sustained frame rate require the assembled cabinet.
