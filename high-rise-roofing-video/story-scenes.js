/* ===================== STORY SCENES (1920x1080, ~46s) =====================
   Leak → call → fast response → repair process → happy customer → logo + CTA */

const PHONE_TXT = () => CONFIG.phone || '(408) 500-6871';
const SKIN = '#e2b08a', SKIN2 = '#a8724f';

/* ---------- characters & props ---------- */
function person(x, y, s, o = {}) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s * (o.dir || 1), s);
  const skin = o.skin || SKIN, shirt = o.shirt || '#3d6fb6', pants = o.pants || '#2b2f3a';
  const w = o.walk || 0, la = Math.sin(w) * .45;
  ctx.lineCap = 'round';
  // legs
  [[-20, la], [20, -la]].forEach(([lx, a]) => {
    ctx.save(); ctx.translate(lx, -175); ctx.rotate(a);
    ctx.strokeStyle = pants; ctx.lineWidth = 38; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, 160); ctx.stroke();
    ctx.fillStyle = '#1a1a1a'; roundRect(-22, 150, 52, 26, 12); ctx.fill();
    ctx.restore();
  });
  const arm = (sx, a, front) => {
    const L = 125, ex = sx + Math.sin(a) * L, ey = -318 + Math.cos(a) * L;
    ctx.strokeStyle = shirt; ctx.lineWidth = 30; ctx.beginPath(); ctx.moveTo(sx, -318); ctx.lineTo(ex, ey); ctx.stroke();
    ctx.fillStyle = skin; ctx.beginPath(); ctx.arc(ex, ey, 17, 0, 7); ctx.fill();
    if (front && o.phone) { ctx.fillStyle = '#111'; roundRect(ex - 14, ey - 34, 28, 50, 6); ctx.fill(); ctx.fillStyle = '#4aa3ff'; ctx.fillRect(ex - 10, ey - 29, 20, 36); }
    if (front && o.thumb) { ctx.fillStyle = skin; roundRect(ex - 6, ey - 42, 13, 30, 6); ctx.fill(); }
  };
  arm(-46, o.armL ?? .15, false);
  // torso
  ctx.fillStyle = shirt; roundRect(-58, -345, 116, 185, 34); ctx.fill();
  if (o.vest) { ctx.fillStyle = 'rgba(255,255,255,.85)'; ctx.fillRect(-58, -270, 116, 14); ctx.fillRect(-58, -235, 116, 14); }
  if (o.logo) { ctx.fillStyle = '#fff'; ctx.font = '26px Anton'; ctx.textAlign = 'center'; ctx.letterSpacing = '1px'; ctx.fillText('HIGH RISE', 0, -300); }
  // head
  ctx.fillStyle = skin; ctx.beginPath(); ctx.arc(0, -350, 16, 0, 7); ctx.fill();
  ctx.beginPath(); ctx.arc(0, -410, 58, 0, 7); ctx.fill();
  ctx.fillStyle = o.hair || '#3a2416';
  if (!o.hat) { ctx.beginPath(); ctx.arc(0, -420, 60, Math.PI * 1.02, Math.PI * 1.98); ctx.quadraticCurveTo(10, -440, -58, -415); ctx.fill(); }
  // face (looks toward +x)
  const big = o.shock ? 1.6 : 1;
  ctx.fillStyle = '#fff'; [[8, -418], [36, -418]].forEach(([ex, ey]) => { ctx.beginPath(); ctx.ellipse(ex, ey, 9 * big, 11 * big, 0, 0, 7); ctx.fill(); });
  ctx.fillStyle = '#1b1b1b'; [[11, -417], [39, -417]].forEach(([ex, ey]) => { ctx.beginPath(); ctx.arc(ex, ey, 5 * big, 0, 7); ctx.fill(); });
  ctx.strokeStyle = '#5a2b1d'; ctx.lineWidth = 5;
  if (o.mouth === 'o') { ctx.fillStyle = '#5a2b1d'; ctx.beginPath(); ctx.ellipse(24, -380, 9, 13, 0, 0, 7); ctx.fill(); }
  else { ctx.beginPath(); ctx.arc(24, -392, 16, .25, Math.PI - .25); ctx.stroke(); }
  if (o.hat) { // hard hat
    ctx.fillStyle = RED; ctx.beginPath(); ctx.arc(0, -430, 62, Math.PI, 0); ctx.fill();
    roundRect(-78, -436, 156, 16, 8); ctx.fill();
    ctx.fillStyle = 'rgba(255,255,255,.35)'; ctx.fillRect(-6, -488, 12, 52);
  }
  arm(46, o.armR ?? -.15, true);
  ctx.restore();
}
function bubble(x, y, text, p, { size = 46, dir = 1, color = '#fff', ink = '#111' } = {}) {
  if (p <= 0) return;
  if (GAME) return gameSubtitle(text, p, color === RED ? 'HIGH RISE' : (text === 'DAMAGE FOUND' ? 'ROOFER' : 'HOMEOWNER'));
  ctx.save(); ctx.font = `${size}px Anton`; ctx.letterSpacing = '1px';
  const lines = text.split('\n'), w = Math.max(...lines.map(l => ctx.measureText(l).width)) + 70, h = lines.length * size * 1.15 + 44;
  const s = eBack(clamp(p)); ctx.translate(x, y); ctx.scale(s, s);
  ctx.shadowColor = 'rgba(0,0,0,.45)'; ctx.shadowBlur = 25; ctx.fillStyle = color;
  roundRect(-w / 2, -h, w, h, 30); ctx.fill();
  ctx.beginPath(); ctx.moveTo(-20 * dir, -4); ctx.lineTo(-50 * dir, 40); ctx.lineTo(25 * dir, -4); ctx.fill();
  ctx.shadowBlur = 0; ctx.fillStyle = ink; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  lines.forEach((l, i) => ctx.fillText(l, 0, -h + 22 + size * .6 + i * size * 1.15));
  ctx.restore();
}
function caption(text, t0, t1, t, y = 960) {
  const p = eOut(prog(t, t0, t0 + .35)) * (1 - eIn(prog(t, t1 - .3, t1)));
  if (p <= 0) return;
  if (GAME) { const o = GAME_OBJ[text]; return o ? gameObjective(o, p) : undefined; }
  ctx.save(); ctx.font = '58px Anton'; ctx.letterSpacing = '4px';
  const w = ctx.measureText(text).width + 110;
  ctx.globalAlpha = p; ctx.translate(W / 2, y + (1 - p) * 60);
  ctx.fillStyle = 'rgba(8,9,11,.86)'; roundRect(-w / 2, -50, w, 100, 14); ctx.fill();
  ctx.fillStyle = RED; roundRect(-w / 2, -50, 16, 100, [14, 0, 0, 14]); ctx.fill();
  txt(text, 8, 4, 58, '#fff', { spacing: 4 });
  ctx.restore();
}
function truck(x, y, s, dist) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  ctx.fillStyle = 'rgba(0,0,0,.35)'; ctx.beginPath(); ctx.ellipse(0, 6, 340, 22, 0, 0, 7); ctx.fill();
  // ladder rack
  ctx.strokeStyle = '#b9bec6'; ctx.lineWidth = 8;
  ctx.beginPath(); ctx.moveTo(-300, -268); ctx.lineTo(90, -268); ctx.moveTo(-300, -248); ctx.lineTo(90, -248); ctx.stroke();
  ctx.lineWidth = 5; ctx.beginPath(); for (let i = -290; i < 90; i += 32) { ctx.moveTo(i, -268); ctx.lineTo(i, -248); } ctx.stroke();
  // box body
  const g = ctx.createLinearGradient(0, -240, 0, -40); g.addColorStop(0, '#e01822'); g.addColorStop(1, '#9e0710');
  ctx.fillStyle = g; roundRect(-320, -240, 440, 205, 16); ctx.fill();
  // cab
  ctx.beginPath(); ctx.moveTo(120, -200); ctx.lineTo(240, -200); ctx.lineTo(310, -120); ctx.lineTo(330, -110); ctx.lineTo(330, -35); ctx.lineTo(120, -35); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#9fd0ff'; ctx.beginPath(); ctx.moveTo(140, -185); ctx.lineTo(232, -185); ctx.lineTo(292, -120); ctx.lineTo(140, -120); ctx.closePath(); ctx.fill();
  ctx.fillStyle = 'rgba(255,255,255,.35)'; ctx.beginPath(); ctx.moveTo(150, -185); ctx.lineTo(180, -185); ctx.lineTo(160, -120); ctx.lineTo(140, -120); ctx.fill();
  ctx.fillStyle = '#ffe9a0'; ctx.fillRect(318, -100, 14, 22); // headlight
  ctx.fillStyle = '#222'; ctx.fillRect(110, -45, 230, 14); ctx.fillRect(-330, -45, 30, 14);
  // logo panel
  ctx.fillStyle = '#0b0b0d'; roundRect(-300, -222, 400, 168, 14); ctx.fill();
  ctx.drawImage(IMG.logo, -290, -214, 380, 380 * 719 / 1521);
  // wheels
  [-200, 220].forEach(wx => {
    ctx.save(); ctx.translate(wx, -10);
    ctx.fillStyle = '#151515'; ctx.beginPath(); ctx.arc(0, 0, 52, 0, 7); ctx.fill();
    ctx.fillStyle = '#9aa0a8'; ctx.beginPath(); ctx.arc(0, 0, 26, 0, 7); ctx.fill();
    ctx.rotate(dist / 52); ctx.strokeStyle = '#555'; ctx.lineWidth = 6;
    ctx.beginPath(); for (let k = 0; k < 5; k++) { const a = k * Math.PI * 2 / 5; ctx.moveTo(0, 0); ctx.lineTo(Math.cos(a) * 24, Math.sin(a) * 24); } ctx.stroke();
    ctx.restore();
  });
  ctx.restore();
}
function houseExt(t, damaged) {
  // ground & driveway
  ctx.fillStyle = '#3f7a3a'; ctx.fillRect(-60, 900, W + 120, 240);
  ctx.fillStyle = '#5c5f66'; ctx.fillRect(-60, 935, W + 120, 150);
  // house
  ctx.fillStyle = '#e4d6bf'; ctx.fillRect(1050, 560, 600, 340);
  ctx.fillStyle = 'rgba(0,0,0,.08)'; for (let y = 580; y < 900; y += 26) ctx.fillRect(1050, y, 600, 3);
  ctx.fillStyle = '#383c44'; ctx.beginPath(); ctx.moveTo(1000, 570); ctx.lineTo(1350, 320); ctx.lineTo(1700, 570); ctx.fill();
  ctx.strokeStyle = 'rgba(255,255,255,.08)'; ctx.lineWidth = 3;
  for (let i = 1; i < 9; i++) { const yy = 320 + i * 28, hw = (yy - 320) * 350 / 250; ctx.beginPath(); ctx.moveTo(1350 - hw, yy); ctx.lineTo(1350 + hw, yy); ctx.stroke(); }
  ctx.fillStyle = '#d8d8d8'; ctx.fillRect(990, 566, 720, 12);
  ctx.fillStyle = '#7a3a22'; ctx.fillRect(1480, 360, 50, 120); // chimney
  if (damaged) {
    ctx.fillStyle = '#1a1c20'; ctx.beginPath(); ctx.moveTo(1400, 440); ctx.lineTo(1470, 432); ctx.lineTo(1480, 470); ctx.lineTo(1410, 482); ctx.fill();
    const pr = .5 + .5 * Math.sin(t * 8);
    ctx.strokeStyle = `rgba(255,40,40,${.5 + .5 * pr})`; ctx.lineWidth = 6; ctx.beginPath(); ctx.arc(1440, 456, 55 + pr * 12, 0, 7); ctx.stroke();
  }
  // door & windows
  ctx.fillStyle = RED; ctx.fillRect(1320, 760, 80, 140); ctx.fillStyle = '#ffd36b'; ctx.beginPath(); ctx.arc(1385, 832, 6, 0, 7); ctx.fill();
  [[1110, 650], [1500, 650]].forEach(([wx, wy]) => {
    ctx.fillStyle = '#fff'; ctx.fillRect(wx - 6, wy - 6, 132, 102);
    ctx.fillStyle = '#8fc4ef'; ctx.fillRect(wx, wy, 120, 90); ctx.fillStyle = '#fff'; ctx.fillRect(wx + 57, wy, 6, 90); ctx.fillRect(wx, wy + 42, 120, 6);
  });
  // bushes
  ctx.fillStyle = '#2f6b2c'; [[1080, 900], [1160, 905], [1580, 900], [1650, 905]].forEach(([bx, by]) => { ctx.beginPath(); ctx.arc(bx, by, 45, Math.PI, 0); ctx.fill(); });
}
function sky(top, bot) {
  const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, top); g.addColorStop(1, bot);
  ctx.fillStyle = g; ctx.fillRect(-60, -60, W + 120, H + 120);
}
function cloud(x, y, s, col) {
  ctx.fillStyle = col; ctx.beginPath();
  [[0, 0, 60], [60, -25, 70], [130, 0, 55], [65, 15, 60]].forEach(([cx, cy, r]) => { ctx.moveTo(x + cx * s + r * s, y + cy * s); ctx.arc(x + cx * s, y + cy * s, r * s, 0, 7); });
  ctx.fill();
}

