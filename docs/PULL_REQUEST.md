## A MacBook that scoots by flapping its screen

This introduces a complete, reproducible hinge-only locomotion experiment: a free-floating laptop learns to move through ground contact using one hypothetical powered display hinge. The final PPO policy travels **2.638 m in 20 seconds** under the nominal simulation settings. An original detailed Blender model replays the recorded physics at real time.

The project is deliberately playful: **No legs. Just hinge.** Stock MacBook hardware has no hinge motor; this repository simulates one.

## Implementation

- MuJoCo: 6 floating-base degrees of freedom plus 1 hinge, 1.24 kg total assumed mass, bounded ±3 Nm torque, gravity and frictional contact. No external push or root-position controller.
- Gymnasium environment and PPO training with randomized initial opening and friction, saved configuration, episode/update logs, intermediate checkpoints and final weights.
- Whole-system COM displacement reward and measurements, avoiding screen-only COM shifts as an unlimited reward source.
- Deterministic evaluation against passive, fixed sine and seeded random torque; lower-friction, near-zero-friction and half-timestep checks.
- Detailed original Blender scene with 295 objects / 197 mesh objects: filleted unibody, staggered keyboard and legends, trackpad, USB-C/charge/headphone insets, camera notch, dual hinges, feet and screws.
- Actual 50 Hz body-pose export, replayed every second sample at 25 fps. Included clean detailed video, telemetry dashboard, MuJoCo preview, still and GIF.
- MIT license, installation/reproduction instructions, model/methods, numerical limitations, results, experiment log, PR template and GitHub Actions physics checks.

## Results and controls

Each row is one fixed-start 20-second trajectory; these are not independent trained-agent replicates.

| Condition | COM travel | Mean speed |
|---|---:|---:|
| Final PPO / friction 0.65 | 2.638 m | 0.1319 m/s |
| Passive | 0.018 m | 0.0009 m/s |
| Fixed 1.5 Hz sine torque | 0.875 m | 0.0437 m/s |
| Seeded random torque | -0.490 m | -0.0245 m/s |
| PPO / configured friction 0 | -0.010 m | -0.0005 m/s |
| PPO / friction 0.30 | 2.875 m | 0.1437 m/s |
| PPO / half timestep | 2.496 m | 0.1248 m/s |

Full telemetry: `outputs/evaluation/`. Final weights: `outputs/ppo_rk4/policy.zip`. Training lineage: 602,112 pilot + 401,408 refinement transitions, seed 7. No seed search or checkpoint selection by evaluation performance.

## An observed failure, retained in the record

The initial implicitfast / 2.5 ms pilot produced substantial spurious horizontal drift with near-zero friction. The accepted environment uses RK4 / 1.25 ms. The 4-second sinusoidal COM check now passes 0.0002 m tolerance. Original pilot checkpoints, logs and failed-condition evaluations remain in `outputs/pilot_implicitfast/`, followed by unchanged-policy transfer tests in `outputs/rk4_transfer/`.

The final half-timestep evaluation is about 5.4% lower than nominal, and the full 20-second near-frictionless test retains about 1 cm drift. Both remain disclosed. The sine controller has comparable late speed, so the results do not establish superiority over optimized periodic control.

## Validation

- `python -m unittest discover -s tests -v`: 4 passing physical/API checks (Gym contract, single internal actuator / mass, torque bound, near-frictionless COM).
- `ruff check walker tests scripts`: passed.
- `python -m walker.evaluate`: all 7 comparisons completed and recorded.
- Editable package installation and model XML loading: passed on macOS ARM64 / Python 3.12.
- Blender 4.5.3 LTS from the official download server, SHA256 verified; product still and all 400 animation frames rendered successfully.
- Encoded/inspected 16-second videos: detailed 1280×720 at 25 fps, dashboard 1600×900 at 25 fps, direct MuJoCo 1280×720 at 50 fps.
- Manually inspected representative model, dashboard and result-figure renders.
- Remote CI status is recorded by the PR checks; local success is not a claim that CI has run.

## Evidence and review map

Start with `README.md`, `media/walker_preview.gif`, `media/experiment_dashboard.mp4`, and `docs/RESULTS.md`. Physics/reward: `walker/env.py`; training/evaluation: `walker/train.py` and `walker/evaluate.py`; full parameter and provenance discussion: `docs/MODEL_AND_METHODS.md`; procedural visual rig: `scripts/blender_scene.py`; complete chronology: `docs/EXPERIMENT_LOG.md`.

## Limits

This is one training lineage in an uncalibrated rigid-body model. Inertias, mass split, friction, contact compliance and motor capability are assumptions. Adjacent base-lid self-contact is simplified, and soft joint limits can briefly overshoot. The detailed Blender mesh is a visual rig over the documented collision surrogate. Real hardware, electrical efficiency, motor thermal limits, uneven ground, disturbance recovery, novelty and conference readiness are untested. No Apple CAD, logos, wallpaper or third-party model assets are included.
