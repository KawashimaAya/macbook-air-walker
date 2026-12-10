"""Render actual physics states; overlays never modify the robot trajectory."""

import argparse
import json
from pathlib import Path

import imageio.v2 as imageio
import mujoco
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from stable_baselines3 import PPO

from walker.env import LaptopEnv


def font(size):
    for path in [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size=size)


def render(policy_path, out_path, seconds=16, width=1280, height=720, kind="ppo", seed=100):
    env = LaptopEnv(episode_seconds=seconds)
    obs, _ = env.reset(seed=seed)
    policy = PPO.load(policy_path, device="cpu") if kind == "ppo" else None
    renderer = mujoco.Renderer(env.model, height=height, width=width)
    camera = mujoco.MjvCamera()
    camera.type = mujoco.mjtCamera.mjCAMERA_FREE
    camera.distance = 1.05
    camera.azimuth = 122
    camera.elevation = -24
    camera.lookat[:] = [0, 0, 0.10]
    path = Path(out_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    writer = imageio.get_writer(path, fps=50, codec="libx264", quality=8, macro_block_size=1)
    frames = []
    metrics = []
    for i in range(env.max_steps):
        action = policy.predict(obs, deterministic=True)[0] if policy else [0.0]
        obs, r, done, trunc, info = env.step(action)
        camera.lookat[:] = [env.com()[0], env.com()[1], 0.10]
        renderer.update_scene(env.data, camera=camera)
        rgb = renderer.render()
        im = Image.fromarray(rgb)
        draw = ImageDraw.Draw(im, "RGBA")
        draw.rectangle([0, 0, width, 104], fill=(12, 19, 30, 225))
        draw.text(
            (34, 19),
            "MacBook Air  /  NO LEGS. JUST HINGE.",
            font=font(30),
            fill="white",
        )
        draw.text(
            (36, 65),
            "PPO policy  |  1 motor  |  simulated physics  |  real-time playback"
            if policy
            else "Passive baseline  |  motor disabled",
            font=font(18),
            fill=(148, 203, 223),
        )
        draw.rounded_rectangle(
            [24, height - 103, width - 24, height - 20],
            radius=12,
            fill=(12, 19, 30, 225),
        )
        draw.text(
            (44, height - 86),
            f"{(i + 1) * env.dt:05.2f} s     COM travel: {info['x']:+.3f} m     Hinge: {info['hinge_deg']:5.1f} deg",
            font=font(24),
            fill="white",
        )
        draw.text(
            (44, height - 49),
            f"Motor: {info['torque_nm']:+.2f} Nm     Work: {info['work_j']:.1f} J     Floor friction: 0.65",
            font=font(17),
            fill=(153, 207, 179),
        )
        # Fixed world-space floor markers make tracking-camera motion inspectable.
        writer.append_data(np.asarray(im))
        if i in [0, 125, 250, 375, 500, 625]:
            frames.append(im.copy())
        metrics.append(dict(time_s=(i + 1) * env.dt, **info))
        if done or trunc:
            break
    writer.close()
    renderer.close()
    env.close()
    (path.with_suffix(".json")).write_text(json.dumps(metrics, indent=2))
    if frames:
        frames[-1].save(path.with_suffix(".png"))
        thumbs = [f.resize((640, 360)) for f in frames]
        sheet = Image.new("RGB", (640 * 3, 360 * 2), (12, 19, 30))
        for j, f in enumerate(thumbs):
            sheet.paste(f, ((j % 3) * 640, (j // 3) * 360))
        sheet.save(path.with_name(path.stem + "_contact_sheet.jpg"))
    print(path.resolve(), flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--policy", default="outputs/ppo_rk4/policy.zip")
    p.add_argument("--out", default="media/macbook_walker.mp4")
    p.add_argument("--seconds", type=float, default=16)
    p.add_argument("--width", type=int, default=1280)
    p.add_argument("--height", type=int, default=720)
    p.add_argument("--kind", default="ppo", choices=["ppo", "passive"])
    args = p.parse_args()
    render(args.policy, args.out, args.seconds, args.width, args.height, args.kind)


if __name__ == "__main__":
    main()
