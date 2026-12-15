# Family Flyers ’95 Screensaver

A tiny, original pixel-art screensaver inspired by the playful sprite demos of the 1990s. Cats, a brown dog, mother and father, cow, pig, sheep, chicken, dinosaur, frog, butterfly, spaceship, rocket, planet, rainbow, kite, teddy bear, and friendly robot drift around a starfield. Stars twinkle and occasional shooting stars cross the scene. Six horizontal pilot ships carry male and female human pilots or friendly aliens; some turn around at the edges, while others leave the screen and re-enter from the opposite side. The artwork is drawn in this project; it does not reuse Windows or other third-party sprites.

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

In demo mode, press **Escape** or click to exit. The default windowed mode is intentionally safe for development. XFCE plugin mode is selected automatically when `XSCREENSAVER_WINDOW` is present.

## Test

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

The suite covers sprite data, deterministic motion, bouncing and wraparound ship paths, pilot variety, shooting-star timing, and GTK XEmbed startup when an X11 display is available. The XEmbed test opens a small temporary GTK host window and closes it afterward.

## License

Family Flyers ’95 Screensaver is licensed under the GNU Affero General Public License, version 3 or (at your option) any later version. See [LICENSE](LICENSE).

## XFCE integration status

A `.desktop` entry is provided in `data/`. It has not been installed or selected in any desktop session yet. The current test uses a GTK socket harness rather than changing XFCE preferences. Packaging, selection through the XFCE Screensaver manager, and deployment to other systems are follow-up steps.
