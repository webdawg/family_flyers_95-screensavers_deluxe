# Project specification — Family Flyers ’95 Screensaver

## Goal

Create a lightweight, original, retro pixel-art animation that can run as an XFCE Screensaver theme on X11 and can also be previewed safely in a normal window.

## First-version requirements

- Include the original characters plus two astronauts, a space shuttle, a galactic cruiser, a moon, a star sprite, and a ringed planet; retain the existing UFO, planet, and other family/animal sprites. Twinkle the background with varied point, cross, and diamond stars; generate a fresh fictional solar-system backdrop with a glowing sun and multiple planets for each visit, varying nebula colors, planet appearance, rings, and moons procedurally without external assets.
- Use newly authored pixel art; do not copy Windows 95/Plus! assets or other copyrighted sprites.
- Move multiple sprites smoothly over a dark, starry background; stars twinkle and occasional shooting stars leave a visible trail.
- After the initial minute, play one short sprite-associated sound about once per minute: playful animal-like calls for animals and original retro electronic effects for other sprites. Pop up a brief comic bubble beside the sound-producing sprite, with a matching caption for every animal and electronic effect. Synthesize the effects in code, keep playback asynchronous and quiet, support muting, and continue silently if no supported system audio player is available.
- Add six horizontally flying pilot ships with male and female human pilots and friendly aliens visible in the cockpits. Some ships turn around at screen edges; others fly off-screen and re-enter from the opposite edge. Alien pilots may fire short, colorful cartoon laser streaks. A distinct galactic cruiser should fly across the display every so often, playing an original short synthesized melody and showing a matching music-note bubble.
- Give sprites occasional brief random actions such as squash-and-stretch, a spin, or sparkles, while keeping motion smooth and the scene uncluttered.
- Transport the scene to another generated planet/solar system at random intervals of one to five minutes. Show a brief tunnel-like warp with expanding rings and outward star streaks, play an original synthesized `WHOOSH!`, and smoothly blend from the old scenery into the new one. Respect the app mute setting and continue silently if no audio player is available.
- Every so often, fly a pixel-art asteroid into a sprite, play an original synthesized “boing,” and show a matching `BOING!` speech bubble. The shockwave affects only sprites and ships within a visible radius: they jump or tumble with a noticeable temporary burst, then settle back to normal speed. Characters outside the radius carry on undisturbed. This is harmless visual slapstick: preserve every sprite.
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
