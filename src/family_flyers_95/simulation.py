"""Display-independent motion model for the screensaver."""

from dataclasses import dataclass
import math
import random

from .space import SpaceScene, SpaceTransition, make_space_scene
from .sprites import ARTS, ASTEROID_ART, PILOT_ROWS, SHIP_ROWS, SpriteArt


@dataclass
class Flyer:
    art: SpriteArt
    x: float
    y: float
    vx: float
    vy: float
    scale: float
    action: str | None = None
    action_elapsed: float = 0.0
    action_duration: float = 0.0
    base_speed: float = 0.0
    knockback_remaining: float = 0.0
    knockback_duration: float = 0.0
    knockback_rotation: float = 0.0
    knockback_height: float = 0.0

    @property
    def knockback_progress(self) -> float:
        if self.knockback_duration <= 0:
            return 0.0
        return min(1.0, max(0.0, 1.0 - self.knockback_remaining / self.knockback_duration))

    @property
    def action_progress(self) -> float:
        if self.action is None or self.action_duration <= 0:
            return 0.0
        return min(1.0, self.action_elapsed / self.action_duration)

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
    laser_timer: float = 0.0
    base_speed: float = 0.0
    knockback_remaining: float = 0.0

    @property
    def width(self) -> float:
        return max(map(len, SHIP_ROWS)) * self.scale

    @property
    def height(self) -> float:
        return len(SHIP_ROWS) * self.scale


@dataclass
class MusicalFlyby:
    art: SpriteArt
    x: float
    y: float
    vx: float
    scale: float
    remaining: float
    lifetime: float
    sound_pending: bool = True

    @property
    def width(self) -> float:
        return self.art.width * self.scale

    @property
    def height(self) -> float:
        return self.art.height * self.scale


@dataclass
class ShootingStar:
    x: float
    y: float
    vx: float
    vy: float
    remaining: float
    lifetime: float


@dataclass
class Asteroid:
    x: float
    y: float
    vx: float
    vy: float
    scale: float
    angle: float
    spin: float
    remaining: float
    lifetime: float
    impact_x: float
    impact_y: float
    target: Flyer

    @property
    def width(self) -> float:
        return ASTEROID_ART.width * self.scale

    @property
    def height(self) -> float:
        return ASTEROID_ART.height * self.scale


@dataclass
class Impact:
    x: float
    y: float
    remaining: float
    lifetime: float
    max_radius: float
    target: Flyer
    sound_pending: bool = True

    @property
    def progress(self) -> float:
        return min(1.0, max(0.0, 1.0 - self.remaining / self.lifetime))


@dataclass
class LaserBolt:
    x: float
    y: float
    vx: float
    remaining: float
    lifetime: float
    color: tuple[float, float, float]


@dataclass
class SpeechBubble:
    target: Flyer | ShipFlyby | MusicalFlyby
    text: str
    remaining: float
    lifetime: float

    @property
    def progress(self) -> float:
        return min(1.0, max(0.0, 1.0 - self.remaining / self.lifetime))


