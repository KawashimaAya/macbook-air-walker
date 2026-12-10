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
