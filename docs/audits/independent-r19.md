# Independent R19 review — 3 December 2026

Reviewer: DX/reference agent, collaborating with physics implementer and root efficiency/reliability implementer. Current review concerns internal correctness and smoothness, not recovery of unknown commercial DX coefficients. Accepted pace, one-way gates and original graphics remain unchanged by this reviewer.

## Controller findings and fixes

Owned `stations.py`, `check_controllers.py`, `test_controller_review_r19.py`, plus controller-only sections in `game.py` by explicit coordination with its physics owner.

* Fixed the diagnostic accepting any button or secondary hat while gameplay only used primary axes 0/1, first hat and button index 0. Shared four-way mapping now uses the existing .35 deadzone. UI calls index 0 **button 1 (Start)**.
* Added queued primary-axis/hat direction handling. A turn followed by neutral between display polls is retained until a legal movement step, like the existing keyboard tap buffer. Held-state polling still works and neutral does not erase a short tap.
* Caught unplug races during axis/hat reads and refreshed stable station ownership. Disconnection removes stale queued turns for its station. Focus loss clears input state and ignores unfocused movement/button events until focus returns.
* Bounded old disconnected-instance history when its reserved station is reclaimed. Identical-GUID ambiguity and explicit pairing policy remain intact.
* Diagnostic now observes event taps as well as current states, records capabilities and mapping, and tolerates a disappearing device during enumeration/read.

