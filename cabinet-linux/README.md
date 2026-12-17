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

## Optional USB cabinet lighting

The game uses [WLED Adalight over USB serial](https://kno.wled.ge/interfaces/serial/). It sends no lighting traffic over the network. The installer includes pySerial. Without a valid `wled.json`, the game leaves all serial ports alone.

The [WeGoIOT board listing](https://www.amazon.com/dp/B0F6LHHKGJ) describes USB-C UART for firmware downloads. Live serial streaming on this particular board and firmware still needs a bench test. Check the board revision and its USB and external power instructions before connecting it. Use a USB data cable and a properly sized LED supply. Do not assume the PC hub can power the LEDs or that simultaneous USB and external power is supported. Keep the firmware programming jumper in its normal operating position.

1. Configure [two WLED outputs](https://kno.wled.ge/features/multi-strip/) in contiguous pixel order. The first data line runs through P1, P2, P3, then P4. Connect the data output of each addressable ring to the next ring's data input. A splitter mirrors the same signal to every ring. The second data line runs to the case. Verify the actual board pin labels, strip types, brightness limit, color order and LED counts in WLED. Keep serial RX available. The game does not flash firmware or change WLED settings.
2. Count independently addressable pixels per ring and on the case. Configure the ring output length as the sum of the four rings. Configure the case output with its own count. Both the game and WLED need the same lengths and order. The listed controller supports up to 800 ICs. For strips with grouped LEDs count the groups.
3. Identify the device by comparing `ls -l /dev/serial/by-id/ /dev/serial/by-path/` before and after connecting it. Prefer the stable by-id path, or by-path for identical bridges. Select only the WLED device. For a serial device owned by the Debian dialout group, grant the dedicated cabinet account access once with `sudo usermod -aG dialout nnarcade`. Restart the service after configuration.
4. Copy the template once and edit the copy. Replace the port placeholder and all five nulls. Reorder the ring entries to match their physical sequence. Move the case entry to the beginning if WLED lists that output first.

```sh
sudo cp -n /opt/neon-nibblers/wled.example.json /var/lib/neon-nibblers/wled.json
sudoedit /var/lib/neon-nibblers/wled.json
sudo systemctl restart neon-nibblers.service
sudo journalctl -u neon-nibblers.service -b -n 40
```

Start with WLED's default 115200 baud. The game caps updates at 30 frames per second and slows transmission for longer strips. For a smooth chase with many pixels, set 460800 baud on both sides if supported. The default chase is two revolutions per second. Adjust `turns_per_second` between 0.1 and 4. No serial port is scanned automatically.

Confirm that all four rings show their own solid player colors. Collect a Giant Orb. Only that ring should run a rainbow chase and the case should match the maze. With simultaneous giants, their rings chase together and the case follows the alternating wall color. Each ring settles independently as its power expires. After the last giant, the case returns to the map color. Test a cold start and reconnect. A serial open message only verifies the PC port, not the LEDs. A missing board retries in the background every two seconds. To disable lighting, rename the configuration file and restart the service.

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