/* ---------- S1: the leak (0 – 6) ---------- */
function room(t, sunny) {
  const g = ctx.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, sunny ? '#f1e4cf' : '#6d6a73'); g.addColorStop(1, sunny ? '#e2cfb0' : '#4b4852');
  ctx.fillStyle = g; ctx.fillRect(-60, -60, W + 120, H + 120);
  ctx.fillStyle = sunny ? '#fbf6ee' : '#85828b'; ctx.fillRect(-60, -60, W + 120, 150); // ceiling
  ctx.fillStyle = sunny ? '#d9c8ab' : '#5a5760'; ctx.fillRect(-60, 86, W + 120, 10);
  ctx.fillStyle = sunny ? '#a0724a' : '#5b4232'; ctx.fillRect(-60, 880, W + 120, 260); // floor
  ctx.fillStyle = 'rgba(0,0,0,.12)'; for (let x = -60; x < W + 60; x += 160) ctx.fillRect(x, 880, 4, 260);
  ctx.fillStyle = sunny ? '#fff' : '#6f6c74'; ctx.fillRect(-60, 870, W + 120, 14);
  // window
  ctx.fillStyle = '#fff'; ctx.fillRect(180, 250, 400, 380);
  ctx.save(); ctx.beginPath(); ctx.rect(195, 265, 370, 350); ctx.clip();
  if (sunny) { sky('#5fb2f0', '#bfe3ff'); ctx.fillStyle = '#ffe27a'; ctx.beginPath(); ctx.arc(470, 340, 45, 0, 7); ctx.fill(); cloud(250, 470, .7, '#fff'); }
  else { sky('#3d4552', '#6b7584'); const fl = (t > 1.6 && t < 1.8) || (t > 4.1 && t < 4.25); if (fl) { ctx.fillStyle = 'rgba(255,255,255,.7)'; ctx.fillRect(0, 0, W, H); } cloud(220, 320, .8, '#2e343e'); cloud(420, 300, .9, '#353c47'); rain(t, 1.6, 120); }
  ctx.restore();
  ctx.fillStyle = '#fff'; ctx.fillRect(372, 250, 16, 380); ctx.fillRect(180, 432, 400, 16);
  // picture frame
  ctx.fillStyle = '#3b2b20'; ctx.fillRect(820, 300, 220, 160); ctx.fillStyle = sunny ? '#7fb6d9' : '#55707f'; ctx.fillRect(836, 316, 188, 128);
  ctx.fillStyle = '#c8101a'; ctx.beginPath(); ctx.moveTo(870, 430); ctx.lineTo(930, 370); ctx.lineTo(990, 430); ctx.fill();
  // couch
  ctx.fillStyle = sunny ? '#7d8fa8' : '#565f6e';
  roundRect(1420, 640, 420, 170, 30); ctx.fill(); roundRect(1380, 720, 500, 130, 30); ctx.fill();
  ctx.fillStyle = '#2b2b2b'; ctx.fillRect(1420, 850, 20, 30); ctx.fillRect(1820, 850, 20, 30);
  // lamp
  ctx.fillStyle = '#3a3a3a'; ctx.fillRect(1310, 560, 10, 320); ctx.fillStyle = sunny ? '#f6e1a8' : '#ffd77a';
  ctx.beginPath(); ctx.moveTo(1265, 560); ctx.lineTo(1365, 560); ctx.lineTo(1340, 480); ctx.lineTo(1290, 480); ctx.fill();
  if (!sunny) { const lg = ctx.createRadialGradient(1315, 540, 10, 1315, 540, 380); lg.addColorStop(0, 'rgba(255,215,120,.25)'); lg.addColorStop(1, 'rgba(255,215,120,0)'); ctx.fillStyle = lg; ctx.fillRect(900, 150, 830, 760); }
}
const DRIP_X = 1110, DRIP_TOP = 100, FLOOR = 878;
function sceneLeak(t) {
  const z = 1 + t * .012;
  ctx.save(); ctx.translate(W / 2, H / 2); ctx.scale(z, z); ctx.translate(-W / 2, -H / 2);
  room(t, false);
  // ceiling stain grows
  const st = .55 + .45 * eOut(prog(t, 0, 5));
  ctx.fillStyle = 'rgba(92,64,38,.75)'; ctx.beginPath(); ctx.ellipse(DRIP_X, 92, 140 * st, 22 * st, 0, 0, 7); ctx.fill();
  ctx.fillStyle = 'rgba(70,46,26,.6)'; ctx.beginPath(); ctx.ellipse(DRIP_X + 15, 94, 70 * st, 12 * st, 0, 0, 7); ctx.fill();
  // puddle
  const pu = .4 + .6 * eOut(prog(t, 0, 6));
  ctx.fillStyle = 'rgba(120,170,220,.55)'; ctx.beginPath(); ctx.ellipse(DRIP_X, FLOOR + 30, 130 * pu, 24 * pu, 0, 0, 7); ctx.fill();
  // drips
  for (let k = 0; k < 9; k++) {
    const t0 = .35 + k * .62, d = t - t0;
    if (d < 0) continue;
    if (d < .42) { const y = DRIP_TOP + (FLOOR + 20 - DRIP_TOP) * (d / .42) ** 2; drop(DRIP_X, y, 1); }
    else if (d < .9) { const sp = (d - .42) / .48; ctx.strokeStyle = `rgba(170,210,245,${1 - sp})`; ctx.lineWidth = 4; ctx.beginPath(); ctx.ellipse(DRIP_X, FLOOR + 30, 30 + sp * 90, 6 + sp * 16, 0, 0, 7); ctx.stroke(); }
  }
  // forming drop at ceiling
  const fp = ((t - .35) % .62) / .62; drop(DRIP_X, DRIP_TOP - 4 + fp * 6, .5 + fp * .5);
  // homeowner
  const noticed = t > 2.3, shock = t > 2.3 && t < 3.6;
  const bob = Math.sin(t * 3) * 3;
  person(640, 878 + bob * 0, 1, {
    dir: 1, shirt: '#3d6fb6', hair: '#3a2416', shock, mouth: noticed ? 'o' : 's',
    armL: shock ? 2.7 : (t > 4.6 ? .2 : .15), armR: shock ? -2.7 + 5.4 : (t > 3.6 && t < 4.6 ? 1.9 : (t > 4.6 ? 2.7 : -.15)), phone: t > 4.6,
  });
  // "!" pop
  const ep = prog(t, 2.3, 2.5);
  if (ep > 0 && t < 3.6) { ctx.save(); ctx.translate(690, 360); ctx.scale(eBack(ep), eBack(ep)); txt('!', 0, 0, 160, RED2, { stroke: ['#fff', 10] }); ctx.restore(); }
  ctx.restore();
  bubble(860, 300, 'IS THAT A LEAK?!', prog(t, 2.7, 3.0) * (1 - prog(t, 4.3, 4.5)), { size: 54 });
  bubble(860, 300, 'I NEED A ROOFER — NOW!', prog(t, 4.6, 4.9), { size: 50 });
  caption('EVERY DRIP MEANS MORE DAMAGE', 3.3, 5.6, t);
  // zoom-into-phone transition
  const zx = prog(t, 5.6, 6.0); if (zx > 0) { ctx.fillStyle = `rgba(0,0,0,${eIn(zx)})`; ctx.fillRect(-60, -60, W + 120, H + 120); }
}
function drop(x, y, s) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = '#9fd0f5';
  ctx.beginPath(); ctx.moveTo(0, -22); ctx.bezierCurveTo(14, -4, 14, 12, 0, 14); ctx.bezierCurveTo(-14, 12, -14, -4, 0, -22); ctx.fill();
  ctx.fillStyle = 'rgba(255,255,255,.7)'; ctx.beginPath(); ctx.arc(-4, 2, 4, 0, 7); ctx.fill(); ctx.restore();
}

