"""Procedurally generated, original planet-and-starfield scenery."""

from __future__ import annotations

from dataclasses import dataclass
import random

Color = tuple[float, float, float]


@dataclass(frozen=True)
class BackgroundStar:
    x: float
    y: float
    size: float
    phase: float
    shape: str


@dataclass(frozen=True)
class CelestialBody:
    kind: str
    x: float
    y: float
    radius: float
    color: Color
    accent: Color
    ringed: bool = False
    banded: bool = False
    moons: int = 0
    orbit_phase: float = 0.0


@dataclass(frozen=True)
class SpaceScene:
    name: str
    background: Color
    nebula: Color
    stars: tuple[BackgroundStar, ...]
    bodies: tuple[CelestialBody, ...]


@dataclass
class SpaceTransition:
    destination: SpaceScene
    elapsed: float
    duration: float
    seed: int
    sound_pending: bool = True

    @property
    def progress(self) -> float:
        if self.duration <= 0.0:
            return 1.0
        return min(1.0, max(0.0, self.elapsed / self.duration))


_PALETTES = (
    ((0.012, 0.025, 0.105), (0.20, 0.08, 0.34)),
    ((0.025, 0.035, 0.12), (0.04, 0.24, 0.38)),
    ((0.055, 0.018, 0.105), (0.36, 0.07, 0.24)),
    ((0.012, 0.055, 0.09), (0.04, 0.30, 0.25)),
    ((0.055, 0.04, 0.10), (0.28, 0.20, 0.08)),
    ((0.018, 0.025, 0.07), (0.14, 0.18, 0.38)),
)
_BODY_COLORS = (
    ((0.20, 0.68, 0.94), (0.07, 0.25, 0.62)),
    ((0.88, 0.40, 0.30), (0.45, 0.12, 0.20)),
    ((0.46, 0.82, 0.48), (0.15, 0.39, 0.27)),
    ((0.76, 0.55, 0.91), (0.31, 0.19, 0.60)),
    ((0.92, 0.70, 0.35), (0.49, 0.24, 0.10)),
    ((0.48, 0.76, 0.78), (0.15, 0.38, 0.48)),
    ((0.86, 0.62, 0.70), (0.44, 0.24, 0.43)),
)
_SUN_COLORS = (
    (1.0, 0.77, 0.34),
    (1.0, 0.53, 0.30),
    (0.64, 0.83, 1.0),
    (0.89, 0.70, 1.0),
)
_ADJECTIVES = ("Amber", "Cobalt", "Velvet", "Sapphire", "Jade", "Crimson", "Violet", "Golden", "Distant", "Twilight")
_NOUNS = ("Reach", "Drift", "Belt", "Harbor", "Nebula", "Orbit", "Expanse", "Crossing", "Archipelago", "Frontier")


def make_space_scene(rng: random.Random, *, star_count: int = 140) -> SpaceScene:
    """Create a reproducible, fictional solar-system backdrop using only generated data."""
    if star_count < 0:
        raise ValueError("star_count cannot be negative")

    background, nebula = rng.choice(_PALETTES)
    stars = tuple(
        BackgroundStar(
            x=rng.random(),
            y=rng.random(),
            size=rng.choice((1.0, 1.0, 1.5, 2.0, 2.5)),
            phase=rng.random() * 6.283185307179586,
            shape=rng.choices(("dot", "cross", "diamond"), weights=(0.58, 0.28, 0.14), k=1)[0],
        )
        for _ in range(star_count)
    )

    bodies: list[CelestialBody] = []
    sun_x, sun_y = rng.uniform(0.12, 0.88), rng.uniform(0.18, 0.82)
    bodies.append(
        CelestialBody(
            kind="sun",
            x=sun_x,
            y=sun_y,
            radius=rng.uniform(0.035, 0.065),
            color=rng.choice(_SUN_COLORS),
            accent=(1.0, 0.88, 0.60),
            orbit_phase=rng.random() * 6.283185307179586,
        )
    )

    planet_count = rng.randint(2, 4)
    vertical_lanes = [(index + rng.random()) / planet_count for index in range(planet_count)]
    rng.shuffle(vertical_lanes)
    for lane in vertical_lanes:
        color, accent = rng.choice(_BODY_COLORS)
        x = rng.uniform(0.04, 0.96)
        y = 0.1 + lane * 0.8
        radius = rng.uniform(0.065, 0.16)
        bodies.append(
            CelestialBody(
                kind="planet",
                x=x,
                y=y,
                radius=radius,
                color=color,
                accent=accent,
                ringed=rng.random() < 0.32,
                banded=rng.random() < 0.58,
                moons=rng.randint(0, 2),
                orbit_phase=rng.random() * 6.283185307179586,
            )
        )

    return SpaceScene(
        name=f"{rng.choice(_ADJECTIVES)} {rng.choice(_NOUNS)}",
        background=background,
        nebula=nebula,
        stars=stars,
        bodies=tuple(bodies),
    )
