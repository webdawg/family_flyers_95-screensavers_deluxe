"""GTK 3/XEmbed frontend for Family Flyers ’95 Screensaver."""

from __future__ import annotations

import argparse
import math
import os
import random
import time

import cairo
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GLib, Gtk

from .audio import SoundEffects
from .simulation import Flyer, Impact, Simulation, SpeechBubble
from .space import CelestialBody, SpaceScene, SpaceTransition
from .sprites import ARTS, ASTEROID_ART, PALETTE, PILOT_ROWS, SHIP_ROWS


BACKGROUND = (0.015, 0.025, 0.11)


def _rgb(hex_color: str) -> tuple[float, float, float]:
    value = hex_color.lstrip("#")
    return tuple(int(value[index:index + 2], 16) / 255.0 for index in (0, 2, 4))


def _socket_id(value: str) -> int:
    try:
        return int(value, 0)
    except ValueError:
        return int(value, 16)


def _draw_pixels(
    context: cairo.Context,
    rows: tuple[str, ...],
    x: float,
    y: float,
    scale: float,
    mirror: bool = False,
) -> None:
    width = max(map(len, rows))
    for row_index, source_row in enumerate(rows):
        row = source_row.ljust(width, ".")
        if mirror:
            row = row[::-1]
        for column_index, pixel in enumerate(row):
            if pixel == ".":
                continue
            context.set_source_rgb(*_rgb(PALETTE[pixel]))
            context.rectangle(
                round(x + column_index * scale),
                round(y + row_index * scale),
                max(1, round(scale)),
                max(1, round(scale)),
            )
            context.fill()


def _draw_flyer(context: cairo.Context, flyer: Flyer) -> None:
    rows = flyer.art.padded_rows()
    center_x = flyer.x + flyer.width / 2.0
    center_y = flyer.y + flyer.height / 2.0

    if flyer.knockback_remaining > 0.0:
        progress = flyer.knockback_progress
        jump = 4.0 * flyer.knockback_height * progress * (1.0 - progress)
        rotation = flyer.knockback_rotation * math.sin(math.pi * progress)
        context.save()
        context.translate(center_x, center_y - jump)
        context.rotate(rotation)
        _draw_pixels(context, rows, -flyer.width / 2.0, -flyer.height / 2.0, flyer.scale)
        context.restore()
    elif flyer.action == "stretch":
        pulse = math.sin(math.pi * flyer.action_progress)
        context.save()
        context.translate(center_x, center_y)
        context.scale(1.0 + 0.42 * pulse, 1.0 - 0.2 * pulse)
        _draw_pixels(context, rows, -flyer.width / 2.0, -flyer.height / 2.0, flyer.scale)
        context.restore()
    elif flyer.action == "spin":
        context.save()
        context.translate(center_x, center_y)
        context.rotate(math.tau * flyer.action_progress)
        _draw_pixels(context, rows, -flyer.width / 2.0, -flyer.height / 2.0, flyer.scale)
        context.restore()
    else:
        _draw_pixels(context, rows, flyer.x, flyer.y, flyer.scale)

    if flyer.action == "sparkle":
        alpha = math.sin(math.pi * flyer.action_progress)
        radius = flyer.scale * 1.25
        context.save()
        context.set_source_rgba(1.0, 0.9, 0.48, alpha)
        context.set_line_width(max(1.0, flyer.scale * 0.35))
        context.set_line_cap(cairo.LINE_CAP_ROUND)
        for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            x = center_x + dx * flyer.width * 0.38
            y = center_y + dy * flyer.height * 0.38
            context.move_to(x - radius, y)
            context.line_to(x + radius, y)
            context.move_to(x, y - radius)
            context.line_to(x, y + radius)
        context.stroke()
        context.restore()


def _rounded_rectangle(context: cairo.Context, x: float, y: float, width: float, height: float, radius: float) -> None:
    radius = min(radius, width / 2.0, height / 2.0)
    context.new_path()
    context.move_to(x + radius, y)
    context.line_to(x + width - radius, y)
    context.arc(x + width - radius, y + radius, radius, -math.pi / 2.0, 0.0)
    context.line_to(x + width, y + height - radius)
    context.arc(x + width - radius, y + height - radius, radius, 0.0, math.pi / 2.0)
    context.line_to(x + radius, y + height)
    context.arc(x + radius, y + height - radius, radius, math.pi / 2.0, math.pi)
    context.line_to(x, y + radius)
    context.arc(x + radius, y + radius, radius, math.pi, 3.0 * math.pi / 2.0)
    context.close_path()


