"""Original, optional sprite sounds for the Family Flyers scene."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import io
import logging
import math
import os
import random
import shutil
import struct
import subprocess
import tempfile
import threading
import time
import wave

SAMPLE_RATE = 22_050
SOUND_INTERVAL = 60.0
AMPLITUDE = 0.18

@dataclass(frozen=True)
class SoundEvent:
    sprite: object
    sprite_name: str
    effect: str
    caption: str


SOUND_CAPTIONS = {
    "meow": "MEOW!",
    "woof": "WOOF!",
    "moo": "MOO!",
    "oink": "OINK!",
    "bleat": "BAA!",
    "cluck": "CLUCK!",
    "roar": "ROAR!",
    "croak": "RIBBIT!",
    "retro_blip": "BEEP!",
    "retro_chirp": "TWEEP!",
    "retro_pew": "PEW!",
    "retro_chime": "DING!",
    "boing": "BOING!",
    "space_melody": "DOO-DOO!",
    "space_warp": "WHOOSH!",
}


SPRITE_SOUNDS = {
    "cat": "meow",
    "dog": "woof",
    "cow": "moo",
    "pig": "oink",
    "sheep": "bleat",
    "chicken": "cluck",
    "dinosaur": "roar",
    "frog": "croak",
    "spaceship": "retro_pew",
    "rocket": "retro_pew",
    "robot": "retro_blip",
    "butterfly": "retro_chirp",
    "kite": "retro_chirp",
    "planet": "retro_chime",
    "rainbow": "retro_chime",
    "teddy_bear": "retro_chime",
    "mother": "retro_chime",
    "father": "retro_chime",
    "astronaut": "retro_chirp",
    "astronaut_orange": "retro_blip",
    "space_shuttle": "retro_pew",
    "galactic_cruiser": "retro_pew",
    "moon": "retro_chime",
    "star": "retro_chime",
    "ringed_planet": "retro_chime",
}

DURATIONS = {
    "meow": 0.58,
    "woof": 0.34,
    "moo": 0.72,
    "oink": 0.38,
    "bleat": 0.58,
    "cluck": 0.42,
    "roar": 0.62,
    "croak": 0.54,
    "retro_blip": 0.34,
    "retro_chirp": 0.30,
    "retro_pew": 0.42,
    "retro_chime": 0.62,
    "boing": 0.58,
    "space_melody": 3.4,
    "space_warp": 3.6,
}


@lru_cache(maxsize=len(DURATIONS))
def _wav_bytes(effect: str) -> bytes:
    """Synthesize a quiet, original mono WAV using only the Python standard library."""
    if effect not in DURATIONS:
        raise ValueError(f"unknown sound effect: {effect}")

    duration = DURATIONS[effect]
    frame_count = round(SAMPLE_RATE * duration)
    noise = random.Random(sum((index + 1) * ord(char) for index, char in enumerate(effect)))
    frames = bytearray()

    for index in range(frame_count):
        t = index / SAMPLE_RATE
        phase = 0.0
        level = 1.0
        value = 0.0

        if effect == "retro_blip":
            segment = min(2, int(t / 0.11))
            frequency = (660.0, 990.0, 1320.0)[segment]
            local_t = t - segment * 0.11
            level = min(1.0, local_t / 0.008) * max(0.0, min(1.0, (0.105 - local_t) / 0.035))
            phase = math.tau * frequency * t
            value = 0.72 * math.sin(phase) + 0.18 * math.sin(phase * 2.0)
        elif effect == "retro_chirp":
            frequency = 760.0 + 620.0 * t / duration
            phase = math.tau * frequency * t
            level = min(1.0, t / 0.025) * max(0.0, min(1.0, (duration - t) / 0.08))
            value = 0.75 * math.sin(phase) + 0.12 * math.sin(phase * 2.0)
        elif effect == "retro_pew":
            frequency = 1_200.0 * (230.0 / 1_200.0) ** (t / duration)
            phase = math.tau * frequency * t
            level = min(1.0, t / 0.01) * max(0.0, min(1.0, (duration - t) / 0.09))
            value = 0.72 * math.sin(phase) + 0.16 * math.sin(phase * 0.5)
        elif effect == "retro_chime":
            for start, frequency in ((0.0, 784.0), (0.14, 988.0), (0.29, 1_176.0)):
                local_t = t - start
                if local_t >= 0:
                    decay = math.exp(-5.2 * local_t)
                    value += decay * (math.sin(math.tau * frequency * local_t) + 0.24 * math.sin(math.tau * frequency * 2.01 * local_t))
            level = min(1.0, t / 0.012) * max(0.0, min(1.0, (duration - t) / 0.12))
            value *= 0.58
        elif effect == "boing":
            phase = math.tau * (300.0 * t + 10.0 * math.sin(math.tau * 2.5 * t))
            level = min(1.0, t / 0.01) * math.exp(-3.8 * t) * max(0.0, min(1.0, (duration - t) / 0.08))
            value = 0.72 * math.sin(phase) + 0.2 * math.sin(phase * 2.0)
        elif effect == "space_melody":
            melody = (
                (523.25, 0.22), (659.25, 0.22), (783.99, 0.30), (1_046.5, 0.42),
                (783.99, 0.22), (659.25, 0.22), (587.33, 0.22), (698.46, 0.22),
                (880.0, 0.42), (1_046.5, 0.50),
            )
            cursor = 0.0
            for frequency, note_duration in melody:
                if cursor <= t < cursor + note_duration:
                    local_t = t - cursor
                    phase = math.tau * frequency * local_t
                    level = min(1.0, local_t / 0.012) * max(
                        0.0, min(1.0, (note_duration - local_t) / 0.055)
                    )
                    value = 0.68 * math.sin(phase) + 0.22 * math.sin(phase * 2.0)
                    break
                cursor += note_duration + 0.04
        elif effect == "space_warp":
            phase = math.tau * (170.0 * t + 125.0 * t * t / duration)
            envelope = math.sin(math.pi * t / duration) ** 0.72
            level = min(1.0, t / 0.11) * envelope * max(0.0, min(1.0, (duration - t) / 0.14))
            turbulence = 0.16 * (noise.random() * 2.0 - 1.0)
            value = 0.62 * math.sin(phase) + 0.2 * math.sin(phase * 0.52) + turbulence
        elif effect == "meow":
            bend = math.sin(math.pi * t / duration)
            frequency = 440.0 + 180.0 * bend - 70.0 * t / duration
            phase = math.tau * frequency * t
            level = min(1.0, t / 0.035) * max(0.0, min(1.0, (duration - t) / 0.11))
            value = 0.62 * math.sin(phase) + 0.23 * math.sin(phase * 2.03) + 0.08 * math.sin(phase * 3.97)
        elif effect == "woof":
            frequency = 145.0 - 42.0 * t / duration
            phase = math.tau * frequency * t
            pulse = 0.72 + 0.28 * math.sin(math.tau * 18.0 * t)
            level = min(1.0, t / 0.012) * max(0.0, min(1.0, (duration - t) / 0.09)) * pulse
            value = 0.62 * math.sin(phase) + 0.2 * math.sin(phase * 2.0) + 0.08 * (noise.random() * 2.0 - 1.0)
        elif effect == "moo":
            frequency = 132.0 + 9.0 * math.sin(math.tau * 3.1 * t)
            phase = math.tau * frequency * t
            tremolo = 0.86 + 0.14 * math.sin(math.tau * 5.0 * t)
            level = min(1.0, t / 0.06) * max(0.0, min(1.0, (duration - t) / 0.16)) * tremolo
            value = 0.65 * math.sin(phase) + 0.28 * math.sin(phase * 2.0) + 0.12 * math.sin(phase * 3.0)
        elif effect == "oink":
            frequency = 360.0 - 155.0 * t / duration
            phase = math.tau * frequency * t
            level = min(1.0, t / 0.012) * max(0.0, min(1.0, (duration - t) / 0.075))
            value = 0.56 * math.sin(phase) + 0.3 * math.sin(phase * 2.0) + 0.1 * math.sin(phase * 3.0)
        elif effect == "bleat":
            frequency = 360.0 + 38.0 * math.sin(math.tau * 8.0 * t)
            phase = math.tau * frequency * t
            level = min(1.0, t / 0.03) * max(0.0, min(1.0, (duration - t) / 0.12))
            value = 0.62 * math.sin(phase) + 0.22 * math.sin(phase * 2.0) + 0.08 * math.sin(phase * 3.0)
        elif effect == "cluck":
            segment = min(2, int(t / 0.14))
            frequency = (520.0, 410.0, 600.0)[segment]
            local_t = t - segment * 0.14
            level = min(1.0, local_t / 0.008) * max(0.0, min(1.0, (0.12 - local_t) / 0.045))
            phase = math.tau * frequency * t
            value = 0.62 * math.sin(phase) + 0.2 * math.sin(phase * 2.0) + 0.06 * (noise.random() * 2.0 - 1.0)
        elif effect == "croak":
            frequency = 290.0 - 125.0 * t / duration
            phase = math.tau * frequency * t
            gate = 0.5 + 0.5 * math.sin(math.tau * 7.0 * t)
            level = min(1.0, t / 0.025) * max(0.0, min(1.0, (duration - t) / 0.1)) * gate
            value = 0.58 * math.sin(phase) + 0.26 * math.sin(phase * 2.0) + 0.08 * math.sin(phase * 3.0)
        elif effect == "roar":
            frequency = 205.0 - 105.0 * t / duration
            phase = math.tau * frequency * t
            level = min(1.0, t / 0.025) * max(0.0, min(1.0, (duration - t) / 0.15))
            value = 0.52 * math.sin(phase) + 0.22 * math.sin(phase * 2.0) + 0.12 * (noise.random() * 2.0 - 1.0)

        sample = max(-1.0, min(1.0, value * level * AMPLITUDE))
        frames.extend(struct.pack("<h", round(sample * 32_767)))

    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(SAMPLE_RATE)
        output.writeframes(frames)
    return buffer.getvalue()


def _find_player() -> tuple[str, str] | None:
    for name in ("pw-play", "paplay", "aplay"):
        path = shutil.which(name)
        if path:
            return name, path
    return None


class SoundEffects:
    """Play one sprite-associated original sound at a time, about once per minute."""

    def __init__(
        self,
        *,
        enabled: bool = True,
        interval: float = SOUND_INTERVAL,
        rng: random.Random | None = None,
        player: tuple[str, str] | None = None,
        start_time: float | None = None,
    ) -> None:
        if interval <= 0:
            raise ValueError("sound interval must be positive")
        self.enabled = enabled
        self.interval = float(interval)
        self.rng = rng or random.Random()
        self.player = _find_player() if player is None else player
        self._warned = False
        self._thread: threading.Thread | None = None
        self._lock = threading.Lock()
        start = time.monotonic() if start_time is None else start_time
        self._next_sound_at = start + self.interval

    def tick(self, simulation, now: float | None = None) -> SoundEvent | None:
        if not self.enabled:
            return None
        current = time.monotonic() if now is None else now
        if current < self._next_sound_at:
            return None
        self._next_sound_at = current + self.interval

        candidates = [(flyer.art.name, flyer) for flyer in simulation.flyers]
        for ship in simulation.ships:
            if -ship.width < ship.x < simulation.width and -ship.height < ship.y < simulation.height:
                candidates.append(("spaceship", ship))
        if not candidates:
            return None

        sprite_name, sprite = self.rng.choice(candidates)
        effect = SPRITE_SOUNDS.get(sprite_name, "retro_chime")
        return self.play_effect(sprite, sprite_name, effect)

    def play_effect(self, sprite: object, sprite_name: str, effect: str) -> SoundEvent | None:
        """Play an event-triggered effect and return its matching caption event."""
        if not self.enabled:
            return None
        if effect not in DURATIONS:
            raise ValueError(f"unknown sprite sound effect: {effect}")
        if not self._play(effect):
            return None
        return SoundEvent(sprite, sprite_name, effect, SOUND_CAPTIONS[effect])

    def _play(self, effect: str) -> bool:
        if self.player is None:
            if not self._warned:
                logging.warning("No supported audio player found; Family Flyers will remain silent")
                self._warned = True
            return False
        with self._lock:
            if self._thread is not None and self._thread.is_alive():
                return False
            self._thread = threading.Thread(target=self._play_worker, args=(effect,), daemon=True)
            self._thread.start()
        return True

    def _play_worker(self, effect: str) -> None:
        path = None
        try:
            with tempfile.NamedTemporaryFile(prefix="family-flyers-", suffix=".wav", delete=False) as audio_file:
                path = audio_file.name
                audio_file.write(_wav_bytes(effect))
            if self.player is None:
                return
            name, executable = self.player
            command = [executable, "-q", path] if name == "aplay" else [executable, path]
            result = subprocess.run(
                command,
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=4.0,
                start_new_session=True,
            )
            if result.returncode != 0:
                logging.warning("Audio player %s exited with status %s", name, result.returncode)
                self.player = None
        except (OSError, subprocess.SubprocessError) as error:
            logging.warning("Unable to play Family Flyers sound: %s", error)
            self.player = None
        finally:
            if path is not None:
                try:
                    os.unlink(path)
                except FileNotFoundError:
                    pass