/* ---------- S2: the call (6 – 11) ---------- */
function scenePhone(t) {
  const g = ctx.createRadialGradient(W / 2, H / 2, 100, W / 2, H / 2, W * .7);
  g.addColorStop(0, '#3a2a30'); g.addColorStop(1, '#0c0b0e'); ctx.fillStyle = g; ctx.fillRect(-60, -60, W + 120, H + 120);
  for (let i = 0; i < 14; i++) { ctx.fillStyle = `rgba(255,${120 + rnd(i) * 100},90,${.06 + rnd(i + 3) * .08})`; ctx.beginPath(); ctx.arc(rnd(i + 7) * W, rnd(i + 9) * H, 40 + rnd(i + 11) * 90, 0, 7); ctx.fill(); }
  const ip = eOut(prog(t, 6.0, 6.45));
  ctx.save(); ctx.translate(W / 2, 560 + (1 - ip) * 500); ctx.rotate(-.05);
  // hand
  ctx.fillStyle = SKIN; ctx.beginPath(); ctx.ellipse(-40, 330, 190, 150, -.3, 0, 7); ctx.fill();
  ctx.fillStyle = SKIN2; ctx.beginPath(); ctx.ellipse(-40, 330, 190, 150, -.3, .2, 1.2); ctx.fill();
  // phone
  ctx.fillStyle = '#0d0d0f'; roundRect(-215, -430, 430, 860, 56); ctx.fill();
  ctx.strokeStyle = '#3c3f45'; ctx.lineWidth = 4; ctx.stroke();
  ctx.save(); roundRect(-195, -410, 390, 820, 40); ctx.clip();
  const sg = ctx.createLinearGradient(0, -410, 0, 410); sg.addColorStop(0, '#1b1e25'); sg.addColorStop(1, '#0f1014'); ctx.fillStyle = sg; ctx.fillRect(-200, -420, 400, 840);
  const num = PHONE_TXT(), digitsT0 = 6.5, per = .11;
  const shown = Math.floor(clamp((t - digitsT0) / per, 0, num.length));
  const calling = t > 8.25;
  if (!calling) {
    txt(num.slice(0, shown), 0, -300, 54, '#fff', { font: 'Oswald', weight: 500, spacing: 2 });
    const keys = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '*', '0', '#'];
    const lastCh = shown > 0 ? num[shown - 1] : '', pressAge = (t - digitsT0) - (shown - 1) * per;
    keys.forEach((k, i) => {
      const kx = (i % 3 - 1) * 112, ky = -150 + Math.floor(i / 3) * 112;
      const on = k === lastCh && pressAge < .1;
      ctx.fillStyle = on ? RED : 'rgba(255,255,255,.12)'; ctx.beginPath(); ctx.arc(kx, ky, 46, 0, 7); ctx.fill();
      txt(k, kx, ky + 2, 44, '#fff', { font: 'Oswald', weight: 500 });
    });
    ctx.fillStyle = '#2bc451'; ctx.beginPath(); ctx.arc(0, 330, 46, 0, 7); ctx.fill();
    txt('CALL', 0, 332, 26, '#fff', { font: 'Oswald', weight: 600 });
  } else {
    const cp = eOut(prog(t, 8.25, 8.6));
    for (let r = 0; r < 3; r++) { const rp = ((t - 8.25 + r * .4) % 1.2) / 1.2; ctx.strokeStyle = `rgba(255,50,50,${(1 - rp) * .6})`; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(0, -160, 110 + rp * 90, 0, 7); ctx.stroke(); }
    ctx.fillStyle = '#000'; ctx.beginPath(); ctx.arc(0, -160, 110 * cp, 0, 7); ctx.fill();
    ctx.globalAlpha = cp; ctx.drawImage(IMG.logo, -100, -207, 200, 200 * 719 / 1521); ctx.globalAlpha = 1;
    txt('HIGH RISE ROOFING', 0, 20, 40, '#fff', { spacing: 2, alpha: cp });
    txt(num, 0, 72, 32, STEEL, { font: 'Oswald', weight: 500, alpha: cp });
    const conn = t > 9.1;
    txt(conn ? `CONNECTED  00:0${Math.min(9, Math.floor(t - 9.1))}` : 'CALLING…', 0, 130, 30, conn ? '#2bc451' : STEEL, { font: 'Oswald', weight: 600, spacing: 3, alpha: cp });
    ctx.fillStyle = '#e5333a'; ctx.beginPath(); ctx.arc(0, 330, 46, 0, 7); ctx.fill();
    ctx.strokeStyle = '#fff'; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(-20, 335); ctx.quadraticCurveTo(0, 320, 20, 335); ctx.stroke();
  }
  ctx.restore();
  ctx.fillStyle = '#0d0d0f'; roundRect(-60, -400, 120, 26, 13); ctx.fill(); // notch
  ctx.restore();
  bubble(500, 470, 'MY ROOF IS LEAKING!', prog(t, 9.2, 9.45), { size: 50, dir: 1 });
  bubble(1440, 660, "HIGH RISE ROOFING —\nWE'RE ON OUR WAY!", prog(t, 9.75, 10.0), { size: 50, dir: -1, color: RED, ink: '#fff' });
  slashWipe(prog(t, 10.55, 11.2));
}

