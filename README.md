# Family Flyers ’95 Screensaver

A tiny, original pixel-art screensaver inspired by the playful sprite demos of the 1990s. Cats, a brown dog, two astronauts, mother and father, cow, pig, sheep, chicken, dinosaur, frog, butterfly, a UFO, space shuttle, galactic cruiser, rocket, planets, a moon, rainbow, kite, teddy bear, star sprites, and friendly robot drift around a starfield. The background has twinkling dot, cross, and diamond stars, plus occasional shooting stars. Six horizontal pilot ships carry male and female human pilots or friendly aliens; some turn around at the edges, while others leave the screen and re-enter from the opposite side. A galactic cruiser also makes a musical cross-screen flyby every so often. The starfield now surrounds a procedurally invented solar system with a glowing sun, colorful planets, rings, and little orbiting moons. About every one to five minutes, the scene makes a playful warp transit to another randomly generated system. Alien pilots occasionally fire brief, colorful cartoon laser streaks, and sprites randomly stretch, spin, or sparkle. Every so often, a pixel-art asteroid sweeps in and bonks a sprite, playing a synthesized “boing” with a matching speech bubble. A visible-radius shockwave makes only nearby sprites and ships jump or tumble with a stronger, temporary burst; their motion settles back to normal after about two seconds. Distant characters carry on undisturbed. Nothing is removed or damaged. The artwork is drawn in this project; it does not reuse Windows or other third-party sprites.

The first version targets XFCE Screensaver on X11. When XFCE starts the saver with `XSCREENSAVER_WINDOW`, the GTK 3 app embeds itself in that XEmbed socket. Without that variable, it opens a regular demo window; `--fullscreen` makes that demo fullscreen. The demo is not a screen lock and does not alter lock/authentication settings.

## Requirements

- Python 3
- GTK 3, PyGObject, Pycairo
- XFCE Screensaver for actual screensaver integration

On Arch/Manjaro these are provided by `gtk3`, `python-gobject`, `python-cairo`, and `xfce4-screensaver`.

## Run locally from the checkout

```sh
PYTHONPATH=src python3 -m family_flyers_95
PYTHONPATH=src python3 -m family_flyers_95 --fullscreen
```

`--count N` sets the number of drifting sprites; the default is 25 so all current sprite kinds appear. In demo mode, press **Escape** or click to exit. The default windowed mode is intentionally safe for development. XFCE plugin mode is selected automatically when `XSCREENSAVER_WINDOW` is present.

## Planetary transports

Each visit gets its own generated starfield, nebula colors, fictional system name, sun, and two to four varied planets; some planets have rings, colored bands, and orbiting moons. After a randomized 60–300 seconds, a roughly four-second warp tunnel with expanding rings and outward star streaks carries the scene into a newly generated system. An original synthesized `WHOOSH!` plays during the transit and fades with the visual cue; it respects `--mute` and the optional system-player behavior. Both interval bounds can be shortened for a preview; normal saver defaults remain one to five minutes.

```sh
PYTHONPATH=src python3 -m family_flyers_95 --fullscreen --transport-interval-min 10 --transport-interval-max 15
```

## Sprite sounds

After the first minute, the scene plays one short sound about every 60 seconds. Animal sprites have playful, synthesized animal-like calls; ships, robots, and other sprites use original retro electronic chirps, pews, or chimes. Each sound pops up a brief comic speech bubble with a matching caption (such as `MEOW!`, `MOO!`, `BEEP!`, or `PEW!`) beside the sprite that made it. The occasional asteroid bonk also has its own original “boing” sound and `BOING!` bubble. A separate galactic cruiser flyby plays a short original synthesized melody with a music-note bubble. The effects are generated from code (no recorded or third-party samples), kept deliberately quiet, and played asynchronously so animation stays smooth.

Playback uses the first available `pw-play`, `paplay`, or `aplay` executable. If none is installed or playback fails, the animation continues silently. Use `--mute` to silence sounds, or `--sound-interval SECONDS` to change the interval for a preview, for example:

```sh
PYTHONPATH=src python3 -m family_flyers_95 --fullscreen --sound-interval 5
```

## Test

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

The suite covers generated solar-system backgrounds and warp timing, sprite data, deterministic motion, asteroid impacts and harmless scatter, bouncing and wraparound ship paths, pilot variety, shooting-star timing, and GTK XEmbed startup when an X11 display is available. The XEmbed test opens a small temporary GTK host window and closes it afterward.

## License

Family Flyers ’95 Screensaver is licensed under the GNU Affero General Public License, version 3 or (at your option) any later version. See [LICENSE](LICENSE).

## XFCE integration status

A `.desktop` entry is provided in `data/`. It has not been installed or selected in any desktop session yet. The current test uses a GTK socket harness rather than changing XFCE preferences. Packaging, selection through the XFCE Screensaver manager, and deployment to other systems are follow-up steps.
