# High Rise Roofing — animated videos

- `high-rise-roofing-promo.mp4`: 32s promo, 1920x1080 landscape
- `high-rise-roofing-ad-15s-vertical.mp4`: 15s ad, 1080x1920 vertical (Reels, TikTok, Shorts, Stories)

- `index.html`: the animation. Open it in a browser to watch it loop. Edit `CONFIG` at the top to add your phone, website and service area.
- `soundtrack.py`: builds `assets/soundtrack.wav` from scratch (no samples, royalty-free). Needs numpy and scipy.
- `render.js`: renders the MP4 with Playwright and ffmpeg. Run `node render.js`.

Open `index.html?ad` to preview the ad. Its scenes are in `ad-scenes.js`.

After editing:
- Promo: `python3 soundtrack.py && node render.js`
- Ad: `python3 soundtrack.py --ad && node render.js --ad`