/* ---------- S3: fast response drive (11 – 16) ---------- */
function sceneDrive(t) {
  const d = t - 11;
  const clear = prog(t, 11, 16);
  sky(`rgb(${lerp(70, 70, clear)},${lerp(80, 150, clear)},${lerp(95, 215, clear)})`, `rgb(${lerp(140, 200, clear)},${lerp(150, 225, clear)},${lerp(160, 245, clear)})`);
  for (let i = 0; i < 5; i++) cloud(((rnd(i) * 2400 - d * 40 * (1 + i * .2)) % 2400 + 2400) % 2400 - 300, 120 + rnd(i + 5) * 180, .9 + rnd(i + 2) * .5, `rgba(255,255,255,${.5 + .3 * clear})`);
  // far hills
  ctx.fillStyle = '#6f8f86'; ctx.beginPath(); ctx.moveTo(-60, 720);
  for (let x = -60; x <= W + 60; x += 40) ctx.lineTo(x, 640 + Math.sin((x + d * 80) * .004) * 50 + Math.sin((x + d * 80) * .011) * 20);
  ctx.lineTo(W + 60, 760); ctx.lineTo(-60, 760); ctx.fill();
  // houses row (mid parallax)
  const off = (d * 420) % 360;
  for (let i = -1; i < 8; i++) {
    const hx = i * 360 - off, hc = ['#d9c7aa', '#c9d3db', '#e1d0c2', '#cfd8c4'][((i + Math.floor(d * 420 / 360)) % 4 + 4) % 4];
    ctx.fillStyle = hc; ctx.fillRect(hx + 40, 620, 220, 150);
    ctx.fillStyle = '#4a4f58'; ctx.beginPath(); ctx.moveTo(hx + 20, 625); ctx.lineTo(hx + 150, 530); ctx.lineTo(hx + 280, 625); ctx.fill();
    ctx.fillStyle = '#8fc4ef'; ctx.fillRect(hx + 70, 660, 50, 40); ctx.fillRect(hx + 180, 660, 50, 40);
  }
  // trees (near parallax)
  const off2 = (d * 900) % 500;
  for (let i = -1; i < 6; i++) { const tx = i * 500 - off2 + 120; ctx.fillStyle = '#5a3d27'; ctx.fillRect(tx - 10, 720, 20, 80); ctx.fillStyle = '#2f6b2c'; ctx.beginPath(); ctx.arc(tx, 700, 60, 0, 7); ctx.fill(); }
  // road
  ctx.fillStyle = '#3c3f45'; ctx.fillRect(-60, 790, W + 120, 330);
  ctx.fillStyle = '#585c63'; ctx.fillRect(-60, 790, W + 120, 12);
  const off3 = (d * 1700) % 260;
  ctx.fillStyle = '#f2d24b'; for (let x = -260; x < W + 260; x += 260) ctx.fillRect(x - off3, 960, 140, 14);
  // truck
  const ip = eOut(prog(t, 11.1, 11.8));
  const bounce = Math.sin(d * 22) * 3 + Math.sin(d * 9) * 2;
  truck(lerp(-500, 860, ip), 905 + bounce, 1.15, d * 1700);
  // speed lines
  ctx.strokeStyle = 'rgba(255,255,255,.5)'; ctx.lineWidth = 4;
  for (let i = 0; i < 16; i++) { const y = 560 + rnd(i) * 380, len = 120 + rnd(i + 4) * 200, x = W - (((d * 2600) + rnd(i + 8) * W * 1.5) % (W * 1.5)); ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + len, y); ctx.stroke(); }
  // text
  slam('ON THE WAY!', W / 2, 180, 150, '#fff', 11.35, t, { spacing: 6, stroke: ['#000', 10], shadow: 20 });
  const sp = prog(t, 12.1, 12.45);
  if (sp > 0) {
    ctx.save(); ctx.translate(W / 2, 320); ctx.scale(eBack(sp), eBack(sp));
    ctx.fillStyle = RED; roundRect(-330, -55, 660, 110, 55); ctx.fill();
    // stopwatch icon
    ctx.strokeStyle = '#fff'; ctx.lineWidth = 7; ctx.beginPath(); ctx.arc(-245, 4, 34, 0, 7); ctx.stroke(); ctx.fillStyle = '#fff'; ctx.fillRect(-253, -42, 16, 12);
    ctx.save(); ctx.translate(-245, 4); ctx.rotate(t * 9); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, -24); ctx.stroke(); ctx.restore();
    txt('FAST RESPONSE', 30, 4, 70, '#fff', { spacing: 5 });
    ctx.restore();
  }
  caption('WE MOVE FAST — BEFORE THE DAMAGE SPREADS', 13.3, 15.8, t);
  const ex = prog(t, 15.7, 16.0); if (ex > 0) { ctx.fillStyle = `rgba(255,255,255,${Math.sin(ex * Math.PI) * .8})`; ctx.fillRect(-60, -60, W + 120, H + 120); }
}

