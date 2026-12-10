# Production Candidate 1 verification — 3 December 2026

**Life-survival correction, 9 December 2026:** new profiles and the packaged keyboard preset no longer use an arbitrary 180-second match cutoff. Saved operator limits remain explicit choices. The lobby now describes life survival correctly. Reference evidence and the still-unresolved DX transition trigger/bonus are documented in [DX_DOTS_AND_TIMER.md](DX_DOTS_AND_TIMER.md). Existing videos and endurance measurements below predate this default change and are not new footage or commercial-rule verification.
**Gate hotfix, 9 December 2026:** the local playtest exposed a logical collision check treating private bay occupants as public-lane obstacles. That check now excludes private bays. The 22 focused contact/review checks passed, including all eight bays on all four maps in both directions and normal contact after exit. The packaged demonstration replay is refreshed for the corrected behavior. The measurements and 426-test totals below describe the December 3 baseline; the hotfix adds two tests. Existing gameplay videos illustrate that baseline, not a new gate-specific recording. Physical/cabinet acceptance limits below still apply.

The reproduced contact, input, performance and save-reliability defects identified in the December audit have been fixed and retested. This is a production candidate, not completed physical cabinet acceptance or an exact DX replica.

## Contacts and input

Normal bodies now separate along legal corridor paths, including corners and crowded lanes, without repeated recoil while held together. Followers retain order. Logical movement cannot collect distant dots while the visible body is blocked. Same-tick layout changes publish separated poses. Ghost movement and contact share the fixed simulation clock with drawing, so a vulnerable roaming ghost cannot remain inside a giant while waiting for a grid-cell trigger. Protected house/return states and respawn shields still apply. Giant shrink finishes when its power expires. Original art, accepted pace and one-way gates are preserved.

USB axes/hat taps are buffered even if released before polling. Disconnect races, stale focus input and misleading diagnostic passes were corrected. Gameplay and the checker share configurable axes, hats, inversion, deadzone and Start mapping. Eight real SDL virtual joystick handles passed simultaneous join/input checks, including alternate axes 2/3 and Start index 7. These are virtual devices, not eight physical boards. The user's Sanwa/USB Pro joystick Zero Delay encoders cannot be connected today; no USB identifier or mapping is assumed from a seller label. [Controller setup](CONTROLLERS.md).

## Correctness and duration checks

* Final complete suite: **426 passed on Windows Python 3.14.2** (105.861 seconds) and **426 passed on Ubuntu Python 3.12.3** (113.019 seconds), pygame-ce 2.5.8. Raw logs are in [verification-r19](verification-r19).
* Independent reviewer added adversarial corner, follower, tunnel, growth, protected-ghost and 30/60/144 Hz drawing cases. Their review found a diagonal recovery defect and an outbox persistence gap; both were fixed and their regressions passed. [Independent review](audits/independent-r19.md).
* Final integrated accelerated hour: 3,600 simulated seconds in 256.95 real seconds, 378 automatic continues, all four maps, all eleven powers, reconciled scores, no sampled overlap or off-lane positions. Geometry in this harness was sampled once per simulated second.
* Separate stricter physics probe: 216,000 fixed ticks, every tick checked, zero equal-body overlap above .05px and zero public-body lag above 50.01px. The later zero-dt rendering compatibility correction is separately covered by the final complete suite. [Physics report](audits/physics-r19.md).
* Integrated hour retained 2,676 ledger events and discarded 68,134 already-consumed entries. Working memory rose from 140.7 MB initially to 211.0 MB at ten simulated minutes and 221.8 MB at 55 minutes as caches filled. Rendering was sampled at 1 Hz: this does not establish an hour of native rendering or an eight-hour cabinet session.
* The current 720-frame deterministic replay reproduces 426 events. Explicit event recording retains complete history; routine play prunes only after audio, popup and presentation consumers catch up.

## Native display performance

Each row uses the actual application loop and SDL display, 1,201 loop frames (about 20 seconds), with automated movement. The first three cases deliberately traverse all four maps. One-player uses seven AI fill opponents, two-player has no fill, and eight-player uses eight actors. Other cases stay on the first map. The spectator case enables actual image/state export. Hardware scaling retains a 1280×720 logical canvas at larger output sizes. Cases run sequentially in one process, so later cases reuse warm caches. This measures display intervals, not physical input latency. WSLg is not a standalone production Linux cabinet.

