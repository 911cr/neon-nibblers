# Physics implementation and verification — 3 December 2026

Implemented on the shared `work/neon-nibblers-repo` checkout. Parent owns the final complete regression, native profiling, packaging and publication. This document reports only the physics specialist's implementation and checks. No claim of recovered commercial DX constants is made.

## Changes

1. Equal-body logical reservations now use wall-aware Euclidean geometry, including the open corners that truncated graph distance missed.
2. Fixed-step body movement is constrained against other equal-sized/powered participants. The existing corridor track is checkpointed and re-sampled to the first contact, so clipping follows real waypoint segments and wrapped tunnels rather than a diagonal shortcut. Existing one-impact/recoil latches remain responsible for bounce. Same-direction following does not manufacture repeated impulses.
3. Initially overlapping bodies and simultaneous growth recover along legal cardinal public corridors. Recovery retains a compact return route for subsequent turns. Private bays are excluded, and bodies on opposite sides of a wall do not interact.
4. A blocked physical body now prevents its logical position from advancing arbitrarily. The next cell can publish when the current tick can complete the prior physical path. A legal collinear outward redirection still lets a body settled past its old center escape. This prevents distant invisible dot collection and unbounded waypoint queues.
5. Ghost corridor tracks moved into the fixed-step simulation. Rendering reads these poses. Normal damage, Crown/Titan eating, Lure capture and carried-ghost hits share visible body contact with wall/tunnel checks. House, leaving, eyes and entering states retain their exclusions. Respawn immunity and once-only awards remain intact.
6. Titan shrinks during its final active quarter-second and reaches normal radius at expiry. The effect duration is not extended. Ghost and player track checkpoints are included in deterministic snapshots.

Files: `player_contacts.py`, `corridor_motion.py`, physics/ghost-render portions of `game.py`, new `test_contact_consistency_r19.py`. Other agents made separate controller, rendering, resource and score-persistence changes in this same checkout.

## Measured outcomes

| Reproduction | Before | After |
|---|---|---|
| Equal normals at open corner | 95/120 overlapping frames,5.716px penetration | Zero overlapping frames; one bump event |
| Eight-player opposing crowd then same-direction release | 1499 overlapping-pair frames,19.996px maximum penetration | Zero overlapping-pair frames; queue can move away |
| Titan expiry | Radius35 after effect had ended | Radius17 at expiry |
| Ghost contact | Logical-cell trigger allowed substantial visible overlap | Shared simulation-body trigger; tests assert event occurs before a living roaming ghost remains visibly intersecting |
| Natural eight-player30s×4maps | First implementation attempt exposed unbounded body/grid divergence | Zero off-lane public-body frames and zero equal-body overlap; maximum measured lag44.624px during50px gate entry |

## Critical second-pass discoveries and fixes

- The reference specialist independently found an initial-junction overlap followed by a turn that caused diagonal motion. Fixed by retaining legal recovery return waypoints; the exact fixture is in their independent `test_audit_review_r19.py`.
- Parent challenged whether visual clipping could allow logical targets to run away. A natural eight-player sweep confirmed that flaw in the first implementation attempt. Step readiness and legal outward redirection corrected it. The new test runs7200 fixed ticks across all four maps, checking body clearance, centerline legality, bounded position lag and continued scoring.
- A first readiness rule stopped packed queues from escaping because a recovered body attempted to return to an old center behind it. Collinear redirection now cancels that obsolete backtracking; the crowd release test verifies forward progress.
- Preserved the legacy first recoil when two actors actually claim the same cell. Same-direction proximity alone does not repeatedly generate recoil. Separated same-direction controls retain their spacing and speed.

## Tests run

- New physics module:10 meaningful cases, including the7200-tick natural sweep.
- Combined physics/independent-review/legacy critical-contact run:29 tests passed in11.006s after the final compatibility correction.
- Earlier larger focused run:96 tests,95 passed; its only failure was the legacy same-cell initial-recoil expectation, corrected and included in the passing29-test rerun.
- Independent DX specialist review tests challenge adjacent followers, faster followers, tunnel contact, equal-giant growth/expiry, protected ghost states, and identical ghost event ticks under actual30/60/144Hz drawing.
- Additional post-handoff stress probes: two growing giants at a junction, eight simultaneous growing giants, and adjacent followers at a terminal wall followed by escape. All stayed on public corridor centerlines; worst numerical overlap was less than0.00008px.
- `git diff --check` reported no whitespace errors.

Root must run the full suite after integration and measure native costs. The solver is bounded for at most eight actors; normal movement does not enter its expensive correction loops unless actual overlap occurs.

## Scope retained

The exact source game's bounce impulse, ghost contact shape and all timing constants remain unmeasured. Our solid circular player contact includes open mouth space intentionally, consistent with the user's expectation that touching the large character should count.

Flare's existing logical ray length/damage cells and cosmetic mouth connector were not broadened. The audit identified that as a further consistency-review area, not a reproduced separate harmful defect; changing every flame pixel into damage would be an additional rule change. Spark/Mist radii and other published tuning estimates also remain unchanged. Physical controller validation remains a production check.

## Extended soak follow-up

Parent's initial one-hour accelerated soak found two rare sampled overlaps and66.67px public body/grid lag. Those findings prevented release and triggered a deeper all-tick reproduction, rather than changing tolerances.

1. At363.633 simulated seconds, seed317's stage12 transition had settled a body32.2px behind its logical center. `pending_distance` incorrectly excluded the retained recovery route, allowing publication of another scoring cell and50.043px lag. Recovery paths now count as movement debt and resume toward the current endpoint under ordinary contact clipping; outward redirection remains available.
2. At209.617 seconds after that fix, the stage7→8 swap discarded the resolved tracks after combat and exposed adjacent20px logical centers for one rendered frame, causing14px overlap. The transition now initializes and separates new-map physical poses in that same tick, without new damage or scoring events. The before-fix diagnostic is `verification-r19/physics-transition-failure-beforefix.json`.
3. Existing zero-time render tests uncovered compatibility requirements: a zero-dt redraw retains the published presentation position, and initializing a previously untracked body at zero time preserves its fallback powered shape instead of restarting growth. Both original assertions remain intact.

Final focused run:44 tests passed in13.045s, including new regressions `test_growth_recovery_debt_cannot_publish_another_scoring_cell` and `test_layout_swap_publishes_separated_bodies_before_next_tick`.

The exact seed317 App8-demo/untimed/automatic-continue path then completed **216,000 fixed ticks /3,600 simulated seconds**, checking every tick: **zero equal-body overlaps exceeding0.05px and zero public body/grid lag exceeding50.01px**. This is stricter sampling than the initial one-Hz soak. Initial50px gate approach was excluded from the public-lag check as in the parent probe. The running process loaded the two substantive contact fixes before the final zero-time compatibility adjustments; those adjustments do not alter its positive-time App simulation path and are separately covered by the44 passing tests. Parent owns the final complete integrated regression and native runs.
