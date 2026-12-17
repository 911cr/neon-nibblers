# Neon Nibblers

**Four-player Linux cabinet** · [Download the Debian 13 amd64 installer](dist/NeonNibblers-Linux-Cabinet.tar.gz) · [Setup and controls](cabinet-linux/README.md). Boots into fullscreen free play on a dedicated PC with one 4K display and four USB arcade encoders. Physical cabinet acceptance is pending.

**Current build: Production Candidate 1, life-survival default (9 December 2026).** [Download the Windows/Linux source package](dist/NeonNibblers-production-candidate-1.zip). Extract the entire ZIP, then use `run_windows.bat` or `sh run_linux.sh` for real USB controller detection. The two-person keyboard preset remains available through `playtest_windows.bat` / `sh playtest_linux.sh`. [Production verification](docs/PRODUCTION_READINESS.md) · [Controller setup](docs/CONTROLLERS.md) · [DX evidence limits](docs/DX_RELEASE_STATUS.md).

Gate fix: players waiting inside their private starting bays no longer block or bump passing players in the public corridor. Collisions resume after exit. Manual departure and one-way gates are unchanged.

Original-code Windows/Linux local arcade maze battle inspired by PAC-MAN Battle Royale CHOMPionship Deluxe. Up to8 human stations, USB gamepad/joystick support, keyboard fallback and AI opponents. No commercial sprites, ROMs, source code, logos or recordings are included.

This candidate corrects corner/crowd body overlap, ghost contact timing, giant shrink timing and logical movement getting ahead of blocked characters. It preserves the accepted pace, gates, original art and existing maze architecture. USB stick/D-pad taps are buffered, disconnect races are handled, and encoder mappings are configurable. SDL display scaling, cached lighting/navigation, reduced paused redraws and bounded event history reduce unnecessary work. Failed score saves have a durable pending-results file when storage is writable. This remains an independently authored adaptation: exact DX physics, all power/AI constants, complete map catalog and several scores are not established.

## Install and run

Requires Python3.10+ and a graphical desktop. Python/pygame are not bundled.

- Windows: extract the entire ZIP, install Python with the `py` launcher, then double-click `run_windows.bat` to use real controller detection.
- Linux: install Python3, pip and venv, extract, then run `sh run_linux.sh` to use real controller detection. Ubuntu/Debian may need `python3-venv`.
- Development launchers visibly assume controller availability as SIMULATED. They never create physical input. Normal `run_windows.bat` / `sh run_linux.sh` use real controller detection and missing/disconnect warnings.

Manual setup: `python -m venv .venv`, activate it, `python -m pip install -r requirements.txt`, then `python game.py`. Launchers create the environment/install dependencies online; offline play works after setup.

New profiles and the bundled two-player preset default to life survival, without the former arbitrary 180-second cutoff. Existing saved time limits are preserved: use F11 time limit0 to save survival, or `--untimed` to override a saved limit for one launch. Positive limits remain a custom score-attack option. See [DX dots and timer evidence](docs/DX_DOTS_AND_TIMER.md): the exact commercial clear trigger and bonus attribution remain unresolved; no guessed replacement was introduced.

## Start, movement and controls

Enter starts the quick-play roster;1–8 select its human count in the lobby. F3–F10 independently Start/Find P1–P8. Controller button1 serves its assigned station. Unjoined stations can replace AI; living humans receive a locator highlight. Stable numbering is top4/8/7/3, bottom1/5/6/2.

| Station/color | Movement |
|---|---|
| P1 Yellow | Arrows |
| P2 Pink | WASD |
| P3 Cyan | IJKL |
| P4 Red | Numpad8246 |
| P5 Green | TFGH |
| P6 Orange | EXCV |
| P7 Purple | YBNM |
| P8 Blue |8456 |

Tab selects a starting maze in the lobby. F12 changes the base wall color. Active giants temporarily color the walls; multiple giants cycle colors every1.25 seconds (an estimated interval). Layout changes alone retain the base hue. P pauses; F1 guide freezes play; F2 mutes immediately. Escape closes guide/editor, returns to lobby or exits. Resize preserves aspect ratio.

