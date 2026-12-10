# Experiment log

Date: 2026-12-10 (Asia/Shanghai).

## 001 — Scope and environment

- Goal: a funny, genuinely simulated laptop that moves by actuating its hinge.
- User removed the smooth-floor requirement and clarified that publication talk was a joke.
- No real MacBook actuation is attempted; stock MacBook hinges have no motor.
- Installed MuJoCo, Gymnasium, Stable-Baselines3/PyTorch, Matplotlib and FFmpeg (via imageio-ffmpeg) into a local `.venv`.
- Full 3D free body, gravity, Coulomb contact, one hinge motor; no commanded root translation or external propulsion.
- Dimensions approximate a 13-inch M2 Air (304.1 × 215 mm), total mass 1.24 kg. Base/lid mass split, inertias, contact friction and 3 Nm motor are uncalibrated assumptions.
- The motor is hypothetical. Neither hardware feasibility nor Apple product accuracy is claimed.
- GitHub publication and a complete pull request explicitly requested. CLI currently has no authenticated account; checking the existing browser session while local work continues.

## 002 — Initial PPO pilot and an important failed check

- Seed 7, eight environments, 602,112 transitions, CPU, 316.86 seconds wall time.
- Pilot: implicitfast, 2.5 ms physics, 20 ms control; dense reward for forward whole-system COM displacement.
- Pilot deterministic rollout moved 2.453 m in 20 s at friction 0.65.
- **Rejected as the final physics configuration:** zero-friction sinusoidal actuation drifted 0.201 m in 4 s. Step-halving reduced drift, indicating a numerical integration artifact.
- Tried normal-only contacts and multiple integration schemes; RK4 at 1.25 ms reduced the same 4 s drift to approximately 0.000034 m. This sanity check now passes a 0.0002 m tolerance.
- Original pilot checkpoints, episode logs, progress, and evaluations retained in `outputs/pilot_implicitfast/`. No unsuccessful result removed or relabelled as the final run.

## 003 — RK4 transfer and policy refinement

- Switched to RK4, 1.25 ms physics, 20 ms control; no root forces or trajectory edits added.
- The pilot policy transferred to RK4 and moved 2.388 m in 20 s. Full evaluation retained in `outputs/rk4_transfer/`.
- Continuing PPO for 400,000 requested transitions from the pilot checkpoint, in the corrected environment. This is sequential refinement, not an independent training seed.
- Tests: Gym API contract, one internal actuator / 1.24 kg total mass, motor torque limit, near-frictionless COM check.
- Offscreen MuJoCo rendering and FFmpeg encoding successfully tested on macOS ARM64.

## 004 — Final refinement and complete evaluation

- Completed RK4 refinement: 401,408 transitions in 517.67 seconds. Combined lineage: 1,003,520 transitions, one training seed (7).
- Final deterministic nominal test: 2.6379 m in 20 s, 0.1319 m/s average. Late speed: 0.1358 m/s.
- Half-timestep test: 2.4956 m; configured-zero-friction residual: -0.0101 m. The approximately 5.4% timestep sensitivity remains disclosed.
- Full passive / sine / seeded-random / lower-friction trajectories retained. Sine torque has competitive late speed; no claim of optimized-baseline superiority.
- Final weights, intermediate checkpoints, raw rollout/update logs, results table and vector plots retained.

## 005 — Detailed visual model and original assets

- User requested an elaborate, academically presented but intentionally useless device.
- Installed Blender 4.5.3 LTS from its official download server, verified the official SHA256 checksum, and ran it in background mode. Software stays outside version control.
- Created the complete visual model procedurally: filleted unibody, keyboard recess, staggered keycaps/legends, trackpad seam, front lip, ports/tongues/contacts, dual hinge barrels, display glass/rim/notch/camera, feet and screws.
- Model scene: 295 objects, 197 mesh objects. Saved editable `.blend`; original screen artwork packed inside. No Apple logo, wallpaper, downloaded CAD or third-party mesh used.
- Visual body transforms replay recorded MuJoCo states, one frame for every two 50 Hz samples, 25 fps in real time. No root motion authored by hand.
- Generated 16-second detailed replay, a telemetry dashboard, product still, source texture, and reproducible scene/encoding scripts.
- Distinguished the screen's decorative schematic waveform from actual dashboard telemetry.
- Browser authorization repeatedly succeeded on the website but failed to persist in CLI due transient transport failures / expired device flow. No credentials or codes are stored in this repository.

## 006 — Publication preparation

- GitHub device authorization successfully persisted in GitHub CLI for KawashimaAya. No credentials committed.
- Removed the local absolute project path from shared test/render stdout logs; all numeric results and warnings retained.
- Ruff passed; 4 physics/API tests passed; all video dimensions, durations and frame rates verified.
- Detailed replay and dashboard both contain 400 frames at 25 fps (16 s), original MuJoCo preview 800 frames at 50 fps (16 s).
