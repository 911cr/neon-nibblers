# DX reference and fidelity review — 2 December 2026

Audit baseline: `work/neon-nibblers-repo`, commit `7cfe4da239d2cf3bddeee583bf5d9ba34289ba13`. Reference specialist review, coordinated with the physics specialist. No production source changes made by this reviewer.

## Finding

This is a substantial playable interpretation with the right broad identity and all eleven advertised power categories. It is not a demonstrated exact graphical or behavioral replica. The most useful next improvement is consistent visible contact and separation, not replacing the engine or guessing more commercial constants. The physics reviewer reproduced normal-body overlap; source evidence does not justify a particular replacement bounce impulse.

Preserve accepted user decisions: bright yellow player, one-way bays until respawn, latest user-selected pace, original art/code/audio, and deferred physical controller testing. Do not reintroduce previously declined gameplay recommendations.

## Evidence actually examined this pass

Fresh online research accessed the official Bandai DX parts catalog and the 28-page Bandai CHOMPionship Deluxe operation manual through a distributor mirror. The official-host manual links and YouTube web open failed; no fresh continuous video replay is claimed. I directly re-viewed retained source frames, the user photograph, the original promotional power poster, and prior comparison sheets. Source-time observations below are retained prior continuous observations, rechecked against the saved images, not newly measured frame timings.