/* ---------- S4: arrival (16 – 20) ---------- */
function sceneArrive(t) {
  sky('#5aa7e6', '#cfe9fb'); cloud(200, 180, 1, '#fff'); cloud(1500, 140, .8, '#fff');
  houseExt(t, true);
  const ap = eOut(prog(t, 16.0, 16.9));
  const stopX = GAME ? 625 : 520, tx = lerp(-500, stopX, ap);
  // dust on stop
  const dd = t - 16.85;
  if (dd > 0 && dd < 1.2) for (let i = 0; i < 10; i++) { const k = dd / 1.2; ctx.fillStyle = `rgba(200,190,175,${.6 * (1 - k)})`; ctx.beginPath(); ctx.arc(tx - 240 - i * 25 * k * 3 - rnd(i) * 40, 930 - rnd(i + 3) * 60 * k, 20 + k * 40 * rnd(i + 5), 0, 7); ctx.fill(); }
  truck(tx, 960, .95, tx);
  // homeowner at door waving
  const wave = Math.sin(t * 10) * .4;
  person(1440, 900, .62, { dir: -1, shirt: '#3d6fb6', armR: 2.6 + wave, mouth: 's' });
  // roofer
  if (t > 17.25) {
    const wk = prog(t, 17.3, 18.2), climb = prog(t, 18.9, 19.9);
    let rx = lerp(stopX + 180, 1000, wk), ry = 900;
    if (climb > 0) { rx = lerp(1000, 1045, climb); ry = lerp(900, 640, climb); }
    person(rx, ry, .62, { dir: 1, shirt: '#c8101a', hat: true, vest: true, walk: wk > 0 && wk < 1 ? t * 14 : 0,
      armL: climb > 0 ? 2.6 + Math.sin(t * 12) * .3 : .15, armR: climb > 0 ? 2.6 - Math.sin(t * 12) * .3 : (t < 18.9 && t > 18.3 ? 1.3 : -.15) });
  }
  // ladder
  const lp = eOut(prog(t, 18.3, 18.8));
  if (lp > 0) {
    const Ll = 380;
    ctx.save(); ctx.translate(985, 905); ctx.rotate(lerp(1.4, .12, lp));
    ctx.strokeStyle = '#c0c5cc'; ctx.lineWidth = 9;
    ctx.beginPath(); ctx.moveTo(-22, 0); ctx.lineTo(-22, -Ll); ctx.moveTo(22, 0); ctx.lineTo(22, -Ll); ctx.stroke();
    ctx.lineWidth = 6; ctx.beginPath(); for (let y = -30; y > -Ll; y -= 42) { ctx.moveTo(-22, y); ctx.lineTo(22, y); } ctx.stroke();
    ctx.restore();
  }
  caption('ON SITE AND READY TO WORK', 17.0, 19.9, t, 1010);
  const ex = prog(t, 19.7, 20.0); if (ex > 0) { ctx.fillStyle = `rgba(0,0,0,${Math.sin(ex * Math.PI)})`; ctx.fillRect(-60, -60, W + 120, H + 120); }
}

