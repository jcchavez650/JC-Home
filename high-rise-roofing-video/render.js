// Renders index.html frame-by-frame into an MP4 (with soundtrack.wav if present).
// Usage: node render.js [--ad|--story] [out.mp4]   full video (--ad = 15s vertical ad, --story = leak-to-repair story)
//        node render.js [--ad] --stills 1,9.6,16     JPG stills to ./stills
const { chromium } = require('playwright');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { spawn } = require('child_process');

const ROOT = __dirname;
const TYPES = { '.html': 'text/html', '.png': 'image/png', '.ttf': 'font/ttf', '.js': 'text/javascript' };
const server = http.createServer((req, res) => {
  const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(ROOT) || !fs.existsSync(p)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': TYPES[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});

(async () => {
  await new Promise(r => server.listen(0, r));
  const AD = process.argv.includes('--ad'), STORY = process.argv.includes('--story'), GAME = process.argv.includes('--game'), REAL = process.argv.includes('--real'), VEO = process.argv.includes('--veo');
  const url = `http://127.0.0.1:${server.address().port}/index.html?render${VEO ? '&veo' : AD ? '&ad' : STORY ? '&story' + (GAME ? '&game' : '') : REAL ? '&real' : ''}`;
  const browser = await chromium.launch(REAL ? { args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] } : {});
  const page = await browser.newPage({ viewport: AD || VEO ? { width: 1080, height: 1920 } : { width: 1920, height: 1080 } });
  page.on('pageerror', e => console.error('PAGE ERROR', e.message));
  page.on('console', m => { if (m.type() === 'error') console.error('CONSOLE', m.text()); });
  await page.goto(url);
  await page.evaluate(() => window.READY);
  const grab = t => page.evaluate(async t => { if (window.prepare) await window.prepare(t); window.render(t); return document.getElementById('c').toDataURL('image/jpeg', 0.95).split(',')[1]; }, t);

  const si = process.argv.indexOf('--stills');
  if (si > -1) {
    fs.mkdirSync(path.join(ROOT, 'stills'), { recursive: true });
    for (const t of process.argv[si + 1].split(',').map(Number)) {
      fs.writeFileSync(path.join(ROOT, 'stills', `${VEO ? 'veo-' : AD ? 'ad-' : STORY ? (GAME ? 'game-' : 'story-') : REAL ? 'real-' : ''}t${t.toFixed(2)}.jpg`), Buffer.from(await grab(t), 'base64'));
    }
  } else {
    const out = process.argv.slice(2).find(a => a.endsWith('.mp4')) || path.join(ROOT, VEO ? 'high-rise-roofing-veo-vertical.mp4' : AD ? 'high-rise-roofing-ad-15s-vertical.mp4' : STORY ? (GAME ? 'high-rise-roofing-story-game-style.mp4' : 'high-rise-roofing-story.mp4') : REAL ? 'high-rise-roofing-3d.mp4' : 'high-rise-roofing-promo.mp4');
    const { DUR, FPS } = await page.evaluate(() => ({ DUR: window.DUR, FPS: window.FPS }));
    const audio = path.join(ROOT, 'assets', VEO ? 'soundtrack-veo.wav' : AD ? 'soundtrack-ad.wav' : STORY ? (GAME ? 'soundtrack-game.wav' : 'soundtrack-story.wav') : REAL ? 'soundtrack-3d.wav' : 'soundtrack.wav');
    const args = ['-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-'];
    if (fs.existsSync(audio)) args.push('-i', audio, '-c:a', 'aac', '-b:a', '192k', '-shortest');
    args.push('-c:v', 'libx264', '-preset', 'slow', '-crf', STORY || REAL ? '22' : VEO ? '23' : '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out);
    const ff = spawn('ffmpeg', args, { stdio: ['pipe', 'ignore', 'inherit'] });
    const n = Math.round(DUR * FPS);
    for (let i = 0; i < n; i++) {
      const buf = Buffer.from(await grab(i / FPS), 'base64');
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (i % 150 === 0) console.log(`frame ${i}/${n}`);
    }
    ff.stdin.end();
    await new Promise(r => ff.on('close', r));
    console.log('wrote', out);
  }
  await browser.close(); server.close();
})();
