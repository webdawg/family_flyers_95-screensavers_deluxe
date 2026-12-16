"""Tests for generated solar-system scenery and warp timing."""

import random
import unittest

from family_flyers_95.simulation import Simulation
from family_flyers_95.space import SpaceTransition, make_space_scene


class SpaceSceneTests(unittest.TestCase):
    def test_scene_generation_is_reproducible(self):
        self.assertEqual(make_space_scene(random.Random(41)), make_space_scene(random.Random(41)))
        self.assertNotEqual(make_space_scene(random.Random(41)), make_space_scene(random.Random(42)))

    def test_generated_scene_has_stars_a_sun_and_multiple_planets(self):
        scene = make_space_scene(random.Random(7))
        self.assertTrue(scene.name)
        self.assertEqual(len(scene.stars), 140)
        self.assertTrue(all(star.shape in {"dot", "cross", "diamond"} for star in scene.stars))
        self.assertEqual(sum(body.kind == "sun" for body in scene.bodies), 1)
        planets = [body for body in scene.bodies if body.kind == "planet"]
        self.assertGreaterEqual(len(planets), 2)
        self.assertLessEqual(len(planets), 4)
        self.assertTrue(all(0.0 < body.radius < 0.2 for body in scene.bodies))
        self.assertTrue(all(0.0 <= channel <= 1.0 for body in scene.bodies for channel in body.color))

    def test_negative_star_count_is_rejected(self):
        with self.assertRaises(ValueError):
            make_space_scene(random.Random(1), star_count=-1)

    def test_transition_progress_is_clamped(self):
        transition = SpaceTransition(make_space_scene(random.Random(3)), elapsed=-1.0, duration=4.0, seed=7)
        self.assertEqual(transition.progress, 0.0)
        transition.elapsed = 2.0
        self.assertEqual(transition.progress, 0.5)
        transition.elapsed = 5.0
        self.assertEqual(transition.progress, 1.0)


class SpaceTransportTests(unittest.TestCase):
    def test_random_transport_blends_into_a_new_system(self):
        simulation = Simulation(960, 540, count=1, ship_count=0, seed=51)
        original = simulation.space_scene
        self.assertGreaterEqual(simulation._space_scene_timer, 60.0)
        self.assertLessEqual(simulation._space_scene_timer, 300.0)
        simulation._space_scene_timer = 0.01
        simulation.advance(0.05)

        transition = simulation.space_transition
        self.assertIsNotNone(transition)
        self.assertIs(simulation.space_scene, original)
        self.assertNotEqual(transition.destination, original)
        self.assertEqual(transition.progress, 0.0)
        for _ in range(8):
            simulation.advance(0.25)
        self.assertAlmostEqual(transition.progress, 0.47619047619047616)
        self.assertIs(simulation.space_scene, original)

        for _ in range(10):
            simulation.advance(0.25)
        self.assertIsNone(simulation.space_transition)
        self.assertIs(simulation.space_scene, transition.destination)
        self.assertGreaterEqual(simulation._space_scene_timer, 55.0)
        self.assertLessEqual(simulation._space_scene_timer, 296.0)


if __name__ == "__main__":
    unittest.main()