def _draw_speech_bubble(
    context: cairo.Context,
    bubble: SpeechBubble,
    screen_width: int,
    screen_height: int,
) -> None:
    target = bubble.target
    context.save()
    context.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    context.set_font_size(18.0)
    extents = context.text_extents(bubble.text)
    padding_x = 12.0
    padding_y = 8.0
    box_width = extents.width + padding_x * 2.0
    box_height = extents.height + padding_y * 2.0
    tail_height = 10.0
    center_x = target.x + target.width / 2.0
    above = (
        target.y >= box_height + tail_height + 8.0
        and target.y + target.height + box_height + tail_height + 8.0 <= screen_height
    ) or target.y + target.height + box_height + tail_height + 8.0 > screen_height
    box_x = min(max(center_x - box_width / 2.0, 4.0), max(4.0, screen_width - box_width - 4.0))
    tail_x = min(max(center_x, box_x + 12.0), box_x + box_width - 12.0)
    if above:
        box_y = max(4.0, target.y - box_height - tail_height - 3.0)
        tail_base = box_y + box_height
        tip_y = target.y - 2.0
        tail_points = ((tail_x - 7.0, tail_base - 1.0), (tail_x + 7.0, tail_base - 1.0), (center_x, tip_y))
    else:
        box_y = min(target.y + target.height + tail_height + 3.0, max(4.0, screen_height - box_height - 4.0))
        tail_base = box_y
        tip_y = target.y + target.height + 2.0
        tail_points = ((tail_x - 7.0, tail_base + 1.0), (tail_x + 7.0, tail_base + 1.0), (center_x, tip_y))

    fade_in = min(1.0, bubble.progress / 0.12)
    fade_out = min(1.0, bubble.remaining / 0.22)
    alpha = min(fade_in, fade_out)
    context.set_line_width(2.0)
    context.move_to(*tail_points[0])
    context.line_to(*tail_points[2])
    context.line_to(*tail_points[1])
    context.close_path()
    context.set_source_rgba(1.0, 0.97, 0.82, alpha)
    context.fill_preserve()
    context.set_source_rgba(0.12, 0.13, 0.2, alpha)
    context.stroke()

    _rounded_rectangle(context, box_x, box_y, box_width, box_height, 8.0)
    context.set_source_rgba(1.0, 0.97, 0.82, alpha)
    context.fill_preserve()
    context.set_source_rgba(0.12, 0.13, 0.2, alpha)
    context.stroke()
    context.set_source_rgba(0.08, 0.09, 0.16, alpha)
    context.move_to(box_x + padding_x - extents.x_bearing, box_y + padding_y - extents.y_bearing)
    context.show_text(bubble.text)
    context.restore()


def _draw_music_note(context: cairo.Context, x: float, y: float, size: float) -> None:
    context.save()
    context.set_source_rgba(0.78, 0.9, 1.0, 0.92)
    context.set_line_width(max(1.0, size * 0.14))
    stem_x = x + size * 0.65
    context.move_to(stem_x, y)
    context.line_to(stem_x, y + size * 0.88)
    context.curve_to(
        stem_x + size * 0.2,
        y + size * 0.28,
        stem_x + size * 0.9,
        y + size * 0.34,
        stem_x + size * 0.55,
        y + size * 0.05,
    )
    context.stroke()
    context.arc(x + size * 0.35, y + size * 0.9, size * 0.28, 0.0, math.tau)
    context.fill()
    context.restore()


