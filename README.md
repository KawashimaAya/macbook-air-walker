# MacBook Air Walker

**No legs. Just hinge.** A laptop learns to scoot by aggressively opening and closing its screen.

一个靠开合屏幕在地上扑腾的 MacBook。离谱的机器人，认真的仿真。

## Open the experiment / 打开实验

On this Mac, double-click **`启动实验室.command`** in the project folder. It starts a local-only service and opens **http://127.0.0.1:8765/** in the default browser. The terminal window can then close. From a terminal on a fresh checkout, install the dependencies below and run:

```bash
python -m walker.lab --open
```

The terminal-style console includes a rotatable black-screen model, world-fixed XYZ axes with metre ticks, a 0.25 m floor grid, 12 checkpoint stages, synchronized translucent Ghost Mode, scrubbing, playback speed, camera views, live numerical tables, angle/torque traces and a phase portrait. **“在本机重新运行此策略”** loads the selected PPO weights and actually recomputes the simulation locally. Playback of recorded results is available immediately; this is not a live training run.

**“导出视频”** renders 500 deterministic samples at 25 fps into a 20-second H.264 MP4, with world axes, ghost comparison, state table and dynamic plots. It does not rely on a wall-clock screen recording. Exported output is `viewer/assets/ghost_terminal.mp4` (generated locally); the delivered video is [media/ghost_terminal.mp4](media/ghost_terminal.mp4). Temporary PNG frames stay under ignored `outputs/tmp/`.

![Terminal-style Ghost comparison, actual checkpoint trajectories](media/ghost_terminal.png)

For the editable black-screen Blender scene, double-click **`打开Blender模型.command`** or open `models/macbook_air_detailed.blend` directly in Blender. Its animation timeline contains the recorded final-policy replay.

The local service binds to loopback only. Three.js and the model are vendored in this repository, so viewing does not require a CDN. Python/MuJoCo are needed for local inference and video encoding. The browser viewer uses Three.js; the separate detailed product video uses Blender EEVEE. Blender-style scene controls are visual conventions, not a claim that the browser is running Blender.

![A detailed Air-inspired laptop in the simulation laboratory](media/detailed_model_hero.png)

![Actual learned locomotion, replayed in Blender at simulation speed](media/walker_preview.gif)

**Measured result:** the final PPO policy moves **2.64 m in 20 s** in the nominal setup, using a single hypothetical ±3 Nm hinge motor. The half-timestep check gives 2.50 m. See [full results and controls](docs/RESULTS.md).

This is a playful MuJoCo + PPO experiment. A free-floating 3D laptop has one powered hinge. Moving the lid changes its mass distribution; reaction torque, gravity, and frictional ground contact produce motion. There is no external push, moving floor, root-position controller, or animation keyframe driving locomotion.

## Quick start

Python 3.12 recommended. The delivered run used macOS ARM64 / CPU.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
python -m unittest discover -s tests -v
```

`requirements-lock.txt` records the training runtime environment. The project pins direct dependencies in `pyproject.toml`. Optional formatting checks: `pip install -e '.[dev]'` then `ruff check walker tests scripts`.

## Model

| Parameter | Value | Status |
|---|---:|---|
| Footprint | 304.1 × 215 mm | Approximate 13-inch M2 Air envelope |
| Total mass | 1.24 kg | Nominal reference |
| Base / lid mass | 0.94 / 0.30 kg | Assumed split |
| Powered degrees of freedom | 1 hinge | Hypothetical motor |
| Motor torque limit | ±3 Nm | Assumed, deliberately lively |
| Opening range | 0.04–2.36 rad (2.3–135.2°) | Soft joint limits |
| Friction coefficient | 0.65 nominal | Assumed ordinary floor |
| Physics / control | RK4 at 800 Hz / torque at 50 Hz | Numerical design |
| Episode length | 10 s training; 20 s evaluation | Fixed protocol |

The original MacBook has **no powered hinge**. This is a fictional motorized laptop, not software that makes real Apple hardware walk. No independent moving ballast is modeled: its center of mass changes through lid articulation. Decorations are massless and non-colliding; collision boxes, rubber feet, and fixed component inertias govern physics. The base-lid collision pair is excluded (adjacent joint bodies), so closed-shell self-contact is simplified.

## Learning

PPO observes base height/orientation/velocity, hinge angle/speed and the previous action. It commands normalized hinge torque. Reward uses whole-system center-of-mass displacement along +X with small torque and action-change penalties. Training randomizes initial hinge angle and contact friction (±15%). A lid-only COM shift cannot earn sustained forward progress.

```bash
# Fresh training in corrected RK4 physics
python -m walker.train --steps 600000 --out outputs/new_run --seed 7

# Recreate the historical pilot (its numerical weakness is documented)
python -m walker.train --steps 600000 --seed 7 \
  --integrator implicitfast --timestep .0025 --out outputs/reproduced_pilot

# Reproduce the delivered two-stage history (the original pilot is retained)
python -m walker.train --steps 400000 \
  --resume outputs/pilot_implicitfast/ppo_seed7/policy.zip \
  --out outputs/reproduced_refinement
