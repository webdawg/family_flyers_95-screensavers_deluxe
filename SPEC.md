# Project specification — Family Flyers ’95 Screensaver

## Goal

Create a lightweight, original, retro pixel-art animation that can run as an XFCE Screensaver theme on X11 and can also be previewed safely in a normal window.

## First-version requirements

- Include 18 recognizable sprite kinds: cat, brown dog, spaceship, mother, father, cow, pig, sheep, chicken, dinosaur, frog, butterfly, rocket, planet, rainbow, kite, teddy bear, and friendly robot.
- Use newly authored pixel art; do not copy Windows 95/Plus! assets or other copyrighted sprites.
- Move multiple sprites smoothly over a dark, starry background; stars twinkle and occasional shooting stars leave a visible trail.
- Add six horizontally flying pilot ships with male and female human pilots and friendly aliens visible in the cockpits. Some ships turn around at screen edges; others fly off-screen and re-enter from the opposite edge.
- Embed through the `XSCREENSAVER_WINDOW` XEmbed socket when launched by XFCE Screensaver.
- Without the XEmbed environment variable, launch a windowed demo by default; fullscreen is opt-in.
- In demo mode, Escape or a mouse click exits. The saver must not change passwords, locking, authentication, or desktop power settings.
- Preserve the scene’s relative spread when the drawable window changes size; ignore transient 1×1 allocations before GTK realizes the window.
- Keep the motion model testable without a display. Exercise GTK embedding on a local X11 display when available.

## Scope boundary

The first delivery is an application and plugin descriptor, not a system installation. Do not change desktop configuration, install packages, or deploy to another system without a separate explicit step. Test locally in a safe development environment; verify any later target deployment independently.

## Public project identity

Display name: **Family Flyers ’95 Screensaver**

Repository name: **`family_flyers_95-screensavers_deluxe`**