* [Official DX catalog](https://bandainamco-am.com/collections/pac-man-battle-royale-deluxe): eight station colors, four-way joystick and FindMyPac/Start parts. This supports discrete cardinal control, not diagonal analog movement or exact buffering policy. Shared SD/DX board compatibility does not establish identical software revisions.
* [Bandai Deluxe operation manual, mirror](https://www.bmigaming.com/Games/Manuals/namco/Pac-Man-Battle-Royale-Chompionship-Deluxe-Video-Arcade-Game-Manual-Bandai-Namco.pdf), PDF pages 13–15: viewed retained page renders `work/dx-manual-13.png` through `-15.png`. Adjustment example shows Deluxe 8-Player, three starting lives and bonus at 10,000. Diagnostic layout shows top stations 4/8/7/3 and bottom 1/5/6/2, matching ours. Once-only bonus, maximum lives, recoil and power timers are not specified by these pages.
* [CHOMP product page hosting the power poster](https://www.gameroomshop.com/products/namco-pac-man-battle-royale-chompionship): directly inspected `work/chomp-power-poster-reference.png`. Its eleven broad effects are listed below in paraphrase. It does not give timings/ranges/stacking.
* [Harold Zheng DX footage](https://www.youtube.com/watch?v=qcO9tzgsdjo): prior continuous review and retained frames at 0:01/0:03, 4:09–4:22, 5:00–5:15. These are the strongest gameplay references already captured. Camera perspective, compression, glare, occlusion and unobserved inputs limit measurements.
* `work/user-gate-reference-r14.png`: directly inspected clear blue-family D photograph. It is strong layout/material evidence, but a static photo cannot prove gate operation or trigger timing.
* `outputs/DX-wall-comparison-r15.png`, `DX-exterior-all-maps-r16.png`, `DX-wall-color-evidence-r15.png`, `DX-power-timing-evidence-r18.png`: directly inspected. The game renders in the first two are historical revisions, not screenshots of today's baseline.

Version discipline: 2011 Battle Royale round-survival descriptions must not override released CHOMP/DX score/life behavior. Several retailer CHOMP listings mix the old last-survivor/five-round description with newer powers. Mega Tunnel Battle/Chomp Champs and PAC-MAN 99 are different games. Do not label facts from those games as DX mechanics.

Confidence: **high** for literal manual/catalog/poster facts, source photo's visible gate/maze features, current code constants and independently reproduced internal geometry defects; **moderate** for four observed topology reconstructions and giant-related wall cycling; **low/provisional** for the single 8–12-second growth estimate and approximate continue interval; **unknown** for exact original input buffering, bounce coefficients, hitboxes, ghost algorithms, power spawn distributions/stacking and paid continuation restoration. No confidence percentage substitutes for missing evidence.

## Graphics, maze and animation assessment

| Area | Supported/implemented | Remaining limitation and smallest useful action |
|---|---|---|
| Maze layouts | Four recognizable observed families; user photo is family D/Golden Rails. Topology is much closer than the early broad-lane prototype. | Complete catalog, exact coordinates, hidden endpoints and stage order are unproven. Keep the four graphs; correct only a reproducible route mismatch from a clear aligned reference. |
| Walls/exterior | Shared supersampled contour material, double exterior/bay edges, uniform joins and rounded corners already replace earlier uneven strokes. | Glow is an authored approximation. Camera blur/glare must not be copied as brightness defects. Compare straight/curve stroke width at equal display scale; avoid globally adding blur. |
| Gates | Photo clearly supports double U pocket plus continuous yellow lip and diagonal dark hatch. Accepted one-way behavior until respawn is implemented. | Photo cannot settle manual release, open-band persistence, delay or return permission. Default and keyboard playtest differ on manual release; retain the explicit profile distinction. |
| Ghost house/tunnels | Double house contour, doorway, wrap lanes and directional eyes exist. Blue bodies inside the house are visible in retained DX frames. | Color does not prove housed ghosts are edible or dangerous. Exact house proportions/release timing and carried poses remain estimates. |
| Players | Eight station colors, spherical shading, mouth motion, directional face, growth/death/arrival and larger-body collision exist. | Original face, lighting and silhouettes differ. Mouth motion is a sine at 22 radians/s (~3.5 cycles/s); that is not a measured cabinet curve. An opaque collision disc deliberately includes mouth space, a sensible readability policy but not proven DX geometry. |
| Ghost art | Procedural dome, moving skirt, directional eyes, blue and returning-eye states. | Current edible ghost retains the ordinary eye layout; exact frightened expression/flashing and normal proportions have not been recovered from clear state strips. Require clear state evidence before a cosmetic rewrite. |
| Power art | All categories have recognizable original symbols; banana was separately improved after feedback. | Reference icons and our art are not identical. Keep silhouette clarity at actual 720p/1080p size, especially smoke/peel/lightning amid effects. |
| Wall color | Retained 5:07 amber, 5:08 red with red giant, 5:10 blue with red+blue giants, 5:11 red/purple transition support giant-related cycling. | Current 1.25-second sorted-station cycle, immediate changes and base-color reversion are authored. A maze change alone is not the supported trigger. Three-or-more giant ordering and expiry behavior remain unknown. |
| Maze transition | Prior 5:00–5:05 shows C→D while amber persists, without general respawn. Existing continuous relocation/pulse/refill captures that broad idea. | 1.1 seconds, shrink/grow curves, midpoint relocation, exact final-dot trigger and 500-point award are unverified. Do not overwrite these with guessed values. |
| HUD | Station ordering and color identities match the manual; scores/lives have reserved bounds. Current captures explicitly say LIVES 3/4 rather than relying only on historical life dots. | Exact DX typography/orientation/layout is not identical. Verify readability at intended display distance, not only pixel bounds. |
| Audio | Original per-event sound system exists, with priority for meaningful events. | Not the commercial audio mix; audibility, speaker balance and event readability have not been personally validated in this review. Synthetic audio initialization is not listening evidence. |

## All eleven powers: scope versus evidence

Values below were read from current `gameplay_tuning.py`/`game.py`; they describe our implementation, not recovered DX constants. Repeat timed pickups refresh their effect; unlike effects can coexist. Duration and stacking need separate verification, not a blanket inventory approval.

| Source category / internal name | Supported broad purpose | Current behavior and unresolved details |
|---|---|---|
| Gold / Crown | Eat ghosts | 7 seconds, collector-specific eating; global blue presentation. Whether every player can eat blue ghosts is unresolved. |
| Green / Titan | Grow and eat ordinary rivals/ghosts | 10 seconds, continuous body-disc rival contact, larger rendering, wall tint. Prior orange sequence bounds a single growth interval roughly 8–12 seconds; 10 is provisional. Blanket damage immunity and equal-giant rules remain authored. |
| Caffeine / Rush | Speed up | 7 seconds, .10075 seconds/cell versus .155 normal (~1.54x speed). Exact ratio and combinations unverified. |
| Smoke / Mist | Smoke slows ghosts | Immediate cloud plus 7-second trail; clouds last 2.5 seconds, radius 2, half-speed roaming ghosts. Burst is supported; persistent trail and numbers are not established. |
| Banana / Slick | Uncontrolled skid | 2 seconds, faster travel, held direction until blocked then random legal turn. This approximates the broad effect; detailed control lock and ratio unknown. |
| Lightning / Spark | Zap nearby foes/rivals | 2-second stun within Manhattan radius 8. Source does not specify radius, geometry, through-wall behavior, immunity or exact damage semantics. |
| Ghost sheet / Veil | Ghosts ignore player | 7-second targeting exclusion; physical contact still harms. Source hiding statement does not establish immunity. |
| Chili / Flare | Burn nearby foes/rivals | 3-second forward ray through 5 legal cells, stopped by walls; damage currently uses logical positions. Shape, length, duration and interaction priority unverified. |
| Earthquake / Quake | Slow everyone | 5 seconds, doubles travel interval for players/roaming ghosts. TNT slowing everyone is intended broad behavior. House/returning-eye exceptions and stacking are custom. |
| Extra life / Heart | Add a life | One life up to cap 5; score 75. Cap/score unverified; at cap there is no life gain. |
| Ghost magnet / Lure | Carry ghost as weapon | 7 seconds, capture on contact and carry ahead. Capture count/range, release, victim interaction and power priority not established. |

Power generation remains an explicit approximation: corner Gold and central Green starts, three other initial items, new item every 3 seconds, maximum 12, equal category selection. Current keyboard profile moves items every .528 seconds rather than base .60. These settings strongly affect fun and encounter density; they are not certified by having all icons present.

## Movement, collisions and ghost behavior

Current normal player/roaming-ghost travel is .155 seconds per 20px step (~6.45 dot spacings/second), selected by the user's keyboard feedback. Both use the same base interval. This supersedes the older provisional four-dot/second footage estimate. Ghost route, stops, release and slowdowns can still make pursuit feel easier than equal nominal speeds suggest.

The ghost policy is four ghosts, nearest legal-distance target with 70% chase/30% random selection, avoidance of needless reversal, flee preference against the chosen powered target, .9/.6-second initial stagger and 1.2-second recovery. These are reasonable independent rules, not recovered DX personalities. There is no evidence for importing the classic game's Blinky/Pinky/Inky/Clyde formulas here.

The physics specialist found normal-body residual overlap despite successful grid separation: a corner example reportedly retains ~5.716px overlap for 95/120 ticks, and a constructed crowd can reach 20px. These are internal visible-body inconsistencies, not measured differences from commercial recoil. Giant bites already use continuous body circles and wall-mask line-of-sight. Normal bumps, ghost damage and fire still use different contact geometry in places. See the physics report for executable repro and severity.

Smallest defensible improvement: extend the existing shared body-pose/contact representation to normal pair separation, preserving legal corridor motion, one impact/recoil per approach, held-input recovery and wall/tunnel constraints. First verify same-direction following, stationary junction blockers, giant growth, opposing giants, eight-body crowds and restored control after separating. Do not replace this with unconstrained two-dimensional rigid-body physics: it could introduce wall cutting and lose the maze feel.

A deeper cross-review challenge was sent to the physics specialist: retain complete geometric separation without reintroducing repetitive bounce under held pressure, or bouncing followers simply because their centers are fewer than two grid cells apart. No currently isolated DX contact sequence establishes a numeric restitution, displacement or contact latch duration.

## Scoring and flow

Source instruction legend supports ordinary dot 10, Gold 100 and Green 1000. Current other pickup 75, ghost 200, rival 300 and stage 500 are estimates. A retained transition includes a 3000 popup but does not establish recipient, multiplier or universal stage bonus, so simply changing 500→3000 would be unjustified.

Manual example supports three starting lives and bonus threshold 10,000; current settings match. Once-only bonus, five-life cap, retained score on continue, three-letter initials and restoration to configured lives are custom policies. Approximate 10-second continue countdown is supported by footage; one-second reveal, payment acceptance and post-expiry availability are not fully observed. Default 180-second score attack is an adaptation; life-survival is available explicitly. These modes must remain distinguished when comparing pacing.

## Critical second pass and release judgment

1. Broad-effect descriptions are insufficient to certify detailed power parity. Neither passing tests nor matching power count fills that gap.
2. A blue ghost sprite does not prove global edibility; a colored ghost during growth does not by itself disprove the power, since flashes/overlapping timers can coexist.
3. A static photo cannot prove one-way release, collision timing or source input response. Preserve the user's accepted one-way behavior without labeling it recovered fact.
4. Historical sheets cannot be presented as fresh baseline screenshots. Current output was reviewed separately as recorded below.
5. Performance and functional correctness are separate from fidelity and subjective fun. Parent owns fresh performance runs; this reviewer has not claimed CPU/memory numbers or new passing tests.
6. No architecture rebuild is supported by the evidence. Focus on reproducible contact defects, bounded rendering costs and consistent state-to-animation mapping. Avoid speculative changes to all timings simultaneously.

Production approval is withheld for exact-match claims. Playability can be improved and verified independently of unavailable cabinet internals. Physical devices remain deferred as requested; audible sound and sustained human fun/latency still need real play. No research browser windows were opened by this agent, so none require closure.

## Fresh native render cross-check

Parent supplied unchanged-HEAD native captures during this audit. I directly viewed `work/expert-audit-20261202/eight-stations.png`, `eight-stations-1080p.png`, `one-human-seven-bots.png` and `two-human-no-bots.png`. These are current automated gameplay captures; 1+7 and 8 differ from the 2-player/no-bot setup. They are not human fun tests.

The current family-D walls have continuous, visually even bright cores and soft glow; exterior pocket joins are coherent. Every closed bay visibly includes the yellow striped threshold. Scores clear the pockets, and LIVES 3/4 is explicit. Yellow remains saturated. Relative spacing matches the broad structure of the user's photo. I do not see grounds for rebuilding those wall/gate systems. Accurate source bloom, exact contours and character shading remain unverified; the photo contains camera artifacts our clean render should not reproduce.

The two-player screenshot shows a blue ghost visibly inside the pink giant's mouth. A still alone cannot distinguish a protected ghost state or a brief legitimate contact frame. The physics specialist independently reproduced a *roaming stunned ghost* overlapping a moving Titan for 14 ticks (about .233 seconds), reaching 29.71px overlap before logical contact resolved, using a conservative 15px ghost-body proxy rather than claiming an exact ghost silhouette. I inspected that probe: the protected-house exception cannot explain its roaming-ghost result. That controlled evidence establishes the internal delayed ghost-contact issue; the screenshot illustrates why it is perceptually distracting. The proposed fix needs simulation-owned ghost poses, since current visual ghost tracks depend on draw calls. Do not substitute a render-frame query into simulation.

The deeper normal-contact review also checked wall-mask visibility and a stable same-direction follower control: the corner overlap has a clear centerline, whereas the three-cell-separated control retained a 26px gap and zero bumps. I challenged the next regression set to include adjacent-cell followers too: those must gain nonpenetration without constant new impulses. This strengthens the recommendation to add continuous overlap/reservation while preserving the existing no-repeat-recoil policy. It still does not recover commercial bounce coefficients.
