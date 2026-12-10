"""Physical sanity checks for a hinge-only locomotor, not a hardware validation."""

import unittest

import numpy as np
from gymnasium.utils.env_checker import check_env

from walker.env import LaptopEnv


class PhysicsChecks(unittest.TestCase):
    def test_gym_contract(self):
        env = LaptopEnv(episode_seconds=0.2)
        check_env(env, skip_render_check=True)
        env.close()

    def test_single_internal_actuator(self):
        env = LaptopEnv()
        self.assertEqual(env.model.nu, 1)
        self.assertEqual(env.model.nv, 7)  # 6 free-body + 1 hinge
        self.assertAlmostEqual(float(env.model.body_mass.sum()), 1.24)
        self.assertEqual(int(env.model.actuator_trnid[0, 0]), env.model.joint("hinge").id)

    def test_zero_friction_preserves_horizontal_com(self):
        env = LaptopEnv(friction=0.0, episode_seconds=4)
        env.reset(seed=0)
        for i in range(env.max_steps):
            _, _, _, _, info = env.step([np.sin(i * 0.19)])
        self.assertLess(abs(info["x"]), 2e-4)
        self.assertLess(abs(info["y"]), 2e-4)
        self.assertLess(env.data.warning.number.sum(), 1)

    def test_motor_is_bounded(self):
        env = LaptopEnv(torque=3.0)
        env.reset()
        env.step([100])
        self.assertLessEqual(abs(env.data.actuator_force[0]), 3.0)


if __name__ == "__main__":
    unittest.main()