AI fills vacant stations by default:1human+7AI,2+6,8+0. F11 can disable fill. Human input/rankings/controller requirements exclude bots. `--demo` steers every actor for demonstrations. AI routes and difficulty are independently authored. Normal travel uses the keyboard playtest setting of about 6.45 dot spacings per second. Use --tuning tuning.fast.json to compare the former10dot/second profile. Holding two keyboard directions now prioritizes the newer press. A short Preparing mazes screen moves geometry setup before play.

USB defaults to axes0/1 or hat0, deadzone0.35; the optional controller mapping can change axes, hat, inversion and Start button. Disconnects do not renumber remaining stations. Unique model GUIDs may reclaim a reservation; identical models require explicit pairing: lobby Shift+F3..F10, then that station's configured Start button. Physical acceptance awaits connecting the actual boards.

## Final life and continue

After a human loses its last life, a custom1-second reveal delay precedes an approximately10-second continue countdown. Other humans, AI and ghosts keep playing. Press that station's Start after the prompt appears. Free play permits it; with free play off, one software credit is required. INSERT adds a development credit while an offer is active. C adds a lobby credit and remains P6 down during play.

An accepted continuation preserves score and the earned bonus flag, restores configured starting lives and releases a fresh avatar from its bay. This restoration policy is our explicit approximation: footage establishes a countdown and continuing AI, but actual paid score/life restoration was not observed. Pending/expired/paused offers and failed payments do not debit. An expired station remains out until a new match. Timed expiration overrides offers.

When the last offer expires, results save once and qualifying scores automatically open original three-letter initials. Other results use N for initials. Type A-Z, use arrows/Backspace, Enter to save each, Escape to discard the current draft. Only current-session qualifying top20 human rows are edited; ties/old entries remain safe. Failed writes roll back and allow retry. Immediate restart preserves queued score saves.

Use `--continue-seconds 0` to disable offers. `--continue-delay 1` changes the custom reveal. Raw Match/replay defaults disable offers unless explicitly configured; normal application default is10seconds.

## Operator, saved data and spectator displays

F11 in lobby/results edits starting lives, bonus threshold, time limit, free play, attract sound and AI fill. Up/Down select; Left/Right change; Enter saves; Escape cancels. Changes apply next match. Default3 lives/10000 bonus are documented manual examples; once-only bonus/life cap5 remain adaptation choices. H shows local scores. Idle12-second original instruction/high-score attraction uses configurable sound.

Data: Windows `%LOCALAPPDATA%/NeonNibblers`; Linux `$XDG_DATA_HOME/neon-nibblers` or `~/.local/share/neon-nibblers`. Override `--data-dir PATH` or `NEON_NIBBLERS_DATA`. Failed result writes retry and use a durable pending file when possible. Completely unavailable storage cannot preserve memory-only results across exit. Unreadable cabinet data is preserved and blocks new matches/credit writes until repaired and restarted.

```text
python game.py --untimed --spectator-state live/state.json
python spectator.py --state live/state.json
```

Run the second command separately; move its window to another monitor. Two viewers may share a feed. Each running game should use its own feed path. Default auto mirrors active/continue play and shows rankings otherwise; `--mode game` / `--mode scores` select a view. Exact DX overhead behavior by state remains unknown.

## Mazes, points and powers

| Profile | Observed family | Public lane cells |
|---|---|---|
|0 Golden Rails | D |569|
|1 Violet Crosscurrent | B |569|
|2 Ember Courtyard | C |585|
|3 Cyan Archway | A |582|

These are independently reconstructed observed topologies with original names/palettes. Perspective, hidden endpoints and20px coordinate quantization remain estimates. Four observed families do not prove the complete catalog. Dot-clear transitions and cycle/repeat/random order remain adaptation policies, preserving scores/lives/effects and legal actor positions. Disappearing cells move to the nearest free public lane; this relocation policy is an approximation. Maze changes have a1.1-second visual pulse and staggered collectible-dot refill. Default starts on Cyan.

The actual DX instruction legend in `qcO9tzgsdjo` at0:01/0:03 shows dot10, Gold100, Giant1000. These now have separate score rules. Other item75, ghost200, rival300 and stage500 remain configurable simulation estimates in `score_ledger.DEFAULT_SCORES` / Match score_values. All awards share one event ledger used by HUD/ranking/replay.

