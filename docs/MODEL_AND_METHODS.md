# Hinge-only locomotion of an Air-inspired laptop

## Intent

An intentionally useless robot, implemented as a real contact-dynamics and reinforcement-learning experiment. The rendered device is an original Air-inspired parametric model, not an Apple CAD file or a validated digital twin. The motorized hinge is hypothetical.

## Coordinate system and degrees of freedom

World +Z is up, +X is the rewarded travel direction, and Y spans the keyboard width. The base is a free rigid body with three translations and three rotations. The display adds one revolute degree of freedom, with axis (0, -1, 0) in the base frame. Thus the system has **seven physical velocity coordinates and one actuator**. Opening the lid changes the whole-system center of mass and creates reaction torque on the base; there is no separately controlled ballast.

The system has the usual constrained rigid-body form:

\[
M(q)\ddot q + h(q,\dot q) = S\tau + J_c(q)^T\lambda_c,
\qquad |\tau|\le3\;\mathrm{Nm}.
\]

Ground reaction forces, including tangential contact friction, are external to the laptop. The hinge torque is internal. In the ideal zero-friction limit, hinge motion cannot accelerate the horizontal center of mass of the entire laptop. This distinction motivates the numerical sanity check.

## Parameters and provenance

| Quantity | Implemented value | Interpretation |
|---|---|---|
| Base collision box | 0.215 × 0.3041 × 0.009 m | Air-inspired rectangular surrogate |
| Lid collision box | 0.208 × 0.3041 × 0.004 m | Rectangular surrogate |
| Base mass | 0.94 kg | Assumed component split |
| Lid mass | 0.30 kg | Assumed component split |
| Total mass | 1.24 kg | Nominal 13-inch Air reference |
| Base COM, local | (0.012, 0, 0) m | Assumed forward offset |
| Lid COM, local | (0.102, 0, 0) m | Assumed |
| Base principal inertia | (0.00727, 0.00363, 0.01089) kg m² | Fixed approximate rigid-body values |
| Lid principal inertia | (0.00231, 0.00111, 0.00342) kg m² | Fixed approximate rigid-body values |
| Hinge pivot | (-0.104, 0, 0.0062) m | Base-local |
| Hinge opening limits | 0.04 to 2.36 rad | Soft MuJoCo limits |
| Hinge damping / armature | 0.025 Nm s/rad / 0.00015 kg m² | Assumed |
| Actuator | Direct hinge torque, ±3 Nm | Ideal torque source; no motor speed/heating model |
| Sliding friction | 0.65 nominal | Isotropic, assumed |
| Contact | condim=3, elliptic cone | Coulomb approximation |
| Contact solref | (0.008, 1) | Soft contact time scale/damping |
| Contact solimp | (0.95, 0.99, 0.001) | MuJoCo impedance parameters |
| Integrator | RK4, 0.00125 s | 16 physics steps per control step |

Width/depth and nominal total mass use a 13-inch M2 Air as a reference. Shell thickness, closed-stack thickness, mass split, inertias and individual feature dimensions are **not measurements of a retail device**. The rounded Blender shell follows the bounding envelope of the physics surrogate. The rendering deliberately improves the visual shape without silently changing the trained contact geometry or reporting it as a higher-fidelity physical model.

Collision is limited to the base/lid boxes and four feet; the adjacent base-lid pair is excluded. This avoids joint-adjacent self-collision, but simplifies closing contact. Soft joint limits can briefly overshoot their nominal range during impacts. Decorative meshes, keys, ports, lettering, screws and floor markings exert no force. Feet and shell share the same nominal sliding-friction setting. MuJoCo applies a small internal lower bound to friction, so a configured value of zero is a near-frictionless numerical test.

## Policy and optimization

The action is a scalar a in [-1,1], converted to tau = 3a Nm. The 14-dimensional observation includes base height, base rotation projected onto the vertical, world angular/linear velocity, sin/cos of hinge opening, hinge speed and the preceding action. Some velocities are clipped before reaching the policy. Absolute world X position and elapsed time are not observed.

Reward per 20 ms control interval:

\[
r_t=12\Delta x_{\mathrm{COM}}-5\times10^{-5}\tau_t^2
     -10^{-4}(a_t-a_{t-1})^2.
\]

COM is computed over both massive bodies. A stationary base merely changing lid angle cannot accumulate unlimited translation reward.

PPO uses separate 64–64 actor/critic MLPs, learning rate 0.0003, gamma 0.995, GAE lambda 0.95, entropy coefficient 0.005, eight synchronous environments, 512 steps/environment/rollout, minibatches of 512, six optimization epochs and default PPO clipping of 0.2. Training episodes last 10 s. Initial opening is 75° ±0.12 rad; friction is multiplied by U(0.85,1.15). All training in this release is one seed-7 lineage. The ideal symmetric setup does not establish robustness to roll, yaw, uneven terrain or real-world disturbances.