/* ---------- S5: the repair process (20 – 32.5) ---------- */
const STEPS = [['INSPECT', 20], ['REMOVE', 22.4], ['REPAIR & SEAL', 24.8], ['INSTALL', 27.2], ['FINAL CHECK', 30]];
const SH_W = 150, SH_H = 84, ROWS = 10, ROOF_Y = 210;
function shingles(cb) {
  let k = 0;
  for (let r = 0; r < ROWS; r++) {
    const y = ROOF_Y + r * 78, offx = (r % 2) * SH_W / 2;
    for (let x = -SH_W + offx; x < W + SH_W; x += SH_W) {
      const cx = x + SH_W / 2, dmg = r >= 4 && r <= 6 && cx > 780 && cx < 1160;
      cb(r, x, y, dmg, dmg ? k++ : -1);
    }
  }
}
let NDMG = 0; shingles((r, x, y, d, k) => { if (d) NDMG++; });
const instIdx = k => NDMG - 1 - k; // lay new shingles bottom-up, like a real roof
const DMG_BOX = [700, ROOF_Y + 4 * 78, 540, 3 * 78 + 8];
function shingle(x, y, col, cracked) {
  ctx.fillStyle = col; ctx.fillRect(x + 2, y, SH_W - 4, SH_H);
  ctx.fillStyle = 'rgba(0,0,0,.35)'; ctx.fillRect(x + 2, y + SH_H - 8, SH_W - 4, 8);
  ctx.fillStyle = 'rgba(255,255,255,.05)'; ctx.fillRect(x + 2, y, SH_W - 4, 6);
  if (cracked) { ctx.strokeStyle = '#15161a'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(x + 30, y + 10); ctx.lineTo(x + 70, y + 40); ctx.lineTo(x + 55, y + 70); ctx.stroke(); }
}
function sceneRepair(t) {
  sky('#78b8ec', '#d3ecfc'); cloud(1500, 60, .7, '#fff');
  const RZ = 1.5 + (t - 20) * .006;
  ctx.save(); ctx.translate(960, 600); ctx.scale(RZ, RZ); ctx.translate(-960, -600);
  const removeT0 = 22.5, installT0 = 27.35;
  // deck under damaged zone (visible after removal)
  const [bx, by, bw, bh] = DMG_BOX;
  ctx.fillStyle = '#2a2d33'; ctx.fillRect(-60, ROOF_Y - 20, W + 120, H);
  ctx.fillStyle = '#b48a58'; ctx.fillRect(bx, by, bw, bh);
  ctx.strokeStyle = 'rgba(0,0,0,.25)'; ctx.lineWidth = 3; for (let x = bx; x < bx + bw; x += 120) { ctx.beginPath(); ctx.moveTo(x, by); ctx.lineTo(x, by + bh); ctx.stroke(); }
  // rotten hole, then patch
  const patch = eOut(prog(t, 24.95, 25.45));
  ctx.fillStyle = '#3b2814'; ctx.beginPath(); ctx.ellipse(960, by + bh / 2, 110, 55, .1, 0, 7); ctx.fill();
  if (patch > 0) {
    ctx.fillStyle = '#d7ad74'; ctx.fillRect(820, by + 30 - (1 - patch) * 300, 280, bh - 60);
    ctx.strokeStyle = 'rgba(0,0,0,.2)'; ctx.strokeRect(820, by + 30 - (1 - patch) * 300, 280, bh - 60);
    const np = prog(t, 25.5, 25.9); ctx.fillStyle = '#555';
    for (let i = 0; i < 8; i++) if (np > i / 8) { ctx.beginPath(); ctx.arc(840 + (i % 4) * 80, by + 50 + Math.floor(i / 4) * (bh - 100), 6, 0, 7); ctx.fill(); }
  }
  // underlayment unroll
  const up = eInOut(prog(t, 25.95, 26.9));
  if (up > 0) {
    ctx.fillStyle = '#1d2026'; ctx.fillRect(bx, by, bw * up, bh);
    ctx.strokeStyle = 'rgba(255,255,255,.12)'; ctx.lineWidth = 2; for (let y = by + 30; y < by + bh; y += 40) { ctx.beginPath(); ctx.moveTo(bx, y); ctx.lineTo(bx + bw * up, y); ctx.stroke(); }
    if (up < 1) { ctx.fillStyle = '#33373f'; roundRect(bx + bw * up - 18, by - 12, 36, bh + 24, 18); ctx.fill(); }
  }
  // shingles
  shingles((r, x, y, dmg, k) => {
    const shade = 52 + Math.floor(rnd(r * 31 + x) * 14);
    const col = `rgb(${shade},${shade + 3},${shade + 9})`;
    if (!dmg) { shingle(x, y, col, false); return; }
    const missing = k === 3 || k === 6;
    // old damaged shingle flying off
    const rp = prog(t, removeT0 + k * .14, removeT0 + k * .14 + .6);
    if (rp < 1 && !(missing)) {
      ctx.save(); ctx.globalAlpha = 1 - rp;
      ctx.translate(x + SH_W / 2 + rp * 600 * (k % 2 ? 1 : -1) * .6, y + SH_H / 2 - rp * 500 + rp * rp * 300); ctx.rotate(rp * 3 * (k % 2 ? 1 : -1));
      shingle(-SH_W / 2, -SH_H / 2, '#6b6157', true); ctx.restore();
    }
    // new shingle drops in
    const ki = instIdx(k), ip = prog(t, installT0 + ki * .2, installT0 + ki * .2 + .3);
    if (ip > 0) {
      const glow = 1 - prog(t, installT0 + ki * .2 + .3, installT0 + ki * .2 + 1.6);
      ctx.save(); ctx.globalAlpha = clamp(ip * 3);
      if (glow > 0) { ctx.shadowColor = `rgba(255,60,60,${glow})`; ctx.shadowBlur = 25 * glow; }
      shingle(x, y - (1 - eBack(ip)) * 140, `rgb(${shade + 4},${shade + 8},${shade + 18})`, false);
      if (glow > 0) { ctx.strokeStyle = `rgba(255,70,70,${glow})`; ctx.lineWidth = 4; ctx.strokeRect(x + 3, y - (1 - eBack(ip)) * 140 + 1, SH_W - 6, SH_H - 2); }
      ctx.restore();
    }
  });
  // hammer taps on install
  shingles((r, x, y, dmg, k) => {
    if (!dmg) return; const tt = installT0 + instIdx(k) * .2 + .3;
    sparks(t, tt, x + SH_W / 2, y + 20, 10, 2000 + k * 17, .25);
    if (t > tt - .2 && t < tt + .15) {
      const sw = Math.sin(clamp((t - (tt - .2)) / .35) * Math.PI);
      ctx.save(); ctx.translate(x + SH_W / 2 + 60, y - 20); ctx.rotate(-.9 + sw * .9); icon('hammer', 0, 0, 1, '#fff'); ctx.restore();
    }
  });
  // ridge
  ctx.fillStyle = '#1b1d22'; ctx.fillRect(-60, ROOF_Y - 30, W + 120, 36);
  // inspect: magnifier sweep then lock on
  const ip = prog(t, 20.1, 21.5);
  if (t > 20 && t < 22.6) {
    const mx = lerp(300, 960, eInOut(ip)), my = lerp(820, by + bh / 2, eInOut(ip)) + Math.sin(ip * 9) * 40 * (1 - ip);
    ctx.save(); ctx.translate(mx, my); ctx.strokeStyle = '#fff'; ctx.lineWidth = 14; ctx.beginPath(); ctx.arc(0, 0, 90, 0, 7); ctx.stroke();
    ctx.fillStyle = 'rgba(255,255,255,.12)'; ctx.fill(); ctx.lineWidth = 22; ctx.beginPath(); ctx.moveTo(64, 64); ctx.lineTo(150, 150); ctx.stroke(); ctx.restore();
    if (t > 21.55) {
      const pr = .5 + .5 * Math.sin(t * 10);
      ctx.strokeStyle = `rgba(255,40,40,${.6 + .4 * pr})`; ctx.lineWidth = 8; ctx.setLineDash([24, 14]); ctx.lineDashOffset = -t * 60;
      ctx.strokeRect(bx - 10, by - 10, bw + 20, bh + 20); ctx.setLineDash([]);
      bubble(960, by - 40, 'DAMAGE FOUND', prog(t, 21.6, 21.85), { size: 46, color: RED, ink: '#fff' });
    }
  }
  ctx.restore();
  // step bar
  const cur = STEPS.reduce((a, s, i) => t >= s[1] ? i : a, 0);
  const pw = 330, gx = (W - pw * 5 - 20 * 4) / 2;
  STEPS.forEach(([name], i) => {
    const x = gx + i * (pw + 20), on = i === cur, done = i < cur || t > 32.1;
    ctx.fillStyle = on ? RED : done ? 'rgba(20,22,26,.92)' : 'rgba(20,22,26,.7)'; roundRect(x, 40, pw, 90, 45); ctx.fill();
    if (on) { ctx.strokeStyle = '#fff'; ctx.lineWidth = 3; ctx.stroke(); }
    ctx.fillStyle = done ? '#2bc451' : on ? '#fff' : 'rgba(255,255,255,.25)'; ctx.beginPath(); ctx.arc(x + 48, 85, 28, 0, 7); ctx.fill();
    txt(done ? '✓' : String(i + 1), x + 48, 87, done ? 34 : 34, on ? RED : '#fff', { font: done ? 'DejaVu Sans' : 'Anton' });
    txt(name, x + 90, 88, fit(name, 40, pw - 110, 'Anton', 2), '#fff', { align: 'left', spacing: 2, alpha: on || done ? 1 : .6 });
  });
  const labels = { 0: 'THOROUGH ROOF INSPECTION', 1: 'REMOVE DAMAGED SHINGLES', 2: 'REPAIR THE DECK & WATERPROOF', 3: 'INSTALL NEW SHINGLES', 4: 'QUALITY CHECK — DONE RIGHT' };
  caption(labels[cur], STEPS[cur][1] + .1, cur < 4 ? STEPS[cur + 1][1] : 32.4, t, 990);
  // final: shine + stamp
  const gp = prog(t, 30.05, 30.9);
  if (gp > 0 && gp < 1) {
    const gx2 = lerp(-400, W + 400, gp); const g = ctx.createLinearGradient(gx2 - 200, 0, gx2 + 200, 0);
    g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(.5, 'rgba(255,255,255,.35)'); g.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = g; ctx.fillRect(-60, ROOF_Y, W + 120, H);
  }
  const cp = prog(t, 30.5, 30.75);
  if (cp > 0) {
    ctx.save(); ctx.translate(W / 2, 560); const s = lerp(2.4, 1, eOut(cp)); ctx.scale(s, s); ctx.rotate(-.08); ctx.globalAlpha = clamp(cp * 2);
    ctx.fillStyle = 'rgba(10,10,12,.85)'; roundRect(-380, -110, 760, 220, 28); ctx.fill();
    ctx.strokeStyle = RED; ctx.lineWidth = 10; ctx.stroke();
    check(-290, 0, 1, 1.5);
    txt('DONE RIGHT.', 80, 6, 110, '#fff', { spacing: 4 });
    ctx.restore();
  }
  const ex = prog(t, 32.2, 32.5); if (ex > 0) { ctx.fillStyle = `rgba(255,255,255,${Math.sin(ex * Math.PI) * .9})`; ctx.fillRect(-60, -60, W + 120, H + 120); }
}

