"""Plot recorded measurements without inventing replicates or hiding controls."""

import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def table(path):
    with Path(path).open() as f:
        return list(csv.DictReader(f))


def main():
    out = Path("media")
    out.mkdir(exist_ok=True)
    plt.rcParams.update(
        {
            "font.size": 10,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "pdf.fonttype": 42,
            "svg.fonttype": "none",
            "figure.facecolor": "white",
        }
    )
    fig, ax = plt.subplots(2, 2, figsize=(12, 7.7), layout="constrained")
    colors = [
        "#0072B2",
        "#D55E00",
        "#009E73",
        "#CC79A7",
        "#666666",
        "#E69F00",
        "#56B4E9",
    ]
    offset = 0
    for name, color, label in [
        (
            "pilot_implicitfast/ppo_seed7",
            colors[4],
            "Pilot: implicitfast (rejected physics)",
        ),
        ("ppo_rk4", colors[0], "Refinement: RK4"),
    ]:
        rows = table(f"outputs/{name}/progress.csv")
        selected = [r for r in rows if r.get("rollout/ep_rew_mean")]
        x = np.array([float(r["time/total_timesteps"]) for r in selected])
        ax[0, 0].plot(
            (x + offset) / 1000,
            [float(r["rollout/ep_rew_mean"]) for r in selected],
            color=color,
            label=label,
        )
        offset += x[-1]
    ax[0, 0].axvline(602.112, ls=":", color="0.5")
    ax[0, 0].set(
        xlabel="Cumulative transitions (thousands)",
        ylabel="Training episode return (100-episode mean)",
        title="A  |  One training lineage, two physics stages",
    )
    ax[0, 0].legend(fontsize=8)
    summary = json.loads(Path("outputs/evaluation/summary.json").read_text())
    labels = [
        "PPO / nominal",
        "Passive",
        "Sine torque (1.5 Hz)",
        "Random torque",
        "PPO / near-zero friction",
        "PPO / friction 0.30",
        "PPO / half timestep",
    ]
    styles = ["-", "--", "-.", ":", "--", "-.", ":"]
    for j, (s, label) in enumerate(zip(summary, labels)):
        rows = table("outputs/evaluation/" + s["name"] + ".csv")
        ax[0, 1].plot(
            [float(r["time_s"]) for r in rows],
            [float(r["x"]) for r in rows],
            label=label,
            color=colors[j],
            ls=styles[j],
            lw=1.8,
        )
    ax[0, 1].set(
        xlabel="Simulation time (s)",
        ylabel="Whole-system COM displacement (m)",
        title="B  |  Fixed-start deterministic evaluation",
    )
    ax[0, 1].legend(fontsize=8, ncol=2)
    rows = table("outputs/evaluation/" + summary[0]["name"] + ".csv")
    rows = [r for r in rows if 5 <= float(r["time_s"]) <= 7]
    t = [float(r["time_s"]) for r in rows]
    ax[1, 0].plot(t, [float(r["hinge_deg"]) for r in rows], color=colors[0])
    ax[1, 0].set(
        xlabel="Simulation time (s)",
        ylabel="Hinge opening (degrees)",
        title="C  |  Learned screen-flapping gait",
    )
    ax[1, 1].plot(
        t,
        [float(r["torque_nm"]) for r in rows],
        color=colors[1],
        drawstyle="steps-post",
    )
    ax[1, 1].set(
        xlabel="Simulation time (s)",
        ylabel="Applied hinge torque (Nm)",
        ylim=(-3.3, 3.3),
        title="D  |  The only actuator",
    )
    for a in ax.flat:
        a.grid(alpha=0.16)
    fig.suptitle("MacBook Air Walker — actual simulation logs", fontsize=16)
    for ext in ["png", "pdf", "svg"]:
        fig.savefig(out / f"experiment_results.{ext}", dpi=180)
    plt.close(fig)
    Path("media/experiment_results.alt.txt").write_text(
        "Four panels show the recorded PPO training returns across a pilot and RK4 refinement, 20-second COM displacement trajectories for PPO and six controls, and a two-second segment of hinge angle and bounded motor torque. One training lineage; controls are individual fixed-start trajectories, not independent trained replicates. Source data are in outputs/. No confidence intervals are implied.\n"
    )


if __name__ == "__main__":
    main()
