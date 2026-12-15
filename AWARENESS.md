# Development status

## Current prototype (2026-12-13)

- GTK 3/XEmbed prototype for XFCE Screensaver on X11, with a safe windowed demo and opt-in fullscreen mode.
- Eighteen original pixel-art sprite kinds, a twinkling starfield, and occasional shooting-star trails.
- Six horizontal pilot-ship flybys carry male and female human pilots or friendly aliens. Some turn at screen edges; others leave the visible area and re-enter from the opposite edge.
- Scene positions scale with the drawable window, so sprites retain their spread when fullscreen dimensions differ from the demo size. Transient 1×1 GTK allocations are ignored.
- `make test`: 16 tests passed, including sprite/palette checks, pilot variety, bounce/wrap movement, shooting-star timing, resize behavior, and GTK XEmbed attachment. Python compilation and `.desktop` validation passed. PyGObject emitted Python 3.14 asyncio deprecation warnings during the GUI smoke test.
- A fullscreen render at 2160×1440 confirmed the sprites distribute across the display. The offline wheel contents were inspected; the app has not been installed or selected through the XFCE Screensaver manager.
- The project is licensed under AGPL-3.0-or-later. Original artwork is project-authored; no Windows or third-party sprites are included.

## Remaining

- Test selection and launch through the XFCE Screensaver manager.
- Document packaging/installation and verify any later deployment separately.
