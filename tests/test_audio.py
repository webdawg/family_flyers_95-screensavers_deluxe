"""Tests for synthesized, optional sprite sound effects."""

import io
import random
import struct
import unittest
import wave
from types import SimpleNamespace

from family_flyers_95.audio import DURATIONS, SAMPLE_RATE, SOUND_CAPTIONS, SPRITE_SOUNDS, SoundEffects, _wav_bytes
from family_flyers_95.sprites import ARTS


class SoundSynthesisTests(unittest.TestCase):
    def test_every_sprite_has_a_sound_style(self):
        self.assertEqual(set(SPRITE_SOUNDS), {art.name for art in ARTS})
        self.assertTrue(any(effect.startswith("retro_") for effect in SPRITE_SOUNDS.values()))
        self.assertTrue(any(not effect.startswith("retro_") for effect in SPRITE_SOUNDS.values()))

    def test_every_effect_is_a_short_mono_pcm_wave(self):
        for effect, expected_duration in DURATIONS.items():
            with self.subTest(effect=effect):
                payload = _wav_bytes(effect)
                with wave.open(io.BytesIO(payload), "rb") as audio:
                    self.assertEqual(audio.getnchannels(), 1)
                    self.assertEqual(audio.getsampwidth(), 2)
                    self.assertEqual(audio.getframerate(), SAMPLE_RATE)
                    self.assertAlmostEqual(audio.getnframes() / SAMPLE_RATE, expected_duration, places=3)
                    samples = struct.unpack(f"<{audio.getnframes()}h", audio.readframes(audio.getnframes()))
                self.assertGreater(max(abs(sample) for sample in samples), 0)
                self.assertLessEqual(max(abs(sample) for sample in samples), round(0.18 * 32767) + 1)

    def test_every_sound_effect_has_a_comic_caption(self):
        self.assertEqual(set(SOUND_CAPTIONS), set(DURATIONS))
        self.assertTrue(all(caption.isupper() and "!" in caption for caption in SOUND_CAPTIONS.values()))

    def test_unknown_effect_is_rejected(self):
        with self.assertRaises(ValueError):
            _wav_bytes("not-a-sprite-sound")


class SoundSchedulerTests(unittest.TestCase):
    @staticmethod
    def simulation(*names):
        flyers = [SimpleNamespace(art=SimpleNamespace(name=name)) for name in names]
        return SimpleNamespace(flyers=flyers, ships=[], width=800, height=600)

    def test_one_sprite_sound_is_scheduled_each_minute(self):
        player = SoundEffects(
            interval=60,
            rng=random.Random(1),
            player=("paplay", "/usr/bin/paplay"),
            start_time=0,
        )
        played = []
        player._play = lambda effect: played.append(effect) or True
        scene = self.simulation("cat")

        self.assertIsNone(player.tick(scene, 59.9))
        first = player.tick(scene, 60)
        self.assertEqual((first.sprite_name, first.effect, first.caption), ("cat", "meow", "MEOW!"))
        self.assertIs(first.sprite, scene.flyers[0])
        self.assertIsNone(player.tick(scene, 119.9))
        second = player.tick(scene, 120)
        self.assertEqual((second.sprite_name, second.effect, second.caption), ("cat", "meow", "MEOW!"))
        self.assertEqual(played, ["meow", "meow"])

    def test_asteroid_boing_sound_returns_matching_caption(self):
        player = SoundEffects(player=("paplay", "/usr/bin/paplay"), start_time=0)
        played = []
        player._play = lambda effect: played.append(effect) or True
        target = object()
        event = player.play_effect(target, "asteroid", "boing")
        self.assertIs(event.sprite, target)
        self.assertEqual((event.sprite_name, event.effect, event.caption), ("asteroid", "boing", "BOING!"))
        self.assertEqual(played, ["boing"])

    def test_musical_flyby_returns_music_caption(self):
        player = SoundEffects(player=("paplay", "/usr/bin/paplay"), start_time=0)
        played = []
        player._play = lambda effect: played.append(effect) or True
        ship = object()
        event = player.play_effect(ship, "musical_flyby", "space_melody")
        self.assertIs(event.sprite, ship)
        self.assertEqual((event.sprite_name, event.effect, event.caption), ("musical_flyby", "space_melody", "DOO-DOO!"))
        self.assertEqual(played, ["space_melody"])

    def test_warp_effect_returns_a_whoosh_caption(self):
        player = SoundEffects(player=("paplay", "/usr/bin/paplay"), start_time=0)
        played = []
        player._play = lambda effect: played.append(effect) or True
        transition = object()
        event = player.play_effect(transition, "space_warp", "space_warp")
        self.assertIs(event.sprite, transition)
        self.assertEqual((event.sprite_name, event.effect, event.caption), ("space_warp", "space_warp", "WHOOSH!"))
        self.assertEqual(played, ["space_warp"])

    def test_animal_and_retro_sprite_effects_are_selected(self):
        player = SoundEffects(player=("paplay", "/usr/bin/paplay"), start_time=0)
        played = []
        player._play = lambda effect: played.append(effect) or True
        animal_event = player.tick(self.simulation("dog"), 60)
        retro_event = player.tick(self.simulation("robot"), 120)
        self.assertEqual((animal_event.sprite_name, animal_event.effect, animal_event.caption), ("dog", "woof", "WOOF!"))
        self.assertEqual((retro_event.sprite_name, retro_event.effect, retro_event.caption), ("robot", "retro_blip", "BEEP!"))
        self.assertEqual(played, ["woof", "retro_blip"])

    def test_muted_scheduler_never_plays(self):
        player = SoundEffects(enabled=False, player=("paplay", "/usr/bin/paplay"), start_time=0)
        player._play = lambda _effect: self.fail("muted sound effect was played")
        self.assertIsNone(player.tick(self.simulation("cat"), 60))

    def test_empty_scene_does_not_play_a_sound(self):
        player = SoundEffects(player=("paplay", "/usr/bin/paplay"), start_time=0)
        player._play = lambda _effect: self.fail("empty scene played a sound")
        self.assertIsNone(player.tick(self.simulation(), 60))

    def test_nonpositive_interval_is_rejected(self):
        with self.assertRaises(ValueError):
            SoundEffects(interval=0)


if __name__ == "__main__":
    unittest.main()
