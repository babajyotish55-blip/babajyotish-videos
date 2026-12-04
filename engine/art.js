/* Baba ज्योतिष video art: paints a full-bleed 1080×1920 background (and an optional slowly turning "wheel" layer)
   for each theme. Everything is drawn here, seeded by the date, so each day looks a little different.
   window.paint(theme, opts) → { bg: dataURL, wheel: dataURL|null } */
(function () {
  const W = 1080, H = 1920;
  let seed = 1;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
  const R = (a, b) => a + (b - a) * rnd();
  const mk = (w = W, h = H) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };

  // value-noise fbm drawn small then scaled up smoothly
  function noise(w, h, oct, fn, f0 = 1 / 18) {
    const [c, x] = mk(w, h); const img = x.createImageData(w, h);
    const g = []; const G = 64; for (let i = 0; i < G * G; i++) g.push(rnd());
    const vn = (u, v) => { const i = Math.floor(u), j = Math.floor(v), fu = u - i, fv = v - j; const s = (t) => t * t * (3 - 2 * t);
      const a = g[((j % G + G) % G) * G + ((i % G + G) % G)], b = g[((j % G + G) % G) * G + (((i + 1) % G + G) % G)], c2 = g[(((j + 1) % G + G) % G) * G + ((i % G + G) % G)], d = g[(((j + 1) % G + G) % G) * G + (((i + 1) % G + G) % G)];
      return (a + (b - a) * s(fu)) + ((c2 + (d - c2) * s(fu)) - (a + (b - a) * s(fu))) * s(fv); };
    for (let y = 0; y < h; y++) for (let X = 0; X < w; X++) {
      let n = 0, amp = 0.5, f = f0; for (let o = 0; o < oct; o++) { n += amp * vn(X * f, y * f); amp *= 0.5; f *= 2; }
      const [r, gg, b, a] = fn(n, X / w, y / h); const k = (y * w + X) * 4; img.data[k] = r; img.data[k + 1] = gg; img.data[k + 2] = b; img.data[k + 3] = a;
    }
    x.putImageData(img, 0, 0); return c;
  }
  const lerp = (a, b, t) => a + (b - a) * t;
  const mix = (c1, c2, t) => c1.map((v, i) => Math.round(lerp(v, c2[i], Math.max(0, Math.min(1, t)))));
  function glow(x, cx, cy, r, col, a = 1) { const g = x.createRadialGradient(cx, cy, 0, cx, cy, r); g.addColorStop(0, `rgba(${col},${a})`); g.addColorStop(1, `rgba(${col},0)`); x.fillStyle = g; x.fillRect(cx - r, cy - r, r * 2, r * 2); }
  function vignette(x, s = 0.65) { const g = x.createRadialGradient(W / 2, H * 0.45, H * 0.25, W / 2, H * 0.5, H * 0.78); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(0,0,0,${s})`); x.fillStyle = g; x.fillRect(0, 0, W, H); }
  function grain(x, a = 0.05) { const n = noise(270, 480, 1, (v) => { const k = Math.round(v * 255); return [k, k, k, 255]; }); x.save(); x.globalAlpha = a; x.globalCompositeOperation = 'overlay'; x.drawImage(n, 0, 0, W, H); x.restore(); }
  function bokeh(x, n, cols, rmin, rmax, ymin = 0, ymax = H, blur = 6) {
    x.save(); x.filter = `blur(${blur}px)`; x.globalCompositeOperation = 'lighter';
    for (let i = 0; i < n; i++) { const r = R(rmin, rmax), cx = R(0, W), cy = R(ymin, ymax), c = cols[Math.floor(R(0, cols.length))]; const g = x.createRadialGradient(cx, cy, r * 0.2, cx, cy, r); g.addColorStop(0, `rgba(${c},${R(0.25, 0.55)})`); g.addColorStop(0.85, `rgba(${c},${R(0.12, 0.3)})`); g.addColorStop(1, `rgba(${c},0)`); x.fillStyle = g; x.beginPath(); x.arc(cx, cy, r, 0, 7); x.fill(); }
    x.restore();
  }
  function stars(x, n, big = 40) {
    for (let i = 0; i < n; i++) { const s = Math.pow(rnd(), 3) * 2.2 + 0.3; x.fillStyle = `rgba(255,${Math.round(R(225, 255))},${Math.round(R(200, 255))},${R(0.35, 1)})`; x.beginPath(); x.arc(R(0, W), R(0, H), s, 0, 7); x.fill(); }
    for (let i = 0; i < big; i++) { const cx = R(0, W), cy = R(0, H), r = R(8, 26); glow(x, cx, cy, r, '255,240,220', 0.6); x.strokeStyle = 'rgba(255,245,230,.5)'; x.lineWidth = 1; x.beginPath(); x.moveTo(cx - r * 1.6, cy); x.lineTo(cx + r * 1.6, cy); x.moveTo(cx, cy - r * 1.6); x.lineTo(cx, cy + r * 1.6); x.stroke(); x.fillStyle = '#fff'; x.beginPath(); x.arc(cx, cy, 1.8, 0, 7); x.fill(); }
  }

  /* ---------------- planets ---------------- */
  function planet(x, kind, cx, cy, r, light = [-0.15, -0.75]) {
    const P = {
      Moon: { base: [196, 192, 186], dark: [90, 88, 86], crater: true },
      Mercury: { base: [170, 160, 150], dark: [80, 74, 70], crater: true },
      Mars: { base: [205, 100, 60], dark: [110, 40, 25], crater: true, dust: true },
      Venus: { base: [236, 214, 160], dark: [170, 130, 80], cloud: true },
      Jupiter: { base: [214, 180, 140], dark: [150, 100, 70], bands: [[230, 205, 170], [170, 110, 75], [215, 175, 130], [190, 140, 100]], spot: true },
      Saturn: { base: [226, 200, 150], dark: [160, 130, 90], bands: [[236, 214, 170], [200, 165, 115], [222, 196, 148]], rings: true },
      Rahu: { base: [70, 60, 90], dark: [20, 16, 30], cloud: true },
      Ketu: { base: [120, 70, 60], dark: [40, 20, 20], crater: true },
      Sun: { sun: true },
    }[kind] || { base: [196, 192, 186], dark: [90, 88, 86], crater: true };
    if (P.sun) {
      glow(x, cx, cy, r * 3.2, '255,150,40', 0.55); glow(x, cx, cy, r * 1.8, '255,200,90', 0.8);
      const g = x.createRadialGradient(cx - r * 0.2, cy - r * 0.2, r * 0.1, cx, cy, r); g.addColorStop(0, '#fffbe6'); g.addColorStop(0.5, '#ffd25a'); g.addColorStop(1, '#ff8a1a'); x.fillStyle = g; x.beginPath(); x.arc(cx, cy, r, 0, 7); x.fill();
      x.save(); x.beginPath(); x.arc(cx, cy, r, 0, 7); x.clip(); x.globalAlpha = 0.25; x.globalCompositeOperation = 'multiply'; x.drawImage(noise(160, 160, 4, (n) => [255, Math.round(150 + n * 100), Math.round(n * 80), 255]), cx - r, cy - r, r * 2, r * 2); x.restore();
      return;
    }
    if (P.rings) ring(x, cx, cy, r, true);
    x.save(); x.beginPath(); x.arc(cx, cy, r, 0, 7); x.clip();
    // surface texture
    const tex = noise(256, 256, 5, (n, u, v) => {
      let c = mix(P.dark, P.base, n * 1.3 - 0.1);
      if (P.bands) { const b = P.bands[Math.floor(((v + n * 0.08) * 14)) % P.bands.length]; c = mix(c, b, 0.75); }
      if (P.cloud) c = mix(P.base, [255, 245, 225], Math.pow(n, 2));
      if (P.dust) c = mix(c, [150, 60, 35], Math.max(0, n - 0.55) * 2.5);
      return [...c, 255];
    });
    x.drawImage(tex, cx - r, cy - r, r * 2, r * 2);
    if (P.crater) for (let i = 0; i < 70; i++) { const a = R(0, 7), d = Math.sqrt(rnd()) * r * 0.95, px = cx + Math.cos(a) * d, py = cy + Math.sin(a) * d, cr = Math.pow(rnd(), 2.5) * r * 0.14 + 3;
      const g = x.createRadialGradient(px - cr * 0.3, py - cr * 0.3, 0, px, py, cr); g.addColorStop(0, 'rgba(0,0,0,.28)'); g.addColorStop(0.8, 'rgba(0,0,0,.12)'); g.addColorStop(1, 'rgba(255,255,255,.12)'); x.fillStyle = g; x.beginPath(); x.arc(px, py, cr, 0, 7); x.fill(); }
    if (P.spot) { x.fillStyle = 'rgba(180,80,50,.65)'; x.beginPath(); x.ellipse(cx + r * 0.25, cy + r * 0.22, r * 0.16, r * 0.09, 0, 0, 7); x.fill(); }
    // lighting: terminator
    const lx = cx + light[0] * r, ly = cy + light[1] * r;
    const sh = x.createRadialGradient(lx, ly, r * 0.1, cx + light[0] * r * 0.3, cy + light[1] * r * 0.3, r * 1.55);
    sh.addColorStop(0, 'rgba(255,250,240,.22)'); sh.addColorStop(0.3, 'rgba(0,0,0,0)'); sh.addColorStop(0.62, 'rgba(0,0,0,.72)'); sh.addColorStop(0.85, 'rgba(0,0,0,.96)'); sh.addColorStop(1, 'rgba(0,0,0,1)');
    x.fillStyle = sh; x.fillRect(cx - r, cy - r, r * 2, r * 2);
    x.restore();
    // atmosphere rim
    x.save(); x.globalCompositeOperation = 'lighter'; const rim = x.createRadialGradient(cx, cy, r * 0.92, cx, cy, r * 1.08); rim.addColorStop(0, 'rgba(255,255,255,0)'); rim.addColorStop(0.5, `rgba(${P.base.join(',')},.35)`); rim.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = rim; x.beginPath(); x.arc(cx, cy, r * 1.08, 0, 7); x.fill(); x.restore();
    if (P.rings) ring(x, cx, cy, r, false);
  }
  function ring(x, cx, cy, r, back) {
    x.save(); x.translate(cx, cy); x.rotate(-0.35); x.scale(1, 0.28);
    x.beginPath(); if (back) x.rect(-r * 2.4, -r * 2.4, r * 4.8, r * 2.4); else x.rect(-r * 2.4, 0, r * 4.8, r * 2.4); x.clip();
    for (let i = 0; i < 26; i++) { const rr = r * (1.25 + i * 0.035); x.strokeStyle = `rgba(${i % 5 === 3 ? '120,100,80' : '230,205,160'},${back ? 0.35 : 0.65 - (i % 7) * 0.05})`; x.lineWidth = r * 0.03; x.beginPath(); x.arc(0, 0, rr, 0, 7); x.stroke(); }
    x.restore();
  }

  /* ---------------- themes ---------------- */
  const T = {};
  // Dawn over a riverside temple: Panchang and Choghadiya mornings
  T.dawn = (x, o) => {
    x.fillStyle = '#1b1446'; x.fillRect(0, 0, W, 260); x.save(); x.translate(0, 250);
    const sky = x.createLinearGradient(0, -250, 0, 1300);
    [[0, '#1b1446'], [0.35, '#4a2a6b'], [0.58, '#b8486a'], [0.76, '#f08a4b'], [0.9, '#ffc66b'], [1, '#ffe2a1']].forEach(([s, c]) => sky.addColorStop(s, c));
    x.fillStyle = sky; x.fillRect(0, -250, W, 1550);
    stars(x, 140, 4); x.fillStyle = 'rgba(0,0,0,0)';
    const sx = R(380, 700), sy = 1215; glow(x, sx, sy, 700, '255,170,80', 0.55); glow(x, sx, sy, 260, '255,220,140', 0.9);
    x.fillStyle = '#fff3cf'; x.beginPath(); x.arc(sx, sy, 92, Math.PI, 0); x.fill();
    // clouds
    x.save(); x.filter = 'blur(14px)'; for (let i = 0; i < 26; i++) { const cy = R(520, 1120), cx = R(-100, W + 100), w = R(180, 420), h = R(26, 60); const t = (cy - 500) / 650; x.fillStyle = `rgba(${Math.round(lerp(140, 255, t))},${Math.round(lerp(80, 170, t))},${Math.round(lerp(130, 120, t))},${R(0.35, 0.7)})`; x.beginPath(); x.ellipse(cx, cy, w, h, 0, 0, 7); x.fill(); } x.restore();
    // far hills
    x.fillStyle = 'rgba(120,60,90,.55)'; x.beginPath(); x.moveTo(0, 1230); for (let X = 0; X <= W; X += 40) x.lineTo(X, 1185 - 40 * Math.sin(X / 160 + 1) - R(0, 18)); x.lineTo(W, 1300); x.lineTo(0, 1300); x.fill();
    // temples and ghat silhouette
    const sil = '#24101e'; x.fillStyle = sil;
    x.fillRect(0, 1250, W, 60);
    const temple = (bx, bw, bh) => { x.beginPath(); x.moveTo(bx - bw / 2, 1260); x.lineTo(bx - bw / 2, 1260 - bh * 0.35); x.quadraticCurveTo(bx - bw * 0.42, 1260 - bh * 0.9, bx, 1260 - bh); x.quadraticCurveTo(bx + bw * 0.42, 1260 - bh * 0.9, bx + bw / 2, 1260 - bh * 0.35); x.lineTo(bx + bw / 2, 1260); x.fill();
      x.beginPath(); x.ellipse(bx, 1260 - bh - 8, bw * 0.12, 9, 0, 0, 7); x.fill(); x.fillRect(bx - 2, 1260 - bh - 70, 4, 62); x.beginPath(); x.moveTo(bx + 2, 1260 - bh - 70); x.lineTo(bx + 46, 1260 - bh - 58); x.lineTo(bx + 2, 1260 - bh - 46); x.fill(); };
    temple(170, 150, 330); temple(320, 90, 200); temple(860, 170, 380); temple(1010, 90, 210); temple(560, 70, 150);
    for (let i = 0; i < 9; i++) { x.fillRect(0, 1300 + i * 9, W, 4); }
    // river with reflections
    const rv = x.createLinearGradient(0, 1310, 0, H); rv.addColorStop(0, '#d9774e'); rv.addColorStop(0.35, '#6b2f4f'); rv.addColorStop(1, '#1a0d22'); x.fillStyle = rv; x.fillRect(0, 1310, W, H - 1310);
    for (let i = 0; i < 160; i++) { const y = R(1320, H), w = R(30, 260) * (1 - (y - 1310) / 900 * 0.5), cxl = sx + R(-1, 1) * (40 + (y - 1310) * 0.35); x.fillStyle = `rgba(255,${Math.round(R(190, 235))},150,${R(0.15, 0.55) * (1 - (y - 1310) / 700)})`; x.fillRect(cxl - w / 2, y, w, R(2, 5)); }
    for (let i = 0; i < 220; i++) { x.fillStyle = `rgba(255,255,255,${R(0.02, 0.08)})`; x.fillRect(R(0, W), R(1320, H), R(40, 200), 2); }
    // birds
    x.strokeStyle = 'rgba(40,20,40,.8)'; x.lineWidth = 3; for (let i = 0; i < 7; i++) { const bx = R(500, 980), by = R(700, 950), s = R(10, 20); x.beginPath(); x.moveTo(bx - s, by - s * 0.4); x.quadraticCurveTo(bx - s * 0.4, by - s * 0.6, bx, by); x.quadraticCurveTo(bx + s * 0.4, by - s * 0.6, bx + s, by - s * 0.4); x.stroke(); }
    x.restore(); vignette(x, 0.55); grain(x, 0.06);
  };
  // Deep-space nebula with a lit planet: Rashifal, weekly rashifal, gochar, eclipse
  T.cosmos = (x, o) => {
    x.fillStyle = '#05040d'; x.fillRect(0, 0, W, H);
    const hue = o.hue || [[90, 40, 160], [30, 90, 170], [190, 60, 130]];
    const neb = noise(216, 384, 6, (n, u, v) => { const t = Math.max(0, n - 0.42) * 2.4; const c = mix(hue[0], mix(hue[1], hue[2], u), v); return [c[0], c[1], c[2], Math.round(255 * Math.min(1, t * t * 1.6))]; }, 1 / 55);
    x.save(); x.filter = 'blur(18px)'; x.globalCompositeOperation = 'lighter'; x.drawImage(neb, -40, -40, W + 80, H + 80); x.globalAlpha = 0.6; x.drawImage(neb, W + 40, -40, -(W + 80), H + 80); x.restore();
    const dust = noise(216, 384, 5, (n) => [8, 4, 12, Math.round(255 * Math.max(0, n - 0.5) * 1.6)], 1 / 40); x.save(); x.filter = 'blur(6px)'; x.drawImage(dust, 0, 0, W, H); x.restore();
    stars(x, 2600, 55);
    if (o.eclipse) {
      const cx = W / 2, cy = 1450, r = 230;
      x.save(); x.globalCompositeOperation = 'lighter'; for (let i = 0; i < 260; i++) { const a = R(0, 7), l = R(r * 1.1, r * (o.eclipse === 'Lunar' ? 1.4 : 2.6)); x.strokeStyle = `rgba(255,${Math.round(R(200, 240))},${Math.round(R(160, 220))},${R(0.04, 0.16)})`; x.lineWidth = R(2, 8); x.beginPath(); x.moveTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r); x.lineTo(cx + Math.cos(a) * l, cy + Math.sin(a) * l); x.stroke(); } x.restore();
      glow(x, cx, cy, r * 2.2, o.eclipse === 'Lunar' ? '200,60,30' : '255,230,190', 0.55);
      if (o.eclipse === 'Lunar') { planet(x, 'Moon', cx, cy, r); x.fillStyle = 'rgba(150,30,10,.55)'; x.globalCompositeOperation = 'multiply'; x.beginPath(); x.arc(cx, cy, r, 0, 7); x.fill(); x.globalCompositeOperation = 'source-over'; }
      else { x.fillStyle = '#000'; x.beginPath(); x.arc(cx, cy, r, 0, 7); x.fill(); glow(x, cx + r * 0.72, cy - r * 0.7, 60, '255,255,255', 1); }
    } else {
      const k = o.planet || 'Moon', big = o.big || 560; planet(x, k, o.px || 820, o.py || 1660, big);
      if (o.second) planet(x, o.second, 170, 520, 110);
    }
    vignette(x, 0.5); grain(x, 0.05);
  };
  // Diyas, marigolds and warm bokeh: vrat, festivals
  T.diya = (x, o) => {
    const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#2a0708'); g.addColorStop(0.55, '#4a1309'); g.addColorStop(1, '#120303'); x.fillStyle = g; x.fillRect(0, 0, W, H);
    bokeh(x, 70, ['255,170,60', '255,120,40', '255,210,120', '230,80,60'], 20, 90, 0, H, 10);
    // marigold garlands
    for (let s = 0; s < 4; s++) { const x0 = s * 300 - 60, x1 = x0 + 420, sag = R(140, 220), y0 = R(-20, 40);
      for (let t = 0; t <= 1.0001; t += 0.035) { const px = lerp(x0, x1, t), py = y0 + Math.sin(t * Math.PI) * sag, r = 22; const gg = x.createRadialGradient(px - 6, py - 6, 2, px, py, r); const c = (Math.floor(t * 30) % 3) ? ['255,190,40', '230,120,10'] : ['255,140,30', '190,70,10']; gg.addColorStop(0, `rgb(${c[0]})`); gg.addColorStop(1, `rgb(${c[1]})`); x.fillStyle = gg; x.beginPath(); x.arc(px, py, r, 0, 7); x.fill(); for (let p = 0; p < 7; p++) { x.strokeStyle = 'rgba(120,40,0,.35)'; x.lineWidth = 1.5; x.beginPath(); x.arc(px, py, r * R(0.3, 0.95), R(0, 7), R(0, 7)); x.stroke(); } }
      x.fillStyle = '#2f6b2a'; for (let l = 0; l < 3; l++) { const lx = lerp(x0, x1, R(0.2, 0.8)), ly = y0 + Math.sin(((lx - x0) / 420) * Math.PI) * sag + 20; x.save(); x.translate(lx, ly); x.rotate(R(1.2, 1.9)); x.beginPath(); x.ellipse(30, 0, 34, 11, 0, 0, 7); x.fill(); x.restore(); } }
    // rangoli
    const rcx = W / 2, rcy = H + 260; const pal = ['#e63946', '#f4a261', '#2a9d8f', '#e9c46a', '#8338ec', '#ff006e'];
    for (let ring2 = 7; ring2 >= 1; ring2--) { const rr = ring2 * 70, n = 8 + ring2 * 4; for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2; x.fillStyle = pal[(ring2 + i) % pal.length]; x.globalAlpha = 0.85; x.beginPath(); x.ellipse(rcx + Math.cos(a) * rr, rcy + Math.sin(a) * rr, 34, 14, a, 0, 7); x.fill(); } } x.globalAlpha = 1;
    // diyas
    const diya = (cx, cy, s) => { glow(x, cx, cy - 70 * s, 260 * s, '255,150,40', 0.55);
      const b = x.createLinearGradient(cx, cy - 30 * s, cx, cy + 40 * s); b.addColorStop(0, '#c4622d'); b.addColorStop(1, '#5a2410'); x.fillStyle = b; x.beginPath(); x.moveTo(cx - 90 * s, cy - 20 * s); x.quadraticCurveTo(cx, cy + 90 * s, cx + 90 * s, cy - 20 * s); x.quadraticCurveTo(cx + 110 * s, cy - 32 * s, cx + 120 * s, cy - 42 * s); x.quadraticCurveTo(cx, cy - 10 * s, cx - 90 * s, cy - 20 * s); x.fill();
      x.fillStyle = '#7a3415'; x.beginPath(); x.ellipse(cx + 10 * s, cy - 22 * s, 95 * s, 16 * s, 0, 0, 7); x.fill(); x.fillStyle = '#3b1607'; x.beginPath(); x.ellipse(cx + 10 * s, cy - 20 * s, 80 * s, 10 * s, 0, 0, 7); x.fill();
      const fx = cx + 92 * s, fy = cy - 44 * s; const f = x.createRadialGradient(fx, fy - 20 * s, 2, fx, fy - 30 * s, 60 * s); f.addColorStop(0, '#ffffff'); f.addColorStop(0.25, '#fff3a6'); f.addColorStop(0.6, '#ffae2b'); f.addColorStop(1, 'rgba(255,90,0,0)'); x.fillStyle = f; x.beginPath(); x.moveTo(fx, fy - 95 * s); x.bezierCurveTo(fx + 30 * s, fy - 40 * s, fx + 26 * s, fy, fx, fy + 4 * s); x.bezierCurveTo(fx - 26 * s, fy, fx - 30 * s, fy - 40 * s, fx, fy - 95 * s); x.fill(); glow(x, fx, fy - 40 * s, 120 * s, '255,200,90', 0.5); };
    diya(190, 1790, 1.3); diya(560, 1850, 1.55); diya(900, 1790, 1.3);
    vignette(x, 0.45); grain(x, 0.06);
  };
  // Carved temple stone, brass bells, lamp light and incense: mantra
  T.temple = (x, o) => {
    const st = noise(270, 480, 6, (n) => { const c = mix([70, 52, 40], [150, 120, 92], n); return [...c, 255]; }, 1 / 30); x.drawImage(st, 0, 0, W, H);
    // carved arch niche
    const ax = W / 2, aw = 760, top = 380; x.save(); x.beginPath(); x.moveTo(ax - aw / 2, H); x.lineTo(ax - aw / 2, top + 380); x.bezierCurveTo(ax - aw / 2, top + 60, ax - 140, top, ax, top - 60); x.bezierCurveTo(ax + 140, top, ax + aw / 2, top + 60, ax + aw / 2, top + 380); x.lineTo(ax + aw / 2, H); x.closePath(); const ng = x.createLinearGradient(0, top, 0, H); ng.addColorStop(0, 'rgba(20,10,6,.75)'); ng.addColorStop(1, 'rgba(10,5,3,.9)'); x.fillStyle = ng; x.fill(); x.lineWidth = 22; x.strokeStyle = 'rgba(190,160,120,.45)'; x.stroke(); x.lineWidth = 6; x.strokeStyle = 'rgba(40,25,15,.7)'; x.stroke(); x.restore();
    for (let i = 0; i < 2; i++) { const px = i ? W - 70 : 70; const pg = x.createLinearGradient(px - 60, 0, px + 60, 0); pg.addColorStop(0, '#3a2a1f'); pg.addColorStop(0.5, '#9a7b5c'); pg.addColorStop(1, '#3a2a1f'); x.fillStyle = pg; x.fillRect(px - 60, 0, 120, H); for (let y = 120; y < H; y += 260) { x.fillStyle = 'rgba(30,20,12,.55)'; x.fillRect(px - 64, y, 128, 22); } }
    // bells
    const bell = (bx, by, s) => { x.strokeStyle = '#6b5333'; x.lineWidth = 4; x.beginPath(); x.moveTo(bx, 0); x.lineTo(bx, by - 70 * s); x.stroke(); const g = x.createLinearGradient(bx - 60 * s, 0, bx + 60 * s, 0); g.addColorStop(0, '#5c3d12'); g.addColorStop(0.35, '#f2cf6b'); g.addColorStop(0.6, '#b8862a'); g.addColorStop(1, '#4a2f0c'); x.fillStyle = g; x.beginPath(); x.moveTo(bx - 20 * s, by - 70 * s); x.bezierCurveTo(bx - 40 * s, by - 50 * s, bx - 50 * s, by + 10 * s, bx - 70 * s, by + 40 * s); x.lineTo(bx + 70 * s, by + 40 * s); x.bezierCurveTo(bx + 50 * s, by + 10 * s, bx + 40 * s, by - 50 * s, bx + 20 * s, by - 70 * s); x.fill(); x.fillStyle = '#3d270a'; x.beginPath(); x.ellipse(bx, by + 40 * s, 70 * s, 12 * s, 0, 0, 7); x.fill(); x.fillStyle = '#c9a24a'; x.beginPath(); x.arc(bx, by + 58 * s, 12 * s, 0, 7); x.fill(); };
    bell(250, 300, 1.1); bell(830, 250, 0.9);
    // lamp light shaft
    x.save(); x.globalCompositeOperation = 'lighter'; const lg = x.createLinearGradient(W, 0, 0, H); lg.addColorStop(0, 'rgba(255,190,110,.35)'); lg.addColorStop(0.6, 'rgba(255,150,60,.05)'); lg.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = lg; x.beginPath(); x.moveTo(W, 0); x.lineTo(W - 260, 0); x.lineTo(0, H * 0.85); x.lineTo(0, H); x.lineTo(380, H); x.closePath(); x.fill(); x.restore();
    // incense smoke
    x.save(); x.filter = 'blur(8px)'; for (let i = 0; i < 5; i++) { x.strokeStyle = `rgba(235,230,220,${R(0.08, 0.18)})`; x.lineWidth = R(10, 30); x.beginPath(); let px = W / 2 + R(-60, 60), py = H; x.moveTo(px, py); for (let k = 0; k < 6; k++) { const nx = px + R(-120, 120), ny = py - R(160, 260); x.quadraticCurveTo(px + R(-140, 140), (py + ny) / 2, nx, ny); px = nx; py = ny; } x.stroke(); } x.restore();
    glow(x, W / 2, H - 120, 340, '255,170,70', 0.45);
    vignette(x, 0.6); grain(x, 0.08);
  };
  // Velvet and brass astrolabe: choghadiya
  T.brass = (x, o) => {
    const g = x.createRadialGradient(W / 2, H * 0.45, 80, W / 2, H * 0.5, H * 0.8); g.addColorStop(0, '#0f4c4a'); g.addColorStop(1, '#03181a'); x.fillStyle = g; x.fillRect(0, 0, W, H);
    const fab = noise(270, 480, 5, (n) => [0, 0, 0, Math.round(90 * n)]); x.drawImage(fab, 0, 0, W, H);
    bokeh(x, 26, ['255,210,130', '120,220,200'], 30, 90, 0, H, 12);
    vignette(x, 0.55); grain(x, 0.05);
  };
  // Midnight blue and gold sacred geometry: numerology
  T.geometry = (x, o) => {
    const g = x.createLinearGradient(0, 0, W, H); g.addColorStop(0, '#0b1636'); g.addColorStop(0.5, '#14245a'); g.addColorStop(1, '#070d22'); x.fillStyle = g; x.fillRect(0, 0, W, H);
    bokeh(x, 40, ['255,210,120', '140,170,255'], 10, 60, 0, H, 8);
    x.save(); x.font = '700 1100px Martel, serif'; x.fillStyle = 'rgba(255,215,140,.06)'; x.textAlign = 'center'; x.fillText(String(o.digit || ''), W / 2, 1500); x.restore();
    stars(x, 400, 10); vignette(x, 0.5); grain(x, 0.05);
  };
  // Aged parchment with an inked kundli chart: learn astrology, questions
  T.parchment = (x, o) => {
    const p = noise(270, 480, 6, (n, u, v) => { const c = mix([196, 160, 108], [246, 230, 192], n * 1.25); return [...c, 255]; }, 1 / 45); x.drawImage(p, 0, 0, W, H);
    const st = noise(135, 240, 4, (n) => [110, 70, 30, Math.round(255 * Math.max(0, n - 0.6) * 1.2)], 1 / 30); x.save(); x.filter = 'blur(8px)'; x.drawImage(st, 0, 0, W, H); x.restore();
    // north-Indian chart in faint ink
    x.save(); x.translate(W / 2, 1460); x.strokeStyle = 'rgba(90,50,20,.22)'; x.lineWidth = 5; const s = 380; x.strokeRect(-s, -s, 2 * s, 2 * s); x.beginPath(); x.moveTo(-s, -s); x.lineTo(s, s); x.moveTo(s, -s); x.lineTo(-s, s); x.moveTo(0, -s); x.lineTo(s, 0); x.lineTo(0, s); x.lineTo(-s, 0); x.closePath(); x.stroke();
    x.font = '600 46px Martel, serif'; x.fillStyle = 'rgba(90,50,20,.25)'; x.textAlign = 'center'; ['१', '२', '३', '४', '५', '६', '७', '८', '९', '१०', '११', '१२'].forEach((t, i) => { const pos = [[0, -s / 2], [-s / 2, -s * 0.78], [-s * 0.78, -s / 2], [-s / 2, 0], [-s * 0.78, s / 2], [-s / 2, s * 0.78], [0, s / 2], [s / 2, s * 0.78], [s * 0.78, s / 2], [s / 2, 0], [s * 0.78, -s / 2], [s / 2, -s * 0.78]][i]; x.fillText(t, pos[0], pos[1] + 16); }); x.restore();
    // burnt edges
    const e = x.createRadialGradient(W / 2, H / 2, H * 0.32, W / 2, H / 2, H * 0.72); e.addColorStop(0, 'rgba(60,30,10,0)'); e.addColorStop(0.8, 'rgba(70,35,10,.45)'); e.addColorStop(1, 'rgba(30,12,4,.95)'); x.fillStyle = e; x.fillRect(0, 0, W, H); grain(x, 0.07);
  };
  // Morning garden light with tulsi leaves: remedies
  T.garden = (x, o) => {
    const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#f6e7b0'); g.addColorStop(0.4, '#9fc77a'); g.addColorStop(1, '#1f4d24'); x.fillStyle = g; x.fillRect(0, 0, W, H);
    bokeh(x, 60, ['255,250,200', '200,240,150', '255,230,150'], 20, 100, 0, H * 0.7, 14);
    x.save(); x.globalCompositeOperation = 'lighter'; for (let i = 0; i < 6; i++) { const a = -0.5 + i * 0.12; x.fillStyle = 'rgba(255,250,210,.07)'; x.beginPath(); x.moveTo(980, -80); x.lineTo(980 + Math.cos(a + 2.0) * 2600, -80 + Math.sin(a + 2.0) * 2600); x.lineTo(980 + Math.cos(a + 2.06) * 2600, -80 + Math.sin(a + 2.06) * 2600); x.fill(); } x.restore();
    const leaf = (cx, cy, l, a, c1, c2) => { x.save(); x.translate(cx, cy); x.rotate(a); const lg = x.createLinearGradient(0, -l * 0.3, 0, l * 0.3); lg.addColorStop(0, c1); lg.addColorStop(1, c2); x.fillStyle = lg; x.beginPath(); x.moveTo(0, 0); x.bezierCurveTo(l * 0.3, -l * 0.32, l * 0.75, -l * 0.28, l, 0); x.bezierCurveTo(l * 0.75, l * 0.28, l * 0.3, l * 0.32, 0, 0); x.fill(); x.strokeStyle = 'rgba(255,255,220,.35)'; x.lineWidth = 2; x.beginPath(); x.moveTo(0, 0); x.lineTo(l * 0.96, 0); for (let k = 1; k < 6; k++) { x.moveTo(l * k / 6, 0); x.lineTo(l * k / 6 + l * 0.1, -l * 0.12); x.moveTo(l * k / 6, 0); x.lineTo(l * k / 6 + l * 0.1, l * 0.12); } x.stroke(); x.restore(); };
    for (let i = 0; i < 46; i++) { const y = R(1300, H + 40), xx = R(-60, W + 60); leaf(xx, y, R(90, 190), R(-2.9, -0.3), ['#7fc15a', '#5ea544', '#3c8a3a'][i % 3], '#1d4d1f'); }
    for (let i = 0; i < 10; i++) leaf(R(-40, W + 40), R(-40, 220), R(80, 150), R(0.3, 2.8), '#6ab04c', '#2a5d27');
    vignette(x, 0.35); grain(x, 0.05);
  };

  /* ---------------- wheel layers (transparent, turned slowly by ffmpeg) ---------------- */
  const WH = {};
  WH.zodiac = (x, s, col = '248,220,152') => { const c = s / 2; x.translate(c, c); x.strokeStyle = `rgba(${col},.32)`; x.lineWidth = 3; [0.98, 0.86, 0.6].forEach((k) => { x.beginPath(); x.arc(0, 0, c * k, 0, 7); x.stroke(); });
    for (let i = 0; i < 360; i += 5) { const a = i * Math.PI / 180, k = i % 30 === 0 ? 0.8 : 0.92; x.lineWidth = i % 30 === 0 ? 3 : 1.4; x.beginPath(); x.moveTo(Math.cos(a) * c * k, Math.sin(a) * c * k); x.lineTo(Math.cos(a) * c * 0.98, Math.sin(a) * c * 0.98); x.stroke(); }
    x.font = `${Math.round(c * 0.1)}px "DejaVu Sans", serif`; x.fillStyle = `rgba(${col},.42)`; x.textAlign = 'center'; x.textBaseline = 'middle'; '♈♉♊♋♌♍♎♏♐♑♒♓'.split('').forEach((g, i) => { const a = (i * 30 + 15 - 90) * Math.PI / 180; x.save(); x.translate(Math.cos(a) * c * 0.73, Math.sin(a) * c * 0.73); x.rotate(a + Math.PI / 2); x.fillText(g + '︎', 0, 0); x.restore(); }); };
  WH.astrolabe = (x, s) => { const c = s / 2; x.translate(c, c);
    const br = (r1, r2) => { const g = x.createRadialGradient(0, 0, r1, 0, 0, r2); g.addColorStop(0, '#6b4a14'); g.addColorStop(0.5, '#e8c56a'); g.addColorStop(1, '#5a3b0e'); x.strokeStyle = g; x.lineWidth = r2 - r1; x.beginPath(); x.arc(0, 0, (r1 + r2) / 2, 0, 7); x.stroke(); };
    br(c * 0.9, c * 0.99); br(c * 0.62, c * 0.66);
    x.strokeStyle = 'rgba(240,205,120,.75)'; for (let i = 0; i < 360; i += 2) { const a = i * Math.PI / 180, k = i % 30 === 0 ? 0.78 : i % 10 === 0 ? 0.83 : 0.86; x.lineWidth = i % 30 === 0 ? 4 : 1.5; x.beginPath(); x.moveTo(Math.cos(a) * c * k, Math.sin(a) * c * k); x.lineTo(Math.cos(a) * c * 0.89, Math.sin(a) * c * 0.89); x.stroke(); }
    x.strokeStyle = 'rgba(240,205,120,.5)'; x.lineWidth = 3; for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; x.beginPath(); x.moveTo(Math.cos(a) * c * 0.2, Math.sin(a) * c * 0.2); x.lineTo(Math.cos(a) * c * 0.62, Math.sin(a) * c * 0.62); x.stroke(); }
    x.font = `600 ${Math.round(c * 0.07)}px Martel, serif`; x.fillStyle = 'rgba(245,215,140,.8)'; x.textAlign = 'center'; x.textBaseline = 'middle'; ['उद्वेग', 'चर', 'लाभ', 'अमृत', 'काल', 'शुभ', 'रोग', 'उद्वेग'].forEach((t, i) => { const a = (i * 45 + 22.5 - 90) * Math.PI / 180; x.save(); x.translate(Math.cos(a) * c * 0.73, Math.sin(a) * c * 0.73); x.rotate(a + Math.PI / 2); x.fillText(t, 0, 0); x.restore(); });
    const g = x.createRadialGradient(0, 0, 0, 0, 0, c * 0.2); g.addColorStop(0, '#f9df98'); g.addColorStop(1, '#6b4a14'); x.fillStyle = g; x.beginPath(); x.arc(0, 0, c * 0.12, 0, 7); x.fill(); };
  WH.flower = (x, s) => { const c = s / 2, r = c * 0.2; x.translate(c, c); x.strokeStyle = 'rgba(255,214,130,.35)'; x.lineWidth = 2.5; const pts = [[0, 0]]; for (let ring = 1; ring <= 2; ring++) for (let i = 0; i < 6 * ring; i++) { const a = i / (6 * ring) * Math.PI * 2; pts.push([Math.cos(a) * r * ring, Math.sin(a) * r * ring]); }
    pts.forEach(([px, py]) => { x.beginPath(); x.arc(px, py, r, 0, 7); x.stroke(); }); x.lineWidth = 4; x.beginPath(); x.arc(0, 0, r * 3, 0, 7); x.stroke(); x.beginPath(); x.arc(0, 0, r * 3.3, 0, 7); x.stroke();
    for (let k = 0; k < 2; k++) { x.beginPath(); for (let i = 0; i < 3; i++) { const a = (i / 3 + k / 6) * Math.PI * 2 - Math.PI / 2; x[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r * 3, Math.sin(a) * r * 3); } x.closePath(); x.stroke(); } };
  WH.mandala = (x, s) => { const c = s / 2; x.translate(c, c); x.strokeStyle = 'rgba(255,214,150,.22)'; x.lineWidth = 2; for (let k = 1; k <= 5; k++) { const n = 8 * k, rr = c * k / 5.4; for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2; x.save(); x.rotate(a); x.beginPath(); x.ellipse(rr, 0, c * 0.08, c * 0.03, 0, 0, 7); x.stroke(); x.restore(); } x.beginPath(); x.arc(0, 0, rr + c * 0.08, 0, 7); x.stroke(); } };

  window.paint = async (theme, o = {}) => {
    await document.fonts.ready; seed = (o.seed || 1) * 7919 % 2147483647 || 1;
    const [c, x] = mk(); T[theme](x, o);
    let wheel = null; if (o.wheel) { const s = o.wheelSize || 1500; const [wc, wx] = mk(s, s); WH[o.wheel](wx, s, o.wheelColor); wheel = wc.toDataURL('image/png'); }
    return { bg: c.toDataURL('image/jpeg', 0.95), wheel };
  };
})();