/* ---------- S6: happy customer (32.5 – 36.5) ---------- */
function sceneHappy(t) {
  room(t, true);
  // sun beam
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = 'rgba(255,230,160,.12)';
  ctx.beginPath(); ctx.moveTo(200, 260); ctx.lineTo(580, 260); ctx.lineTo(1100, 880); ctx.lineTo(500, 880); ctx.fill(); ctx.restore();
  const hs = Math.sin(t * 9) * .08 * prog(t, 32.9, 33.2) * (1 - prog(t, 34.2, 34.4));
  person(780, 878, 1, { dir: 1, shirt: '#3d6fb6', armR: t < 34.3 ? 1.45 + hs : 2.75, thumb: t >= 34.3, armL: .15 });
  person(1140, 878, 1, { dir: -1, shirt: '#c8101a', hat: true, vest: true, armR: t < 34.3 ? 1.45 - hs : 2.75, thumb: t >= 34.3, armL: .15 });
  for (let i = 0; i < 10; i++) {
    const a = prog(t, 33.0 + i * .12, 33.8 + i * .12); if (a <= 0 || a >= 1) continue;
    const x = 960 + Math.cos(i * 2.4) * (200 + a * 220), y = 450 + Math.sin(i * 2.4) * (120 + a * 140);
    ctx.save(); ctx.translate(x, y); ctx.rotate(a * 3); ctx.globalAlpha = 1 - a; ctx.fillStyle = i % 2 ? '#ffd34d' : RED2;
    ctx.beginPath(); for (let k = 0; k < 10; k++) { const r = k % 2 ? 9 : 24, an = k * Math.PI / 5; ctx.lineTo(Math.cos(an) * r, Math.sin(an) * r); } ctx.fill(); ctx.restore();
  }
  bubble(620, 330, 'THAT WAS FAST!', prog(t, 33.1, 33.35), { size: 54 });
  bubble(1330, 330, 'HAPPY TO HELP!', prog(t, 33.8, 34.05), { size: 54, dir: -1, color: RED, ink: '#fff' });
  caption('LEAK FIXED. HOME PROTECTED.', 34.3, 36.6, t);
  const ex = prog(t, 36.1, 36.5); if (ex > 0) { ctx.fillStyle = `rgba(0,0,0,${eIn(ex)})`; ctx.fillRect(-60, -60, W + 120, H + 120); }
}

function storyScenes(t) {
  SUBS = [];
  if (t < 6) sceneLeak(t);
  else if (t < 11) scenePhone(t);
  else if (t < 16) sceneDrive(t);
  else if (t < 20) sceneArrive(t);
  else if (t < 32.5) sceneRepair(t);
  else if (t < 36.5) sceneHappy(t);
  else if (t < 40.5) sceneLogo(t - 28.4);   // logo reveal (promo timing 8.1 → 12.1)
  else sceneCTA(t - 14.3);                  // CTA (promo timing 26.2 → 32)
}

/* ===================== GAME STYLE (?story&game) =====================
   An original open-world action-game look: sunset grade, letterboxed cutscenes,
   mission title card, minimap HUD, objectives, XP pop-ups, "JOB COMPLETE". */
const GAME = new URLSearchParams(location.search).has('game');
const PINK = '#ff4f9a', ORANGE = '#ff9a3c', TEAL = '#21c2d6';
let SUBN = 0, SUBS = [];
const GAME_OBJ = {
  'EVERY DRIP MEANS MORE DAMAGE': 'CALL A ROOFER', 'WE MOVE FAST — BEFORE THE DAMAGE SPREADS': 'REACH THE CUSTOMER FAST',
  'ON SITE AND READY TO WORK': 'GET ON THE ROOF', 'THOROUGH ROOF INSPECTION': 'FIND THE DAMAGE', 'REMOVE DAMAGED SHINGLES': 'REMOVE DAMAGED SHINGLES',
  'REPAIR THE DECK & WATERPROOF': 'REPAIR & WATERPROOF THE DECK', 'INSTALL NEW SHINGLES': 'INSTALL NEW SHINGLES', 'QUALITY CHECK — DONE RIGHT': 'PASS THE QUALITY CHECK',
};
const g2 = document.createElement('canvas'); g2.width = W; g2.height = H; const g2x = g2.getContext('2d');
function gameSubtitle(text, p, speaker) { if (p > 0) SUBS.push([text, p, speaker]); }
function drawSubtitle(text, p, speaker, y) {
  const line = text.replace(/\n/g, ' ');
  ctx.save(); ctx.globalAlpha = clamp(p * 3);
  ctx.font = '44px Oswald'; ctx.letterSpacing = '1px'; ctx.textBaseline = 'middle';
  const sw = ctx.measureText(speaker + ':  ').width; ctx.font = '500 44px Oswald';
  const lw = ctx.measureText(line).width, x0 = W / 2 - (sw + lw) / 2;
  ctx.shadowColor = 'rgba(0,0,0,.9)'; ctx.shadowBlur = 8; ctx.lineWidth = 6; ctx.strokeStyle = 'rgba(0,0,0,.85)';
  ctx.font = '600 44px Oswald'; ctx.strokeText(speaker + ':', x0, y); ctx.fillStyle = speaker === 'HOMEOWNER' ? TEAL : PINK; ctx.fillText(speaker + ':', x0, y);
  ctx.font = '500 44px Oswald'; ctx.strokeText(line, x0 + sw, y); ctx.fillStyle = '#fff'; ctx.fillText(line, x0 + sw, y);
  ctx.restore();
}
function gameObjective(text, p) {
  if (p <= 0) return;
  ctx.save(); ctx.globalAlpha = p; ctx.translate((1 - p) * -80, 0);
  ctx.font = '42px Anton'; ctx.letterSpacing = '2px'; const w = ctx.measureText(text).width + 60;
  const g = ctx.createLinearGradient(50, 0, 50 + w, 0); g.addColorStop(0, 'rgba(0,0,0,.75)'); g.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = g; ctx.fillRect(50, 150, w + 80, 110);
  ctx.fillStyle = PINK; ctx.fillRect(50, 150, 8, 110);
  txt('OBJECTIVE', 80, 180, 28, PINK, { font: 'Oswald', weight: 600, align: 'left', spacing: 6 });
  txt(text, 80, 228, 42, '#fff', { align: 'left', spacing: 2, shadow: 6 });
  ctx.restore();
}
const XP = [[9.1, '+150 XP', 'CALL ANSWERED'], [16.9, '+200 XP', 'ARRIVED FAST'], [22.4, '+250 XP', 'DAMAGE FOUND'], [24.8, '+250 XP', 'TEAR-OFF'],
  [27.2, '+250 XP', 'DECK SEALED'], [30.0, '+300 XP', 'SHINGLES INSTALLED'], [32.3, '+500 XP', 'QUALITY CHECK']];
