/* ===================== VEO CUT (?veo) — real AI footage + branding =====================
   veo-frames/ holds the edited Veo footage as 30fps JPGs (1080x1920, 54.4s):
   0 leak · 8 discovery · 16.9 call · 25.3 van & arrival · 36.3 repair · 45.9 handshake · 54.4 end card.
   This file loads the frame for each moment and draws titles, phone number and end card on top. */
const VEO_LEN = 54.4, VEO_END = 59.4, VEO_FRAMES = 1633;
let VEO_IMG = null, VEO_IDX = -1;
window.prepare = async t => {
  if (!VEO || t >= VEO_LEN) return;
  const i = Math.min(VEO_FRAMES, Math.floor(t * 30) + 1);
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
  if (t >= VEO_LEN) { adCTA(t - 44.4); return; }
  if (VEO_IMG) ctx.drawImage(VEO_IMG, -14, -24, W + 28, H + 48);
  const gb = ctx.createLinearGradient(0, H * .55, 0, H); gb.addColorStop(0, 'rgba(0,0,0,0)'); gb.addColorStop(1, 'rgba(0,0,0,.55)');
  ctx.fillStyle = gb; ctx.fillRect(-30, H * .55, W + 60, H * .5);
  // logo bug
  const la = Math.min(prog(t, .3, .9), 1 - prog(t, 53.7, 54.3)) * .92;
  if (la > 0) { ctx.save(); ctx.globalAlpha = la; ctx.shadowColor = 'rgba(0,0,0,.8)'; ctx.shadowBlur = 20; ctx.drawImage(IMG.logo, 40, 70, 300, 300 * 719 / 1521); ctx.restore(); }
  // 1: the leak (0 – 8)
  if (t < 6.6) {
    ctx.save(); ctx.globalAlpha = 1 - prog(t, 6.0, 6.5);
    slam('IS YOUR ROOF', W / 2, 1330, fit('IS YOUR ROOF', 150, 980), '#fff', .6, t, { spacing: 4, shadow: 30, from: 2 });
    slam('LEAKING?', W / 2, 1500, 190, RED2, 1.3, t, { spacing: 6, shadow: 30, stroke: ['#000', 8], from: 2.2 });
    ctx.restore();
  }
  caption('EVERY DRIP = MORE DAMAGE', 6.6, 10.4, t, 1560);
  // 2: discovery (8 – 16.9)
  caption("DON'T WAIT. MAKE ONE CALL.", 12.0, 16.8, t, 1560);
  // 3: the call (16.9 – 25.3)
  if (t >= 16.9 && t < 25.3) veoPhonePill(t, 17.5, 1520);
  // 4: fast response + arrival (25.3 – 36.3)
  if (t >= 25.3 && t < 36.3) {
    ctx.save(); ctx.globalAlpha = 1 - prog(t, 29.3, 29.8);
    slam('FAST', W / 2, 560, 200, '#fff', 25.6, t, { spacing: 10, shadow: 30, stroke: ['#000', 8], from: 2.2 });
    slam('RESPONSE', W / 2, 740, 170, RED2, 25.9, t, { spacing: 8, shadow: 30, stroke: ['#000', 8], from: 2.2 });
    ctx.restore();
    caption('ON SITE & READY TO WORK', 30.2, 36.2, t, 1560);
  }
  // 5: the repair (36.3 – 45.9)
  if (t >= 36.3 && t < 45.9) {
    const hp = Math.min(eOut(prog(t, 36.4, 36.8)), 1 - prog(t, 45.4, 45.8));
    if (hp > 0) {
      ctx.save(); ctx.globalAlpha = hp; ctx.translate(W / 2, 330 + (1 - hp) * -40);
      ctx.fillStyle = RED; roundRect(-300, -52, 600, 104, 52); ctx.fill();
      txt('THE REPAIR', 0, 4, 66, '#fff', { spacing: 8 });
      ctx.restore();
    }
    caption('NEW DECKING WHERE IT\'S DAMAGED', 36.6, 38.4, t, 1560);
    caption('WATERPROOF UNDERLAYMENT', 38.5, 40.4, t, 1560);
    caption('NEW SHINGLES, NAILED RIGHT', 40.5, 45.8, t, 1560);
    const cp = prog(t, 43.9, 44.15);
    if (cp > 0) {
      ctx.save(); ctx.translate(W / 2, 980); const sc = lerp(2.4, 1, eOut(cp)); ctx.scale(sc, sc); ctx.rotate(-.06);
      ctx.globalAlpha = clamp(cp * 2) * (1 - prog(t, 45.5, 45.85));
      ctx.fillStyle = 'rgba(10,10,12,.85)'; roundRect(-380, -110, 760, 220, 28); ctx.fill(); ctx.strokeStyle = RED; ctx.lineWidth = 10; ctx.stroke();
      check(-290, 0, 1, 1.5); txt('DONE RIGHT.', 80, 6, 110, '#fff', { spacing: 4 });
      ctx.restore();
    }
  }
  // 6: happy customer (45.9 – 54.4)
  if (t >= 45.9) {
    ctx.save(); ctx.globalAlpha = 1 - prog(t, 53.6, 54.1);
    slam('PROTECTING', W / 2, 1290, 130, '#fff', 46.6, t, { spacing: 8, shadow: 30, from: 1.8 });
    slam('WHAT MATTERS MOST', W / 2, 1430, fit('WHAT MATTERS MOST', 120, 980, 'Anton', 4), RED2, 47.1, t, { spacing: 4, shadow: 30, stroke: ['#000', 7], from: 1.8 });
    ctx.restore();
    caption('FREE ROOF INSPECTIONS', 49.6, 54.2, t, 1600);
  }
  const fp = prog(t, 54.1, 54.4); if (fp > 0) { ctx.fillStyle = `rgba(255,255,255,${fp * .9})`; ctx.fillRect(-60, -60, W + 120, H + 120); }
}
