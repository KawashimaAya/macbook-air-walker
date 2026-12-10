# Hinge Lab — terminal experiment console

## Open

On the prepared Mac, double-click `启动实验室.command`. A local-only service starts in the background and the default browser opens http://127.0.0.1:8765/. Its terminal window may then close. On another computer, install Python 3.12 and the project dependencies, then use `python -m walker.lab --open`.

`打开Blender模型.command` opens the editable source scene. The console itself is a Three.js viewer using a glTF export, while the separate detailed movie is rendered in Blender. Both use the same MuJoCo poses.

## Controls

| Control | Behavior |
|---|---|
| Stage tile | Makes that checkpoint the solid main model |
| Tile checkbox | Includes/excludes that checkpoint as a translucent ghost |
| Ghost Mode | Turns all selected ghosts on/off |
| Play / Space | Plays/pauses simulation time |
| Timeline | Scrubs all models to the same simulation time |
| R / reset arrow | Returns to the initial state |
| 0.25×–2× | Changes playback speed without recomputing the trajectory |
| Perspective / side / top | Camera presets |
| Full trajectory | Fixed overview of the full displacement, no following |
| Follow | Moves the camera with the primary COM; world axes stay fixed |
| Grid / wireframe | Visual inspection aids |
| Local rerun | Actually loads the selected PPO weights and re-simulates on CPU |
| Export video | Deterministic 500-frame rendering and FFmpeg MP4 encoding |

Drag to orbit, right-drag to pan, wheel to zoom. The XYZ orientation gizmo is a camera-direction guide; the metre rulers in the scene are world-fixed measurements. Floor grid spacing is 0.25 m. The numeric displacement is whole-system COM X displacement relative to its initial position, not screen-edge movement.

## Data panels

The state table reports simulation time, finite-difference COM velocity, COM height, hinge angular velocity, recorded absolute mechanical work, and estimated absolute mechanical power. Dynamic plots show hinge angle, applied torque, and angle–angular-velocity phase portrait over the latest four seconds. Derivatives use 40 ms finite differences; power uses the sampled torque and angular velocity estimate. They should not be interpreted as exact physics-substep values or electrical measurements.

The training curve shows recorded 100-episode mean reward from the original single training lineage. Selecting a stage moves its marker on the curve. Checkpoint comparison values are individual deterministic 20 s trajectories in the same corrected RK4 environment. The initial network is reconstructed from seed 7; no historical step-zero checkpoint was saved.

The nominal opening range is a soft joint constraint. Recorded negative angle excursions in intermediate policies remain visible; the graph covers -25 to 145 degrees rather than clipping those overshoots. The 3D replay preserves those states, including simplified base-lid self-contact.

## Export provenance

`media/ghost_terminal.mp4`: terminal-style comparison, 1800×1080, H.264, 25 fps, 20 s. The delivered recording compares the reconstructed initial network, 200k and 400k pilot checkpoints, and the final 1,003,520-transition policy. More stages are available interactively.

The export samples t=0, 0.04, …, 19.96 s. Rendering may take longer than playback; each sample has one output frame, so playback speed remains 1× regardless of compute speed. Exported local files land in `viewer/assets/ghost_terminal.mp4`; source PNGs remain under ignored `outputs/tmp/export_<timestamp>/`. A new export replaces the local generated MP4, while the delivered file under `media/` remains versioned.

The separate 16 s `media/macbook_walker_detailed.mp4` and `media/experiment_dashboard.mp4` were re-rendered with black glass and world coordinate rulers in actual Blender EEVEE. Their camera follows the final model; the Ghost comparison uses a fixed overview. The terminal visual style is a presentation choice, not a claim of meeting a specific publication's artwork rules.