function hud(t) {
  const a = clamp(Math.min(prog(t, 11, 11.4), 1 - prog(t, 32.3, 32.5)));
  if (a <= 0) return;
  ctx.save(); ctx.globalAlpha = a;
  // minimap
  const mx = 185, my = H - 200, R = 132;
  ctx.save(); ctx.beginPath(); ctx.arc(mx, my, R, 0, 7); ctx.clip();
  ctx.fillStyle = 'rgba(18,30,38,.88)'; ctx.fillRect(mx - R, my - R, R * 2, R * 2);
  ctx.translate(mx, my); ctx.rotate(-.35 + Math.sin(t * .3) * .2);
  const drive = t < 16.9 ? (t - 11) * 60 : 350;
  ctx.fillStyle = '#2c4a3a'; for (let i = -3; i < 4; i++) for (let j = -3; j < 5; j++) ctx.fillRect(i * 90 + 12, j * 90 + 12 + (drive % 90), 66, 66);
  ctx.strokeStyle = '#7a8a96'; ctx.lineWidth = 10;
  for (let i = -3; i < 4; i++) { ctx.beginPath(); ctx.moveTo(i * 90, -400); ctx.lineTo(i * 90, 400); ctx.stroke(); }
  for (let j = -4; j < 5; j++) { const y = j * 90 + (drive % 90); ctx.beginPath(); ctx.moveTo(-400, y); ctx.lineTo(400, y); ctx.stroke(); }
  const ty = Math.max(-10, -380 + drive);
  ctx.strokeStyle = PINK; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, ty); ctx.lineTo(90, ty); ctx.stroke();
  ctx.fillStyle = RED2; ctx.beginPath(); ctx.arc(90, ty, 16 + Math.sin(t * 8) * 3, 0, 7); ctx.fill();
  ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.moveTo(90, ty - 9); ctx.lineTo(80, ty + 1); ctx.lineTo(100, ty + 1); ctx.fill(); ctx.fillRect(84, ty, 12, 8);
  ctx.restore();
  ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.moveTo(mx, my - 18); ctx.lineTo(mx + 13, my + 14); ctx.lineTo(mx, my + 7); ctx.lineTo(mx - 13, my + 14); ctx.fill();
  ctx.strokeStyle = 'rgba(255,255,255,.75)'; ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(mx, my, R, 0, 7); ctx.stroke();
  txt('N', mx, my - R + 22, 26, '#fff', { font: 'Oswald', weight: 600 });
  // energy bars
  ctx.fillStyle = 'rgba(0,0,0,.6)'; ctx.fillRect(mx - R, my + R + 20, R * 2, 14);
  ctx.fillStyle = '#4fdc6e'; ctx.fillRect(mx - R, my + R + 20, R * 1.25, 14); ctx.fillStyle = '#4aa3ff'; ctx.fillRect(mx - R + R * 1.3, my + R + 20, R * .7, 14);
  // reputation (top-right)
  const done = XP.filter(x => t >= x[0]).length, rep = clamp((2 + done) / 10);
  ctx.globalAlpha = a * (1 - Math.min(prog(t, 19.8, 20.1), 1 - prog(t, 32.4, 32.6)));
  txt('HIGH RISE ROOFING', W - 60, 60, 34, '#fff', { align: 'right', spacing: 3, shadow: 6 });
  txt('REPUTATION', W - 60, 100, 24, PINK, { font: 'Oswald', weight: 600, align: 'right', spacing: 5, stroke: ['#000', 5] });
  ctx.fillStyle = 'rgba(0,0,0,.6)'; ctx.fillRect(W - 420, 120, 360, 16);
  const rg = ctx.createLinearGradient(W - 420, 0, W - 60, 0); rg.addColorStop(0, ORANGE); rg.addColorStop(1, PINK);
  ctx.fillStyle = rg; ctx.fillRect(W - 420, 120, 360 * rep, 16);
  ctx.restore();
}
function xpPops(t) {
  XP.forEach(([t0, a, b]) => {
    const p = prog(t, t0, t0 + 1.6); if (p <= 0 || p >= 1) return;
    const al = Math.min(1, p * 6, (1 - p) * 4), y = 210 - eOut(p) * 30;
    ctx.save(); ctx.globalAlpha = al;
    txt(a, W - 60, y, 64, '#ffd34d', { align: 'right', spacing: 2, stroke: ['#000', 6] });
    txt(b, W - 60, y + 50, 30, '#fff', { font: 'Oswald', weight: 600, align: 'right', spacing: 4, stroke: ['#000', 5] });
    ctx.restore();
  });
}
function gradText(s, x, y, size, c1, c2, opts = {}) {
  ctx.save(); ctx.font = `${size}px Anton`; ctx.letterSpacing = (opts.spacing || 0) + 'px';
  ctx.textAlign = opts.align || 'center'; ctx.textBaseline = 'middle';
  const g = ctx.createLinearGradient(0, y - size / 2, 0, y + size / 2); g.addColorStop(0, c1); g.addColorStop(1, c2);
  ctx.lineWidth = opts.stroke || 10; ctx.strokeStyle = '#000'; ctx.lineJoin = 'round'; ctx.strokeText(s, x, y);
  ctx.fillStyle = g; ctx.fillText(s, x, y); ctx.restore();
}
function gamePost(t) {
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (t < 36.5) { // sunset color grade
    g2x.clearRect(0, 0, W, H); g2x.drawImage(C, 0, 0);
    ctx.filter = 'saturate(1.45) contrast(1.12) brightness(1.02)'; ctx.drawImage(g2, 0, 0); ctx.filter = 'none';
    ctx.globalCompositeOperation = 'soft-light';
    const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, 'rgba(255,70,150,.75)'); g.addColorStop(.5, 'rgba(255,150,60,.45)'); g.addColorStop(1, 'rgba(20,180,210,.6)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    ctx.globalCompositeOperation = 'source-over';
  }
  // letterbox for cutscenes
  const lb = t < 36.5 ? Math.max(1 - prog(t, 10.6, 11.0), prog(t, 32.4, 32.8)) * (t < 11 || t >= 32.4 ? 1 : 0) : 0;
  if (lb > 0) { ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, 95 * lb); ctx.fillRect(0, H - 95 * lb, W, 95 * lb); }
  if (t < 36.5) { hud(t); xpPops(t); }
  SUBS.forEach(([s, p, sp], i) => drawSubtitle(s, p, sp, H - 150 - (SUBS.length - 1 - i) * 62));
  // mission title card
  const tp = Math.min(prog(t, .15, .6), 1 - prog(t, 2.1, 2.5));
  if (tp > 0) {
    ctx.save(); ctx.globalAlpha = tp; ctx.translate((1 - eOut(prog(t, .15, .6))) * -200, 0);
    const bg = ctx.createLinearGradient(0, 0, 1100, 0); bg.addColorStop(0, 'rgba(0,0,0,.7)'); bg.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = bg; ctx.fillRect(0, 700, 1200, 230);
    txt('HIGH RISE ROOFING  •  MISSION 01', 90, 745, 34, PINK, { font: 'Oswald', weight: 600, align: 'left', spacing: 8 });
    ctx.save(); ctx.translate(90, 845); ctx.transform(1, 0, -.12, 1, 0, 0); gradText('THE LEAK', 0, 0, 150, '#ffd34d', PINK, { align: 'left', spacing: 6 }); ctx.restore();
    ctx.restore();
  }
  // job complete
  const jp = prog(t, 34.3, 34.6), jo = prog(t, 36.0, 36.4);
  if (jp > 0 && jo < 1) {
    ctx.save(); ctx.globalAlpha = 1 - jo;
    ctx.fillStyle = 'rgba(0,0,0,.6)'; ctx.fillRect(0, 140 + (1 - eOut(jp)) * 70, W, 220 * eOut(jp));
    ctx.translate(W / 2, 225); const s = lerp(1.6, 1, eOut(jp)); ctx.scale(s, s);
    gradText('JOB COMPLETE', 0, 0, 140, '#ffe27a', ORANGE, { spacing: 8, stroke: 12 });
    txt('+1,000 XP   •   REPUTATION UP   •   HAPPY CUSTOMER', 0, 100, 36, '#fff', { font: 'Oswald', weight: 600, spacing: 4, alpha: prog(t, 34.6, 34.9) });
    ctx.restore();
  }
  ctx.restore();
}