Documentation consulted: [pygame-ce joystick API](https://pyga.me/docs/ref/joystick.html) and [event API](https://pyga.me/docs/ref/event.html). SDL instance identifiers, primary control reads and event handling were checked against these public APIs. Device indices are not treated as persistent identities.

Verification: eleven new controller tests pass on Windows/Pygame CE 2.5.8/SDL 2.32.10. They cover deadzone/cardinal interpretation, primary-hat priority, secondary-input rejection, independent simultaneous taps, diagnostic button false positives, focus, menu isolation, unplug exceptions, bounded reconnect history, and actual SDL virtual-device integration. The latter opens eight real SDL virtual joystick handles, uses SDL-generated Start events to join eight stations and retains eight short axis taps followed by neutral before polling. These are **virtual devices**, not proof of a physical USB model or human button press. Existing diagnostic/hotplug checks also pass. User subsequently reported devices cannot be plugged in today; physical acceptance is still unavailable.

## Independent physics review

Added `test_audit_review_r19.py`. First critical pass found a new recovery regression: in Golden Rails, `(16,1)` moving down against `(16,2)` wanting right, recovery displaced a visible body sideways and subsequent motion cut diagonally back toward its logical endpoint. At tick 24 the body was `(312.3891,30.6271)`, outside legal corridor centerlines. Reported exact reproduction; physics implementer corrected the recovered path to retain necessary corridor junctions. The independent case then passed.

Other independent cases cover initially adjacent 20px same-direction followers without perpetual recoil, a Rush follower preserving order/clearance behind a slower leader, wrapped head-on contact, equal giants growing and expiring, protected ghost modes despite geometric overlap, and identical ghost-eat event ticks under actual App drawing at 30/60/144 Hz. The initial seven physics cases passed after the correction. Two invalid test fixtures (a guessed portal row and nonexistent lane) were corrected; they were not reported as production defects.

## Efficiency/reliability cross-review

Inspected root's SDL scaling fallback, exact static ghost-light cache, AI decision cache keys, three-consumer ledger pruning, durable scores/outbox, bounded receipt retention and spectator-frame cache. The static-light change preserves dynamic feet/eyes/stars rather than quantizing animation. AI cache inputs cover its present policy. Explicit event logging disables pruning; audio/presentation/popup cursors must all consume before normal-runtime pruning.

Found a durable-outbox gap: a newly finished match appended during retry backoff returned before persisting the new pending row. A crash during that backoff could lose that result even when the pending file was writable. Root fixed the early-return path to persist new rows. Independent regression reloads the pending file immediately during a forced 60-second backoff and confirms both old and new results survive. It passes, along with all ten resource tests. No additional concrete defect was found in those reviewed changes at that point.

## Hardware-specific mapping follow-up

User supplied the Sanwa-labelled stick/generic Zero Delay encoder information, but cannot connect the boards today. Fresh primary-source review of SDL issues [3197](https://github.com/libsdl-org/SDL/issues/3197) and [15549](https://github.com/libsdl-org/SDL/issues/15549) confirms that shared USB identifiers do not guarantee a shared mapping for that controller family. No vendor/product identifier was hardcoded or treated as verification of these particular boards.

Added `controller_mapping.py`, `controller-mapping.example.json` and `docs/CONTROLLERS.md`. The active cabinet data folder can now hold a validated mapping file with default, observed-GUID and station-specific overrides. Axes, hat, Start button, inversion and deadzone are configurable; original defaults are preserved. Invalid files warn and fall back atomically. Both gameplay and diagnostics resolve the same mapping. Pairing uses the configured Start button for the target station. The diagnostic reports raw axes/ranges, hats, counts, pressed button numbers and effective mapping, so users need not rewire a START-labelled socket merely to match button index 0.

The final controller module contains fifteen passing tests. Its actual SDL virtual-device test exercises eight alternate-axis devices (axes 2/3, Start index 7, inverted X), not merely the original default layout. The latest combined controller, station, real-SDL reliability and independent audit run passed **41 tests**. Physical USB acceptance remains explicitly unverified.

## Final independent natural geometry sweep

After the physics implementer's logical/visible lag correction, ran twelve independent cases: 1, 2 and 8 actors on all four maps, 720 fixed ticks each, seeds `137 + map`. All passed legal corridor centerlines (allowing only the legitimate owner-gate entry path), equal-body clearance within .05px and a 50px bound on visible-body versus logical-target lag. Maximum observed lag was47.31183px; ordinary gate entry accounts for44.62366px. Each case accrued score. Results: `work/r19-independent-natural-geometry.json`.

This sweep preceded two rare soak-discovered fixes described below; it is not substituted for the final integrated release suite.

## Final critical code pass and fresh visual review

Reviewed the final recovery-debt and same-tick layout-transition changes in `corridor_motion.py` and `game.py`, plus their two targeted regressions. Recovery routes now count toward pending travel, so contact displacement cannot authorize another scoring cell prematurely. Returning along the unchanged target resumes legal waypoints, while a legal collinear outward target can still release the body. Layout replacement now publishes and separates new-map body poses in the transition tick, after assigning legal cells, without running a damage pass. The regressions check both the previously premature dot collection and the previously exposed adjacent-center overlap. No additional concrete objection was found in this code pass. The physics implementer separately reports 216,000 fixed ticks / one simulated hour with zero equal-body overlap violations above .05px and zero public-body lag violations above50.01px; the precise scope and later zero-dt compatibility caveat are retained in `work/verification-r19/physics-soak-verification.json`. This reviewer did not independently rerun that entire hour.

Directly inspected the final rendered `media/all-maps.png` and `media/transitions.png` sheets, all five `contact-0.png` through `contact-4.png` controlled frames, and full-resolution `media/1-1.png`, `media/2-2.png` and `media/8-3.png` under `work/verification-r19/`. The sheets cover all four maps with 1, 2 and8 designated human stations, using automated movement and AI fill where configured. They are not evidence of human keyboard play or connected physical controllers.

* Wall cores and glow remain coherent around exterior corners and interior bends across the blue, violet, amber and cyan map presentations. No new isolated brightness seam or malformed exterior corner was apparent in these inspected frames. Full-resolution inspection supports this finding beyond the small contact-sheet thumbnails.
* All eight starting bays retain the outlined U-shaped pocket and yellow striped threshold. Scores, station prompts and explicit `LIVES` labels clear those pockets and remain legible. The full-resolution samples do not reproduce the previously reported score/gate overlap or missing yellow threshold.
* Controlled normal corner contact and the eight-player corridor crowd show separated or tangent bodies rather than obvious body penetration. The giant/ghost frame records one eaten ghost and shows returning eyes; those eyes are not an uneaten roaming foe. The normal/ghost damage frame shows the player's reduced life count and return to its own bay. Giant shrink timing is established by simulation checks, not a single still.
* Transition samples show wall morph/refill progression with stable station HUD placement and persistent actors. The inspected samples show no new gate/HUD interference. They do not establish every intermediate animation frame or the commercial game's exact relocation and timing rules.

Visual verdict: **no newly observed blocking graphical defect in this final capture set**. This is a bounded review of actual rendered output, not a claim of pixel identity, exhaustive animation coverage, measured fun, audible sound acceptance or unavailable physical USB acceptance. The original-art treatment and previously documented unknown DX timings, impulse coefficients and undocumented rules remain explicit fidelity limits. Root owns final integrated test totals, performance results, video decode verification and packaging.
