# High Rise Roofing — animated promo (32s, 1080p)

**Output:** `high-rise-roofing-promo.mp4`

- `index.html`: the animation. Open it in a browser to watch it loop. Edit `CONFIG` at the top to add your phone, website and service area.
- `soundtrack.py`: builds `assets/soundtrack.wav` from scratch (no samples, royalty-free). Needs numpy and scipy.
- `render.js`: renders the MP4 with Playwright and ffmpeg. Run `node render.js`.

After editing: `python3 soundtrack.py && node render.js`
