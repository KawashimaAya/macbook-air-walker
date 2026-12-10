## Terminal experiment console, world rulers, and checkpoint ghosts

The original tracking-camera video made absolute travel hard to judge and did not expose the training checkpoints interactively. This adds a double-click local launcher, a black-screen model with world-fixed XYZ rulers, and a terminal-style experiment console. Select any of **12 policy stages**, overlay synchronized translucent ghosts from the same initial state, inspect numerical state and feature plots, or actually re-run the chosen PPO weights on the local CPU.

The new delivered Ghost MP4 shows the reconstructed initial policy, 200k/400k pilot checkpoints, and final policy in the same world coordinate system. Every frame comes from measured poses; recording speed is fixed by sampling, not browser wall-clock performance.

## User-facing behavior

- `启动实验室.command` starts a loopback-only Python service and opens the default browser. `打开Blender模型.command` opens the editable source scene.
- 3D XYZ axes in metres, 0.25 m floor grid, start marker, COM trail, displacement marker, orientation gizmo; perspective/side/top/full-trajectory cameras, orbit/pan/zoom and optional follow.
- Black powered-off glass replaces the decorative desktop in the browser asset and re-rendered Blender scene/videos.
- All 12 stages are available: a seed-7 reconstructed initial policy, six saved pilot checkpoints, four refinement checkpoints, and final weights. Historical stage selection controls the solid model; checkboxes control translucent ghosts. All re-evaluated in identical RK4 physics with identical resets.
- Monospace terminal/ASCII presentation, explicit experiment panels and units, live state table, latest-4-second angle and torque traces, finite-difference phase portrait, recorded training curve and checkpoint comparison table.
- “在本机重新运行此策略” performs actual inference and MuJoCo simulation, then plays the new trajectory. It does not retrain.
- “导出视频” renders 500 states at 25 fps into a 20 s H.264 MP4 with coordinates, synchronized ghosts, state table and dynamic plots.
- Local Three.js 0.180.0 modules/model/data are bundled with upstream MIT attribution. No CDN is needed.

## Evidence and validation

- Recomputed every checkpoint for 20 s; **all 12 produced zero MuJoCo warnings**. Stored trajectories include source policy paths/hashes and 501 states each.
- Initial, 100k and 200k policies travel about 0.018, 0.017 and 0.022 m. At 300k/400k: 1.279/1.909 m. Final: 2.638 m. Nonmonotonic later checkpoints remain visible.
- Actual browser controls exercised: initial/final stage selection, timeline to t=20 s, side/full-trajectory views, live final-policy rerun and complete video export.
- Independent local rerun: **all 501 sampled final-policy frames equal the stored viewer replay exactly**.
- Python tests: **6 passing**, including original physics checks plus checkpoint provenance and local endpoint request boundaries.
- Ruff, JavaScript module parse and shell launcher syntax checks passed.
- Updated Blender animation: all 400 frames successfully rendered; black screen / coordinate rulers visually inspected.
- MP4 metadata verified: Ghost 1800×1080 / 25 fps / 20 s; Blender detailed and dashboard 16 s / 25 fps. Representative images, axes, state labels and plots manually inspected.
- CI must pass before merge; remote success is not inferred from local checks.

## Data/physics details

The initial network is reconstructed using seed 7; no step-zero checkpoint was saved. Historical pilot checkpoints were trained under the previous implicitfast configuration and are evaluated here under corrected RK4 physics. All comparison rows are single deterministic rollouts, not independent trained replicates.

No trajectory normalization or lane offsets are applied. To avoid overlapping-mesh flicker, ghost geometry within 0.045 m COM distance of the main model is temporarily hidden; its trail/table/result remain. Soft joint-limit overshoots remain in replay and angle plots. COM and angular velocities use finite differences at 40 ms; the power value is a sampled estimate, not electrical power.

The browser is Three.js/WebGL, while separate product video uses actual Blender EEVEE. These are explicitly distinguished. The editable model adds visual axes but retains the same trained collision dynamics. The new terminal style is not claimed to meet a particular venue's figure requirements.

## Review map

- `walker/export_progress.py`, `viewer/data/progress.json`: checkpoint evaluation and provenance.
- `walker/lab.py`: local-only service, whitelisted inference and deterministic frame/MP4 export.
- `viewer/app.js`, `viewer/index.html`, `viewer/style.css`: state playback, ghosts, cameras, analysis and terminal presentation.
- `scripts/export_viewer_model.py`, `scripts/blender_scene.py`: original black-glass model asset and coordinate rulers.
- `media/ghost_terminal.mp4`, `media/ghost_terminal.png`: delivered result.
- `docs/GHOST_LAB.md`, `docs/MODEL_AND_METHODS.md`, `docs/EXPERIMENT_LOG.md`: usage and full disclosure.