```

Training writes configuration, all PPO update metrics, every completed episode, intermediate snapshots and the final policy. A requested step count is rounded up to a full PPO rollout. Delivered results are one training lineage, not a multi-seed benchmark.

## Evaluate and render

```bash
python -m walker.evaluate --policy outputs/ppo_rk4/policy.zip
python -m walker.render --policy outputs/ppo_rk4/policy.zip --out media/macbook_walker.mp4
```

Evaluation includes passive, fixed sine, seeded random torque, lower-friction, near-zero-friction, and half-timestep checks. The camera follows the robot, but the floor stays fixed. Videos play at simulation speed with measured COM travel, hinge angle, torque and work overlays. This fast preview renderer uses MuJoCo itself. FFmpeg comes from `imageio-ffmpeg`.

Headless Linux may need `MUJOCO_GL=egl` and system EGL libraries for rendering. Physics tests do not require a renderer. macOS rendering was tested offscreen; the interactive viewer, if used, should be launched with MuJoCo's `mjpython`.

## Detailed model and laboratory replay

The editable [Blender scene](models/macbook_air_detailed.blend) contains a rounded aluminium enclosure, staggered keycaps and individual key legends, glass trackpad, display notch/camera, USB-C and magnetic-charge insets, headphone port, hinge barrels, feet and underside screws. The screen is now powered-off black glass. Including world coordinate axes, ruler ticks and labels, the scene has 341 objects / 223 mesh objects. This visual detail does not change the collision model used for training.

- [Detailed replay, 16 s / 25 fps / real time](media/macbook_walker_detailed.mp4)
- [Laboratory dashboard with actual telemetry](media/experiment_dashboard.mp4)
- [MuJoCo preview with direct simulation overlays](media/macbook_walker.mp4)
- [Parameter definitions, equations and rendering provenance](docs/MODEL_AND_METHODS.md)
- [Recorded results, vector PDF and raw data](media/experiment_results.pdf)

![Recorded training and evaluation results](media/experiment_results.png)

To rebuild with [Blender 4.5 LTS](https://www.blender.org/download/lts/4-5/) installed (set `BLENDER` to its executable; macOS example below):

```bash
python -m walker.export_replay
python scripts/make_screen_texture.py
BLENDER='/Applications/Blender.app/Contents/MacOS/Blender'
"$BLENDER" --background --python scripts/blender_scene.py -- \
  --mode animation --engine BLENDER_EEVEE_NEXT --width 1280 --height 720
python scripts/compose_video.py
# Optional high-quality product still; also saves the editable scene
"$BLENDER" --background --python scripts/blender_scene.py -- \
  --mode still --width 2000 --height 1250 --samples 48
python -m walker.plots
```

The animation replays recorded MuJoCo base/lid transforms. It never generates replacement motion or advances its own rigid-body solver. The camera follows the COM while the metrology floor and XYZ ruler stay fixed. The display is black; dashboard curves use recorded telemetry. Earlier commits retain the original decorative screen and product video.

To regenerate all 12 checkpoint comparisons and the browser visual asset:

```bash
python -m walker.export_progress
"$BLENDER" --background --python scripts/export_viewer_model.py
```

Checkpoint comparisons share identical RK4 physics, reset state, friction and deterministic action selection. The initial policy is reconstructed from seed-7 initialization (no step-zero weights were saved). Six pilot checkpoints, four refinement checkpoints, and the final checkpoint are retained. Progress is not monotonic; all recorded checkpoints are shown without selection by performance. Phase velocity and reported COM velocity use finite differences at 40 ms and are labeled as such; they are sampled descriptors, not exact substep derivatives.

## Audit trail

- [Experiment log](docs/EXPERIMENT_LOG.md): chronology, assumptions, failures and fixes.
- [Model and methods](docs/MODEL_AND_METHODS.md): physical versus visual geometry, coordinate system, exact parameters, reward and caveats.
- `outputs/pilot_implicitfast/`: initial pilot, including the failed zero-friction configuration.
- `outputs/rk4_transfer/`: unchanged pilot policy evaluated with corrected physics.
- `outputs/ppo_rk4/`: subsequent PPO refinement, raw logs and checkpoints.
- `outputs/evaluation/`: final measured trajectories and comparison summaries.
- `outputs/replay/trajectory.json`: recorded physics poses replayed by Blender.
- `viewer/data/progress.json`: all 12 same-environment trajectories plus source-checkpoint SHA256 hashes.
- `viewer/vendor/`: Three.js 0.180.0 modules and upstream MIT license.
- `media/`: rendered simulation, not AI-generated motion.
- Git commits and the pull request preserve implementation milestones.

## Scope and credits

This is a comic simulation prototype. No real-hardware validation, multi-seed performance claim, research novelty claim, or conference-readiness claim is made. Component inertias, contact compliance, friction, torque-speed behavior, backlash and motor heating are uncalibrated. The model can tumble and strike the floor; hardware survival is outside the experiment.

Built with [MuJoCo](https://mujoco.org/), [Gymnasium](https://gymnasium.farama.org/), [Stable-Baselines3](https://stable-baselines3.readthedocs.io/) and [PyTorch](https://pytorch.org/). No Apple assets or logos are included; the device is assembled from original primitive geometry. MacBook Air is an Apple trademark; this project is unaffiliated. MIT license covers this project's code and original assets; dependencies retain their own licenses.