def _draw_celestial_body(
    context: cairo.Context,
    body: CelestialBody,
    width: float,
    height: float,
    elapsed: float,
    alpha: float,
) -> None:
    center_x = body.x * width
    center_y = body.y * height
    radius = body.radius * min(width, height)

    if body.kind == "planet" and body.ringed:
        context.save()
        context.translate(center_x, center_y)
        context.rotate(-0.24)
        context.scale(1.0, 0.38)
        context.arc(0.0, 0.0, radius * 1.55, 0.0, math.tau)
        context.set_line_width(max(2.0, radius * 0.2))
        context.set_source_rgba(*body.accent, 0.72 * alpha)
        context.stroke()
        context.restore()

    if body.kind == "sun":
        glow = cairo.RadialGradient(center_x, center_y, radius * 0.45, center_x, center_y, radius * 2.5)
        glow.add_color_stop_rgba(0.0, *body.color, 0.42 * alpha)
        glow.add_color_stop_rgba(1.0, *body.color, 0.0)
        context.arc(center_x, center_y, radius * 2.5, 0.0, math.tau)
        context.set_source(glow)
        context.fill()

    bright = tuple(min(1.0, channel * 1.28 + 0.06) for channel in body.color)
    shade = cairo.RadialGradient(
        center_x - radius * 0.34,
        center_y - radius * 0.36,
        radius * 0.04,
        center_x,
        center_y,
        radius * 1.12,
    )
    shade.add_color_stop_rgba(0.0, *bright, alpha)
    shade.add_color_stop_rgba(0.68, *body.color, 0.96 * alpha)
    shade.add_color_stop_rgba(1.0, *body.accent, 0.9 * alpha)
    context.arc(center_x, center_y, radius, 0.0, math.tau)
    context.set_source(shade)
    context.fill()

    if body.kind == "planet" and body.banded:
        context.save()
        context.arc(center_x, center_y, radius * 0.98, 0.0, math.tau)
        context.clip()
        context.set_source_rgba(*body.accent, 0.36 * alpha)
        for offset, band_height in ((-0.42, 0.13), (-0.08, 0.09), (0.28, 0.16)):
            context.rectangle(
                center_x - radius,
                center_y + radius * offset,
                radius * 2.0,
                radius * band_height,
            )
            context.fill()
        context.restore()

    if body.kind == "planet" and body.ringed:
        context.save()
        context.translate(center_x, center_y)
        context.rotate(-0.24)
        context.scale(1.0, 0.38)
        context.arc(0.0, 0.0, radius * 1.55, math.pi, math.tau)
        context.set_line_width(max(1.0, radius * 0.075))
        context.set_source_rgba(0.92, 0.84, 0.63, 0.8 * alpha)
        context.stroke()
        context.restore()

    for moon_index in range(body.moons):
        angle = elapsed * 0.12 + body.orbit_phase + math.tau * moon_index / max(1, body.moons)
        moon_x = center_x + math.cos(angle) * radius * 1.85
        moon_y = center_y + math.sin(angle) * radius * 0.88
        moon_radius = max(2.0, radius * 0.14)
        context.arc(moon_x, moon_y, moon_radius, 0.0, math.tau)
        context.set_source_rgba(0.74, 0.82, 0.92, 0.78 * alpha)
        context.fill()
        context.arc(moon_x - moon_radius * 0.25, moon_y - moon_radius * 0.2, moon_radius * 0.68, 0.0, math.tau)
        context.set_source_rgba(0.92, 0.94, 1.0, 0.48 * alpha)
        context.fill()


def _draw_space_scene(
    context: cairo.Context,
    scene: SpaceScene,
    width: float,
    height: float,
    elapsed: float,
    alpha: float = 1.0,
) -> None:
    if alpha <= 0.0:
        return
    context.save()
    context.push_group()
    context.set_antialias(cairo.ANTIALIAS_BEST)
    context.set_source_rgb(*scene.background)
    context.paint()

    for x_ratio, y_ratio, strength in ((0.27, 0.34, 0.22), (0.76, 0.7, 0.15)):
        x, y = x_ratio * width, y_ratio * height
        radius = max(width, height) * 0.58
        nebula = cairo.RadialGradient(x, y, 0.0, x, y, radius)
        nebula.add_color_stop_rgba(0.0, *scene.nebula, strength)
        nebula.add_color_stop_rgba(0.56, *scene.nebula, strength * 0.45)
        nebula.add_color_stop_rgba(1.0, *scene.nebula, 0.0)
        context.rectangle(0.0, 0.0, width, height)
        context.set_source(nebula)
        context.fill()

    for star in scene.stars:
        x, y = star.x * width, star.y * height
        brightness = 0.28 + 0.55 * (0.5 + 0.5 * math.sin(elapsed * 1.4 + star.phase))
        context.set_source_rgba(0.72, 0.84, 1.0, brightness)
        if star.shape == "cross":
            context.rectangle(x - star.size / 2.0, y - star.size * 2.0, star.size, star.size * 4.0)
            context.rectangle(x - star.size * 2.0, y - star.size / 2.0, star.size * 4.0, star.size)
            context.fill()
        elif star.shape == "diamond":
            context.move_to(x, y - star.size * 1.5)
            context.line_to(x + star.size, y)
            context.line_to(x, y + star.size * 1.5)
            context.line_to(x - star.size, y)
            context.close_path()
            context.fill()
        else:
            context.rectangle(x, y, star.size, star.size)
            context.fill()

    for body in sorted(scene.bodies, key=lambda item: item.radius, reverse=True):
        _draw_celestial_body(context, body, width, height, elapsed, alpha)

    group = context.pop_group()
    context.set_source(group)
    context.paint_with_alpha(alpha)
    context.restore()


