/* Baba ज्योतिष 3D worlds for the video backgrounds (three.js r149).
   window.setup(theme, opts) builds a scene; window.renderAt(t, T) draws second t of a T-second video.
   Every world moves slowly and continuously, so it works for any length. Text is added on top later. */
(function () {
  const W = window.innerWidth, H = window.innerHeight;
  const R = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  R.setSize(W, H); R.setPixelRatio(1); R.outputEncoding = THREE.sRGBEncoding; R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.1;
  document.body.appendChild(R.domElement);
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const tex = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; return t; };
  const radial = (stops) => tex(128, 128, (x, w) => { const g = x.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); stops.forEach(([s, c]) => g.addColorStop(s, c)); x.fillStyle = g; x.fillRect(0, 0, w, w); });
  const GLOW = radial([[0, 'rgba(255,240,200,1)'], [.25, 'rgba(255,180,70,.75)'], [.6, 'rgba(255,110,30,.18)'], [1, 'rgba(255,80,0,0)']]);
  const DOT = radial([[0, 'rgba(255,255,255,1)'], [1, 'rgba(255,255,255,0)']]);
  const sprite = (map, s, o = 1, add = true) => { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map, transparent: true, opacity: o, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending, depthWrite: false })); m.scale.set(s, s, 1); return m; };
  const label = (text, color = '#ffe6b8', size = 54) => { const m = sprite(tex(320, 110, (x, w, h) => { x.font = `600 ${size}px Mukta`; x.textAlign = 'center'; x.fillStyle = color; x.shadowColor = '#000'; x.shadowBlur = 14; x.fillText(text, w / 2, 72); }), 1, false); m.scale.set(5.8, 2, 1); return m; };
  const glyph = (g, color = '#ffd98a') => sprite(tex(128, 128, (x, w) => { x.font = '96px "DejaVu Sans"'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = color; x.shadowColor = '#ff9a2a'; x.shadowBlur = 18; x.fillText(g + '︎', w / 2, w / 2 + 4); }), 8, 1, false);
  const points = (n, spread, size, color, map = DOT, opacity = .7) => { const g = new THREE.BufferGeometry(), p = []; for (let i = 0; i < n; i++) p.push((rnd() - .5) * spread[0], (rnd() - .5) * spread[1], (rnd() - .5) * spread[2]); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); return new THREE.Points(g, new THREE.PointsMaterial({ size, map, color, transparent: true, opacity, blending: THREE.AdditiveBlending, depthWrite: false })); };
  const starfield = (scene, n = 5000) => { const g = new THREE.BufferGeometry(), p = [], c = []; for (let i = 0; i < n; i++) { const r = 400 + rnd() * 500, a = rnd() * Math.PI * 2, b = Math.acos(2 * rnd() - 1); p.push(r * Math.sin(b) * Math.cos(a), r * Math.cos(b), r * Math.sin(b) * Math.sin(a)); const k = new THREE.Color().setHSL(.08 + rnd() * .6, .5, .75 + rnd() * .25); c.push(k.r, k.g, k.b); }
    g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); const s = new THREE.Points(g, new THREE.PointsMaterial({ size: 2.4, map: DOT, vertexColors: true, transparent: true, depthWrite: false })); scene.add(s); return s; };
  const skydome = (scene, draw) => { const m = new THREE.Mesh(new THREE.SphereGeometry(1100, 48, 32), new THREE.MeshBasicMaterial({ map: tex(1024, 512, draw), side: THREE.BackSide, fog: false })); scene.add(m); return m; };
  const nebula = (cols) => (x, w, h) => { x.fillStyle = '#05030c'; x.fillRect(0, 0, w, h); x.filter = 'blur(40px)'; for (let i = 0; i < 44; i++) { const c = cols[i % cols.length]; x.fillStyle = `rgba(${c},${.08 + rnd() * .14})`; x.beginPath(); x.ellipse(rnd() * w, h * .25 + rnd() * h * .5, 60 + rnd() * 200, 30 + rnd() * 90, rnd() * 3, 0, 7); x.fill(); } };
  const lathe = (pts, mat, seg = 48) => new THREE.Mesh(new THREE.LatheGeometry(pts.map(([a, b]) => new THREE.Vector2(a, b)), seg), mat);
  const gold = () => new THREE.MeshStandardMaterial({ color: 0xd8a84a, metalness: 1, roughness: .3, emissive: 0x2a1804 });
  const flame = (parent, x, y, z, s = 1) => { const core = sprite(radial([[0, 'rgba(255,255,240,1)'], [.3, 'rgba(255,220,120,.9)'], [.7, 'rgba(255,140,30,.35)'], [1, 'rgba(255,80,0,0)']]), 1.2 * s); core.scale.set(.9 * s, 1.8 * s, 1); core.position.set(x, y, z);
    const halo = sprite(GLOW, 7 * s, .55); halo.position.set(x, y, z); const L = new THREE.PointLight(0xffa040, 1.6, 30 * s, 2); L.position.set(x, y + .3, z); parent.add(core, halo, L); return { core, halo, L, s, ph: rnd() * 6 }; };
  const flick = (f, t) => { const n = .85 + .15 * Math.sin(t * 13 + f.ph) * Math.sin(t * 7.3 + f.ph * 2); f.core.scale.set(.9 * f.s * n, 1.8 * f.s * (.9 + .2 * n), 1); f.halo.material.opacity = .45 + .15 * n; f.L.intensity = 1.3 + .5 * n; };
  function planetTex(base, band, crater) { return tex(512, 256, (x, w, h) => { x.fillStyle = base; x.fillRect(0, 0, w, h);
    if (band) for (let y = 0; y < h; y += 6 + rnd() * 14) { x.fillStyle = band[Math.floor(rnd() * band.length)]; x.globalAlpha = .55; x.fillRect(0, y, w, 4 + rnd() * 10); }
    x.globalAlpha = 1; if (crater) for (let i = 0; i < 160; i++) { const r = 2 + Math.pow(rnd(), 3) * 18; x.fillStyle = `rgba(0,0,0,${.12 + rnd() * .2})`; x.beginPath(); x.arc(rnd() * w, rnd() * h, r, 0, 7); x.fill(); }
    for (let i = 0; i < 3000; i++) { x.fillStyle = `rgba(255,255,255,${rnd() * .05})`; x.fillRect(rnd() * w, rnd() * h, 2, 2); } }); }
  const PLANETS = { Mercury: ['बुध', 11, .9, '#9a8f86', null, true, 1.6], Venus: ['शुक्र', 15, 1.4, '#e8cf98', ['#f3e2b8', '#d8b878'], false, 1.25], Moon: ['चंद्र', 19, 1.1, '#c9c6c0', null, true, 1.05],
    Mars: ['मंगल', 24, 1.2, '#c4572e', ['#a84422', '#d26b3e'], true, .85], Jupiter: ['गुरु', 33, 3.2, '#d4b08a', ['#e8d2b0', '#b07a52', '#caa07a', '#9a6a48'], false, .55],
    Saturn: ['शनि', 44, 2.7, '#e2c68e', ['#f0dcae', '#c9a466', '#dcbf86'], false, .42], Rahu: ['राहु', 52, 1.3, '#3d3355', ['#2a2240', '#54467a'], false, .33], Ketu: ['केतु', 58, 1.1, '#6b3a34', null, true, .3] };
  const ease = (t) => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;

  const WORLDS = {};
  // ---------- deep space: the Navagraha around the Sun, golden zodiac ring (rashifal, weekly, gochar, nakshatra, eclipse)
  WORLDS.cosmos = (scene, cam, o) => {
    scene.fog = new THREE.FogExp2(0x05030c, .005);
    const sky = skydome(scene, nebula((o.hue || [[120, 50, 200], [40, 90, 200], [210, 70, 140], [230, 140, 60]]).map((c) => c.join ? c.join(',') : c))); starfield(scene);
    const sunTex = tex(512, 256, (x, w, h) => { x.fillStyle = '#ffb040'; x.fillRect(0, 0, w, h); x.filter = 'blur(3px)'; for (let i = 0; i < 4000; i++) { x.fillStyle = `hsl(${28 + rnd() * 22},100%,${55 + rnd() * 30}%)`; x.beginPath(); x.ellipse(rnd() * w, rnd() * h, 3 + rnd() * 8, 2 + rnd() * 5, 0, 0, 7); x.fill(); } });
    const sun = new THREE.Mesh(new THREE.SphereGeometry(6, 64, 48), new THREE.MeshBasicMaterial({ map: sunTex, color: 0xffd27a })); scene.add(sun);
    const halos = [[34, .95], [60, .45], [110, .18]].map(([s, a]) => { const m = sprite(GLOW, s, a); sun.add(m); return m; });
    scene.add(new THREE.PointLight(0xfff0d0, 2.6, 0, 0)); scene.add(new THREE.AmbientLight(0x3a3050, .7));
    const pl = Object.entries(PLANETS).map(([k, [name, r, s, base, band, crater, sp]]) => {
      const m = new THREE.Mesh(new THREE.SphereGeometry(s * 1.5, 48, 32), new THREE.MeshStandardMaterial({ map: planetTex(base, band, crater), roughness: .85 }));
      const orbit = new THREE.Mesh(new THREE.RingGeometry(r - .05, r + .05, 256), new THREE.MeshBasicMaterial({ color: 0xe8be6e, transparent: true, opacity: .16, side: THREE.DoubleSide })); orbit.rotation.x = -Math.PI / 2; scene.add(orbit, m);
      if (k === 'Saturn') { const rg = new THREE.Mesh(new THREE.RingGeometry(s * 2.1, s * 3.6, 128), new THREE.MeshStandardMaterial({ color: 0xd9c08a, transparent: true, opacity: .75, side: THREE.DoubleSide, roughness: 1 })); rg.rotation.x = -Math.PI / 2.4; m.add(rg); }
      const lb = label(name); lb.position.y = s * 1.5 + 2; m.add(lb);
      return { k, m, r, sp, ph: rnd() * Math.PI * 2, size: s * 1.5 };
    });
    const ring = new THREE.Group(); scene.add(ring); const G = gold();
    ring.add(new THREE.Mesh(new THREE.TorusGeometry(68, .45, 16, 256), G), new THREE.Mesh(new THREE.TorusGeometry(73, .3, 16, 256), G));
    '♈♉♊♋♌♍♎♏♐♑♒♓'.split('').forEach((g, i) => { const a = i / 12 * Math.PI * 2, s = glyph(g); s.position.set(Math.cos(a) * 70.5, 0, Math.sin(a) * 70.5); ring.add(s); });
    const dust = points(1200, [180, 60, 180], .45, 0xffd08a); scene.add(dust);
    const focus = o.planet && o.planet !== 'Sun' ? pl.find((p) => p.k === o.planet) : null;
    // eclipse: Moon passes in front of the Sun (Solar) or into shadow (Lunar)
    let moonE = null; if (o.eclipse) { pl.forEach((p) => { p.m.visible = false; }); ring.visible = false; moonE = new THREE.Mesh(new THREE.SphereGeometry(5.6, 64, 48), new THREE.MeshStandardMaterial({ map: planetTex('#c9c6c0', null, true), roughness: .9 })); scene.add(moonE); }
    return (t, T) => {
      const k = ease(Math.min(1, t / Math.min(T, 14)));
      pl.forEach((p) => { const a = p.ph + t * p.sp * .25; p.m.position.set(Math.cos(a) * p.r, 0, Math.sin(a) * p.r); p.m.rotation.y = t * .4; });
      sun.rotation.y = t * .05; ring.rotation.y = -t * .02; dust.rotation.y = t * .01; sky.rotation.y = t * .003; halos[0].material.opacity = .9 + .08 * Math.sin(t * 1.3);
      if (moonE) {
        const u = Math.min(1, t / T); moonE.position.set(-14 + 28 * u, 0, 40); cam.position.set(0, 2, 70); cam.lookAt(0, 0, 0);
        if (o.eclipse === 'Lunar') { sun.position.set(0, 0, -400); moonE.position.set(0, 0, 25); moonE.material.color.setRGB(1, .55 + .45 * Math.abs(1 - 2 * u), .45 + .55 * Math.abs(1 - 2 * u)); cam.position.set(0, 0, 52); cam.lookAt(0, 0, 0); }
        return;
      }
      if (focus) {  // fly toward the planet that is changing sign, then keep circling it
        const p = focus.m.position, ang = Math.atan2(p.z, p.x) + .5 + t * .02, d = 26 + 120 * (1 - k), h = 8 + 70 * (1 - k);
        cam.position.set(p.x + Math.cos(ang) * d, h, p.z + Math.sin(ang) * d); cam.lookAt(p.x * (.6 + .4 * k), 0, p.z * (.6 + .4 * k));
      } else {  // sweep in, then a slow orbit of the whole system
        const ang = .9 + k * 1.6 + t * .03, dist = 175 - k * 105 + 6 * Math.sin(t * .1), h = 95 - k * 75 + 4 * Math.sin(t * .07);
        cam.position.set(Math.cos(ang) * dist, h, Math.sin(ang) * dist); cam.lookAt(0, 2, 0);
      }
    };
  };
  // ---------- sunrise over a riverside temple (panchang)
  WORLDS.dawn = (scene, cam, o) => {
    const sky = skydome(scene, (x, w, h) => { const g = x.createLinearGradient(0, 0, 0, h); [[0, '#120c33'], [.3, '#3a2160'], [.43, '#a8466a'], [.49, '#f08a4b'], [.52, '#ffc66b'], [.6, '#5a2a3a'], [1, '#1a0d18']].forEach(([s, c]) => g.addColorStop(s, c)); x.fillStyle = g; x.fillRect(0, 0, w, h);
      x.filter = 'blur(14px)'; for (let i = 0; i < 70; i++) { const y = h * (.3 + rnd() * .18), tt = (y / h - .3) / .18; x.fillStyle = `rgba(${Math.round(150 + 105 * tt)},${Math.round(80 + 90 * tt)},${Math.round(130 - 10 * tt)},${.3 + rnd() * .4})`; x.beginPath(); x.ellipse(rnd() * w, y, 40 + rnd() * 120, 8 + rnd() * 16, 0, 0, 7); x.fill(); } });
    scene.fog = new THREE.Fog(0x6a3048, 120, 520);
    const sunG = new THREE.Group(); scene.add(sunG); const sun = new THREE.Mesh(new THREE.SphereGeometry(14, 48, 32), new THREE.MeshBasicMaterial({ color: 0xfff0c0, fog: false })); sunG.add(sun);
    [[120, .8], [260, .35]].forEach(([s, a]) => sunG.add(sprite(GLOW, s, a)));
    const L = new THREE.DirectionalLight(0xffb070, 1.6); scene.add(L, new THREE.AmbientLight(0x5a3050, .9));
    // river: a dark reflective plane with a shimmering sun path
    const water = new THREE.Mesh(new THREE.PlaneGeometry(1400, 1400), new THREE.MeshStandardMaterial({ color: 0x3a1a2c, metalness: .6, roughness: .25 })); water.rotation.x = -Math.PI / 2; scene.add(water);
    const shimmer = []; for (let i = 0; i < 90; i++) { const s = sprite(radial([[0, 'rgba(255,220,150,.9)'], [1, 'rgba(255,180,90,0)']]), 1, .6); s.scale.set(6 + rnd() * 20, .6, 1); s.position.set((rnd() - .5) * 18 * (1 + i / 30), .2, -30 - i * 4); scene.add(s); shimmer.push(s); }
    // ghat and temples (lathe shikharas), dark against the sky with a warm rim
    const stone = new THREE.MeshStandardMaterial({ color: 0x2a1420, roughness: .9 });
    const ghat = new THREE.Mesh(new THREE.BoxGeometry(600, 6, 40), stone); ghat.position.set(0, 3, -330); scene.add(ghat);
    const shikhara = (x, z, hgt, wid) => { const g = new THREE.Group(); const prof = []; for (let i = 0; i <= 20; i++) { const u = i / 20; prof.push([wid * (1 - Math.pow(u, 1.6)) * (1 + .06 * Math.sin(u * 40)), u * hgt]); } prof.push([0.01, hgt]);
      g.add(lathe(prof, stone, 12)); const base = new THREE.Mesh(new THREE.BoxGeometry(wid * 2.6, hgt * .3, wid * 2.6), stone); base.position.y = -hgt * .12; g.add(base);
      const kal = lathe([[0.01, 0], [wid * .3, wid * .2], [wid * .15, wid * .5], [0.01, wid * .7]], gold()); kal.position.y = hgt; g.add(kal);
      const pole = new THREE.Mesh(new THREE.CylinderGeometry(.25, .25, hgt * .3), stone); pole.position.y = hgt * 1.15; g.add(pole);
      const flag = new THREE.Mesh(new THREE.PlaneGeometry(wid * .9, wid * .5), new THREE.MeshStandardMaterial({ color: 0xff7a1a, side: THREE.DoubleSide, emissive: 0x401000 })); flag.position.set(wid * .45, hgt * 1.25, 0); g.add(flag);
      g.position.set(x, 6, z); scene.add(g); return flag; };
    const flags = [[-140, -335, 95, 16], [-80, -330, 60, 11], [-20, -345, 40, 8], [95, -335, 110, 18], [170, -330, 62, 11]].map((a) => shikhara(...a));
    const birds = []; for (let i = 0; i < 8; i++) { const b = sprite(tex(64, 32, (x) => { x.strokeStyle = '#1a0c18'; x.lineWidth = 4; x.beginPath(); x.moveTo(4, 8); x.quadraticCurveTo(20, 4, 32, 20); x.quadraticCurveTo(44, 4, 60, 8); x.stroke(); }), 1, 1, false); b.scale.set(6, 3, 1); scene.add(b); birds.push({ b, x: -150 + rnd() * 200, y: 90 + rnd() * 60, z: -250 + rnd() * 80, v: 4 + rnd() * 4 }); }
    const motes = points(600, [300, 120, 300], .8, 0xffd9a0); motes.position.z = -100; scene.add(motes);
    return (t, T) => {
      const u = Math.min(1, t / Math.max(20, T)); sunG.position.set(-20, 18 + 75 * u, -520); L.position.copy(sunG.position);
      shimmer.forEach((s, i) => { s.material.opacity = .25 + .35 * Math.abs(Math.sin(t * 1.5 + i)); s.position.x = (Math.sin(i * 7.1) * (6 + i * .5)) + Math.sin(t + i) * 1.5 - 20 * (i / 90); });
      flags.forEach((f, i) => { f.rotation.y = .25 * Math.sin(t * 2 + i); });
      birds.forEach((b) => { b.b.position.set(b.x + t * b.v, b.y + 2 * Math.sin(t * 1.2 + b.x), b.z); b.b.scale.y = 3 * (.6 + .4 * Math.abs(Math.sin(t * 5 + b.x))); });
      motes.rotation.y = t * .01; sky.rotation.y = .1 + t * .002;
      cam.position.set(Math.sin(t * .05) * 25, 22 + 4 * Math.sin(t * .08), 120 - Math.min(t, 60) * .8); cam.lookAt(0, 55, -330);
    };
  };
  // ---------- diyas on a brass plate with marigold garlands (vrat, festival)
  WORLDS.diya = (scene, cam, o) => {
    scene.background = new THREE.Color(0x160404); scene.fog = new THREE.Fog(0x160404, 40, 160); scene.add(new THREE.AmbientLight(0x502018, .9));
    const plate = lathe([[0.01, 0], [14, 0], [15, .6], [14.2, .9], [0.01, .5]], new THREE.MeshStandardMaterial({ color: 0xc89a3a, metalness: 1, roughness: .25, emissive: 0x201000 }), 64); scene.add(plate);
    const clay = new THREE.MeshStandardMaterial({ color: 0xa0502a, roughness: .8 }); const flames = [];
    const ring2 = [[0, 0], ...[0, 1, 2, 3, 4, 5].map((i) => [Math.cos(i / 6 * Math.PI * 2) * 8.5, Math.sin(i / 6 * Math.PI * 2) * 8.5])];
    ring2.forEach(([x, z], i) => { const s = i ? 1 : 1.35; const d = lathe([[0.01, 0], [1.6 * s, .2 * s], [2.4 * s, .9 * s], [2.2 * s, 1.1 * s], [1.2 * s, .7 * s], [0.01, .6 * s]], clay, 32); d.position.set(x, .8, z); scene.add(d); flames.push(flame(scene, x, .8 + 2 * s, z, s)); });
    // marigold garlands hanging behind
    const orange = new THREE.MeshStandardMaterial({ color: 0xff9a1a, roughness: .9, emissive: 0x401000 }), yellow = new THREE.MeshStandardMaterial({ color: 0xffc42a, roughness: .9, emissive: 0x402800 });
    const ball = new THREE.SphereGeometry(.75, 12, 10);
    for (let gl = 0; gl < 7; gl++) { const x0 = -60 + gl * 20, z = -40 - (gl % 2) * 8; for (let i = 0; i <= 40; i++) { const u = i / 40, m = new THREE.Mesh(ball, (i % 3) ? orange : yellow); m.position.set(x0 + u * 26, 36 - Math.sin(u * Math.PI) * 14, z); scene.add(m); } }
    const bokeh = []; for (let i = 0; i < 60; i++) { const b = sprite(radial([[0, 'rgba(255,190,90,.7)'], [.8, 'rgba(255,150,60,.3)'], [1, 'rgba(255,120,40,0)']]), 3 + rnd() * 6, .5); b.position.set((rnd() - .5) * 140, rnd() * 70, -70 - rnd() * 40); scene.add(b); bokeh.push(b); }
    const embers = points(300, [40, 40, 40], .35, 0xffb050); embers.position.y = 15; scene.add(embers);
    return (t) => { flames.forEach((f) => flick(f, t)); bokeh.forEach((b, i) => { b.material.opacity = .35 + .2 * Math.sin(t * .8 + i); }); embers.position.y = 15 + (t * 2) % 20; embers.rotation.y = t * .05;
      const a = t * .06; cam.position.set(Math.sin(a) * 34, 17 + 2 * Math.sin(t * .2), Math.cos(a) * 34); cam.lookAt(0, 6, 0); };
  };
  // ---------- temple: carved stone arch, a swinging brass bell, lamp and incense (mantra)
  WORLDS.temple = (scene, cam, o) => {
    scene.background = new THREE.Color(0x120a06); scene.fog = new THREE.Fog(0x120a06, 40, 140); scene.add(new THREE.AmbientLight(0x8a6440, 1.1));
    const stoneTex = tex(512, 512, (x, w, h) => { x.fillStyle = '#5a4636'; x.fillRect(0, 0, w, h); x.filter = 'blur(1px)'; for (let i = 0; i < 20000; i++) { const v = Math.round(rnd() * 50); x.fillStyle = `rgba(${40 + v},${30 + v},${22 + v},.3)`; x.fillRect(rnd() * w, rnd() * h, 1 + rnd() * 3, 1 + rnd() * 3); } x.filter = 'none'; x.strokeStyle = 'rgba(20,12,8,.5)'; x.lineWidth = 3; for (let y = 0; y < h; y += 64) { x.beginPath(); x.moveTo(0, y); x.lineTo(w, y); x.stroke(); for (let k = (y / 64) % 2 * 64; k < w; k += 128) { x.beginPath(); x.moveTo(k, y); x.lineTo(k, y + 64); x.stroke(); } } }); stoneTex.wrapS = stoneTex.wrapT = THREE.RepeatWrapping; stoneTex.repeat.set(3, 2);
    const stone = new THREE.MeshStandardMaterial({ map: stoneTex, roughness: .95 });
    const wall = new THREE.Mesh(new THREE.BoxGeometry(120, 90, 4), stone); wall.position.set(0, 30, -30); scene.add(wall);
    [-16, 16].forEach((x) => { const p = new THREE.Mesh(new THREE.CylinderGeometry(2.6, 3, 50, 16), stone); p.position.set(x, 10, -24); scene.add(p); for (let k = 0; k < 4; k++) { const r = new THREE.Mesh(new THREE.TorusGeometry(2.9, .5, 8, 20), stone); r.rotation.x = Math.PI / 2; r.position.set(x, -10 + k * 12, -24); scene.add(r); } });
    const arch = new THREE.Mesh(new THREE.TorusGeometry(16, 2.2, 12, 48, Math.PI), stone); arch.position.set(0, 35, -24); scene.add(arch);
    const brass = new THREE.MeshStandardMaterial({ color: 0xd9a441, metalness: 1, roughness: .22, emissive: 0x1a0e02 });
    const bellG = new THREE.Group(); bellG.position.set(0, 46, -12); scene.add(bellG);
    const chain = new THREE.Mesh(new THREE.CylinderGeometry(.18, .18, 12), brass); chain.position.y = -6; bellG.add(chain);
    const bell = lathe([[0.01, 0], [1.2, -.3], [2.6, -2.5], [3.4, -6], [4.6, -8.2], [4.8, -8.6], [0.01, -8.4]].map(([a, b]) => [a * 1.6, b * 1.6]), brass, 48); bell.position.y = -12; bellG.add(bell);
    const clap = new THREE.Mesh(new THREE.SphereGeometry(1.3, 16, 12), brass); clap.position.y = -26; bellG.add(clap);
    const lampL = new THREE.SpotLight(0xffc080, 5, 160, .7, .5); lampL.position.set(40, 70, 40); lampL.target.position.set(0, 20, -20); scene.add(lampL, lampL.target);
    const lamp = lathe([[0.01, 0], [2, .3], [3, 1.4], [2.6, 1.7], [0.01, 1.2]], brass, 32); lamp.position.set(0, 0, 6); scene.add(lamp); const f = flame(scene, 0, 2.6, 6, 1.1);
    const smoke = []; for (let i = 0; i < 26; i++) { const s = sprite(radial([[0, 'rgba(230,225,215,.35)'], [1, 'rgba(230,225,215,0)']]), 4, .3, false); scene.add(s); smoke.push({ s, ph: i / 26 }); }
    const motes = points(500, [60, 60, 40], .4, 0xffe0b0); motes.position.y = 25; scene.add(motes);
    return (t) => { bellG.rotation.z = .16 * Math.sin(t * 1.4); flick(f, t);
      smoke.forEach((m) => { const u = (m.ph + t * .05) % 1; m.s.position.set(-8 + 3 * Math.sin(u * 9 + m.ph * 6), 2 + u * 50, 2); m.s.scale.set(3 + u * 10, 3 + u * 10, 1); m.s.material.opacity = .28 * (1 - u); });
      motes.rotation.y = t * .02; cam.position.set(6 * Math.sin(t * .07), 26 + 2 * Math.sin(t * .1), 50 - Math.min(t, 40) * .2); cam.lookAt(0, 30, -14); };
  };
  // ---------- brass astrolabe over teal velvet (choghadiya)
  WORLDS.brass = (scene, cam, o) => {
    scene.background = new THREE.Color(0x031a1a); scene.fog = new THREE.Fog(0x031a1a, 60, 200); scene.add(new THREE.AmbientLight(0x3a6a64, .7));
    const L = new THREE.DirectionalLight(0xffe0b0, 1.8); L.position.set(30, 60, 50); scene.add(L); const L2 = new THREE.PointLight(0x4fd1b5, 1.2, 200); L2.position.set(-50, -20, 40); scene.add(L2);
    const br = new THREE.MeshStandardMaterial({ color: 0xd9a441, metalness: 1, roughness: .25, emissive: 0x140a02 });
    const rings = [[30, 1.2], [24, .9], [18, .7], [12, .6]].map(([r, w], i) => { const g = new THREE.Group(); g.add(new THREE.Mesh(new THREE.TorusGeometry(r, w, 16, 160), br));
      for (let k = 0; k < (i === 0 ? 72 : 24); k++) { const a = k / (i === 0 ? 72 : 24) * Math.PI * 2, tk = new THREE.Mesh(new THREE.BoxGeometry(.25, k % 6 ? 1.4 : 3, .4), br); tk.position.set(Math.cos(a) * (r - 2.2), Math.sin(a) * (r - 2.2), 0); tk.rotation.z = a + Math.PI / 2; g.add(tk); }
      scene.add(g); return g; });
    ['अमृत', 'शुभ', 'लाभ', 'चर', 'रोग', 'काल', 'उद्वेग', 'शुभ'].forEach((n, i) => { const a = i / 8 * Math.PI * 2 + Math.PI / 8, lb = label(n, '#ffe3a0', 62); lb.scale.set(8, 2.8, 1); lb.position.set(Math.cos(a) * 21, Math.sin(a) * 21, 2); rings[1].add(lb); });
    const hand = new THREE.Mesh(new THREE.BoxGeometry(.8, 26, .6), br); hand.geometry.translate(0, 11, 0); scene.add(hand);
    const hub = new THREE.Mesh(new THREE.SphereGeometry(2.4, 24, 16), br); scene.add(hub);
    const glints = points(400, [120, 160, 60], .6, 0xffe0a0); scene.add(glints);
    return (t) => { rings.forEach((g, i) => { g.rotation.z = (i % 2 ? -1 : 1) * t * (.04 + i * .02); g.rotation.x = .25 * Math.sin(t * .1 + i); }); hand.rotation.z = -t * .25; glints.rotation.y = t * .02;
      cam.position.set(18 * Math.sin(t * .06), 6 * Math.sin(t * .09), 128); cam.lookAt(0, 0, 0); };
  };
  // ---------- gold sacred geometry in deep blue (numerology)
  WORLDS.geometry = (scene, cam, o) => {
    scene.background = new THREE.Color(0x060b24); scene.fog = new THREE.FogExp2(0x060b24, .008); starfield(scene, 2500);
    const gm = new THREE.MeshStandardMaterial({ color: 0xffd27a, metalness: 1, roughness: .2, emissive: 0x3a2a08 }); scene.add(new THREE.AmbientLight(0x5060a0, .8)); const L = new THREE.PointLight(0xffe6b0, 2, 300); L.position.set(20, 30, 60); scene.add(L);
    const flower = new THREE.Group(); scene.add(flower); const r = 9; const centers = [[0, 0]]; for (let ring = 1; ring <= 2; ring++) for (let i = 0; i < 6 * ring; i++) { const a = i / (6 * ring) * Math.PI * 2; centers.push([Math.cos(a) * r * ring, Math.sin(a) * r * ring]); }
    centers.forEach(([x, y]) => { const m = new THREE.Mesh(new THREE.TorusGeometry(r, .22, 8, 96), gm); m.position.set(x, y, 0); flower.add(m); }); flower.add(new THREE.Mesh(new THREE.TorusGeometry(r * 3, .5, 12, 160), gm));
    const knot = new THREE.Mesh(new THREE.TorusKnotGeometry(6, 1.3, 220, 24, 2, 3), gm); knot.position.z = 14; scene.add(knot);
    const digit = sprite(tex(512, 512, (x, w) => { x.font = '700 420px Martel, serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = 'rgba(255,215,140,.85)'; x.shadowColor = '#ffb040'; x.shadowBlur = 40; x.fillText(String(o.digit || ''), w / 2, w / 2 + 30); }), 40, .55, true); digit.position.z = -20; scene.add(digit);
    const sparks = points(900, [160, 200, 120], .6, 0xffd890); scene.add(sparks);
    return (t) => { flower.rotation.z = t * .05; flower.rotation.x = .3 * Math.sin(t * .08); knot.rotation.set(t * .2, t * .3, 0); sparks.rotation.y = t * .015; digit.material.opacity = .45 + .15 * Math.sin(t * .7);
      cam.position.set(14 * Math.sin(t * .05), 8 * Math.sin(t * .07), 86); cam.lookAt(0, 0, 0); };
  };
  // ---------- warm study: parchment, a golden armillary sphere and an inked kundli (learn, faq)
  WORLDS.parchment = (scene, cam, o) => {
    scene.background = new THREE.Color(0xe9d6ae); scene.fog = new THREE.Fog(0xe9d6ae, 80, 220); scene.add(new THREE.AmbientLight(0xfff0d8, 1.1));
    const L = new THREE.DirectionalLight(0xffe2b0, 1.4); L.position.set(-40, 80, 60); scene.add(L);
    const paperTex = tex(1024, 1024, (x, w, h) => { x.fillStyle = '#f0dfb8'; x.fillRect(0, 0, w, h); for (let i = 0; i < 300; i++) { x.fillStyle = `rgba(150,100,50,${rnd() * .06})`; x.beginPath(); x.arc(rnd() * w, rnd() * h, 20 + rnd() * 120, 0, 7); x.fill(); }
      x.strokeStyle = 'rgba(90,45,15,.55)'; x.lineWidth = 8; const s = 300, c = w / 2; x.strokeRect(c - s, c - s, 2 * s, 2 * s); x.beginPath(); x.moveTo(c - s, c - s); x.lineTo(c + s, c + s); x.moveTo(c + s, c - s); x.lineTo(c - s, c + s); x.moveTo(c, c - s); x.lineTo(c + s, c); x.lineTo(c, c + s); x.lineTo(c - s, c); x.closePath(); x.stroke();
      x.font = '600 50px Martel'; x.fillStyle = 'rgba(90,45,15,.6)'; x.textAlign = 'center'; ['१', '२', '३', '४', '५', '६', '७', '८', '९', '१०', '११', '१२'].forEach((tt, i) => { const p = [[0, -.5], [-.5, -.78], [-.78, -.5], [-.5, 0], [-.78, .5], [-.5, .78], [0, .5], [.5, .78], [.78, .5], [.5, 0], [.78, -.5], [.5, -.78]][i]; x.fillText(tt, c + p[0] * s, c + p[1] * s + 18); }); });
    const desk = new THREE.Mesh(new THREE.PlaneGeometry(160, 160), new THREE.MeshStandardMaterial({ map: paperTex, roughness: 1 })); desk.rotation.x = -Math.PI / 2; scene.add(desk);
    const gm = new THREE.MeshStandardMaterial({ color: 0xc8902e, metalness: 1, roughness: .3 });
    const arm = new THREE.Group(); arm.position.y = 24; scene.add(arm);
    [0, 1, 2].forEach((i) => { const m = new THREE.Mesh(new THREE.TorusGeometry(13 - i * .2, .35, 12, 128), gm); m.rotation.set(i === 1 ? Math.PI / 2 : 0, i === 2 ? Math.PI / 2 : 0, 0); arm.add(m); });
    const ecl = new THREE.Mesh(new THREE.TorusGeometry(12.4, 1, 8, 128), new THREE.MeshStandardMaterial({ color: 0x9c3d10, metalness: .4, roughness: .5 })); ecl.rotation.x = Math.PI / 2 - .41; arm.add(ecl);
    const core = new THREE.Mesh(new THREE.SphereGeometry(2.6, 32, 24), new THREE.MeshStandardMaterial({ color: 0x1f5f7a, roughness: .5 })); arm.add(core);
    const stand = lathe([[0.01, 0], [7, 0], [6, 1.5], [1.2, 3], [1, 11], [0.01, 11]], gm, 32); scene.add(stand);
    const dust = points(300, [80, 60, 80], .5, 0xffffff, DOT, .35); dust.material.blending = THREE.NormalBlending; dust.position.y = 30; scene.add(dust);
    return (t) => { arm.rotation.y = t * .15; ecl.rotation.z = t * .1; dust.rotation.y = t * .01; cam.position.set(54 * Math.sin(t * .04 + .4), 46 + 3 * Math.sin(t * .1), 54 * Math.cos(t * .04 + .4)); cam.lookAt(0, 16, 0); };
  };
  // ---------- morning garden: tulsi in a clay pot, falling leaves, sun rays (remedy)
  WORLDS.garden = (scene, cam, o) => {
    const sky = skydome(scene, (x, w, h) => { const g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#bfe0ff'); g.addColorStop(.45, '#fff2c8'); g.addColorStop(.55, '#a8d08a'); g.addColorStop(1, '#2e5a2a'); x.fillStyle = g; x.fillRect(0, 0, w, h); });
    scene.fog = new THREE.Fog(0xe8f0c8, 60, 260); scene.add(new THREE.HemisphereLight(0xfff6d8, 0x3a6a2a, 1.1)); const L = new THREE.DirectionalLight(0xfff0c0, 1.3); L.position.set(60, 90, 30); scene.add(L);
    const ground = new THREE.Mesh(new THREE.CircleGeometry(300, 64), new THREE.MeshStandardMaterial({ color: 0x5f9a45, roughness: 1 })); ground.rotation.x = -Math.PI / 2; scene.add(ground);
    const pot = lathe([[0.01, 0], [6, 0], [8, 6], [7.4, 12], [8.6, 13], [8.2, 14], [0.01, 13.5]], new THREE.MeshStandardMaterial({ color: 0x9a3e12, roughness: .8, envMapIntensity: .25 }), 48); scene.add(pot);
    const leafTex = tex(128, 128, (x, w) => { x.translate(w / 2, w / 2); x.fillStyle = '#4e9a3a'; x.beginPath(); x.moveTo(0, -56); x.bezierCurveTo(40, -30, 40, 30, 0, 56); x.bezierCurveTo(-40, 30, -40, -30, 0, -56); x.fill(); x.strokeStyle = 'rgba(230,255,200,.6)'; x.lineWidth = 3; x.beginPath(); x.moveTo(0, -50); x.lineTo(0, 50); x.stroke(); });
    const plant = new THREE.Group(); plant.position.y = 14; scene.add(plant);
    for (let i = 0; i < 260; i++) { const s = sprite(leafTex, 1.6 + rnd() * 1.4, 1, false); const y = rnd() * 18, a = rnd() * Math.PI * 2, r = Math.sqrt(rnd()) * 9 * Math.sin(Math.PI * Math.min(1, (y + 2) / 21)); s.position.set(Math.cos(a) * r, y, Math.sin(a) * r); s.material.rotation = rnd() * 6; plant.add(s); }
    const stem = new THREE.Mesh(new THREE.CylinderGeometry(.5, .7, 12), new THREE.MeshStandardMaterial({ color: 0x4a3018 })); stem.position.y = 6; plant.add(stem);
    const falling = []; for (let i = 0; i < 40; i++) { const s = sprite(leafTex, 2.4, 1, false); scene.add(s); falling.push({ s, x: (rnd() - .5) * 80, z: (rnd() - .5) * 60, ph: rnd(), v: .03 + rnd() * .03 }); }
    const rays = []; for (let i = 0; i < 5; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(10, 260), new THREE.MeshBasicMaterial({ color: 0xfff6c0, transparent: true, opacity: .08, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide })); m.position.set(30 + i * 12, 70, -40); m.rotation.z = .5; scene.add(m); rays.push(m); }
    const bok = points(200, [200, 80, 120], 2.4, 0xfff6c0, DOT, .35); bok.position.set(0, 50, -80); scene.add(bok);
    return (t) => { plant.rotation.y = t * .05; falling.forEach((f) => { const u = (f.ph + t * f.v) % 1; f.s.position.set(f.x + 6 * Math.sin(u * 12 + f.ph * 9), 60 - u * 60, f.z); f.s.material.rotation = u * 8; });
      rays.forEach((r, i) => { r.material.opacity = .05 + .04 * Math.sin(t * .6 + i); }); cam.position.set(46 * Math.sin(t * .05 + .5), 24 + 2 * Math.sin(t * .1), 46 * Math.cos(t * .05 + .5)); cam.lookAt(0, 18, 0); };
  };

  let draw = null; const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(50, W / H, .1, 3000);
  const ENV = { cosmos: ['#1a1040', '#ffcf80', '#3a2a70'], dawn: ['#3a2160', '#ffb870', '#2a1420'], diya: ['#3a0c08', '#ffc070', '#200404'], temple: ['#2a1a10', '#ffd090', '#100805'],
    brass: ['#0a3a38', '#ffe0a0', '#031a1a'], geometry: ['#0a1440', '#ffe0a0', '#060b24'], parchment: ['#fff4dc', '#ffffff', '#c8a878'], garden: ['#bfe0ff', '#fff6d0', '#4a7a3a'] };
  window.setup = (theme, o = {}) => { seed = (o.seed || 7) % 2147483646 + 1; draw = (WORLDS[theme] || WORLDS.cosmos)(scene, cam, o);
    const [top, mid, bot] = ENV[theme] || ENV.cosmos;   // a soft studio-like surrounding, so gold and brass shine
    const env = tex(512, 256, (x, w, h) => { const g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, top); g.addColorStop(.45, mid); g.addColorStop(.55, mid); g.addColorStop(1, bot); x.fillStyle = g; x.fillRect(0, 0, w, h);
      x.filter = 'blur(12px)'; for (let i = 0; i < 6; i++) { x.fillStyle = 'rgba(255,255,255,.55)'; x.beginPath(); x.ellipse(w * (i / 6 + .08), h * .35, 26, 14, 0, 0, 7); x.fill(); } });
    env.mapping = THREE.EquirectangularReflectionMapping; const pm = new THREE.PMREMGenerator(R); scene.environment = pm.fromEquirectangular(env).texture;
    window.__ready = 1; };
  window.renderAt = (t, T) => { draw(t, T); R.render(scene, cam); };
})();
