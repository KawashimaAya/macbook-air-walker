# Results — final seed-7 lineage

Fixed-start deterministic rollouts, 20 seconds each. Positive displacement is world +X. This table reports individual simulation trajectories, not replicated real-world measurements.

| Controller / condition | COM displacement (m) | Mean speed (m/s) | Late speed (m/s) | Absolute mechanical work (J) |
|---|---:|---:|---:|---:|
| PPO, friction 0.65 | 2.638 | 0.1319 | 0.1358 | 654.3 |
| Passive hinge | 0.018 | 0.0009 | approximately 0 | 0 |
| Fixed 1.5 Hz sine torque | 0.875 | 0.0437 | 0.1419 | 441.0 |
| Seeded random torque | -0.490 | -0.0245 | -0.0129 | 229.3 |
| PPO, configured friction 0 | -0.010 | -0.0005 | -0.0008 | 691.5 |
| PPO, friction 0.30 | 2.875 | 0.1437 | 0.1519 | 695.3 |
| PPO, half timestep | 2.496 | 0.1248 | 0.1219 | 665.6 |

The policy achieves sustained forward scooting in the nominal setting. Lower friction gives a larger displacement for this policy; robustness is not monotonic in friction. The sine controller's late speed is comparable to PPO, despite a smaller total displacement, so this is not evidence that PPO dominates every periodic controller. The near-frictionless and timestep checks bound some obvious numerical concerns; they do not validate the contact model against hardware.

Source: `outputs/evaluation/summary.json` and the corresponding full CSV trajectories. Training: 602,112 pilot transitions plus 401,408 RK4 refinement transitions, one seed-7 lineage. The pilot's failed integration configuration remains available under `outputs/pilot_implicitfast/`.
