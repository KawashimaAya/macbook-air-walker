"""Train PPO on the single powered hinge, retaining snapshots and raw logs."""

import argparse
import json
import time
from pathlib import Path

import torch
from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import CheckpointCallback
from stable_baselines3.common.vec_env import DummyVecEnv, VecMonitor

from walker.env import LaptopEnv


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--steps", type=int, default=600_000)
    p.add_argument("--seed", type=int, default=7)
    p.add_argument("--envs", type=int, default=8)
    p.add_argument("--out", default="outputs/ppo_rk4")
    p.add_argument("--resume")
    p.add_argument("--integrator", default="RK4", choices=["RK4", "implicitfast"])
    p.add_argument("--timestep", type=float, default=0.00125)
    args = p.parse_args()
    torch.set_num_threads(1)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "config.json").write_text(json.dumps(vars(args), indent=2))
    env = VecMonitor(
        DummyVecEnv(
            [
                lambda: LaptopEnv(
                    randomize=True, integrator=args.integrator, timestep=args.timestep
                )
                for _ in range(args.envs)
            ]
        ),
        filename=str(out / "episodes"),
    )
    model = (
        PPO.load(args.resume, env=env, device="cpu")
        if args.resume
        else PPO(
            "MlpPolicy",
            env,
            seed=args.seed,
            device="cpu",
            verbose=1,
            n_steps=512,
            batch_size=512,
            n_epochs=6,
            learning_rate=3e-4,
            gamma=0.995,
            gae_lambda=0.95,
            ent_coef=0.005,
            policy_kwargs=dict(net_arch=dict(pi=[64, 64], vf=[64, 64])),
        )
    )
    from stable_baselines3.common.logger import configure

    model.set_logger(configure(str(out), ["stdout", "csv"]))
    start = time.time()
    model.learn(
        args.steps,
        callback=CheckpointCallback(
            save_freq=max(100_000 // args.envs, 1),
            save_path=str(out / "checkpoints"),
            name_prefix="hinge",
        ),
    )
    model.save(out / "policy")
    (out / "runtime.json").write_text(
        json.dumps(
            {
                "wall_seconds": time.time() - start,
                "actual_steps": model.num_timesteps,
                "integrator": args.integrator,
                "physics_timestep": args.timestep,
            },
            indent=2,
        )
    )
    env.close()


if __name__ == "__main__":
    main()
