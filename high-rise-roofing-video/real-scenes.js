/* ===================== 3D REALISTIC CUT (?real) =====================
   real3d.js renders the 3D scene; this file draws it and adds the titles. */
const REAL_STEPS = [['INSPECT', 19.2], ['REMOVE', 21.6], ['REPAIR & SEAL', 24.2], ['INSTALL', 27.0], ['FINAL CHECK', 30.6]];
const REAL_CAPS = ['THOROUGH ROOF INSPECTION', 'REMOVE DAMAGED SHINGLES', 'REPLACE ROTTED DECK & WATERPROOF', 'INSTALL NEW SHINGLES — BOTTOM UP', 'QUALITY CHECK — DONE RIGHT'];
function realStepBar(t) {
  const a = Math.min(prog(t, 19.1, 19.5), 1 - prog(t, 32.6, 32.9)); if (a <= 0) return;
  const cur = REAL_STEPS.reduce((c, s, i) => t >= s[1] ? i : c, 0);
  const pw = 320, gx = (W - pw * 5 - 18 * 4) / 2;
  ctx.save(); ctx.globalAlpha = a;
  REAL_STEPS.forEach(([name], i) => {
    const x = gx + i * (pw + 18), on = i === cur, done = i < cur || t > 32.2;
    ctx.fillStyle = on ? RED : 'rgba(12,13,16,.78)'; roundRect(x, 40, pw, 84, 42); ctx.fill();
    if (on) { ctx.strokeStyle = '#fff'; ctx.lineWidth = 3; ctx.stroke(); }
    ctx.fillStyle = done ? '#2bc451' : on ? '#fff' : 'rgba(255,255,255,.25)'; ctx.beginPath(); ctx.arc(x + 44, 82, 26, 0, 7); ctx.fill();
    txt(done ? '✓' : String(i + 1), x + 44, 84, 32, on ? RED : '#fff', { font: done ? 'DejaVu Sans' : 'Anton' });
    txt(name, x + 84, 85, fit(name, 38, pw - 100, 'Anton', 2), '#fff', { align: 'left', spacing: 2, alpha: on || done ? 1 : .65 });
  });
  ctx.restore();
  caption(REAL_CAPS[cur], REAL_STEPS[cur][1] + .1, cur < 4 ? REAL_STEPS[cur + 1][1] : 32.7, t, 980);
}
function whiteCut(t, at, d = .4) { const p = prog(t, at - d / 2, at + d / 2); if (p > 0 && p < 1) { ctx.fillStyle = `rgba(255,255,255,${Math.sin(p * Math.PI) * .85})`; ctx.fillRect(-60, -60, W + 120, H + 120); } }
function realScenes(t) {
  if (t >= 38) { if (t < 42) sceneLogo(t - 29.9); else sceneCTA(t - 15.8); return; }
  ctx.drawImage(window.REAL3D.render3d(t), -24, -14, W + 48, H + 28);
  // A: hook
  const outA = 1 - prog(t, 6.3, 6.8);
  if (t < 7) {
    ctx.save(); ctx.globalAlpha = outA;
    slam('A SMALL LEAK TODAY...', W / 2, 170, 120, '#fff', 1.0, t, { spacing: 5, shadow: 30, from: 1.8 });
    slam('...IS A BIG REPAIR TOMORROW.', W / 2, 300, 92, RED2, 3.3, t, { spacing: 4, shadow: 30, stroke: ['#000', 6], from: 1.8 });
    ctx.restore();
  }
  // B: the call
  if (t >= 7 && t < 12.2) {
    caption("DON'T WAIT — MAKE ONE CALL", 7.3, 12.1, t);
    const bp = eBack(prog(t, 8.2, 8.7));
    if (bp > 0) {
      ctx.save(); ctx.translate(W / 2, 230); ctx.scale(bp, bp);
      for (let r = 0; r < 3; r++) { const rp = ((t - 8.2 + r * .45) % 1.35) / 1.35; ctx.strokeStyle = `rgba(255,50,50,${(1 - rp) * .7})`; ctx.lineWidth = 5; roundRect(-470 - rp * 60, -80 - rp * 30, 940 + rp * 120, 160 + rp * 60, 80 + rp * 30); ctx.stroke(); }
      const g = ctx.createLinearGradient(0, -80, 0, 80); g.addColorStop(0, '#ff3434'); g.addColorStop(1, '#a8000a');
      ctx.shadowColor = 'rgba(0,0,0,.6)'; ctx.shadowBlur = 40; ctx.fillStyle = g; roundRect(-470, -80, 940, 160, 80); ctx.fill(); ctx.shadowBlur = 0;
      txt('HIGH RISE ROOFING', 0, -36, 34, 'rgba(255,255,255,.85)', { font: 'Oswald', weight: 600, spacing: 8 });
      txt(PHONE_TXT(), 0, 22, 92, '#fff', { spacing: 4 });
      ctx.restore();
    }
  }
  whiteCut(t, 12);
  // C: fast response
  if (t >= 12 && t < 19) {
    slam('FAST RESPONSE', W / 2, 160, 140, '#fff', 13.0, t, { spacing: 8, shadow: 30, from: 2 });
    caption('ON THE WAY — BEFORE THE DAMAGE SPREADS', 14.3, 18.8, t);
  }
  whiteCut(t, 19);
  // D: repair
  realStepBar(t);
  const cp = prog(t, 31.2, 31.45);
  if (cp > 0 && t < 33) {
    ctx.save(); ctx.translate(W / 2, 560); const s = lerp(2.4, 1, eOut(cp)); ctx.scale(s, s); ctx.rotate(-.06); ctx.globalAlpha = clamp(cp * 2) * (1 - prog(t, 32.5, 32.9));
    ctx.fillStyle = 'rgba(10,10,12,.82)'; roundRect(-380, -110, 760, 220, 28); ctx.fill(); ctx.strokeStyle = RED; ctx.lineWidth = 10; ctx.stroke();
    check(-290, 0, 1, 1.5); txt('DONE RIGHT.', 80, 6, 110, '#fff', { spacing: 4 });
    ctx.restore();
  }
  whiteCut(t, 33);
  // E: golden hour reveal
  if (t >= 33) {
    slam('PROTECTING WHAT MATTERS MOST', W / 2, 150, 84, '#fff', 34.0, t, { spacing: 6, shadow: 30, from: 1.6 });
    const f = prog(t, 37.3, 38); if (f > 0) { ctx.fillStyle = `rgba(0,0,0,${f})`; ctx.fillRect(-60, -60, W + 120, H + 120); }
  }
}
