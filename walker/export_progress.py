"""Re-run all saved checkpoints in the SAME RK4 environment for ghost comparison."""

import argparse
import hashlib
import json
from pathlib import Path

import torch
from stable_baselines3 import PPO

from walker.env import LaptopEnv

ROOT = Path(__file__).resolve().parents[1]


def checkpoint_specs():
    specs = [dict(id="untrained", label="未训练", steps=0, stage="initial", path=None)]
    for steps in range(100_000, 600_001, 100_000):
        specs.append(
            dict(
                id=f"pilot_{steps}",
                label=f"{steps // 1000}k · 初训",
                steps=steps,
                stage="pilot",
                path=f"outputs/pilot_implicitfast/ppo_seed7/checkpoints/hinge_{steps}_steps.zip",
            )
        )
    for steps in [100_000, 200_000, 300_000, 400_000]:
        total = 602_112 + steps
        specs.append(
            dict(
                id=f"refine_{steps}",
                label=f"{total / 1e6:.2f}M · 精修",
                steps=total,
                stage="refinement",
                path=f"outputs/ppo_rk4/checkpoints/hinge_{steps}_steps.zip",
            )
        )
    specs.append(
        dict(
            id="final",
            label="最终 · 1.004M",
            steps=1_003_520,
            stage="final",
            path="outputs/ppo_rk4/policy.zip",
        )
    )
    return specs


def load_policy(spec):
    torch.set_num_threads(1)
    if spec["path"]:
        return PPO.load(ROOT / spec["path"], device="cpu")
    env = LaptopEnv(randomize=True)
    model = PPO(
        "MlpPolicy",
        env,
        seed=7,
        device="cpu",
        n_steps=512,
        batch_size=512,
        n_epochs=6,
        learning_rate=3e-4,
        gamma=0.995,
        gae_lambda=0.95,
        ent_coef=0.005,
        policy_kwargs=dict(net_arch=dict(pi=[64, 64], vf=[64, 64])),
    )
    env.close()
    return model


def simulate(spec, seconds=20):
    policy = load_policy(spec)
    env = LaptopEnv(episode_seconds=seconds)
    obs, _ = env.reset(seed=100)
    lid = env.model.body("lid").id
    frames = []

    def record(info):
        return [
            *env.data.xpos[env.base],
            *env.data.xquat[env.base],
            *env.data.xpos[lid],
            *env.data.xquat[lid],
            *env.com(),
            info["x"],
            info["hinge_deg"],
            info["torque_nm"],
            info["work_j"],
        ]

    frames.append(record(dict(x=0, hinge_deg=75, torque_nm=0, work_j=0)))
    for i in range(env.max_steps):
        obs, _, done, truncated, info = env.step(policy.predict(obs, deterministic=True)[0])
        if (i + 1) % 2 == 0:
            frames.append(record(info))
        if done or truncated:
            break
    warnings = int(env.data.warning.number.sum())
    env.close()
    return dict(
        **spec,
        dt=0.04,
        duration=seconds,
        displacement=info["x"],
        work_j=info["work_j"],
        warnings=warnings,
        frames=[[round(float(v), 7) for v in f] for f in frames],
        policy_sha256=hashlib.sha256((ROOT / spec["path"]).read_bytes()).hexdigest()
        if spec["path"]
        else None,
    )


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--seconds", type=float, default=20)
    p.add_argument("--out", default="viewer/data/progress.json")
    args = p.parse_args()
    records = []
    for spec in checkpoint_specs():
        result = simulate(spec, args.seconds)
        records.append(result)
        print(
            f"{result['id']}: {result['displacement']:+.4f} m, warnings={result['warnings']}",
            flush=True,
        )
    path = ROOT / args.out
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(
        json.dumps(
            dict(
                version=1,
                physics="RK4 / 800 Hz, control 50 Hz, mu=0.65",
                comparison="Same reset and corrected physics for all checkpoints; deterministic actions. Training-stage names do not imply monotonic improvement.",
                frame_layout="base_pos[0:3], base_quat_wxyz[3:7], lid_pos[7:10], lid_quat_wxyz[10:14], com[14:17], dx[17], hinge_deg[18], torque_nm[19], work_j[20]",
                checkpoints=records,
            ),
            ensure_ascii=False,
            separators=(",", ":"),
        )
    )


if __name__ == "__main__":
    main()
