"""Original procedural screen artwork; no Apple wallpaper or logo assets."""

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


def main():
    width, height = 1920, 1248
    y, x = np.mgrid[0:height, 0:width]
    u, v = x / width, y / height
    glow = np.exp(-((u - 0.75) ** 2 / 0.15 + (v - 0.35) ** 2 / 0.32))
    wave = 0.5 + 0.5 * np.sin(5 * u + 3 * v + 3 * np.sin(v * 3))
    rgb = (
        np.stack(
            [14 + 13 * wave + 10 * glow, 29 + 31 * wave + 70 * glow, 54 + 59 * wave + 75 * glow],
            axis=-1,
        )
        .clip(0, 255)
        .astype("uint8")
    )
    im = Image.fromarray(rgb)
    d = ImageDraw.Draw(im, "RGBA")
    regular = "/System/Library/Fonts/Supplemental/Arial.ttf"
    mono = "/System/Library/Fonts/Menlo.ttc"
    if not Path(regular).exists():
        regular = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    if not Path(mono).exists():
        mono = regular

    def f(s):
        return ImageFont.truetype(regular, s)

    def fm(s):
        return ImageFont.truetype(mono, s)

    d.rectangle((0, 0, width, 42), fill=(8, 14, 23, 200))
    d.text(
        (30, 10),
        "HINGE LAB     File     Simulation     Policy     Telemetry",
        font=f(22),
        fill=(224, 234, 243),
    )
    d.text((width - 220, 10), "PPO  /  ONLINE", font=f(21), fill=(151, 227, 202))
    d.rounded_rectangle(
        (110, 125, 1810, 1115),
        radius=25,
        fill=(8, 15, 25, 221),
        outline=(137, 173, 201, 90),
        width=2,
    )
    for i, c in enumerate([(240, 109, 106), (241, 199, 90), (91, 194, 143)]):
        d.ellipse((137 + 35 * i, 148, 155 + 35 * i, 166), fill=c)
    d.text((280, 145), "air-walker  —  hinge_controller.py", font=fm(21), fill=(173, 192, 208))
    d.text((160, 231), "HINGE-ONLY LOCOMOTION", font=f(60), fill=(231, 241, 248))
    d.text(
        (164, 315),
        "1 actuator    /    6 floating-base DOF    /    0 useful applications",
        font=fm(24),
        fill=(129, 191, 211),
    )
    lines = [
        ("$ python -m walker.train --seed 7", (131, 220, 183)),
        ("[env]   MuJoCo  |  gravity = 9.81 m/s^2", (180, 197, 214)),
        ("[ctrl]  hinge torque bounded at +/- 3.0 Nm", (180, 197, 214)),
        ("[obs]   base pose, velocity, hinge state", (180, 197, 214)),
        ("[goal]  maximize forward center-of-mass travel", (180, 197, 214)),
        ("[note]  no legs were involved in this experiment", (131, 220, 183)),
    ]
    for i, (line, color) in enumerate(lines):
        d.text((165, 407 + 46 * i), line, font=fm(25), fill=color)
    d.text((165, 762), "POLICY ACTIVITY / SCHEMATIC", font=fm(22), fill=(130, 156, 180))
    for yy in [830, 890, 950, 1010]:
        d.line((165, yy, 1735, yy), fill=(113, 145, 174, 45), width=1)
    points = [
        (165 + i * 3, 920 - 65 * np.sin(i * 0.095) - 18 * np.sin(i * 0.25)) for i in range(524)
    ]
    d.line(points, fill=(110, 211, 193, 255), width=4)
    path = Path("models/textures/screen.png")
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)


if __name__ == "__main__":
    main()
