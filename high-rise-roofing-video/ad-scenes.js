/* ===================== AD SCENES (1080x1920, 15s) ===================== */
function fit(s, size, maxW, font = 'Anton', spacing = 0) {
  ctx.save(); ctx.font = `${size}px ${font}`; ctx.letterSpacing = spacing + 'px';
  const w = ctx.measureText(s).width; ctx.restore();
  return w > maxW ? size * maxW / w : size;
}
function wipeV(p) {
  if (p <= 0 || p >= 1) return;
  const sl = 500, x = lerp(-(W + sl) * 1.05, (W + sl) * 1.05, eInOut(p));
  ctx.save(); ctx.fillStyle = RED;
  ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x + W + sl, 0); ctx.lineTo(x + W, H); ctx.lineTo(x - sl, H); ctx.fill();
  ctx.fillStyle = '#fff';
  ctx.beginPath(); ctx.moveTo(x + W + sl, 0); ctx.lineTo(x + W + sl + 30, 0); ctx.lineTo(x + W + 30, H); ctx.lineTo(x + W, H); ctx.fill();
  ctx.restore();
}
function adHook(t) { // 0 – 2.8
  bgDark(t, .1);
  const fl = Math.max(t > .05 ? Math.max(0, 1 - (t - .05) / .25) : 0, t > 1.05 ? Math.max(0, 1 - (t - 1.05) / .3) : 0);
  ctx.fillStyle = `rgba(200,215,255,${fl * .35})`; ctx.fillRect(-60, -60, W + 120, H + 120);
  bolt(11, 820, t > .05 ? 1 - (t - .05) / .3 : 0);
  bolt(77, 250, t > 1.05 ? 1 - (t - 1.05) / .35 : 0);
  rain(t, 1, 220);
  const lines = [['ROOF LEAKING?', .1, '#fff', 720], ['MISSING SHINGLES?', .6, '#fff', 920], ['STORM DAMAGE?', 1.1, RED2, 1120]];
  lines.forEach(([s, t0, col, y]) => {
    const size = fit(s, 170, 940, 'Anton', 3);
    if (t0 === 1.1) { // red bar under the last one
      const bp = eOut(prog(t, t0 - .05, t0 + .25));
      ctx.save(); ctx.fillStyle = '#fff'; ctx.beginPath(); const bw = 1040 * bp;
      ctx.moveTo(W / 2 - bw / 2 + 30, y - size * .62); ctx.lineTo(W / 2 + bw / 2 + 30, y - size * .62);
      ctx.lineTo(W / 2 + bw / 2 - 30, y + size * .62); ctx.lineTo(W / 2 - bw / 2 - 30, y + size * .62); ctx.fill(); ctx.restore();
    }
    slam(s, W / 2, y, size, col, t0, t, { spacing: 3, shadow: t0 === 1.1 ? 0 : 30, from: 2.2 });
  });
  const pt = prog(t, 1.65, 1.95);
  if (pt > 0) txt("WE'VE GOT YOU COVERED.", W / 2, 1360 + (1 - eOut(pt)) * 50, fit("WE'VE GOT YOU COVERED.", 80, 900, 'Anton', 4), '#fff', { spacing: 4, alpha: pt, shadow: 20 });
  wipeV(prog(t, 2.25, 2.85));
}
const AK = .68, ALX = W / 2 - 1460 * AK / 2, ALY = 700;
function adLogo(t) { // 2.8 – 6.0
  bgDark(t, .55); rays(t, eOut(prog(t, 2.85, 3.8))); embers(t, eOut(prog(t, 2.9, 4)));
  const zoom = 1 + (t - 2.8) * .02;
  ctx.save(); ctx.translate(W / 2, H / 2); ctx.scale(zoom, zoom); ctx.translate(-W / 2, -H / 2);
  const rp = eOut(prog(t, 2.85, 3.4));
  if (rp > 0) {
    const [x, y, w, h] = pieceRect('roof', ALX, ALY, AK);
    ctx.save(); ctx.beginPath(); ctx.rect(x + w / 2 - w / 2 * rp, y - 20, w * rp, h + 40); ctx.clip();
    piece('roof', ALX, ALY + (1 - rp) * 30, AK); ctx.restore();
  }
  sparks(t, 2.9, W / 2, ALY + 100, 40, 400, .6);
  const wp = prog(t, 3.5 - .2, 3.5);
  if (wp > 0) {
    const [x, y, w, h] = pieceRect('word', ALX, ALY, AK);
    off.width = Math.ceil(w) + 2; off.height = Math.ceil(h) + 2;
    octx.clearRect(0, 0, off.width, off.height); octx.globalCompositeOperation = 'source-over';
    octx.drawImage(IMG.word, 0, 0, w, h);
    const gp = prog(t, 4.3, 4.95);
    if (gp > 0 && gp < 1) {
      octx.globalCompositeOperation = 'source-atop';
      const gx = lerp(-300, w + 300, gp);
      const gr = octx.createLinearGradient(gx - 110, 0, gx + 110, 0);
      gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(.5, 'rgba(255,255,255,.85)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
      octx.fillStyle = gr; octx.save(); octx.transform(1, 0, -.4, 1, 0, 0); octx.fillRect(-200, 0, w + 800, h); octx.restore();
    }
    const sc = lerp(1.9, 1, eIn(wp));
    ctx.save(); ctx.translate(x + w / 2, y + h / 2); ctx.scale(sc, sc); ctx.globalAlpha = clamp(wp * 2); ctx.drawImage(off, -w / 2, -h / 2); ctx.restore();
  }
  shockwave(t, 3.5, W / 2, ALY + 430 * AK, 700);
  sparks(t, 3.5, W / 2, ALY + 430 * AK, 110, 900, 1);
  const fp = eOut(prog(t, 3.8, 4.25));
  if (fp > 0) {
    const [x, y, w, h] = pieceRect('roofing', ALX, ALY, AK);
    ctx.save(); ctx.beginPath(); ctx.rect(x + w / 2 - w / 2 * fp, y - 10, w * fp, h + 20); ctx.clip(); piece('roofing', ALX, ALY, AK, fp); ctx.restore();
  }
  const tp = prog(t, 4.3, 5.0);
  if (tp > 0) {
    const [x, y, w, h] = pieceRect('tagline', ALX, ALY, AK);
    ctx.save(); ctx.beginPath(); ctx.rect(x, y - 10, w * tp, h + 20); ctx.clip(); piece('tagline', ALX, ALY, AK); ctx.restore();
  }
  ctx.restore();
  const ex = prog(t, 5.65, 6.0);
  if (ex > 0) { ctx.fillStyle = `rgba(0,0,0,${eIn(ex)})`; ctx.fillRect(-60, -60, W + 120, H + 120); }
}
const AD_SERV = [['house', 'ROOF REPLACEMENT', ''], ['hammer', 'ROOF REPAIRS', ''], ['bolt', 'STORM DAMAGE', '& INSURANCE CLAIMS'], ['search', 'FREE INSPECTIONS', '']];
function adServices(t) { // 6.0 – 10.0
  bgDark(t, .25); stripes(t, 1.2);
  const hp = eOut(prog(t, 6.05, 6.4));
  txt('WE DO IT ALL', W / 2, lerp(250, 420, hp), 130, '#fff', { spacing: 6, alpha: hp, shadow: 20 });
  ctx.fillStyle = RED; ctx.fillRect(W / 2 - 160 * hp, 505, 320 * hp, 10);
  AD_SERV.forEach(([ic, a, b], i) => {
    const t0 = 6.3 + i * .3, p = prog(t, t0, t0 + .5); if (p <= 0) return;
    const ex = eIn(prog(t, 9.55 + i * .05, 9.95 + i * .05));
    const dir = i % 2 ? 1 : -1;
    const bw = 920, bh = 200, x = (W - bw) / 2 + dir * (1 - eBack(p)) * 1100 - dir * ex * 1300, y = 620 + i * 250;
    const hl = Math.max(0, 1 - Math.abs(t - (7.7 + i * .45)) / .35);
    ctx.save(); ctx.globalAlpha = clamp(p * 2);
    ctx.translate(x + bw / 2, y + bh / 2); ctx.scale(1 + hl * .05, 1 + hl * .05); ctx.translate(-bw / 2, -bh / 2);
    const g = ctx.createLinearGradient(0, 0, bw, 0); g.addColorStop(0, '#22242a'); g.addColorStop(1, '#0d0e11');
    ctx.shadowColor = hl > 0 ? `rgba(255,30,30,${.8 * hl})` : 'rgba(0,0,0,.6)'; ctx.shadowBlur = 30 + hl * 50;
    roundRect(0, 0, bw, bh, 26); ctx.fillStyle = g; ctx.fill(); ctx.shadowBlur = 0;
    ctx.lineWidth = 3 + hl * 4; ctx.strokeStyle = `rgba(${140 + 115 * hl},${70 - 50 * hl},${70 - 50 * hl},1)`; ctx.stroke();
    ctx.fillStyle = RED; roundRect(0, 0, 14, bh, [26, 0, 0, 26]); ctx.fill();
    ctx.fillStyle = `rgba(227,16,27,${.2 + hl * .5})`; ctx.beginPath(); ctx.arc(125, bh / 2, 78, 0, 7); ctx.fill();
    ctx.save(); ctx.translate(125, bh / 2); ctx.scale(.75, .75); icon(ic, 0, 0, eOut(prog(t, t0 + .2, t0 + .9))); ctx.restore();
    txt(a, 245, b ? bh / 2 - 22 : bh / 2 + 4, fit(a, 84, 640), '#fff', { align: 'left', spacing: 2 });
    if (b) txt(b, 247, bh / 2 + 50, 40, STEEL, { font: 'Oswald', weight: 600, align: 'left', spacing: 3 });
    ctx.restore();
  });
}
function adCTA(t) { // 10.0 – 15
  bgDark(t, .6); rays(t, .8); embers(t, 1);
  const lp = eOut(prog(t, 10.05, 10.5));
  const k = .6, lx = W / 2 - 1460 * k / 2, ly = 240 - (1 - lp) * 300;
  ctx.save(); ctx.globalAlpha = lp; ['roof', 'word', 'roofing', 'tagline'].forEach(n => piece(n, lx, ly, k)); ctx.restore();
  shockwave(t, 10.1, W / 2, 400, 600);
  slam('GET YOUR', W / 2, 880, 90, '#fff', 10.5, t, { spacing: 14, from: 1.8 });
  const pulse = 1 + Math.sin(Math.max(0, t - 12) * 6.5) * .025 * prog(t, 12, 12.4);
  ctx.save(); ctx.translate(W / 2, 1050); ctx.scale(pulse, pulse);
  slam('FREE ROOF', 0, 0, fit('FREE ROOF', 230, 960, 'Anton', 4), RED2, 10.75, t, { spacing: 4, stroke: ['#000', 8], shadow: 30 });
  slam('INSPECTION', 0, 215, fit('INSPECTION', 230, 960, 'Anton', 4), RED2, 11.0, t, { spacing: 4, stroke: ['#000', 8], shadow: 30 });
  ctx.restore();
  sparks(t, 11.05, W / 2, 1150, 90, 1300, 1);
  const bp = eBack(prog(t, 11.6, 12.1));
  if (bp > 0) {
    const label = CONFIG.phone ? `CALL ${CONFIG.phone}` : 'CALL TODAY';
    ctx.save(); const fs = fit(label, 76, 820, 'Anton', 4);
    ctx.font = `${fs}px Anton`; ctx.letterSpacing = '4px';
    const bw = ctx.measureText(label).width + 120, bh = 150;
    ctx.translate(W / 2, 1520); const bs = bp * (1 + Math.sin(t * 7) * .035 * prog(t, 12.3, 12.7)); ctx.scale(bs, bs);
    ctx.shadowColor = 'rgba(255,30,30,.85)'; ctx.shadowBlur = 45 + Math.sin(t * 7) * 20;
    roundRect(-bw / 2, -bh / 2, bw, bh, 75); const g = ctx.createLinearGradient(0, -bh / 2, 0, bh / 2);
    g.addColorStop(0, '#ff3434'); g.addColorStop(1, '#b8000a'); ctx.fillStyle = g; ctx.fill();
    ctx.shadowBlur = 0; ctx.lineWidth = 4; ctx.strokeStyle = 'rgba(255,255,255,.6)'; ctx.stroke();
    ctx.clip(); const sx = lerp(-bw, bw, (Math.max(0, t - 12.3) % 1.6) / 1.0);
    const sg = ctx.createLinearGradient(sx - 80, 0, sx + 80, 0);
    sg.addColorStop(0, 'rgba(255,255,255,0)'); sg.addColorStop(.5, 'rgba(255,255,255,.45)'); sg.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = sg; ctx.fillRect(-bw / 2, -bh / 2, bw, bh);
    txt(label, 0, 5, fs, '#fff', { spacing: 4 });
    ctx.restore();
  }
  const sub = [CONFIG.website, CONFIG.area].filter(Boolean).join('   •   ');
  if (sub) txt(sub.toUpperCase(), W / 2, 1660, 40, STEEL, { font: 'Oswald', weight: 600, spacing: 5, alpha: prog(t, 12.4, 12.9) });
  const f = prog(t, 14.7, 15);
  if (f > 0) { ctx.fillStyle = `rgba(0,0,0,${f})`; ctx.fillRect(-60, -60, W + 120, H + 120); }
}
function scenes(t) {
  if (t < 2.8) adHook(t);
  else if (t < 6.0) adLogo(t);
  else if (t < 10.0) adServices(t);
  else adCTA(t);
}
