"""A free-floating laptop with a single internal hinge actuator.

Dimensions approximate a 13-inch M2 Air; component masses, friction, motor and
inertias are design assumptions, not measurements of Apple hardware.
All visual decorations are massless and excluded from collision detection.
"""

from __future__ import annotations

import gymnasium as gym
import mujoco
import numpy as np
from gymnasium import spaces


def make_xml(friction=0.65, torque=3.0, timestep=0.00125, planar=False, integrator="RK4"):
    if integrator not in {"RK4", "implicitfast", "implicit", "Euler"}:
        raise ValueError("Unsupported MuJoCo integrator")
    root = (
        (
            '<joint name="x" type="slide" axis="1 0 0" damping="0"/>'
            '<joint name="z" type="slide" axis="0 0 1" damping="0"/>'
            '<joint name="pitch" type="hinge" axis="0 1 0" damping="0"/>'
        )
        if planar
        else '<freejoint name="root"/>'
    )
    keys = "".join(
        f'<geom type="box" pos="{x} {y} 0.0053" size="0.0055 0.0055 0.0003" rgba="0.10 0.12 0.15 1" class="decor"/>'
        for x in np.linspace(-0.072, 0.011, 6)
        for y in np.linspace(-0.125, 0.125, 15)
    )
    feet = "".join(
        f'<geom name="foot_{i}" type="cylinder" pos="{x} {y} -0.005" size="0.006 0.0015" rgba="0.12 0.14 0.16 1"/>'
        for i, (x, y) in enumerate(
            [(-0.088, -0.131), (-0.088, 0.131), (0.088, -0.131), (0.088, 0.131)]
        )
    )
    ticks = "".join(
        f'<geom type="box" pos="{x} -0.32 0.0003" size="0.001 {0.035 if i % 4 == 0 else 0.015} 0.0002" rgba="0.40 0.75 0.73 1" class="decor"/>'
        for i, x in enumerate(np.arange(-2, 10, 0.125))
    )
    return f'''<mujoco model="MacBook Air Walker">
    <compiler angle="radian"/>
    <option timestep="{timestep}" gravity="0 0 -9.81" integrator="{integrator}" iterations="60" cone="elliptic"/>
    <default>
      <geom friction="{friction} 0.002 0.0001" condim="3" solref="0.008 1" solimp="0.95 0.99 0.001"/>
      <default class="decor"><geom contype="0" conaffinity="0" mass="0" group="1"/></default>
    </default>
    <visual><global offwidth="1440" offheight="900"/><quality shadowsize="2048"/><headlight ambient="0.45 0.45 0.45" diffuse="0.6 0.6 0.6" specular="0.3 0.3 0.3"/></visual>
    <asset>
      <texture name="floor_tex" type="2d" builtin="checker" rgb1="0.17 0.21 0.26" rgb2="0.20 0.25 0.30" width="512" height="512"/>
      <material name="floor_mat" texture="floor_tex" texrepeat="16 16" reflectance="0.12"/>
      <material name="metal" rgba="0.68 0.72 0.78 1" specular="0.7" shininess="0.7"/>
    </asset>
    <worldbody>
      <light pos="0 -2 3" dir="0 0 -1" diffuse="0.8 0.85 1"/>
      <light pos="1 2 2" dir="-0.3 -0.3 -1" diffuse="0.7 0.55 0.4"/>
      <geom name="floor" type="plane" size="8 8 0.1" material="floor_mat"/>
      {ticks}
      <body name="base" pos="0 0 0.0067">
        {root}
        <inertial pos="0.012 0 0" mass="0.94" diaginertia="0.00727 0.00363 0.01089"/>
        <geom name="base_shell" type="box" size="0.1075 0.15205 0.0045" material="metal"/>
        {feet}{keys}
        <geom type="box" pos="0.066 0 0.0052" size="0.028 0.047 0.0002" rgba="0.49 0.54 0.61 1" class="decor"/>
        <body name="lid" pos="-0.104 0 0.0062">
          <joint name="hinge" type="hinge" axis="0 -1 0" range="0.04 2.36" limited="true" damping="0.025" armature="0.00015"/>
          <inertial pos="0.102 0 0" mass="0.30" diaginertia="0.00231 0.00111 0.00342"/>
          <geom name="lid_shell" type="box" pos="0.104 0 0" size="0.104 0.15205 0.002" material="metal"/>
          <geom type="box" pos="0.104 0 -0.00215" size="0.098 0.146 0.0001" rgba="0.025 0.035 0.055 1" class="decor"/>
          <geom type="box" pos="0.104 0 -0.00235" size="0.090 0.137 0.0001" rgba="0.003 0.005 0.008 1" class="decor"/>
          <geom type="box" pos="0.111 -0.049 -0.0026" size="0.004 0.014 0.0001" rgba="0.003 0.005 0.008 1" class="decor"/>
          <geom type="box" pos="0.111 0.049 -0.0026" size="0.004 0.014 0.0001" rgba="0.003 0.005 0.008 1" class="decor"/>
          <geom type="box" pos="0.064 0 -0.0026" size="0.003 0.030 0.0001" rgba="0.003 0.005 0.008 1" class="decor"/>
        </body>
      </body>
    </worldbody>
    <contact><exclude body1="base" body2="lid"/></contact>
    <actuator><motor name="hinge_motor" joint="hinge" ctrllimited="true" ctrlrange="{-torque} {torque}"/></actuator>
    </mujoco>'''


