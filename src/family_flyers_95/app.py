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

from .simulation import Simulation
from .sprites import ARTS, PALETTE, PILOT_ROWS, SHIP_ROWS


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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Family Flyers ’95 Screensaver")
    parser.add_argument("--fullscreen", action="store_true", help="show the standalone demo fullscreen")
    parser.add_argument("--count", type=int, default=20, help="number of drifting sprites (default: 20)")
    parser.add_argument("--seed", type=int, help="optional deterministic animation seed")
    args = parser.parse_args(argv)
    if args.count < 1:
        parser.error("--count must be at least one")

    Gtk.init([])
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

    simulation = Simulation(960, 540, count=args.count, seed=args.seed)
    rng = random.Random(args.seed)
    stars = [
        (rng.random(), rng.random(), rng.choice((1.0, 1.0, 2.0)), rng.random())
        for _ in range(100)
    ]
    last_tick = time.monotonic()

    def draw(_area: Gtk.DrawingArea, context: cairo.Context) -> bool:
        allocation = _area.get_allocation()
        width = max(1, allocation.width)
        height = max(1, allocation.height)
        simulation.resize(width, height)
        context.set_antialias(cairo.ANTIALIAS_NONE)
        context.set_source_rgb(*BACKGROUND)
        context.paint()

        for x_ratio, y_ratio, size, phase in stars:
            brightness = 0.32 + 0.4 * (0.5 + 0.5 * math.sin(simulation.elapsed * 1.4 + phase))
            context.set_source_rgba(0.68, 0.82, 1.0, brightness)
            context.rectangle(x_ratio * width, y_ratio * height, size, size)
            context.fill()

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

        for flyer in simulation.flyers:
            _draw_pixels(context, flyer.art.padded_rows(), flyer.x, flyer.y, flyer.scale)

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
        return False

    def tick() -> bool:
        nonlocal last_tick
        now = time.monotonic()
        dt = min(now - last_tick, 0.25)
        last_tick = now
        allocation = area.get_allocation()
        simulation.resize(max(1, allocation.width), max(1, allocation.height))
        simulation.advance(dt)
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
