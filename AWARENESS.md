# Development status

## Current prototype (2026-12-15)

- GTK 3/XEmbed prototype for XFCE Screensaver on X11, with a safe windowed demo and opt-in fullscreen mode.
- Twenty-five original pixel-art sprite kinds, including two astronauts, multiple spacecraft, a star sprite, planets and a moon; the background also has twinkling dot/cross/diamond stars and occasional shooting-star trails.
- Sprites now occasionally stretch, spin, or sparkle; alien-piloted ships fire short, colorful cartoon laser streaks. A pixel-art asteroid periodically bonks one sprite, plays an original synthesized boing with a matching bubble, and gives only nearby sprites/ships a visible jump or tumble. The stronger knockback fades back to normal in about two seconds; distant characters continue undisturbed and no sprites are removed. Event timing and behavior are covered by display-independent tests.
- Six horizontal pilot-ship flybys carry male and female human pilots or friendly aliens. Some turn at screen edges; others leave the visible area and re-enter from the opposite edge. A separate galactic cruiser crosses the screen every 45–65 seconds after a short initial delay, playing an original synthesized melody and showing a music-note bubble.
- Scene positions scale with the drawable window, so sprites retain their spread when fullscreen dimensions differ from the demo size. Transient 1×1 GTK allocations are ignored.
- `make test`: 37 tests passed, including sprite/palette checks, new astronaut/spacecraft/planet/moon/star art and audio mappings, musical ship flyby and melody caption, motion, radius-limited asteroid impacts/tumbling/settling, randomized actions, alien laser timing/lifetime, speech-bubble target/lifetime and complete sound-caption mapping, audio waveform/scheduling, resize behavior, and GTK XEmbed attachment. Python compilation passed. PyGObject emitted Python 3.14 asyncio deprecation warnings during the GUI smoke test.
- A fullscreen render at 2160×1440 confirmed the sprites distribute across the display. The offline wheel contents were inspected. The app was subsequently deployed to the kids laptop and selected in XFCE Screensaver settings; its daemon starts after reboot. Actual Family Flyers scene launch and no-password interaction still need acceptance.
- Added original, synthesized animal-like and retro electronic sound effects, scheduled one per minute after the initial minute. Every effect has matching comic onomatopoeia in a bubble anchored to the sprite that made the sound. They use only Python standard-library waveform generation and optional `pw-play`, `paplay`, or `aplay`; playback runs asynchronously and can be muted with `--mute`. Animal/retro effects, asteroid boing, and the new galactic flyby melody have matching bubbles. Both styles were auditioned locally through `pw-play`. The already-deployed laptop wheel predates the current sound, bubble, random-action, asteroid, and space-sprite features.
- The project is licensed under AGPL-3.0-or-later. Original artwork and sounds are project-authored; no Windows or third-party art/audio assets are included.

## Remaining

- Verify which supported audio player is available on the kids laptop before a future deployment.
- Test Family Flyers scene launch and no-password behavior through the kids laptop's screensaver.
- Rebuild/publish the current feature-complete wheel and deploy to the laptop only as a separate authorized step.