## Recorded training history

1. Pilot: implicitfast, 2.5 ms physics, 602,112 transitions. Its zero-friction check exposed unacceptable drift. Retained for inspection; not the accepted physics configuration.
2. Transfer: evaluated the unchanged pilot policy in RK4, 1.25 ms physics.
3. Refinement: resumed that policy in RK4 for 401,408 additional transitions, for **1,003,520 total transitions**. PPO's iteration counter restarts in the second run; optimizer history continues from the checkpoint. This is not a second independent seed.

No search over seeds or hidden selection of a favorable checkpoint was used. The delivered policy is the final refinement checkpoint.

## Evaluation and limitations

Deterministic actions, fixed initial opening of 75°, no reset randomization, 20 s rollouts. Passive, 1.5 Hz full-amplitude sine and seeded uniform random torque are transparent illustrative baselines, not exhaustively optimized competitors. Sensitivities include lower friction and half the physics timestep. Each primary comparison is a single trajectory, not a mean over independent trained agents.

Whole-system COM travel is the principal outcome. Late speed compares the second half of the trajectory, helping distinguish sustained locomotion from an initial transient. Logged absolute mechanical work approximates the integral of |tau times hinge angular velocity|, sampled at physics steps; it is not electrical energy use or a calibrated motor-efficiency model.

The nominal final policy moves 2.638 m in 20 s; the half-timestep result is 2.496 m (about 5.4% lower). This sensitivity remains disclosed. Near-zero-friction residual travel is about -0.010 m in 20 s. The short 4 s sinusoidal sanity check passes a 0.0002 m tolerance. Neither check proves numerical exactness.

## Rendering provenance

MuJoCo supplies body positions, body quaternions, joint state, COM and telemetry at 50 Hz. Blender replays every other recorded pose at 25 fps. There is no independent Blender rigid-body simulation, procedural root propulsion, invented gait, speed-up, or generated video. The editable `.blend` includes the exact replay keyframes and packed original screen texture. Camera motion follows the COM; the floor and its 0.125 m grid remain fixed in world coordinates.

The current scene uses powered-off black glass. Earlier commits retain the decorative screen, whose waveform was marked SCHEMATIC. Current dashboard plots and numeric overlays use real recorded telemetry. Technical illustrations and product stills are labeled as visual/model views, separate from empirical trajectories.

## Checkpoint Ghost Mode and terminal analysis

`python -m walker.export_progress` re-evaluates 12 policies in the same 20-second RK4 environment. Source files and SHA256 hashes appear in `viewer/data/progress.json`. All trajectories start at the identical physical state; no lateral lane offsets or normalized displacement are introduced. Six pilot checkpoints and four refinement checkpoints supplement the final model. A seed-7 initialization reconstructs the untrained network because step-zero weights were not saved. This reconstructed policy is explicitly distinguished from a historical checkpoint.

The browser uses a Z-up glTF export of the Blender visual rig with a black screen. Saved poses have MuJoCo quaternion order w,x,y,z, converted to Three.js order x,y,z,w when applied. Positions and quaternions interpolate between 25 Hz samples for interaction. World metre axes, ground grid, starting marker, COM trail and displacement marker remain spatially registered. Ghosts share physical coordinates; when a ghost COM is within 0.045 m of the primary, its overlapping mesh is temporarily suppressed to avoid flicker. Its trajectory, checkbox and numerical result remain available.

The local inference endpoint accepts only a whitelisted checkpoint ID, binds to 127.0.0.1 and rejects a different browser Origin. It loads the saved PPO checkpoint and re-simulates. It does not train or update weights. The viewer state table shows displacement, finite-difference COM velocity, COM height, hinge angle, finite-difference hinge velocity, torque and recorded absolute work. The instantaneous power descriptor is |sampled torque × finite-difference hinge speed|; it is an estimate from 40 ms samples, not electrical power. Feature plots use recent 4 s windows. The phase portrait connects sampled angle–angular-velocity pairs; no spectral or causal claim is made.

The Ghost MP4 export samples 500 states at t=0, 0.04, …, 19.96 s, renders each frame and encodes at 25 fps. Thus the 20-second video duration is independent of compute speed. The last frame precedes the exact t=20 s endpoint; the interactive endpoint table reports the complete 20 s trajectory. Browser rendering uses Three.js, with terminal/Blender-view conventions; separate product rendering uses actual Blender EEVEE/Cycles. Both are disclosed in output labels and documentation.