def _draw_warp_streaks(
    context: cairo.Context,
    transition: SpaceTransition,
    width: float,
    height: float,
) -> None:
    progress = transition.progress
    intensity = math.sin(math.pi * progress)
    if intensity <= 0.0:
        return
    rng = random.Random(transition.seed)
    center_x, center_y = width / 2.0, height / 2.0
    max_radius = math.hypot(width, height) * 0.62
    context.save()
    context.set_antialias(cairo.ANTIALIAS_BEST)
    context.set_line_cap(cairo.LINE_CAP_ROUND)

    # Expanding luminous ellipses create the feeling of flying through a tube.
    for index in range(7):
        depth = (index / 7.0 + progress * 0.9) % 1.0
        radius_x = width * (0.08 + depth * 0.78)
        radius_y = height * (0.08 + depth * 0.80)
        ring_color = (0.42, 0.82, 1.0) if index % 2 == 0 else (0.82, 0.56, 1.0)
        context.save()
        context.translate(center_x, center_y)
        context.scale(radius_x, radius_y)
        context.arc(0.0, 0.0, 1.0, 0.0, math.tau)
        context.set_line_width(max(0.001, 2.8 / min(radius_x, radius_y)))
        context.set_source_rgba(*ring_color, intensity * (0.42 + 0.32 * (1.0 - depth)))
        context.stroke()
        context.restore()

    for _ in range(90):
        angle = rng.random() * math.tau
        start = rng.random() * max_radius * (0.2 + progress * 0.55)
        length = (18.0 + rng.random() * min(width, height) * 0.22) * intensity
        end = min(max_radius, start + length)
        x1 = center_x + math.cos(angle) * start
        y1 = center_y + math.sin(angle) * start
        x2 = center_x + math.cos(angle) * end
        y2 = center_y + math.sin(angle) * end
        color = rng.choice(((0.65, 0.86, 1.0), (1.0, 0.85, 0.62), (0.82, 0.69, 1.0)))
        context.set_source_rgba(*color, intensity * rng.uniform(0.3, 0.82))
        context.set_line_width(rng.choice((1.0, 1.3, 1.8)))
        context.move_to(x1, y1)
        context.line_to(x2, y2)
        context.stroke()

    context.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    context.set_font_size(24.0)
    label = "WHOOSH!"
    extents = context.text_extents(label)
    padding = 14.0
    box_width = extents.width + padding * 2.0
    box_height = extents.height + 12.0
    box_x = center_x - box_width / 2.0
    box_y = height * 0.83
    _rounded_rectangle(context, box_x, box_y, box_width, box_height, 10.0)
    context.set_source_rgba(0.015, 0.035, 0.12, 0.82 * intensity)
    context.fill_preserve()
    context.set_line_width(2.0)
    context.set_source_rgba(0.55, 0.86, 1.0, 0.9 * intensity)
    context.stroke()
    context.set_source_rgba(0.94, 0.98, 1.0, intensity)
    context.move_to(box_x + padding - extents.x_bearing, box_y + 6.0 - extents.y_bearing)
    context.show_text(label)
    context.restore()


