"""Display-independent motion model for the screensaver."""

from dataclasses import dataclass
import random

from .sprites import ARTS, PILOT_ROWS, SHIP_ROWS, SpriteArt


@dataclass
class Flyer:
    art: SpriteArt
    x: float
    y: float
    vx: float
    vy: float
    scale: float

    @property
    def width(self) -> float:
        return self.art.width * self.scale

    @property
    def height(self) -> float:
        return self.art.height * self.scale


@dataclass
class ShipFlyby:
    pilot: str
    mode: str
    x: float
    y: float
    vx: float
    scale: float

    @property
    def width(self) -> float:
        return max(map(len, SHIP_ROWS)) * self.scale

    @property
    def height(self) -> float:
        return len(SHIP_ROWS) * self.scale


@dataclass
class ShootingStar:
    x: float
    y: float
    vx: float
    vy: float
    remaining: float
    lifetime: float


class Simulation:
    """Seedable sprite motion, pilot ship flybys, and occasional shooting stars."""

    def __init__(
        self,
        width: float,
        height: float,
        count: int = 20,
        seed: int | None = None,
        ship_count: int = 6,
    ) -> None:
        if width <= 0 or height <= 0:
            raise ValueError("simulation dimensions must be positive")
        if count < 1:
            raise ValueError("count must be at least one")
        if ship_count < 0:
            raise ValueError("ship_count cannot be negative")
        self.width = float(width)
        self.height = float(height)
        self.elapsed = 0.0
        self._random = random.Random(seed)
        self.flyers = [self._spawn(index) for index in range(count)]
        self.ship_count = ship_count
        self.ships = [self._spawn_ship(index) for index in range(ship_count)]
        self.shooting_stars: list[ShootingStar] = []
        self._shooting_star_timer = self._random.uniform(2.0, 3.5)

    def _spawn(self, index: int) -> Flyer:
        art = ARTS[index % len(ARTS)]
        scale = self._random.choice((3.0, 3.5, 4.0, 4.5))
        width = art.width * scale
        height = art.height * scale
        max_x = max(0.0, self.width - width)
        max_y = max(0.0, self.height - height)
        direction_x = self._random.choice((-1.0, 1.0))
        direction_y = self._random.choice((-1.0, 1.0))
        return Flyer(
            art=art,
            x=self._random.uniform(0.0, max_x),
            y=self._random.uniform(0.0, max_y),
            vx=direction_x * self._random.uniform(24.0, 76.0),
            vy=direction_y * self._random.uniform(16.0, 58.0),
            scale=scale,
        )

    def _spawn_ship(self, index: int) -> ShipFlyby:
        pilots = tuple(PILOT_ROWS)
        scale = self._random.choice((2.8, 3.2, 3.6))
        ship_width = max(map(len, SHIP_ROWS)) * scale
        ship_height = len(SHIP_ROWS) * scale
        max_x = max(0.0, self.width - ship_width)
        max_y = max(0.0, self.height - ship_height)
        direction = 1.0 if index % 2 == 0 else -1.0
        speed = self._random.uniform(48.0, 88.0)
        lane_fraction = (index + 0.5) / max(1, self.ship_count)
        return ShipFlyby(
            pilot=pilots[index % len(pilots)],
            mode="bounce" if index % 2 == 0 else "wrap",
            x=self._random.uniform(0.0, max_x),
            y=max_y * lane_fraction,
            vx=direction * speed,
            scale=scale,
        )

    def resize(self, width: float, height: float) -> None:
        # GTK can briefly report a 1x1 allocation before the window is realized.
        if width <= 1 or height <= 1:
            return
        new_width = float(width)
        new_height = float(height)
        if new_width == self.width and new_height == self.height:
            return

        # Preserve the scene layout when moving from the demo's nominal size to
        # a larger fullscreen monitor (or when the user resizes the window).
        scale_x = new_width / self.width
        scale_y = new_height / self.height
        self.width = new_width
        self.height = new_height
        for flyer in self.flyers:
            flyer.x = min(max(flyer.x * scale_x, 0.0), max(0.0, self.width - flyer.width))
            flyer.y = min(max(flyer.y * scale_y, 0.0), max(0.0, self.height - flyer.height))
        for ship in self.ships:
            ship.y = min(max(ship.y * scale_y, 0.0), max(0.0, self.height - ship.height))
            if ship.mode == "bounce":
                ship.x = min(max(ship.x * scale_x, 0.0), max(0.0, self.width - ship.width))
            else:
                ship.x *= scale_x
        for shooting_star in self.shooting_stars:
            shooting_star.x *= scale_x
            shooting_star.y *= scale_y

    @staticmethod
    def _bounce(position: float, velocity: float, limit: float, dt: float) -> tuple[float, float]:
        if limit <= 0:
            return 0.0, velocity
        position += velocity * dt
        while position < 0.0 or position > limit:
            if position < 0.0:
                position = -position
                velocity = abs(velocity)
            elif position > limit:
                position = 2.0 * limit - position
                velocity = -abs(velocity)
        return position, velocity

    def _advance_shooting_stars(self, dt: float) -> None:
        self._shooting_star_timer -= dt
        if self._shooting_star_timer <= 0.0:
            lifetime = 1.0
            self.shooting_stars.append(
                ShootingStar(
                    x=self._random.uniform(0.0, self.width),
                    y=self._random.uniform(0.0, max(1.0, self.height * 0.55)),
                    vx=self._random.uniform(190.0, 320.0),
                    vy=self._random.uniform(60.0, 140.0),
                    remaining=lifetime,
                    lifetime=lifetime,
                )
            )
            self._shooting_star_timer = self._random.uniform(4.0, 9.0)

        for shooting_star in self.shooting_stars:
            shooting_star.x += shooting_star.vx * dt
            shooting_star.y += shooting_star.vy * dt
            shooting_star.remaining -= dt
        self.shooting_stars = [star for star in self.shooting_stars if star.remaining > 0.0]

    def advance(self, dt: float) -> None:
        if dt < 0:
            raise ValueError("dt cannot be negative")
        dt = min(float(dt), 0.25)
        self.elapsed += dt
        for flyer in self.flyers:
            max_x = max(0.0, self.width - flyer.width)
            max_y = max(0.0, self.height - flyer.height)
            flyer.x, flyer.vx = self._bounce(flyer.x, flyer.vx, max_x, dt)
            flyer.y, flyer.vy = self._bounce(flyer.y, flyer.vy, max_y, dt)

        for ship in self.ships:
            if ship.mode == "bounce":
                max_x = max(0.0, self.width - ship.width)
                ship.x, ship.vx = self._bounce(ship.x, ship.vx, max_x, dt)
            else:
                ship.x += ship.vx * dt
                if ship.vx > 0 and ship.x > self.width:
                    ship.x = -ship.width
                elif ship.vx < 0 and ship.x + ship.width < 0:
                    ship.x = self.width

        self._advance_shooting_stars(dt)
