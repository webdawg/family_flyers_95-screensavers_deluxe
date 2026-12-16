import unittest

from family_flyers_95.simulation import Simulation
from family_flyers_95.sprites import ARTS, ASTEROID_ART, GRID_LIMIT, PALETTE, PILOT_ROWS, SHIP_ROWS, TRANSPARENT


class SpriteDataTests(unittest.TestCase):
    def test_all_requested_sprite_kinds_are_present(self):
        self.assertEqual(
            {art.name for art in ARTS},
            {
                "cat", "dog", "spaceship", "mother", "father", "cow", "pig",
                "sheep", "chicken", "dinosaur", "frog", "butterfly", "rocket",
                "planet", "rainbow", "kite", "teddy_bear", "robot", "astronaut",
                "astronaut_orange", "space_shuttle", "galactic_cruiser", "moon", "star",
                "ringed_planet",
            },
        )

    def test_dog_uses_brown_coat_pixels(self):
        dog = next(art for art in ARTS if art.name == "dog")
        used = {pixel for row in dog.rows for pixel in row}
        self.assertIn("d", used)
        self.assertIn("t", used)
        self.assertNotIn("o", used)

    def test_pixel_art_fits_grid_and_uses_known_colors(self):
        for art in ARTS:
            self.assertGreater(art.height, 0)
            self.assertLessEqual(art.height, GRID_LIMIT)
            self.assertGreater(art.width, 0)
            self.assertLessEqual(art.width, GRID_LIMIT)
            self.assertTrue(all(len(row) <= GRID_LIMIT for row in art.rows))
            used = {pixel for row in art.rows for pixel in row if pixel != TRANSPARENT}
            self.assertTrue(used)
            self.assertTrue(used <= PALETTE.keys(), f"unknown pixel in {art.name}")
            self.assertTrue(all(len(row) == art.width for row in art.padded_rows()))

    def test_asteroid_art_fits_grid_and_uses_known_colors(self):
        self.assertLessEqual(ASTEROID_ART.width, GRID_LIMIT)
        self.assertLessEqual(ASTEROID_ART.height, GRID_LIMIT)
        used = {pixel for row in ASTEROID_ART.rows for pixel in row if pixel != TRANSPARENT}
        self.assertTrue(used <= PALETTE.keys())

    def test_pilot_ship_art_uses_known_colors(self):
        self.assertEqual(set(PILOT_ROWS), {"human_male", "human_female", "alien"})
        for name, rows in {"ship": SHIP_ROWS, **PILOT_ROWS}.items():
            width = max(map(len, rows))
            self.assertGreater(width, 0, name)
            self.assertLessEqual(width, 26, name)
            self.assertLessEqual(len(rows), 16, name)
            used = {pixel for row in rows for pixel in row if pixel != TRANSPARENT}
            self.assertTrue(used <= PALETTE.keys(), f"unknown pixel in {name}")