class LaptopEnv(gym.Env):
    metadata = {"render_modes": ["rgb_array"], "render_fps": 50}

    def __init__(
        self,
        friction=0.65,
        torque=3.0,
        timestep=0.00125,
        episode_seconds=10.0,
        planar=False,
        randomize=False,
        render_mode=None,
        integrator="RK4",
    ):
        self.friction, self.torque = friction, torque
        self.planar, self.randomize = planar, randomize
        self.model = mujoco.MjModel.from_xml_string(
            make_xml(friction, torque, timestep, planar, integrator)
        )
        self.data = mujoco.MjData(self.model)
        self.base = self.model.body("base").id
        self.hinge_q = self.model.jnt_qposadr[self.model.joint("hinge").id]
        self.hinge_v = self.model.jnt_dofadr[self.model.joint("hinge").id]
        self.frame_skip = round(0.02 / timestep)
        self.dt = self.frame_skip * timestep
        self.max_steps = round(episode_seconds / self.dt)
        self.action_space = spaces.Box(-1, 1, (1,), dtype=np.float32)
        self.observation_space = spaces.Box(-np.inf, np.inf, (14,), dtype=np.float32)
        self.render_mode = render_mode
        self.renderer = None

    def com(self):
        return self.data.subtree_com[self.base].copy()

    def obs(self):
        rot = self.data.xmat[self.base].reshape(3, 3)
        velocity = np.zeros(6)
        mujoco.mj_objectVelocity(
            self.model, self.data, mujoco.mjtObj.mjOBJ_BODY, self.base, velocity, 0
        )
        q = self.data.qpos[self.hinge_q]
        return np.asarray(
            [
                self.data.xpos[self.base, 2],
                *rot[2],
                *np.clip(velocity, -20, 20),
                np.sin(q),
                np.cos(q),
                np.clip(self.data.qvel[self.hinge_v], -30, 30),
                self.last_action,
            ],
            np.float32,
        )

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        mujoco.mj_resetData(self.model, self.data)
        self.data.qpos[self.hinge_q] = np.deg2rad(75) + (
            self.np_random.uniform(-0.12, 0.12) if self.randomize else 0
        )
        if self.randomize:
            self.model.geom_friction[:, 0] = self.friction * self.np_random.uniform(0.85, 1.15)
        self.steps, self.last_action, self.work = 0, 0.0, 0.0
        mujoco.mj_forward(self.model, self.data)
        self.start_com = self.com()
        self.previous_com = self.start_com.copy()
        return self.obs(), {}

    def step(self, action):
        a = float(np.clip(action[0], -1, 1))
        torque = a * self.torque
        self.data.ctrl[0] = torque
        for _ in range(self.frame_skip):
            self.work += abs(torque * self.data.qvel[self.hinge_v]) * self.model.opt.timestep
            mujoco.mj_step(self.model, self.data)
        # mj_step leaves some position-derived arrays at the preceding integration
        # state. Recompute before recording COM, observations, and rewards.
        mujoco.mj_forward(self.model, self.data)
        com = self.com()
        vx = (com[0] - self.previous_com[0]) / self.dt
        reward = (
            12 * (com[0] - self.previous_com[0])
            - 0.00005 * torque**2
            - 0.0001 * (a - self.last_action) ** 2
        )
        self.previous_com = com.copy()
        self.last_action = a
        self.steps += 1
        fail = not np.isfinite(self.data.qpos).all() or self.data.xpos[self.base, 2] > 1.5
        info = dict(
            x=float(com[0] - self.start_com[0]),
            y=float(com[1] - self.start_com[1]),
            vx=float(vx),
            work_j=float(self.work),
            hinge_deg=float(np.rad2deg(self.data.qpos[self.hinge_q])),
            height=float(self.data.xpos[self.base, 2]),
            torque_nm=torque,
        )
        return self.obs(), float(reward), fail, self.steps >= self.max_steps, info

    def close(self):
        if self.renderer is not None:
            self.renderer.close()

    def render(self):
        if self.renderer is None:
            self.renderer = mujoco.Renderer(self.model, height=720, width=1280)
        camera = mujoco.MjvCamera()
        camera.distance = 1.05
        camera.azimuth = 122
        camera.elevation = -24
        camera.lookat[:] = [self.com()[0], self.com()[1], 0.10]
        self.renderer.update_scene(self.data, camera=camera)
        return self.renderer.render()
