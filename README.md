# MacBook Air Walker

**No legs. Just hinge.** A laptop learns to scoot by aggressively opening and closing its screen.

一个靠开合屏幕在地上扑腾的 MacBook。离谱的机器人，认真的仿真。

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

The editable [Blender scene](models/macbook_air_detailed.blend) contains a rounded aluminium enclosure, staggered keycaps and individual key legends, glass trackpad, display notch/camera, USB-C and magnetic-charge insets, headphone port, hinge barrels, feet and underside screws. Its original screen texture is packed into the `.blend`. The scene has 295 objects, including 197 mesh objects. This visual detail does not change the collision model used for training.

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

The animation replays recorded MuJoCo base/lid transforms. It never generates replacement motion or advances its own rigid-body solver. The camera follows the COM while the metrology floor stays fixed. The decorative waveform on the laptop screen is marked **SCHEMATIC**; dashboard curves are real telemetry.

## Audit trail

- [Experiment log](docs/EXPERIMENT_LOG.md): chronology, assumptions, failures and fixes.
- [Model and methods](docs/MODEL_AND_METHODS.md): physical versus visual geometry, coordinate system, exact parameters, reward and caveats.
- `outputs/pilot_implicitfast/`: initial pilot, including the failed zero-friction configuration.
- `outputs/rk4_transfer/`: unchanged pilot policy evaluated with corrected physics.
- `outputs/ppo_rk4/`: subsequent PPO refinement, raw logs and checkpoints.
- `outputs/evaluation/`: final measured trajectories and comparison summaries.
- `outputs/replay/trajectory.json`: recorded physics poses replayed by Blender.
- `media/`: rendered simulation, not AI-generated motion.
- Git commits and the pull request preserve implementation milestones.

## Scope and credits

This is a comic simulation prototype. No real-hardware validation, multi-seed performance claim, research novelty claim, or conference-readiness claim is made. Component inertias, contact compliance, friction, torque-speed behavior, backlash and motor heating are uncalibrated. The model can tumble and strike the floor; hardware survival is outside the experiment.

Built with [MuJoCo](https://mujoco.org/), [Gymnasium](https://gymnasium.farama.org/), [Stable-Baselines3](https://stable-baselines3.readthedocs.io/) and [PyTorch](https://pytorch.org/). No Apple assets or logos are included; the device is assembled from original primitive geometry. MacBook Air is an Apple trademark; this project is unaffiliated. MIT license covers this project's code and original assets; dependencies retain their own licenses.
