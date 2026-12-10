"""Encode detailed replay plus an evidence dashboard from recorded telemetry."""

import json
from pathlib import Path

import imageio.v2 as imageio
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]


def font(size, bold=False):
    candidates = [
        f"/System/Library/Fonts/Supplemental/Arial{' Bold' if bold else ''}.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size=size)


def chart(draw, box, x, y, domain, label, color):
    left, top, right, bottom = box
    draw.text((left, top - 25), label, font=font(16, True), fill="#344454")
    for k in range(3):
        yy = top + (bottom - top) * k / 2
        draw.line((left, yy, right, yy), fill="#D8DFE5", width=1)
    low, high = domain
    points = [
        (left + t / 16 * (right - left), bottom - (value - low) / (high - low) * (bottom - top))
        for t, value in zip(x, y)
    ]
    if len(points) > 1:
        draw.line(points, fill=color, width=3)
    draw.text((left, bottom + 6), f"{low:g}", font=font(13), fill="#617181")
    draw.text((right - 30, top - 3), f"{high:g}", font=font(13), fill="#617181")


def main():
    rows = json.loads((ROOT / "outputs/replay/trajectory.json").read_text())[::2]
    frames = sorted((ROOT / "outputs/tmp/blender_frames").glob("frame_*.png"))
    if len(frames) != len(rows):
        raise RuntimeError(f"Expected {len(rows)} frames, got {len(frames)}")
    clean = imageio.get_writer(
        ROOT / "media/macbook_walker_detailed.mp4",
        fps=25,
        codec="libx264",
        quality=8,
        macro_block_size=1,
    )
    annotated = imageio.get_writer(
        ROOT / "media/experiment_dashboard.mp4",
        fps=25,
        codec="libx264",
        quality=8,
        macro_block_size=1,
    )
    preview = []
    for i, (path, row) in enumerate(zip(frames, rows)):
        im = Image.open(path).convert("RGB")
        clean.append_data(np.asarray(im))
        page = Image.new("RGB", (1600, 900), "#F2F4F6")
        page.paste(im, (0, 90))
        d = ImageDraw.Draw(page)
        d.rectangle((0, 0, 1600, 89), fill="#101D2B")
        d.text((35, 18), "HINGE-ONLY LOCOMOTION", font=font(29, True), fill="white")
        d.text(
            (36, 56),
            "MacBook Air-inspired robot  /  MuJoCo dynamics + Blender replay",
            font=font(16),
            fill="#A3BACA",
        )
        d.text((1340, 24), f"t = {row['time_s']:05.2f} s", font=font(26, True), fill="#9ED7C5")
        d.rectangle((1280, 90, 1600, 810), fill="#EAF0F4")
        d.text((1305, 116), "RECORDED TELEMETRY", font=font(18, True), fill="#24384C")
        for j, (label, value) in enumerate(
            [
                ("COM displacement", f"{row['x']:+.3f} m"),
                ("Hinge opening", f"{row['hinge_deg']:.1f} deg"),
                ("Mechanical absolute work", f"{row['work_j']:.1f} J"),
            ]
        ):
            yy = 158 + 74 * j
            d.text((1305, yy), label, font=font(15), fill="#5B6C7C")
            d.text((1305, yy + 22), value, font=font(27, True), fill="#18334A")
        prefix = rows[: i + 1]
        t = [r["time_s"] for r in prefix]
        chart(
            d,
            (1305, 420, 1570, 495),
            t,
            [r["x"] for r in prefix],
            (0, 2.2),
            "COM travel / m",
            "#0072B2",
        )
        chart(
            d,
            (1305, 550, 1570, 625),
            t,
            [r["hinge_deg"] for r in prefix],
            (0, 140),
            "Hinge angle / deg",
            "#009E73",
        )
        chart(
            d,
            (1305, 680, 1570, 755),
            t,
            [r["torque_nm"] for r in prefix],
            (-3, 3),
            "Applied torque / Nm",
            "#D55E00",
        )
        d.line((35, 822, 1565, 822), fill="#C4CED6", width=1)
        d.text(
            (35, 837),
            "1 motor     1.24 kg     friction 0.65     RK4 800 Hz     control 50 Hz     playback 1x",
            font=font(19, True),
            fill="#24384C",
        )
        d.text(
            (35, 872),
            "A hypothetical motorized hinge. Assumed inertias/contact parameters. All robot poses come from the simulation.",
            font=font(14),
            fill="#667789",
        )
        annotated.append_data(np.asarray(page))
        if i < 150 and i % 2 == 0:
            preview.append(im.resize((640, 360)))
        if i == 100:
            page.save(ROOT / "media/experiment_dashboard.png")
    clean.close()
    annotated.close()
    preview[0].save(
        ROOT / "media/walker_preview.gif",
        save_all=True,
        append_images=preview[1:],
        duration=80,
        loop=0,
        optimize=True,
    )
    print("Encoded detailed replay, dashboard, and preview.", flush=True)


if __name__ == "__main__":
    main()