def _draw_impact(context: cairo.Context, impact: Impact) -> None:
    progress = impact.progress
    alpha = max(0.0, 1.0 - progress)
    radius = max(2.0, impact.max_radius * progress)
    context.save()
    context.set_line_cap(cairo.LINE_CAP_ROUND)
    context.set_line_width(9.0 * alpha + 2.0)
    context.set_source_rgba(1.0, 0.55, 0.18, 0.8 * alpha)
    context.arc(impact.x, impact.y, radius, 0.0, math.tau)
    context.stroke()
    context.set_line_width(3.0 * alpha + 1.0)
    context.set_source_rgba(1.0, 0.88, 0.42, 0.9 * alpha)
    context.arc(impact.x, impact.y, radius * 0.88, 0.0, math.tau)
    context.stroke()

    for index in range(12):
        angle = math.tau * index / 12.0
        context.move_to(
            impact.x + math.cos(angle) * radius * 0.91,
            impact.y + math.sin(angle) * radius * 0.91,
        )
        context.line_to(
            impact.x + math.cos(angle) * radius * 1.02,
            impact.y + math.sin(angle) * radius * 1.02,
        )
    context.set_line_width(3.0 * alpha + 1.0)
    context.stroke()

    context.restore()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Family Flyers ’95 Screensaver")
    parser.add_argument("--fullscreen", action="store_true", help="show the standalone demo fullscreen")
    parser.add_argument("--count", type=int, default=25, help="number of drifting sprites (default: 25)")
    parser.add_argument("--seed", type=int, help="optional deterministic animation seed")
    parser.add_argument("--mute", action="store_true", help="disable sprite sounds")
    parser.add_argument(
        "--sound-interval",
        type=float,
        default=60.0,
        metavar="SECONDS",
        help="seconds between sprite sounds (default: 60)",
    )
    parser.add_argument(
        "--transport-interval-min",
        type=float,
        default=60.0,
        metavar="SECONDS",
        help="minimum seconds between planet/solar-system transports (default: 60)",
    )
    parser.add_argument(
        "--transport-interval-max",
        type=float,
        default=300.0,
        metavar="SECONDS",
        help="maximum seconds between planet/solar-system transports (default: 300)",
    )
    args = parser.parse_args(argv)
    if args.count < 1:
        parser.error("--count must be at least one")
    if args.sound_interval <= 0:
        parser.error("--sound-interval must be positive")
    if (
        not math.isfinite(args.transport_interval_min)
        or not math.isfinite(args.transport_interval_max)
        or args.transport_interval_min < 4.2
        or args.transport_interval_max < args.transport_interval_min
    ):
        parser.error("transport interval bounds must be finite, min >= 4.2, and max >= min")

    Gtk.init([])
    sound_effects = SoundEffects(enabled=not args.mute, interval=args.sound_interval)
    socket_value = os.environ.get("XSCREENSAVER_WINDOW")
    if socket_value:
        window = Gtk.Plug.new(_socket_id(socket_value))
        embedded = True
    else:
        window = Gtk.Window(title="Family Flyers ’95 Screensaver")
        window.set_default_size(960, 540)
        embedded = False
        if args.fullscreen:
            window.set_decorated(False)
            window.fullscreen()

    area = Gtk.DrawingArea()
    area.set_can_focus(True)
    window.add(area)

    simulation = Simulation(
        960,
        540,
        count=args.count,
        seed=args.seed,
        space_interval_min=args.transport_interval_min,
        space_interval_max=args.transport_interval_max,
    )
    last_tick = time.monotonic()

    def draw(_area: Gtk.DrawingArea, context: cairo.Context) -> bool:
        allocation = _area.get_allocation()
        width = max(1, allocation.width)
        height = max(1, allocation.height)
        simulation.resize(width, height)
        context.set_antialias(cairo.ANTIALIAS_NONE)
        transition = simulation.space_transition
        _draw_space_scene(context, simulation.space_scene, width, height, simulation.elapsed)
        if transition is not None:
            progress = transition.progress
            blend = progress * progress * (3.0 - 2.0 * progress)
            _draw_space_scene(context, transition.destination, width, height, simulation.elapsed, blend)
            _draw_warp_streaks(context, transition, width, height)

        for shooting_star in simulation.shooting_stars:
            alpha = max(0.0, min(1.0, shooting_star.remaining / shooting_star.lifetime))
            context.set_line_width(3.0)
            context.set_line_cap(cairo.LINE_CAP_ROUND)
            context.set_source_rgba(0.82, 0.91, 1.0, alpha * 0.95)
            context.move_to(shooting_star.x, shooting_star.y)
            context.line_to(
                shooting_star.x - shooting_star.vx * 0.16,
                shooting_star.y - shooting_star.vy * 0.16,
            )
            context.stroke()
            context.set_source_rgba(1.0, 0.98, 0.82, alpha)
            context.arc(shooting_star.x, shooting_star.y, 2.0, 0, math.tau)
            context.fill()

        for asteroid in simulation.asteroids:
            center_x = asteroid.x + asteroid.width / 2.0
            center_y = asteroid.y + asteroid.height / 2.0
            context.save()
            context.set_line_cap(cairo.LINE_CAP_ROUND)
            context.set_line_width(asteroid.scale * 2.8)
            context.set_source_rgba(1.0, 0.48, 0.2, 0.56)
            context.move_to(center_x - asteroid.vx * 0.12, center_y - asteroid.vy * 0.12)
            context.line_to(center_x, center_y)
            context.stroke()
            context.set_line_width(asteroid.scale * 0.9)
            context.set_source_rgba(1.0, 0.88, 0.58, 0.78)
            context.move_to(center_x - asteroid.vx * 0.08, center_y - asteroid.vy * 0.08)
            context.line_to(center_x, center_y)
            context.stroke()
            context.translate(center_x, center_y)
            context.rotate(asteroid.angle)
            _draw_pixels(
                context,
                ASTEROID_ART.padded_rows(),
                -asteroid.width / 2.0,
                -asteroid.height / 2.0,
                asteroid.scale,
            )
            context.restore()

        for flyer in simulation.flyers:
            _draw_flyer(context, flyer)

        for ship in simulation.ships:
            moving_left = ship.vx < 0
            _draw_pixels(context, SHIP_ROWS, ship.x, ship.y, ship.scale, mirror=moving_left)
            _draw_pixels(
                context,
                PILOT_ROWS[ship.pilot],
                ship.x + 8.5 * ship.scale,
                ship.y + 2.5 * ship.scale,
                ship.scale,
                mirror=moving_left,
            )

        for flyby in simulation.musical_flybys:
            moving_left = flyby.vx < 0
            _draw_pixels(
                context,
                flyby.art.padded_rows(),
                flyby.x,
                flyby.y,
                flyby.scale,
                mirror=moving_left,
            )
            note_direction = 1.0 if moving_left else -1.0
            for index in range(3):
                note_x = flyby.x + flyby.width / 2.0 + note_direction * (index + 1) * flyby.scale * 3.2
                note_y = flyby.y - flyby.scale * (1.0 + 0.8 * (index % 2))
                _draw_music_note(context, note_x, note_y, flyby.scale * 2.7)

        for impact in simulation.impacts:
            _draw_impact(context, impact)

        for laser in simulation.lasers:
            alpha = max(0.0, min(1.0, laser.remaining / laser.lifetime))
            tail_x = laser.x - laser.vx * 0.045
            context.save()
            context.set_line_cap(cairo.LINE_CAP_ROUND)
            context.set_line_width(5.0)
            context.set_source_rgba(*laser.color, 0.48 * alpha)
            context.move_to(tail_x, laser.y)
            context.line_to(laser.x, laser.y)
            context.stroke()
            context.set_line_width(1.8)
            context.set_source_rgba(0.94, 1.0, 1.0, alpha)
            context.move_to(tail_x, laser.y)
            context.line_to(laser.x, laser.y)
            context.stroke()
            context.restore()

        for bubble in simulation.speech_bubbles:
            _draw_speech_bubble(context, bubble, width, height)
        return False

    def tick() -> bool:
        nonlocal last_tick
        now = time.monotonic()
        dt = min(now - last_tick, 0.25)
        last_tick = now
        allocation = area.get_allocation()
        simulation.resize(max(1, allocation.width), max(1, allocation.height))
        simulation.advance(dt)
        sound_event = sound_effects.tick(simulation, now)
        if sound_event is not None:
            simulation.show_speech_bubble(sound_event.sprite, sound_event.caption)
        transition = simulation.space_transition
        if transition is not None and transition.sound_pending:
            sound_effects.play_effect(transition, "space_warp", "space_warp")
            transition.sound_pending = False
        for impact in simulation.impacts:
            if impact.sound_pending:
                impact_event = sound_effects.play_effect(impact.target, "asteroid", "boing")
                if impact_event is not None:
                    simulation.show_speech_bubble(impact.target, impact_event.caption)
                    impact.sound_pending = False
        for flyby in simulation.musical_flybys:
            visible_center = 0.0 <= flyby.x + flyby.width / 2.0 <= simulation.width
            if flyby.sound_pending and visible_center:
                music_event = sound_effects.play_effect(flyby, "musical_flyby", "space_melody")
                if music_event is not None:
                    simulation.show_speech_bubble(flyby, music_event.caption, lifetime=3.8)
                    flyby.sound_pending = False
        area.queue_draw()
        return GLib.SOURCE_CONTINUE

    def close_demo(*_args: object) -> bool:
        Gtk.main_quit()
        return True

    window.connect("destroy", lambda *_args: Gtk.main_quit())
    if not embedded:
        window.add_events(Gdk.EventMask.KEY_PRESS_MASK | Gdk.EventMask.BUTTON_PRESS_MASK)
        window.connect("key-press-event", lambda _w, event: close_demo() if event.keyval == Gdk.KEY_Escape else False)
        window.connect("button-press-event", close_demo)
    area.connect("draw", draw)
    window.show_all()
    area.grab_focus()
    GLib.timeout_add(33, tick)
    Gtk.main()
    return 0
