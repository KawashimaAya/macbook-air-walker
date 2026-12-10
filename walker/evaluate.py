"""Evaluate without policy updates. Logs use whole-system COM displacement."""

import argparse
import json
from pathlib import Path

import numpy as np
from stable_baselines3 import PPO

from walker.env import LaptopEnv


def rollout(
    policy=None,
    seconds=20,
    seed=100,
    friction=0.65,
    torque=3,
    timestep=0.00125,
    kind="ppo",
    randomize=False,
):
    env = LaptopEnv(
        episode_seconds=seconds,
        friction=friction,
        torque=torque,
        timestep=timestep,
        randomize=randomize,
    )
    obs, _ = env.reset(seed=seed)
    rows = []
    rng = np.random.default_rng(seed)
    for i in range(env.max_steps):
        if kind == "ppo":
            action = policy.predict(obs, deterministic=True)[0]
        elif kind == "passive":
            action = [0.0]
        elif kind == "sine":
            action = [np.sin(2 * np.pi * 1.5 * i * env.dt)]
        elif kind == "random":
            action = [rng.uniform(-1, 1)]
        else:
            raise ValueError(kind)
        obs, r, done, trunc, info = env.step(action)
        rows.append(dict(time_s=(i + 1) * env.dt, reward=r, **info))
        if done or trunc:
            break
    env.close()
    return rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--policy", default="outputs/ppo_rk4/policy.zip")
    p.add_argument("--out", default="outputs/evaluation")
    p.add_argument("--seconds", type=float, default=20)
    args = p.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    policy = PPO.load(args.policy, device="cpu")
    records = []
    import csv

    for kind, mu, dt in [
        ("ppo", 0.65, 0.00125),
        ("passive", 0.65, 0.00125),
        ("sine", 0.65, 0.00125),
        ("random", 0.65, 0.00125),
        ("ppo", 0.0, 0.00125),
        ("ppo", 0.3, 0.00125),
        ("ppo", 0.65, 0.000625),
    ]:
        rows = rollout(policy, args.seconds, friction=mu, timestep=dt, kind=kind)
        name = f"{kind}_mu{mu}_dt{dt}"
        with (out / f"{name}.csv").open("w") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
        r = rows[-1]
        record = dict(
            name=name,
            displacement_m=r["x"],
            mean_speed_m_s=r["x"] / r["time_s"],
            work_j=r["work_j"],
            late_speed_m_s=(r["x"] - rows[len(rows) // 2]["x"])
            / (r["time_s"] - rows[len(rows) // 2]["time_s"]),
        )
        records.append(record)
        print(json.dumps(record), flush=True)
    (out / "summary.json").write_text(json.dumps(records, indent=2))


if __name__ == "__main__":
    main()