| Power | Implemented effect (durations are estimates) |
|---|---|
| Gold Orb | Eat ghosts7s;100points |
| Giant Orb | Grow/eat smaller rivals and ghosts10s;1000points |
| Caffeine | Faster movement7s |
| Smoke Bomb | Immediate cloud plus trail slows nearby ghosts7s; clouds2.5s (trail/timers approximate) |
| Banana Peel | Uncontrolled fast skid2s |
| Lightning | Nearby ghost/rival stun2s |
| Ghost Sheet | Ghost target concealment7s; incidental contact still dangerous |
| Chili Pepper |3s wall-bounded fire, up to5 corridor cells |
| Earthquake | Slow everyone5s |
| Extra Life | One life, cap5 |
| Ghost Magnet | Carry contacted ghosts as weapons7s |

`--tuning tuning.example.json` loads validated partial duration/range/speed/cadence/cap overrides. The guide shows effective durations. Defaults do not claim recovered exact timers. Repeated powers refresh; damage clears effects. Stacking, spawn frequencies/probabilities, house release and combat details retain documented approximations.

## Verification and recordings

Run `python -m unittest discover -v` for the complete automated suite. New checks cover actual visible-body clearance, independent ghost contact at different draw rates, crowd escape, bounded logical/body distance, giant expiry, eight SDL virtual controllers, remapping, disconnects, score recovery and resource limits. Virtual devices do not certify physical USB hardware.

`python check_controllers.py --expected 8` observes the actual configured four directions and Start button. See [controller setup](docs/CONTROLLERS.md) for the supplied Sanwa/USB Pro joystick encoder family, optional mapping and identical-board pairing. Physical testing is requested now but awaits a day when the boards can be connected to this computer. Their actual firmware/IDs/mapping are not assumed.

`python replay.py verify replay_sample.json` checks the current deterministic replay. Explicit `--event-log PATH` retains the entire current-match history for diagnosis; ordinary play retains a bounded recent window while preserving cumulative score accounts. Recording tools also retain their complete traces.

The current videos show automated gameplay in all four maps at 1/2/8 human-designated stations; vacant stations are AI-filled. They are not human fun or hardware tests. Capture with `python record_video.py --players 8 --seconds 6 --reference-blue --output gameplay.mp4 --data-dir capture-data` after installing `requirements-capture.txt`. Optional transition/continue showcases are clearly labelled controlled scenarios.

## Display and storage

The game keeps its original 1280×720 artwork and uses SDL display scaling on supported desktops. Window resizing preserves the logical playfield. If a driver cannot create that renderer it falls back to software; `NEON_NIBBLERS_SOFTWARE=1` explicitly selects compatibility mode. This does not turn the original sprites into native 4K artwork. Paused/help/results screens redraw at up to10Hz while input is processed at60Hz and events trigger immediate redraw. Active play remains60Hz.

Scores are atomically replaced after flushing their data. If the main save fails but the profile directory is writable, `pending-results.json` retains results across restart and is retried without duplicate qualifying scores. When all storage is unavailable, a warning says to keep the game open; memory-only results cannot survive termination. At128 pending matches, new matches stop before charging until storage is restored. Corrupt pending data is preserved and blocks new matches until repaired/restarted. Only one game can use a profile at a time.

The optional spectator viewer reuses unchanged decoded/scaled frames. Feed publication remains optional local JPEG/JSON output; its enabled performance is measured separately.

## Photo map

The user's blue-maze photo is Golden Rails / observed family D. `photo_map_windows.bat` or `sh photo_map_linux.sh` selects that map and palette in development mode. Manual real-controller equivalent: `python game.py --arena 0 --palette 4 --untimed`. Closed gates have continuous yellow striped thresholds, bodies sit in their own pockets, and scores/lives have reserved space. Exact source contours and materials remain approximations.

Historical revision comparisons remain in `docs/audits`; current acceptance is summarized in `docs/PRODUCTION_READINESS.md`. Commercial reference media is not included in the runnable package.
