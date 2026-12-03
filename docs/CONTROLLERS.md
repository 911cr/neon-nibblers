# USB arcade controls

The reported setup is a Sanwa-labelled orange stick (`sanwa-JS-orange-us-fba` / `X002MWFFEB`) wired to a generic Zero Delay encoder labelled **USB Pro joystick**, sold under names such as EGSTARTS, Easyget or Reyann. The encoder's actual USB identity, wiring-to-button numbering, directional report and number of devices have not yet been observed on the computer. The product labels do not prove a particular USB chipset or pinout.

Neon Nibblers reads raw SDL/Pygame joysticks. It supports axes, D-pad hats and a configurable Start/Find button. It does not require the encoder to pretend to be a keyboard or serial port, and it does not hardcode a vendor/product ID. The Sanwa stick label does not determine which button or axis number the USB encoder reports.

SDL maintainers document that some DragonRise-family products share USB identifiers while having different layouts. That makes a blanket mapping based on a suspected `0079:0006` identifier unreliable. That identifier is **not verified for these boards**. See [SDL's shared-identity report](https://github.com/libsdl-org/SDL/issues/3197) and [the maintainer's mapping explanation](https://github.com/libsdl-org/SDL/issues/15549). Raw joystick access avoids dependence on an SDL GameController layout, but its raw indices still need verification. [Pygame joystick API](https://pyga.me/docs/ref/joystick.html).

## Defaults and remapping

Defaults preserve existing behavior: X/Y axes 0/1, hat 0, deadzone .35, and button index 0 for Start/Find. The diagnostic labels that last control **button 1**. A socket labelled START on an encoder is not guaranteed to report that index. Remap it in software if needed; rewiring is unnecessary.

Copy `controller-mapping.example.json` to **controller-mapping.json** in the game's active data folder, then restart:

* Windows: `%LOCALAPPDATA%\NeonNibblers`
* Linux: `$XDG_DATA_HOME/neon-nibblers`, or `~/.local/share/neon-nibblers`
* A game launched with `--data-dir` uses that folder instead. The two-person playtest launcher uses its `duel-data` folder.

The shipped example is the existing default, not a certified mapping for these boards. Configure `default` for all encoders, `devices` keyed by an **actually observed GUID** for a model, or `stations` keyed by player numbers `"1"` through `"8"` for different wiring on otherwise identical boards. Precedence is default, then GUID, then station. GUIDs identify models, not individual units.

For example, **only if the diagnostic actually reports those controls**, this selects raw axes 2/3, disables hats and uses displayed button 8 (raw index 7) for every board:

```json
{
  "default": {"axes": [2, 3], "hat": null, "start_button": 7},
  "stations": {"2": {"invert_x": true}}
}
```

`invert_x` and `invert_y` correct reversed directions, including hats. Axis indices may be 0–15 or `null` for an unused axis; hat may be 0–7 or `null`; Start may be 0–127. Invalid files visibly warn and fall back to defaults. No mapping is silently inferred from a guessed chipset.

## Verification when the boards can be plugged in

Use real controller detection, not a launcher labelled SIMULATED. The diagnostic runs as:

```text
python check_controllers.py --expected 8 --output controller-check.json
```

It shows each device, the four accepted gameplay directions, Start, the last displayed button number (`B1` means raw button index 0), and the most recent axis number. Its JSON also retains reported axis/hat/button counts, GUID, observed raw axis ranges, pressed button numbers and the effective mapping. Unsupported axes, a secondary hat or an unrelated button cannot falsely satisfy the configured control check. A mapping file error prevents a passing result.

For a custom data folder, pass `--mapping PATH\controller-mapping.json`. To inspect one board using a specific station override, use `--expected 1 --station 2`. Restart the diagnostic after an ambiguous identical-model reconnect, or test the board by the intended station. In the game, return to the lobby, use Shift+F3 through Shift+F10 to select the station, then press that station's configured Start. Existing connected players keep their stations when another device disconnects.

Physical acceptance still requires observed four-way input and Start on every actual board, simultaneous play, unplug/reconnect and identical-board pairing, plus testing on the intended Windows/Linux computer. The diagnostic checks control reports, not the subjective feel of eight humans. Automated checks exercised eight SDL virtual devices, including alternate axes and Start mappings; these are not physical USB verification.

The reported Mode/Turbo/Clear/Auto features and connector pinouts are unverified for the exact boards. Keep the chosen operating mode stable during the check, and do not infer a pinout or button numbering from another seller's photograph. A mode change should be followed by another diagnostic run.