| System | Case | Average FPS | p99 frame ms | Worst ms | CPU, one core |
|---|---|---:|---:|---:|---:|
| Windows | one-player | 60.22 | 20.31 | 31.605 | 39.3% |
| Windows | two-players | 60.65 | 18.133 | 19.423 | 31.7% |
| Windows | eight-players | 60.26 | 20.301 | 21.578 | 38.5% |
| Windows | eight-1080p | 60.46 | 20.332 | 22.438 | 29.6% |
| Windows | eight-4k | 60.73 | 20.041 | 27.315 | 28.7% |
| Windows | eight-spectator | 60.42 | 20.314 | 21.913 | 33.4% |
| Ubuntu/WSLg | one-player | 61.72 | 19.448 | 85.823 | 78.0% |
| Ubuntu/WSLg | two-players | 61.99 | 17.578 | 146.385 | 70.7% |
| Ubuntu/WSLg | eight-players | 61.95 | 19.458 | 68.398 | 77.3% |
| Ubuntu/WSLg | eight-1080p | 61.7 | 19.759 | 84.672 | 88.6% |
| Ubuntu/WSLg | eight-4k | 45.23 | 29.295 | 148.228 | 321.6% |
| Ubuntu/WSLg | eight-spectator | 55.46 | 34.662 | 79.254 | 69.3% |

The preceding same-PC Windows 4K audit measured 38.44 FPS and 98.6% of one CPU core; the candidate measured 60.73 FPS and 28.7%. Windows paused drawing fell from roughly 60 Hz/24.7% of one core to 9.06 Hz/4.5%; input polling remains at 60 Hz. Paused draw intervals are deliberately longer and must not be counted as gameplay hitches. GPU/display buffers increase memory use at high resolution; this change is not a claim that all resource metrics decreased. Full measurements include memory, actual window dimensions and driver in the linked JSON files.

WSLg remains a performance limitation: its 4K run reached 45.23 FPS with a 148.23 ms worst interval; spectator export reached 55.46 FPS. Isolated hitches also occurred at lower resolutions. These do not meet a strict uninterrupted 60 FPS cabinet target. Target Linux graphics hardware and spectator storage must be measured before production approval; use the tested 720p/1080p window sizes for the current Linux playtest.

Static ghost lighting retains exact pixels in the tested golden images while caching reusable work. AI decisions reuse results only when their actual inputs match. Spectator viewers avoid re-decoding unchanged images. SDL scaling has a software fallback (`NEON_NIBBLERS_SOFTWARE=1`). No extra input thread was needed.

## Saves and release artifacts

Cabinet writes flush before atomic replacement. Score receipts are bounded while retaining high-score identities. Failed results use a durable pending outbox when storage is writable, including new results arriving during retry backoff. The queue blocks new matches at its limit. An unreadable cabinet file is preserved and blocks new matches/credit writes until repaired and restarted. The existing single-writer profile lock remains. Total storage failure cannot preserve memory-only results through power loss.

The ZIP contains original source, pinned requirements, Windows/Linux launchers, tests, replay, controller mapping example and instructions. It requires Python and first-run dependency installation; it is not a standalone EXE. BUILD_INFO.json records the source commit and hashes. Archive CRC, source hashes and tests from the extracted package are checked separately at delivery.

Updated videos: [1 designated player](images/r19-1-player.mp4), [2 designated players](images/r19-2-player.mp4), [8 designated players](images/r19-8-player.mp4), and [controlled contact checks](images/r19-contact-check.mp4). The first three cover all four maps and a labelled forced transition; they use automated inputs, with AI fill in the one/two-player videos. The separate native two-player performance case has no fill. Videos were fully decoded and sampled across maps/transitions; the independent reviewer inspected those sheets and full-size frames. No new blocking graphical defect was observed in that bounded review.

## Acceptance still outstanding

1. Connect the actual USB encoders: check every direction/Start, simultaneous input, disconnect/reconnect and identical-board pairing on the intended computers. Confirm real missing-device warnings and keyboard fallback. Software/virtual tests cannot complete this hardware check.
2. Listen to the audio on intended speakers and conduct a real multiplayer playtest for responsiveness and enjoyment. Automated simulations do not prove subjective fun.
3. Clean install and run an extended wall-clock session at the cabinet's actual resolution on intended Windows/Linux hardware, with consecutive matches, continues, powers, score persistence and restarts. The accelerated hour and short native benchmarks are different tests.
4. Keep the fidelity claim accurate: original graphics/audio and inferred power timing, scores, AI, bounce coefficients, map catalog/order and paid continue policies are documented in [DX release status](DX_RELEASE_STATUS.md). Neither successful tests nor expert agreement establishes an exact commercial replica.

No research browser windows were opened during this fix cycle.