class SimulationTests(unittest.TestCase):
    def test_pilot_ships_include_humans_and_aliens_in_both_motion_modes(self):
        simulation = Simulation(800, 600, count=1, seed=7)
        self.assertEqual(len(simulation.ships), 6)
        self.assertEqual({ship.pilot for ship in simulation.ships}, set(PILOT_ROWS))
        self.assertEqual({ship.mode for ship in simulation.ships}, {"bounce", "wrap"})

    def test_only_alien_pilots_fire_brief_laser_bolts(self):
        simulation = Simulation(800, 600, count=1, seed=7)
        for ship in simulation.ships:
            ship.laser_timer = 0.01
        simulation.advance(0.05)
        self.assertEqual(len(simulation.lasers), 2)
        self.assertTrue(all(laser.lifetime == 0.28 for laser in simulation.lasers))
        self.assertTrue(all(laser.vx != 0 for laser in simulation.lasers))
        self.assertTrue(all(ship.laser_timer > 0 for ship in simulation.ships if ship.pilot == "alien"))

    def test_laser_bolts_expire(self):
        simulation = Simulation(800, 600, count=1, seed=7)
        next(ship for ship in simulation.ships if ship.pilot == "alien").laser_timer = 0.01
        simulation.advance(0.05)
        self.assertEqual(len(simulation.lasers), 1)
        for _ in range(2):
            simulation.advance(0.25)
        self.assertEqual(simulation.lasers, [])

    def test_asteroid_flyby_triggers_a_harmless_impact(self):
        simulation = Simulation(800, 600, count=8, seed=21, ship_count=6)
        sprite_count = len(simulation.flyers)
        ship_count = len(simulation.ships)
        simulation._asteroid_timer = 0.01
        simulation.advance(0.05)
        self.assertEqual(len(simulation.asteroids), 1)

        for _ in range(10):
            simulation.advance(0.25)
            if not simulation.asteroids:
                break

        self.assertEqual(simulation.asteroids, [])
        self.assertEqual(len(simulation.impacts), 1)
        self.assertIn(simulation.impacts[0].target, simulation.flyers)
        self.assertTrue(simulation.impacts[0].sound_pending)
        self.assertGreater(simulation.impacts[0].max_radius, 0)
        self.assertEqual(len(simulation.flyers), sprite_count)
        self.assertEqual(len(simulation.ships), ship_count)
        self.assertTrue(any(flyer.knockback_remaining > 0 for flyer in simulation.flyers))

    def test_musical_galactic_ship_flyby_crosses_the_scene(self):
        simulation = Simulation(800, 600, count=2, seed=31, ship_count=0)
        sprite_count = len(simulation.flyers)
        simulation._music_flyby_timer = 0.01
        simulation.advance(0.05)
        self.assertEqual(len(simulation.musical_flybys), 1)
        flyby = simulation.musical_flybys[0]
        self.assertEqual(flyby.art.name, "galactic_cruiser")
        self.assertTrue(flyby.sound_pending)
        self.assertNotEqual(flyby.vx, 0.0)
        simulation.show_speech_bubble(flyby, "DOO-DOO!")
        self.assertIs(simulation.speech_bubbles[0].target, flyby)

        for _ in range(30):
            simulation.advance(0.25)
            if not simulation.musical_flybys:
                break
        self.assertEqual(simulation.musical_flybys, [])
        self.assertEqual(len(simulation.flyers), sprite_count)
        self.assertGreater(simulation._music_flyby_timer, 30.0)

    def test_asteroid_only_upsets_nearby_sprites_then_they_settle(self):
        simulation = Simulation(1400, 1000, count=3, seed=23, ship_count=0)
        target, nearby, distant = simulation.flyers
        target.x, target.y = 100.0, 100.0
        nearby.x, nearby.y = 210.0, 120.0
        distant.x, distant.y = 1100.0, 800.0
        distant_velocity = (distant.vx, distant.vy)
        simulation._trigger_asteroid_impact(target)

        self.assertGreater(target.knockback_remaining, 0)
        self.assertGreater(nearby.knockback_remaining, 0)
        self.assertEqual(distant.knockback_remaining, 0)
        self.assertEqual((distant.vx, distant.vy), distant_velocity)
        self.assertGreater(target.knockback_height, 30.0)
        self.assertNotEqual(target.knockback_rotation, 0.0)
        self.assertGreater((target.vx**2 + target.vy**2) ** 0.5, target.base_speed + 100.0)

        for _ in range(8):
            simulation.advance(0.25)
        for flyer in (target, nearby):
            speed = (flyer.vx**2 + flyer.vy**2) ** 0.5
            self.assertEqual(flyer.knockback_remaining, 0)
            self.assertAlmostEqual(speed, flyer.base_speed)


    def test_asteroid_impacts_are_infrequent(self):
        simulation = Simulation(800, 600, count=2, seed=22, ship_count=0)
        simulation._asteroid_timer = 0.01
        simulation.advance(0.05)
        for _ in range(30):
            simulation.advance(0.25)
        self.assertEqual(simulation.asteroids, [])
        self.assertEqual(len(simulation.impacts), 0)

    def test_sound_bubble_tracks_its_sprite_and_expires(self):
        simulation = Simulation(800, 600, count=1, seed=9, ship_count=0)
        flyer = simulation.flyers[0]
        simulation.show_speech_bubble(flyer, "MEOW!")
        bubble = simulation.speech_bubbles[0]
        self.assertIs(bubble.target, flyer)
        self.assertEqual(bubble.text, "MEOW!")
        simulation.advance(0.25)
        self.assertAlmostEqual(bubble.remaining, 2.15)
        for _ in range(9):
            simulation.advance(0.25)
        self.assertEqual(simulation.speech_bubbles, [])

    def test_random_sprite_action_starts_and_expires(self):
        simulation = Simulation(800, 600, count=5, seed=9, ship_count=0)
        simulation._action_timer = 0.01
        simulation.advance(0.05)
        active = [flyer for flyer in simulation.flyers if flyer.action is not None]
        self.assertEqual(len(active), 1)
        self.assertIn(active[0].action, {"stretch", "spin", "sparkle"})
        self.assertGreaterEqual(active[0].action_duration, 0.75)
        self.assertLessEqual(active[0].action_duration, 1.25)
        for _ in range(6):
            simulation.advance(0.25)
        self.assertTrue(all(flyer.action is None for flyer in simulation.flyers))

    def test_bouncing_ship_turns_around_at_edge(self):
        simulation = Simulation(320, 240, count=1, seed=2)
        ship = next(item for item in simulation.ships if item.mode == "bounce")
        ship.x = simulation.width - ship.width - 1
        ship.vx = 100.0
        simulation.advance(0.25)
        self.assertLess(ship.vx, 0)

    def test_wrapping_ship_reenters_after_leaving_edge(self):
        simulation = Simulation(320, 240, count=1, seed=2)
        ship = next(item for item in simulation.ships if item.mode == "wrap")
        ship.x = simulation.width - 1
        ship.vx = 100.0
        simulation.advance(0.25)
        self.assertEqual(ship.x, -ship.width)

    def test_shooting_star_appears_and_expires(self):
        simulation = Simulation(800, 600, count=1, seed=3, ship_count=0)
        simulation._shooting_star_timer = 0.01
        simulation.advance(0.05)
        self.assertEqual(len(simulation.shooting_stars), 1)
        for _ in range(4):
            simulation.advance(0.25)
        self.assertEqual(simulation.shooting_stars, [])

    def test_population_cycles_through_every_sprite_kind(self):
        simulation = Simulation(800, 600, count=len(ARTS), seed=7)
        self.assertEqual({flyer.art.name for flyer in simulation.flyers}, {art.name for art in ARTS})

    def test_default_population_includes_every_new_space_sprite(self):
        simulation = Simulation(1200, 800, seed=7)
        self.assertEqual(len(simulation.flyers), len(ARTS))
        self.assertTrue({"astronaut", "astronaut_orange", "space_shuttle", "galactic_cruiser", "moon", "star", "ringed_planet"} <= {flyer.art.name for flyer in simulation.flyers})

    def test_seed_makes_initial_population_repeatable(self):
        first = Simulation(800, 600, count=8, seed=123)
        second = Simulation(800, 600, count=8, seed=123)
        self.assertEqual(
            [(f.art.name, f.x, f.y, f.vx, f.vy, f.scale) for f in first.flyers],
            [(f.art.name, f.x, f.y, f.vx, f.vy, f.scale) for f in second.flyers],
        )

    def test_flyers_bounce_inside_their_bounds(self):
        simulation = Simulation(320, 240, count=5, seed=2)
        flyer = simulation.flyers[0]
        flyer.x = simulation.width - flyer.width - 1
        flyer.vx = 100.0
        flyer.y = 1.0
        flyer.vy = -100.0
        simulation.advance(0.25)
        self.assertLess(flyer.vx, 0)
        self.assertGreater(flyer.vy, 0)
        for item in simulation.flyers:
            self.assertGreaterEqual(item.x, 0)
            self.assertGreaterEqual(item.y, 0)
            self.assertLessEqual(item.x, max(0, simulation.width - item.width))
            self.assertLessEqual(item.y, max(0, simulation.height - item.height))

    def test_resize_clamps_existing_flyers(self):
        simulation = Simulation(800, 600, count=5, seed=10)
        simulation.resize(48, 36)
        for flyer in simulation.flyers:
            self.assertEqual(flyer.x, 0)
            self.assertEqual(flyer.y, 0)

    def test_resize_preserves_layout_when_fullscreen_grows(self):
        simulation = Simulation(960, 540, count=18, seed=10)
        flyer_positions = [(flyer.x, flyer.y) for flyer in simulation.flyers]
        ship_positions = [(ship.x, ship.y) for ship in simulation.ships]
        simulation.resize(1920, 1080)
        for flyer, (old_x, old_y) in zip(simulation.flyers, flyer_positions):
            self.assertAlmostEqual(flyer.x, old_x * 2)
            self.assertAlmostEqual(flyer.y, old_y * 2)
        for ship, (old_x, old_y) in zip(simulation.ships, ship_positions):
            self.assertAlmostEqual(ship.x, old_x * 2)
            self.assertAlmostEqual(ship.y, old_y * 2)

    def test_unrealized_one_pixel_allocation_is_ignored(self):
        simulation = Simulation(960, 540, count=5, seed=11)
        position = (simulation.flyers[0].x, simulation.flyers[0].y)
        simulation.resize(1, 1)
        self.assertEqual((simulation.width, simulation.height), (960.0, 540.0))
        self.assertEqual((simulation.flyers[0].x, simulation.flyers[0].y), position)

    def test_invalid_dimensions_and_negative_time_are_rejected(self):
        with self.assertRaises(ValueError):
            Simulation(0, 100)
        with self.assertRaises(ValueError):
            Simulation(100, 100, count=0)
        with self.assertRaises(ValueError):
            Simulation(100, 100, count=1, space_interval_min=3.0)
        with self.assertRaises(ValueError):
            Simulation(100, 100, count=1, space_interval_min=90.0, space_interval_max=60.0)
        simulation = Simulation(100, 100, count=1, seed=1)
        with self.assertRaises(ValueError):
            simulation.advance(-0.1)


if __name__ == "__main__":
    unittest.main()