class Simulation:
    """Seedable sprite motion, random actions, alien lasers, and shooting stars."""

    def __init__(
        self,
        width: float,
        height: float,
        count: int = 25,
        seed: int | None = None,
        ship_count: int = 6,
        space_interval_min: float = 60.0,
        space_interval_max: float = 300.0,
    ) -> None:
        if width <= 0 or height <= 0:
            raise ValueError("simulation dimensions must be positive")
        if count < 1:
            raise ValueError("count must be at least one")
        if ship_count < 0:
            raise ValueError("ship_count cannot be negative")
        if (
            not math.isfinite(space_interval_min)
            or not math.isfinite(space_interval_max)
            or space_interval_min < 4.2
            or space_interval_max < space_interval_min
        ):
            raise ValueError("space interval must be finite, at least 4.2 seconds, and max must be >= min")
        self.width = float(width)
        self.height = float(height)
        self.elapsed = 0.0
        self._random = random.Random(seed)
        self.flyers = [self._spawn(index) for index in range(count)]
        self.ship_count = ship_count
        self.ships = [self._spawn_ship(index) for index in range(ship_count)]
        self.musical_flybys: list[MusicalFlyby] = []
        self.shooting_stars: list[ShootingStar] = []
        self.asteroids: list[Asteroid] = []
        self.impacts: list[Impact] = []
        self.lasers: list[LaserBolt] = []
        self.speech_bubbles: list[SpeechBubble] = []
        self.space_scene: SpaceScene = make_space_scene(self._random)
        self.space_transition: SpaceTransition | None = None
        self._space_interval_min = float(space_interval_min)
        self._space_interval_max = float(space_interval_max)
        self._space_scene_timer = self._random.uniform(self._space_interval_min, self._space_interval_max)
        self._shooting_star_timer = self._random.uniform(2.0, 3.5)
        self._action_timer = self._random.uniform(2.0, 4.0)
        self._asteroid_timer = self._random.uniform(10.0, 18.0)
        self._music_flyby_timer = self._random.uniform(10.0, 18.0)

    def _spawn(self, index: int) -> Flyer:
        art = ARTS[index % len(ARTS)]
        scale = self._random.choice((3.0, 3.5, 4.0, 4.5))
        width = art.width * scale
        height = art.height * scale
        max_x = max(0.0, self.width - width)
        max_y = max(0.0, self.height - height)
        direction_x = self._random.choice((-1.0, 1.0))
        direction_y = self._random.choice((-1.0, 1.0))
        vx = direction_x * self._random.uniform(24.0, 76.0)
        vy = direction_y * self._random.uniform(16.0, 58.0)
        return Flyer(
            art=art,
            x=self._random.uniform(0.0, max_x),
            y=self._random.uniform(0.0, max_y),
            vx=vx,
            vy=vy,
            scale=scale,
            base_speed=math.hypot(vx, vy),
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
        pilot = pilots[index % len(pilots)]
        return ShipFlyby(
            pilot=pilot,
            mode="bounce" if index % 2 == 0 else "wrap",
            x=self._random.uniform(0.0, max_x),
            y=max_y * lane_fraction,
            vx=direction * speed,
            scale=scale,
            laser_timer=self._random.uniform(2.5, 6.0) if pilot == "alien" else 0.0,
            base_speed=speed,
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
        for flyby in self.musical_flybys:
            flyby.x *= scale_x
            flyby.y *= scale_y
            flyby.vx *= scale_x
        for ship in self.ships:
            ship.y = min(max(ship.y * scale_y, 0.0), max(0.0, self.height - ship.height))
            if ship.mode == "bounce":
                ship.x = min(max(ship.x * scale_x, 0.0), max(0.0, self.width - ship.width))
            else:
                ship.x *= scale_x
        for shooting_star in self.shooting_stars:
            shooting_star.x *= scale_x
            shooting_star.y *= scale_y
        for laser in self.lasers:
            laser.x *= scale_x
            laser.y *= scale_y
            laser.vx *= scale_x
        for asteroid in self.asteroids:
            asteroid.x *= scale_x
            asteroid.y *= scale_y
            asteroid.vx *= scale_x
            asteroid.vy *= scale_y
            asteroid.impact_x *= scale_x
            asteroid.impact_y *= scale_y
        for impact in self.impacts:
            impact.x *= scale_x
            impact.y *= scale_y
            impact.max_radius = min(420.0, min(self.width, self.height) * 0.42)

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

    def show_speech_bubble(
        self, target: Flyer | ShipFlyby | MusicalFlyby, text: str, lifetime: float = 2.4
    ) -> None:
        if lifetime <= 0:
            raise ValueError("speech bubble lifetime must be positive")
        self.speech_bubbles = [bubble for bubble in self.speech_bubbles if bubble.target is not target]
        self.speech_bubbles.append(SpeechBubble(target, text, lifetime, lifetime))

    def _spawn_asteroid(self) -> Asteroid:
        scale = self._random.choice((2.8, 3.2, 3.6))
        duration = self._random.uniform(1.0, 1.6)
        from_left = self._random.choice((True, False))
        start_x = -ASTEROID_ART.width * scale if from_left else self.width
        start_y = self._random.uniform(self.height * 0.12, self.height * 0.88)
        target = self._random.choice(self.flyers)
        target_x, _ = self._bounce(
            target.x, target.vx, max(0.0, self.width - target.width), duration
        )
        target_y, _ = self._bounce(
            target.y, target.vy, max(0.0, self.height - target.height), duration
        )
        impact_x = target_x + target.width / 2.0
        impact_y = target_y + target.height / 2.0
        return Asteroid(
            x=start_x,
            y=start_y,
            vx=(impact_x - start_x) / duration,
            vy=(impact_y - start_y) / duration,
            scale=scale,
            angle=self._random.uniform(0.0, math.tau),
            spin=self._random.choice((-1.0, 1.0)) * self._random.uniform(1.2, 2.8),
            remaining=duration,
            lifetime=duration,
            impact_x=impact_x,
            impact_y=impact_y,
            target=target,
        )

    def _trigger_asteroid_impact(self, target: Flyer) -> None:
        x = target.x + target.width / 2.0
        y = target.y + target.height / 2.0
        radius = min(420.0, min(self.width, self.height) * 0.42)
        self.impacts.append(Impact(x, y, 1.1, 1.1, radius, target))
        for flyer in self.flyers:
            dx = flyer.x + flyer.width / 2.0 - x
            dy = flyer.y + flyer.height / 2.0 - y
            distance = math.hypot(dx, dy)
            if distance > radius:
                continue
            if distance < 1.0:
                angle = self._random.uniform(0.0, math.tau)
                dx, dy = math.cos(angle), math.sin(angle)
            else:
                dx /= distance
                dy /= distance
            falloff = 0.35 + 0.65 * (1.0 - distance / radius)
            impulse = self._random.uniform(230.0, 330.0) * falloff
            sideways = self._random.uniform(-45.0, 45.0)
            flyer.vx = flyer.vx * 0.25 + dx * impulse - dy * sideways
            flyer.vy = flyer.vy * 0.25 + dy * impulse + dx * sideways
            flyer.knockback_remaining = 2.0
            flyer.knockback_duration = 2.0
            flyer.knockback_rotation = self._random.choice((-1.0, 1.0)) * self._random.uniform(2.2, 3.8)
            flyer.knockback_height = self._random.uniform(35.0, 65.0) * falloff

        for ship in self.ships:
            dx = ship.x + ship.width / 2.0 - x
            dy = ship.y + ship.height / 2.0 - y
            distance = math.hypot(dx, dy)
            if distance > radius:
                continue
            side = (1.0 if dx >= 0 else -1.0) if abs(dx) >= 1.0 else self._random.choice((-1.0, 1.0))
            falloff = 0.35 + 0.65 * (1.0 - distance / radius)
            ship.vx = side * (ship.base_speed + self._random.uniform(120.0, 220.0) * falloff)
            ship.knockback_remaining = 2.0

    def _advance_asteroids(self, dt: float) -> None:
        self._asteroid_timer -= dt
        if self._asteroid_timer <= 0.0 and not self.asteroids:
            self.asteroids.append(self._spawn_asteroid())
            self._asteroid_timer = self._random.uniform(38.0, 58.0)

        active: list[Asteroid] = []
        for asteroid in self.asteroids:
            asteroid.x += asteroid.vx * dt
            asteroid.y += asteroid.vy * dt
            asteroid.angle = (asteroid.angle + asteroid.spin * dt) % math.tau
            asteroid.remaining -= dt
            if asteroid.remaining <= 0.0:
                asteroid.x = asteroid.target.x + asteroid.target.width / 2.0 - asteroid.width / 2.0
                asteroid.y = asteroid.target.y + asteroid.target.height / 2.0 - asteroid.height / 2.0
                self._trigger_asteroid_impact(asteroid.target)
            else:
                active.append(asteroid)
        self.asteroids = active

        for impact in self.impacts:
            impact.remaining -= dt
        self.impacts = [impact for impact in self.impacts if impact.remaining > 0.0]

    def _spawn_musical_flyby(self) -> MusicalFlyby:
        art = next(item for item in ARTS if item.name == "galactic_cruiser")
        scale = 3.5
        width = art.width * scale
        direction = self._random.choice((-1.0, 1.0))
        speed = self._random.uniform(160.0, 220.0)
        start_x = -width if direction > 0 else self.width
        duration = (self.width + width) / speed
        return MusicalFlyby(
            art=art,
            x=start_x,
            y=self._random.uniform(self.height * 0.12, self.height * 0.42),
            vx=direction * speed,
            scale=scale,
            remaining=duration,
            lifetime=duration,
        )

    def _advance_musical_flybys(self, dt: float) -> None:
        self._music_flyby_timer -= dt
        if self._music_flyby_timer <= 0.0 and not self.musical_flybys:
            self.musical_flybys.append(self._spawn_musical_flyby())
            self._music_flyby_timer = self._random.uniform(45.0, 65.0)
        for flyby in self.musical_flybys:
            flyby.x += flyby.vx * dt
            flyby.remaining -= dt
        self.musical_flybys = [flyby for flyby in self.musical_flybys if flyby.remaining > 0.0]

    def _advance_space_scenes(self, dt: float) -> None:
        transition = self.space_transition
        if transition is None:
            self._space_scene_timer -= dt
            if self._space_scene_timer <= 0.0:
                self.space_transition = SpaceTransition(
                    destination=make_space_scene(self._random),
                    elapsed=0.0,
                    duration=4.2,
                    seed=self._random.getrandbits(64),
                )
            return

        transition.elapsed += dt
        if transition.elapsed >= transition.duration:
            self.space_scene = transition.destination
            self.space_transition = None
            # Space the starts of successive transports 1–5 minutes apart.
            self._space_scene_timer = max(
                1.0,
                self._random.uniform(self._space_interval_min, self._space_interval_max) - transition.duration,
            )

    def _advance_random_actions(self, dt: float) -> None:
        for flyer in self.flyers:
            if flyer.action is None:
                continue
            flyer.action_elapsed += dt
            if flyer.action_elapsed >= flyer.action_duration:
                flyer.action = None
                flyer.action_elapsed = 0.0
                flyer.action_duration = 0.0

        self._action_timer -= dt
        if self._action_timer <= 0.0:
            available = [flyer for flyer in self.flyers if flyer.action is None]
            if available:
                flyer = self._random.choice(available)
                flyer.action = self._random.choices(
                    ("stretch", "spin", "sparkle"), weights=(0.5, 0.25, 0.25), k=1
                )[0]
                flyer.action_elapsed = 0.0
                flyer.action_duration = self._random.uniform(0.75, 1.25)
            self._action_timer = self._random.uniform(5.0, 9.0)

    def _advance_lasers(self, dt: float) -> None:
        for ship in self.ships:
            if ship.pilot != "alien":
                continue
            ship.laser_timer -= dt
            if ship.laser_timer <= 0.0:
                direction = 1.0 if ship.vx >= 0 else -1.0
                muzzle_x = ship.x + (19.0 if direction > 0 else 5.0) * ship.scale
                muzzle_y = ship.y + 7.5 * ship.scale
                self.lasers.append(
                    LaserBolt(
                        x=muzzle_x,
                        y=muzzle_y,
                        vx=direction * 620.0,
                        remaining=0.28,
                        lifetime=0.28,
                        color=self._random.choice(
                            ((0.32, 0.92, 1.0), (1.0, 0.38, 0.72), (0.62, 1.0, 0.42))
                        ),
                    )
                )
                ship.laser_timer = self._random.uniform(4.0, 8.0)

        for laser in self.lasers:
            laser.x += laser.vx * dt
            laser.remaining -= dt
        self.lasers = [laser for laser in self.lasers if laser.remaining > 0.0]

    def _settle_flyer(self, flyer: Flyer, dt: float) -> None:
        if flyer.knockback_remaining <= 0.0:
            return
        speed = math.hypot(flyer.vx, flyer.vy)
        if speed > 0.0:
            target_speed = flyer.base_speed
            settled_speed = target_speed + (speed - target_speed) * math.exp(-1.8 * dt)
            flyer.vx *= settled_speed / speed
            flyer.vy *= settled_speed / speed
        flyer.knockback_remaining = max(0.0, flyer.knockback_remaining - dt)
        if flyer.knockback_remaining == 0.0:
            settled_speed = math.hypot(flyer.vx, flyer.vy)
            if settled_speed > 0.0:
                ratio = flyer.base_speed / settled_speed
                flyer.vx *= ratio
                flyer.vy *= ratio

    def _settle_ship(self, ship: ShipFlyby, dt: float) -> None:
        if ship.knockback_remaining <= 0.0:
            return
        direction = 1.0 if ship.vx >= 0.0 else -1.0
        speed = abs(ship.vx)
        settled_speed = ship.base_speed + (speed - ship.base_speed) * math.exp(-1.8 * dt)
        ship.vx = direction * settled_speed
        ship.knockback_remaining = max(0.0, ship.knockback_remaining - dt)
        if ship.knockback_remaining == 0.0:
            ship.vx = direction * ship.base_speed

    def advance(self, dt: float) -> None:
        if dt < 0:
            raise ValueError("dt cannot be negative")
        dt = min(float(dt), 0.25)
        self.elapsed += dt
        for flyer in self.flyers:
            self._settle_flyer(flyer, dt)
            max_x = max(0.0, self.width - flyer.width)
            max_y = max(0.0, self.height - flyer.height)
            flyer.x, flyer.vx = self._bounce(flyer.x, flyer.vx, max_x, dt)
            flyer.y, flyer.vy = self._bounce(flyer.y, flyer.vy, max_y, dt)

        for ship in self.ships:
            self._settle_ship(ship, dt)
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
        self._advance_random_actions(dt)
        self._advance_lasers(dt)
        self._advance_asteroids(dt)
        self._advance_musical_flybys(dt)
        self._advance_space_scenes(dt)
        for bubble in self.speech_bubbles:
            bubble.remaining -= dt
        self.speech_bubbles = [bubble for bubble in self.speech_bubbles if bubble.remaining > 0.0]
