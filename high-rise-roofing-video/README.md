# High Rise Roofing — animated videos

- `high-rise-roofing-promo.mp4`: 32s promo, 1920x1080 landscape
- `high-rise-roofing-ad-15s-vertical.mp4`: 15s ad, 1080x1920 vertical (Reels, TikTok, Shorts, Stories)
- `high-rise-roofing-story.mp4`: 46s animated story (leak, call, fast response, repair steps, happy customer, logo), 1920x1080
- `high-rise-roofing-story-game-style.mp4`: the same story in an original action-video-game style (sunset color grade, minimap, objectives, XP pop-ups, "JOB COMPLETE")
- `high-rise-roofing-3d.mp4`: 48s 3D version (modeled house, street, branded van, rain, sun and shadows, shingle-by-shingle repair) rendered with three.js
- `high-rise-roofing-veo-vertical.mp4`: 59s vertical ad built from the realistic Google Veo footage (leak, call, van, repair, happy customer), with titles, phone number, logo, music and end card
- `VEO-PROMPTS.md`: Google Veo prompt kit
- `AI-VIDEO-PROMPTS.md`: shot-by-shot prompts for making a photorealistic version with an AI video tool

- `index.html`: the animation. Open it in a browser to watch it loop. Edit `CONFIG` at the top to add your phone, website and service area.
- `soundtrack.py`: builds `assets/soundtrack.wav` from scratch (no samples, royalty-free). Needs numpy and scipy.
- `render.js`: renders the MP4 with Playwright and ffmpeg. Run `node render.js`.

Open `index.html?ad` or `index.html?story` to preview. Their scenes are in `ad-scenes.js` and `story-scenes.js`.

After editing:
- Promo: `python3 soundtrack.py && node render.js`
- Ad: `python3 soundtrack.py --ad && node render.js --ad`
- Story: `python3 soundtrack.py --story && node render.js --story`
- Game style: `python3 soundtrack.py --game && node render.js --story --game` (preview: `index.html?story&game`)
- Veo cut: extract the edited footage to `veo-frames/` (see `veo-scenes.js`), then `python3 soundtrack.py --veo`, mix with `assets/veo-ambience.wav` into `assets/soundtrack-veo.wav`, and run `node render.js --veo`
- 3D: `npm install && python3 soundtrack.py --real && node render.js --real` (preview: `index.html?real`, served over http; the scene is in `real3d.js`, titles in `real-scenes.js`)
