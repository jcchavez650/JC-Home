/* ===================== VEO CUT (?veo) — real AI footage + branding =====================
   veo-frames/ holds the edited Veo footage as 30fps JPGs (1080x1920, 40.3s).
   This file loads the frame for each moment and draws titles, phone number and end card on top. */
const VEO_LEN = 40.3, VEO_END = 45.3;
let VEO_IMG = null, VEO_IDX = -1;
window.prepare = async t => {
  if (!VEO || t >= VEO_LEN) return;
  const i = Math.min(1209, Math.floor(t * 30) + 1);
  if (i === VEO_IDX) return;
  const im = new Image(); im.src = `veo-frames/f${String(i).padStart(5, '0')}.jpg`;
  await im.decode(); VEO_IMG = im; VEO_IDX = i;
};
function veoPhonePill(t, t0, y) {
  const bp = eBack(prog(t, t0, t0 + .5)); if (bp <= 0) return;
  ctx.save(); ctx.translate(W / 2, y); ctx.scale(bp, bp);
  for (let r = 0; r < 3; r++) { const rp = ((t - t0 + r * .45) % 1.35) / 1.35; ctx.strokeStyle = `rgba(255,50,50,${(1 - rp) * .7})`; ctx.lineWidth = 5; roundRect(-450 - rp * 40, -95 - rp * 25, 900 + rp * 80, 190 + rp * 50, 95 + rp * 25); ctx.stroke(); }
  const g = ctx.createLinearGradient(0, -95, 0, 95); g.addColorStop(0, '#ff3434'); g.addColorStop(1, '#a8000a');
  ctx.shadowColor = 'rgba(0,0,0,.6)'; ctx.shadowBlur = 40; ctx.fillStyle = g; roundRect(-450, -95, 900, 190, 95); ctx.fill(); ctx.shadowBlur = 0;
  ctx.strokeStyle = 'rgba(255,255,255,.6)'; ctx.lineWidth = 4; ctx.stroke();
  txt('CALL HIGH RISE ROOFING', 0, -45, 36, 'rgba(255,255,255,.9)', { font: 'Oswald', weight: 600, spacing: 6 });
  txt(PHONE_TXT(), 0, 25, fit(PHONE_TXT(), 100, 800, 'Anton', 4), '#fff', { spacing: 4 });
  ctx.restore();
}
function veoScenes(t) {
  if (t >= VEO_LEN) { adCTA(t - 30.3); return; }
  if (VEO_IMG) ctx.drawImage(VEO_IMG, -14, -24, W + 28, H + 48);
  // gentle cinematic bottom gradient for legibility
  const gb = ctx.createLinearGradient(0, H * .55, 0, H); gb.addColorStop(0, 'rgba(0,0,0,0)'); gb.addColorStop(1, 'rgba(0,0,0,.55)');
  ctx.fillStyle = gb; ctx.fillRect(-30, H * .55, W + 60, H * .5);
  // logo bug
  const la = Math.min(prog(t, .3, .9), 1 - prog(t, 39.6, 40.2)) * .92;
  if (la > 0) { ctx.save(); ctx.globalAlpha = la; ctx.shadowColor = 'rgba(0,0,0,.8)'; ctx.shadowBlur = 20; ctx.drawImage(IMG.logo, 40, 70, 300, 300 * 719 / 1521); ctx.restore(); }
  // 1: hook over the drip
  if (t < 7.2) {
    ctx.save(); ctx.globalAlpha = 1 - prog(t, 6.6, 7.1);
    slam('IS YOUR ROOF', W / 2, 1330, fit('IS YOUR ROOF', 150, 980), '#fff', .6, t, { spacing: 4, shadow: 30, from: 2 });
    slam('LEAKING?', W / 2, 1500, 190, RED2, 1.3, t, { spacing: 6, shadow: 30, stroke: ['#000', 8], from: 2.2 });
    ctx.restore();
  }
  caption('EVERY DRIP = MORE DAMAGE', 7.6, 11.4, t, 1560);
  caption("DON'T WAIT. MAKE ONE CALL.", 14.6, 19.8, t, 1560);
  // 2: the call
  if (t >= 19.9 && t < 29.3) veoPhonePill(t, 20.5, 1520);
  // 3: fast response
  if (t >= 29.3) {
    ctx.save(); ctx.globalAlpha = 1 - prog(t, 33.3, 33.8);
    slam('FAST', W / 2, 560, 200, '#fff', 29.6, t, { spacing: 10, shadow: 30, stroke: ['#000', 8], from: 2.2 });
    slam('RESPONSE', W / 2, 740, 170, RED2, 29.9, t, { spacing: 8, shadow: 30, stroke: ['#000', 8], from: 2.2 });
    ctx.restore();
    caption('ON SITE & READY TO WORK', 34.2, 37.4, t, 1560);
    caption('FREE ROOF INSPECTIONS', 37.6, 40.3, t, 1560);
  }
  // cut flash into the end card
  const fp = prog(t, 40.0, 40.3); if (fp > 0) { ctx.fillStyle = `rgba(255,255,255,${fp * .9})`; ctx.fillRect(-60, -60, W + 120, H + 120); }
}
