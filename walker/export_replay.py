"""Export exact 50 Hz body poses for downstream visual-only replay."""

import argparse
import json
from pathlib import Path

from stable_baselines3 import PPO

from walker.env import LaptopEnv


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--policy", default="outputs/ppo_rk4/policy.zip")
    p.add_argument("--seconds", type=float, default=16)
    p.add_argument("--out", default="outputs/replay/trajectory.json")
    args = p.parse_args()
    policy = PPO.load(args.policy, device="cpu")
    env = LaptopEnv(episode_seconds=args.seconds)
    obs, _ = env.reset(seed=100)
    lid = env.model.body("lid").id
    rows = []
    for i in range(env.max_steps):
        obs, _, done, truncated, info = env.step(policy.predict(obs, deterministic=True)[0])
        rows.append(
            dict(
                time_s=(i + 1) * env.dt,
                base_pos=env.data.xpos[env.base].tolist(),
                base_quat=env.data.xquat[env.base].tolist(),
                lid_pos=env.data.xpos[lid].tolist(),
                lid_quat=env.data.xquat[lid].tolist(),
                com=env.com().tolist(),
                qpos=env.data.qpos.tolist(),
                **info,
            )
        )
        if done or truncated:
            break
    path = Path(args.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rows, separators=(",", ":")))
    print(f"Exported {len(rows)} physics states to {path}")
    env.close()


if __name__ == "__main__":
    main()
