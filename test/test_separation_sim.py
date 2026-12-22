"""Physics checks for the separation simulator. Skipped where MuJoCo is not installed."""
import importlib.util
from pathlib import Path
import sys
import unittest

HAVE = all(importlib.util.find_spec(n) for n in ("mujoco", "numpy"))
if HAVE:
    import numpy as np
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sim" / "separation"))
    import camera
    import contact
    import run
    import world


@unittest.skipUnless(HAVE, "MuJoCo is not installed (see sim/separation/requirements.txt)")
class SeparationTests(unittest.TestCase):
    def test_drops_are_grouped_by_time(self):
        self.assertEqual(run.groups([(1.0, 0), (1.2, 1), (1.4, 2), (2.0, 3)]), [3, 1])

    def test_ramp_releases_a_group_as_seen_on_the_bench(self):
        for seed in (1, 2, 3):
            result = run.trial(("ramp", seed, {"parts": 5}))
            self.assertTrue(result["valid"], result.get("error"))
            self.assertGreaterEqual(max(result["groups"]), 2)

    def test_every_loop_accounts_for_every_part(self):
        for name in ("ribbed_belt", "loop_one_stop_belt", "loop_two_stop_belts", "loop_vibrating_channel"):
            with self.subTest(name):
                result = run.trial((name, 4, {"parts": 4, "limit": 25}))
                self.assertTrue(result["valid"], result.get("error"))
                self.assertEqual(result["lost"], 0)
                self.assertEqual(len(result["delivered"]) + result["left"], 4)
                self.assertEqual(len(result["delivered"]), sum(n == 1 for n in result["sizes"]))
                self.assertGreater(len(result["sizes"]), 1)   # a blind spot on the plate would stall here

    def test_big_load_stays_in_the_machine(self):
        # Seed 9706 used to lose 5 parts over the rim of the loading cup, which looked like a belt fault.
        for name in ("ribbed_belt", "ribbed_belt_dump"):
            with self.subTest(name):
                result = run.trial((name, 9706, {"parts": 24, "limit": 12}))
                self.assertTrue(result["valid"], result.get("error"))
                self.assertEqual(result["lost"], 0)
                self.assertGreater(len(result["sizes"]), 0)

    def test_full_machine_moves_every_part_physically(self):
        result = run.trial(("elevator", 4, {"parts": 8, "limit": 40, "mix": world.HOBBY}))
        self.assertTrue(result["valid"], result.get("error"))
        self.assertEqual(result["lost"], 0)
        self.assertGreater(len(result["delivered"]), 1)
        self.assertEqual(len(result["delivered"]) + result["unapproved"] + result["left"], 8)

    def test_judge_needs_every_neighbour_to_be_single(self):
        known, labels = np.array([[0.0], [1.0], [10.0]]), np.array([1, 2, 1])
        self.assertEqual(camera.judge(known, labels, np.array([[0.1]]), 1).tolist(), [True])
        self.assertEqual(camera.judge(known, labels, np.array([[0.1]]), 2).tolist(), [False])

    def test_lead_needs_a_strip_of_its_own(self):
        def lead(x):
            return np.array([[x, y, 0.3, 0.25] for y in np.linspace(0, 10, 41)])
        args = dict(top=2.0, pitch=4.0, width=3.0, give=2.0)
        self.assertTrue(contact.readable([lead(0), lead(8)], boards=1, **args))
        self.assertFalse(contact.readable([lead(0), lead(0.5)], boards=2, **args))

    def test_same_seed_gives_same_result(self):
        a, b = (run.trial(("ribbed_belt", 7, {"parts": 4, "limit": 10})) for _ in range(2))
        self.assertEqual(a["sizes"], b["sizes"])


if __name__ == "__main__":
    unittest.main()
