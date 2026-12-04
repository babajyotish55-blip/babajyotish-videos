/* Baba Jyotish engine part 2: divisional charts, Bhav Chalit, Ashtakavarga, KP (Placidus, sub-lords, horary),
   Varshphal, Lal Kitab, Gochar, muhurat finder, transits/stations, eclipses, hora, Chinese zodiac. */
(function (root) {
  'use strict';
  const A = root.Astro;
  const D2R = Math.PI / 180, R2D = 180 / Math.PI;
  const norm = (x) => ((x % 360) + 360) % 360;
  const sind = (x) => Math.sin(x * D2R), cosd = (x) => Math.cos(x * D2R), tand = (x) => Math.tan(x * D2R);
  const atan2d = (y, x) => Math.atan2(y, x) * R2D;
  const SL = A.SIGN_LORD, ORDER = A.DASHA_ORDER, YRS = A.DASHA_YEARS;

  /* ---------- divisional charts (Parashari) ---------- */
  const VARGAS = [
    ['D1', 'Rashi', 'Body, overall life'], ['D2', 'Hora', 'Wealth'], ['D3', 'Drekkana', 'Siblings, courage'], ['D4', 'Chaturthamsa', 'Property, fortune'],
    ['D7', 'Saptamsa', 'Children'], ['D9', 'Navamsa', 'Spouse, dharma'], ['D10', 'Dasamsa', 'Career'], ['D12', 'Dwadasamsa', 'Parents'],
    ['D16', 'Shodasamsa', 'Vehicles, comforts'], ['D20', 'Vimsamsa', 'Spiritual practice'], ['D24', 'Chaturvimsamsa', 'Education'], ['D27', 'Saptavimsamsa', 'Strength'],
    ['D30', 'Trimsamsa', 'Misfortunes'], ['D40', 'Khavedamsa', 'Maternal legacy'], ['D45', 'Akshavedamsa', 'Paternal legacy'], ['D60', 'Shashtiamsa', 'Past karma']
  ];
  function varga(lon, n) {
    lon = norm(lon); const s = Math.floor(lon / 30), d = lon - s * 30, odd = s % 2 === 0, q = s % 3; // q: 0 movable, 1 fixed, 2 dual
    const P = (w) => Math.floor(d / w);
    switch (n) {
      case 1: return s;
      case 2: return odd ? (d < 15 ? 4 : 3) : (d < 15 ? 3 : 4);
      case 3: return (s + 4 * P(10)) % 12;
      case 4: return (s + 3 * P(7.5)) % 12;
      case 7: return (s + (odd ? 0 : 6) + P(30 / 7)) % 12;
      case 9: return Math.floor(lon / (10 / 3)) % 12;
      case 10: return (s + (odd ? 0 : 8) + P(3)) % 12;
      case 12: return (s + P(2.5)) % 12;
      case 16: return ([0, 4, 8][q] + P(1.875)) % 12;
      case 20: return ([0, 8, 4][q] + P(1.5)) % 12;
      case 24: return ((odd ? 4 : 3) + P(1.25)) % 12;
      case 27: return Math.floor(lon * 27 / 30) % 12;
      case 30: if (odd) return d < 5 ? 0 : d < 10 ? 10 : d < 18 ? 8 : d < 25 ? 2 : 6; return d < 5 ? 1 : d < 12 ? 5 : d < 20 ? 11 : d < 25 ? 9 : 7;
      case 40: return ((odd ? 0 : 6) + P(0.75)) % 12;
      case 45: return ([0, 4, 8][q] + P(2 / 3)) % 12;
      case 60: return (s + P(0.5)) % 12;
    }
    return s;
  }

  /* ---------- Bhav Chalit (equal bhavas centred on the Lagna degree) ---------- */
  function chalit(k) {
    const a = k.asc.lon;
    return k.planets.map((p) => ({ name: p.name, abbr: p.abbr, rashiHouse: p.house, bhava: Math.floor(norm(p.lon - a + 15) / 30) + 1 }));
  }

  /* ---------- Ashtakavarga ---------- */
  const AV = { // contributor order: Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, Lagna
    Sun: [[1, 2, 4, 7, 8, 9, 10, 11], [3, 6, 10, 11], [1, 2, 4, 7, 8, 9, 10, 11], [3, 5, 6, 9, 10, 11, 12], [5, 6, 9, 11], [6, 7, 12], [1, 2, 4, 7, 8, 9, 10, 11], [3, 4, 6, 10, 11, 12]],
    Moon: [[3, 6, 7, 8, 10, 11], [1, 3, 6, 7, 10, 11], [2, 3, 5, 6, 9, 10, 11], [1, 3, 4, 5, 7, 8, 10, 11], [1, 4, 7, 8, 10, 11, 12], [3, 4, 5, 7, 9, 10, 11], [3, 5, 6, 11], [3, 6, 10, 11]],
    Mars: [[3, 5, 6, 10, 11], [3, 6, 11], [1, 2, 4, 7, 8, 10, 11], [3, 5, 6, 11], [6, 10, 11, 12], [6, 8, 11, 12], [1, 4, 7, 8, 9, 10, 11], [1, 3, 6, 10, 11]],
    Mercury: [[5, 6, 9, 11, 12], [2, 4, 6, 8, 10, 11], [1, 2, 4, 7, 8, 9, 10, 11], [1, 3, 5, 6, 9, 10, 11, 12], [6, 8, 11, 12], [1, 2, 3, 4, 5, 8, 9, 11], [1, 2, 4, 7, 8, 9, 10, 11], [1, 2, 4, 6, 8, 10, 11]],
    Jupiter: [[1, 2, 3, 4, 7, 8, 9, 10, 11], [2, 5, 7, 9, 11], [1, 2, 4, 7, 8, 10, 11], [1, 2, 4, 5, 6, 9, 10, 11], [1, 2, 3, 4, 7, 8, 10, 11], [2, 5, 6, 9, 10, 11], [3, 5, 6, 12], [1, 2, 4, 5, 6, 7, 9, 10, 11]],
    Venus: [[8, 11, 12], [1, 2, 3, 4, 5, 8, 9, 11, 12], [3, 5, 6, 9, 11, 12], [3, 5, 6, 9, 11], [5, 8, 9, 10, 11], [1, 2, 3, 4, 5, 8, 9, 10, 11], [3, 4, 5, 8, 9, 10, 11], [1, 2, 3, 4, 5, 8, 9, 11]],
    Saturn: [[1, 2, 4, 7, 8, 10, 11], [3, 6, 11], [3, 5, 6, 10, 11, 12], [6, 8, 9, 10, 11, 12], [5, 6, 11, 12], [6, 11, 12], [3, 5, 6, 11], [1, 3, 4, 6, 10, 11]]
  };
  const AV_PL = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn'];
  function ashtakavarga(k) {
    const refSigns = AV_PL.map((p) => k.planets.find((x) => x.name === p).sign).concat([k.lagnaSign]);
    const bav = {}, sav = new Array(12).fill(0);
    AV_PL.forEach((p) => {
      const row = new Array(12).fill(0);
      AV[p].forEach((houses, ci) => houses.forEach((h) => { row[(refSigns[ci] + h - 1) % 12]++; }));
      bav[p] = row; row.forEach((v, i) => { sav[i] += v; });
    });
    return { bav, sav, total: sav.reduce((a, b) => a + b, 0) };
  }

  /* ---------- KP: Placidus cusps, star & sub lords ---------- */
  function placidus(jd, lat, lon, ayan) {
    const ramc = norm(A.gmst(jd) + lon), eps = A.obliquity(jd);
    const lamOf = (ra) => norm(atan2d(sind(ra), cosd(ra) * cosd(eps)));
    const asc = A.ascendantTropical(jd, lat, lon), mc = lamOf(ramc);
    const cusp = (k, above) => {
      let lam = lamOf(ramc + (above ? 30 * k : 180 - 30 * k));
      for (let i = 0; i < 50; i++) {
        const dec = Math.asin(sind(eps) * sind(lam)) * R2D;
        let x = tand(lat) * tand(dec); x = Math.max(-1, Math.min(1, x));
        const ad = Math.asin(x) * R2D;
        const ra = above ? ramc + k / 3 * (90 + ad) : ramc + 180 - k / 3 * (90 - ad);
        const nl = lamOf(ra); if (Math.abs(nl - lam) < 1e-7) { lam = nl; break; } lam = nl;
      }
      return lam;
    };
    const c = new Array(13);
    c[1] = asc; c[10] = mc; c[11] = cusp(1, true); c[12] = cusp(2, true); c[3] = cusp(1, false); c[2] = cusp(2, false);
    c[4] = norm(mc + 180); c[7] = norm(asc + 180); c[5] = norm(c[11] + 180); c[6] = norm(c[12] + 180); c[8] = norm(c[2] + 180); c[9] = norm(c[3] + 180);
    return c.slice(1).map((x) => norm(x - ayan));
  }
  function kpLords(lon) {
    lon = norm(lon); const span = 360 / 27, n = Math.floor(lon / span), start = ORDER.indexOf(ORDER[n % 9]);
    let pos = lon - n * span, sub = null, subsub = null;
    for (let i = 0; i < 9; i++) {
      const L = ORDER[(start + i) % 9], w = span * YRS[L] / 120;
      if (pos < w || i === 8) {
        sub = L;
        let p2 = pos; const s2 = ORDER.indexOf(L);
        for (let j = 0; j < 9; j++) { const L2 = ORDER[(s2 + j) % 9], w2 = w * YRS[L2] / 120; if (p2 < w2 || j === 8) { subsub = L2; break; } p2 -= w2; }
        break;
      }
      pos -= w;
    }
    return { sign: SL[Math.floor(lon / 30)], star: ORDER[n % 9], sub, subsub };
  }
  function kpChart(inp) {
    const jd = A.jdFromLocal(inp.y, inp.m, inp.d, inp.hh, inp.mm, inp.tz), ay = A.ayanamsaOf(jd, 'kp');
    const cusps = placidus(jd, inp.lat, inp.lon, ay), sid = A.sidereal(jd, 'kp');
    const houseOf = (lon) => { for (let h = 0; h < 12; h++) { const a = cusps[h], b = cusps[(h + 1) % 12]; const span = norm(b - a); if (norm(lon - a) < span) return h + 1; } return 1; };
    const planets = A.PLANETS.map((p) => ({ name: p, lon: sid[p], house: houseOf(sid[p]), ...kpLords(sid[p]) }));
    // significators (simplified 4-level): occupants of house, planets in star of occupants, owner, planets in star of owner
    const sig = [];
    for (let h = 1; h <= 12; h++) {
      const occ = planets.filter((p) => p.house === h).map((p) => p.name), owner = SL[Math.floor(cusps[h - 1] / 30)];
      const set = new Set();
      planets.filter((p) => occ.includes(p.star)).forEach((p) => set.add(p.name)); occ.forEach((x) => set.add(x));
      planets.filter((p) => p.star === owner).forEach((p) => set.add(p.name)); set.add(owner);
      sig.push({ house: h, list: [...set] });
    }
    return { jd, ayanamsa: ay, cusps: cusps.map((c, i) => ({ house: i + 1, lon: c, ...kpLords(c) })), planets, significators: sig };
  }
  function rulingPlanets(jd, lat, lon) {
    const ay = A.ayanamsaOf(jd, 'kp'), asc = norm(A.ascendantTropical(jd, lat, lon) - ay), moon = A.sidereal(jd, 'kp').Moon;
    const wd = new Date((jd - 2440587.5) * 86400000).getUTCDay();
    const DAYL = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn'];
    const la = kpLords(asc), mo = kpLords(moon);
    return { 'Day lord': DAYL[wd], 'Lagna sign lord': la.sign, 'Lagna star lord': la.star, 'Lagna sub lord': la.sub, 'Moon sign lord': mo.sign, 'Moon star lord': mo.star, 'Moon sub lord': mo.sub };
  }
  let HORARY = null;
  function horaryTable() {
    if (HORARY) return HORARY;
    const out = [], span = 360 / 27;
    for (let n = 0; n < 27; n++) {
      let a = n * span; const st = ORDER.indexOf(ORDER[n % 9]);
      for (let i = 0; i < 9; i++) {
        const L = ORDER[(st + i) % 9], b = a + span * YRS[L] / 120;
        const cut = Math.ceil((a + 1e-9) / 30) * 30;
        if (cut < b - 1e-9) { out.push({ start: a, end: cut, star: ORDER[n % 9], sub: L }); out.push({ start: cut, end: b, star: ORDER[n % 9], sub: L }); }
        else out.push({ start: a, end: b, star: ORDER[n % 9], sub: L });
        a = b;
      }
    }
    HORARY = out; return out;
  }
  function horaryChart(num, jd, lat, lon) {
    const seg = horaryTable()[num - 1], target = seg.start + 0.0001, ay = A.ayanamsaOf(jd, 'kp');
    // find a JD near jd where the sidereal ascendant equals target (scan one sidereal day)
    const f = (t) => norm(norm(A.ascendantTropical(t, lat, lon) - ay) - target + 180) - 180;
    let best = jd, step = 1 / 288, prev = f(jd);
    for (let t = jd + step; t < jd + 1.01; t += step) { const v = f(t); if (prev < 0 && v >= 0 && Math.abs(v - prev) < 90) { let a = t - step, b = t; for (let i = 0; i < 40; i++) { const m = (a + b) / 2; if (f(m) < 0) a = m; else b = m; } best = (a + b) / 2; break; } prev = v; }
    const cusps = placidus(best, lat, lon, ay), sid = A.sidereal(jd, 'kp');
    const houseOf = (l) => { for (let h = 0; h < 12; h++) { const a = cusps[h], b = cusps[(h + 1) % 12]; if (norm(l - a) < norm(b - a)) return h + 1; } return 1; };
    return { seg, cusps: cusps.map((c, i) => ({ house: i + 1, lon: c, ...kpLords(c) })), planets: A.PLANETS.map((p) => ({ name: p, lon: sid[p], house: houseOf(sid[p]), ...kpLords(sid[p]) })) };
  }

  /* ---------- Varshphal (Tajik solar return) ---------- */
  const MUDDA = { Sun: 18, Moon: 30, Mars: 21, Rahu: 54, Jupiter: 48, Saturn: 57, Mercury: 51, Ketu: 21, Venus: 60 };
  const MUDDA_ORDER = ['Sun', 'Moon', 'Mars', 'Rahu', 'Jupiter', 'Saturn', 'Mercury', 'Ketu', 'Venus'];
  function varshphal(inp, year) {
    const jd0 = A.jdFromLocal(inp.y, inp.m, inp.d, inp.hh, inp.mm, inp.tz), natSun = A.sidereal(jd0).Sun;
    let jd = A.julianDay(year, inp.m, Math.min(inp.d, 28), 12 - inp.tz);
    for (let i = 0; i < 20; i++) { let df = norm(natSun - A.sidereal(jd).Sun + 180) - 180; jd += df / 0.98565; if (Math.abs(df) < 1e-6) break; }
    const L = A.jdToLocal(jd, inp.tz);
    const chart = A.kundli({ ...inp, y: L.y, m: L.m, d: L.d, hh: L.h, mm: L.mi + L.s / 60 });
    const natal = A.kundli(inp), age = year - inp.y;
    const muntha = (natal.lagnaSign + age) % 12;
    const nakNo = natal.nakshatra.index + 1, rem = ((nakNo + age - 2) % 9 + 9) % 9;
    const startLord = MUDDA_ORDER[(rem + 8) % 9];
    const periods = []; let t = jd, si = MUDDA_ORDER.indexOf(startLord);
    for (let i = 0; i < 9; i++) { const lord = MUDDA_ORDER[(si + i) % 9], dur = MUDDA[lord] * 365.2425 / 360; periods.push({ lord, start: t, end: t + dur }); t += dur; }
    return { jd, chart, age, muntha, munthaLord: SL[muntha], munthaHouse: ((muntha - chart.lagnaSign + 12) % 12) + 1, mudda: periods };
  }

  /* ---------- Gochar from Moon ---------- */
  const GOOD_FROM_MOON = { Sun: [3, 6, 10, 11], Moon: [1, 3, 6, 7, 10, 11], Mars: [3, 6, 11], Mercury: [2, 4, 6, 8, 10, 11], Jupiter: [2, 5, 7, 9, 11], Venus: [1, 2, 3, 4, 5, 8, 9, 11, 12], Saturn: [3, 6, 11], Rahu: [3, 6, 11], Ketu: [3, 6, 11] };
  function gochar(moonSign, jd) {
    const tr = A.transits(jd);
    return A.PLANETS.map((p) => { const h = ((tr[p].sign - moonSign + 12) % 12) + 1; return { name: p, sign: tr[p].sign, house: h, good: GOOD_FROM_MOON[p].includes(h), retro: tr[p].retro }; });
  }

  /* ---------- daily scan helpers ---------- */
  function dayInfo(y, m, d, place) {
    const mid = A.jdFromLocal(y, m, d, 0, 0, place.tz);
    const sr = A.riseSet(mid, 'Sun', place.lat, place.lon, true) || mid + 0.25;
    const ss = A.riseSet(sr, 'Sun', place.lat, place.lon, false) || sr + 0.5;
    const nsr = A.riseSet(sr + 0.5, 'Sun', place.lat, place.lon, true) || sr + 1;
    return { mid, sr, ss, nsr, wd: A.jdToLocal(sr, place.tz).wd };
  }

  /* ---------- Muhurat finder ---------- */
  const NK = (names) => names.map((n) => A.NAKSHATRAS.indexOf(n));
  const MUHURAT = {
    marriage: { name: 'Vivah (marriage)', nak: NK(['Rohini', 'Mrigashira', 'Magha', 'Uttara Phalguni', 'Hasta', 'Swati', 'Anuradha', 'Mula', 'Uttara Ashadha', 'Uttara Bhadrapada', 'Revati']), wd: [1, 3, 4, 5], night: true, chaturmas: true, kharmas: true, combust: true },
    griha: { name: 'Griha Pravesh (house warming)', nak: NK(['Rohini', 'Mrigashira', 'Uttara Phalguni', 'Chitra', 'Anuradha', 'Uttara Ashadha', 'Dhanishta', 'Shatabhisha', 'Uttara Bhadrapada', 'Revati']), wd: [1, 3, 4, 5, 6], chaturmas: true, kharmas: true },
    vehicle: { name: 'Vehicle purchase', nak: NK(['Ashwini', 'Mrigashira', 'Punarvasu', 'Pushya', 'Hasta', 'Chitra', 'Swati', 'Anuradha', 'Shravana', 'Dhanishta', 'Shatabhisha', 'Revati']), wd: [0, 1, 3, 4, 5] },
    property: { name: 'Property purchase', nak: NK(['Mrigashira', 'Punarvasu', 'Magha', 'Vishakha', 'Anuradha', 'Mula', 'Purva Phalguni', 'Purva Ashadha', 'Purva Bhadrapada', 'Revati']), wd: [4, 5, 1] },
    naamkaran: { name: 'Naamkaran (naming ceremony)', nak: NK(['Ashwini', 'Rohini', 'Mrigashira', 'Punarvasu', 'Pushya', 'Uttara Phalguni', 'Uttara Ashadha', 'Uttara Bhadrapada', 'Hasta', 'Chitra', 'Swati', 'Anuradha', 'Shravana', 'Dhanishta', 'Shatabhisha', 'Revati']), wd: [1, 3, 4, 5] },
    mundan: { name: 'Mundan (first haircut)', nak: NK(['Ashwini', 'Mrigashira', 'Punarvasu', 'Pushya', 'Hasta', 'Chitra', 'Swati', 'Jyeshtha', 'Shravana', 'Dhanishta', 'Shatabhisha', 'Revati']), wd: [1, 3, 4, 5], chaturmas: true },
    business: { name: 'Starting a business', nak: NK(['Ashwini', 'Rohini', 'Mrigashira', 'Pushya', 'Uttara Phalguni', 'Uttara Ashadha', 'Uttara Bhadrapada', 'Hasta', 'Chitra', 'Anuradha', 'Revati']), wd: [3, 4, 5] },
    annaprashan: { name: 'Annaprashan (first rice)', nak: NK(['Ashwini', 'Rohini', 'Mrigashira', 'Punarvasu', 'Pushya', 'Uttara Phalguni', 'Uttara Ashadha', 'Uttara Bhadrapada', 'Hasta', 'Chitra', 'Swati', 'Anuradha', 'Shravana', 'Dhanishta', 'Shatabhisha', 'Revati']), wd: [1, 3, 4, 5] }
  };
  const BAD_TITHI = [3, 8, 13, 29, 18, 23, 28]; // Rikta (4, 9, 14 both pakshas) and Amavasya, 0-based
  function muhuratMonth(type, year, month, place) {
    const R = MUHURAT[type], out = [];
    const days = new Date(Date.UTC(year, month, 0)).getUTCDate();
    for (let d = 1; d <= days; d++) {
      const di = dayInfo(year, month, d, place);
      if (!R.wd.includes(di.wd)) continue;
      const sid = A.sidereal(di.sr), sunSign = A.signOf(sid.Sun);
      if (R.kharmas && (sunSign === 8 || sunSign === 11)) continue;
      if (R.chaturmas) { const lm = lunarIdx(di.sr), t = A.tithiAt(di.sr); if (inChaturmas(lm, t)) continue; }
      if (R.combust) { const c = (p, orb) => { let x = Math.abs(sid[p] - sid.Sun); if (x > 180) x = 360 - x; return x < orb; }; if (c('Jupiter', 11) || c('Venus', 9)) continue; }
      const endT = R.night ? di.nsr : di.ss, step = 1 / 96;
      let win = null; const wins = [];
      for (let t = di.sr; t <= endT; t += step) {
        const ok = R.nak.includes(A.nakOf(A.sidereal(t).Moon).index) && !BAD_TITHI.includes(A.tithiAt(t));
        if (ok && !win) win = { start: t }; if (!ok && win) { win.end = t; wins.push(win); win = null; }
      }
      if (win) { win.end = endT; wins.push(win); }
      const longW = wins.filter((w) => w.end - w.start >= 1 / 24);
      if (longW.length) out.push({ y: year, m: month, d, windows: longW, nak: A.NAKSHATRAS[A.nakOf(A.sidereal(longW[0].start).Moon).index], tithi: (() => { const tn = A.tithiName(A.tithiAt(longW[0].start)); return tn.paksha + ' ' + tn.name; })() });
    }
    return out;
  }
  function lunarIdx(jd) { const nm = A.newMoonBefore(jd); return (A.signOf(A.sidereal(nm).Sun) + 1) % 12; }
  function inChaturmas(monthIdx, t) { // Ashadha Shukla Ekadashi (3,10) to Kartika Shukla Ekadashi (7,10)
    const v = monthIdx * 30 + t; return v >= 3 * 30 + 10 && v < 7 * 30 + 10;
  }

  /* ---------- transits, stations, eclipses, moon phases ---------- */
  function yearTransits(year) {
    const start = A.julianDay(year, 1, 1, 0), end = A.julianDay(year + 1, 1, 1, 0), events = [];
    ['Sun', 'Mercury', 'Venus', 'Mars', 'Jupiter', 'Saturn', 'Rahu'].forEach((p) => {
      const step = p === 'Mercury' || p === 'Venus' ? 0.25 : 0.5;
      let prev = A.sidereal(start - step), prevSign = A.signOf(prev[p]), prevSpd = null;
      for (let t = start; t < end; t += step) {
        const cur = A.sidereal(t), sg = A.signOf(cur[p]);
        let spd = cur[p] - prev[p]; if (spd > 180) spd -= 360; if (spd < -180) spd += 360;
        if (sg !== prevSign) {
          let a = t - step, b = t; for (let i = 0; i < 30; i++) { const m = (a + b) / 2; if (A.signOf(A.sidereal(m)[p]) === prevSign) a = m; else b = m; }
          events.push({ jd: b, planet: p, kind: 'ingress', sign: sg, retro: spd < 0 });
          if (p === 'Rahu') events.push({ jd: b, planet: 'Ketu', kind: 'ingress', sign: (sg + 6) % 12, retro: true });
        }
        if (p !== 'Sun' && p !== 'Rahu' && prevSpd !== null && Math.sign(spd) !== Math.sign(prevSpd) && spd !== 0) events.push({ jd: t, planet: p, kind: spd < 0 ? 'retro' : 'direct', sign: sg });
        prev = cur; prevSign = sg; prevSpd = spd;
      }
    });
    return events.sort((a, b) => a.jd - b.jd);
  }
  function lunations(year) {
    const out = []; let t = A.julianDay(year, 1, 1, 0) - 30;
    const end = A.julianDay(year + 1, 1, 1, 0);
    const solve = (t0, target) => { let t1 = t0; for (let i = 0; i < 8; i++) { let e = norm(A.elong(t1) - target + 180) - 180; t1 -= e / 12.19; } return t1; };
    for (let k = 0; k < 30; k++) {
      const nm = solve(t, 0); const fm = solve(nm + 14.7, 180);
      [[nm, 'new'], [fm, 'full']].forEach(([jd, kind]) => { if (jd >= A.julianDay(year, 1, 1, 0) && jd < end) out.push({ jd, kind }); });
      t = nm + 29.53;
      if (t > end + 30) break;
    }
    const seen = new Set();
    return out.filter((x) => { const key = x.kind + Math.round(x.jd); if (seen.has(key)) return false; seen.add(key); return true; }).sort((a, b) => a.jd - b.jd);
  }
  function eclipses(year) {
    return lunations(year).map((l) => {
      const d = l.jd - 2451543.5, mo = A.moonPos(d), beta = Math.abs(mo.lat);
      if (l.kind === 'new' && beta < 1.55) {
        const s = A.sunPos(d), moonR = Math.asin(0.2725 / mo.dist) * R2D, sunR = 0.2666 / s.r;
        const central = beta < 0.95;
        return { jd: l.jd, kind: 'Solar', type: central ? (moonR >= sunR ? 'Total' : 'Annular') : 'Partial', beta };
      }
      if (l.kind === 'full' && beta < 1.55) return { jd: l.jd, kind: 'Lunar', type: beta < 0.42 ? 'Total' : beta < 0.95 ? 'Partial' : 'Penumbral', beta };
      return null;
    }).filter(Boolean);
  }

  /* ---------- Hora ---------- */
  const CHALDEAN = ['Saturn', 'Jupiter', 'Mars', 'Sun', 'Venus', 'Mercury', 'Moon'];
  const DAY_LORD = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn'];
  function horas(y, m, d, place) {
    const di = dayInfo(y, m, d, place), dl = (di.ss - di.sr) / 12, nl = (di.nsr - di.ss) / 12, out = [];
    let idx = CHALDEAN.indexOf(DAY_LORD[di.wd]);
    for (let i = 0; i < 24; i++) {
      const start = i < 12 ? di.sr + i * dl : di.ss + (i - 12) * nl, end = start + (i < 12 ? dl : nl);
      out.push({ lord: CHALDEAN[(idx + i) % 7], start, end, day: i < 12 });
    }
    return out;
  }

  /* ---------- Monthly calendar ---------- */
  function monthCalendar(year, month, place) {
    const days = new Date(Date.UTC(year, month, 0)).getUTCDate(), out = [];
    for (let d = 1; d <= days; d++) {
      const di = dayInfo(year, month, d, place), t = A.tithiAt(di.sr), tn = A.tithiName(t);
      out.push({ d, wd: di.wd, tithi: tn.name, paksha: tn.paksha, t, nak: A.NAKSHATRAS[A.nakOf(A.sidereal(di.sr).Moon).index], sr: di.sr, ss: di.ss });
    }
    return out;
  }

  /* ---------- Chinese zodiac ---------- */
  const CN_ANIMALS = ['Rat', 'Ox', 'Tiger', 'Rabbit', 'Dragon', 'Snake', 'Horse', 'Goat', 'Monkey', 'Rooster', 'Dog', 'Pig'];
  const CN_ELEM = ['Wood', 'Wood', 'Fire', 'Fire', 'Earth', 'Earth', 'Metal', 'Metal', 'Water', 'Water'];
  function chineseNewYear(year) { // new moon between 21 Jan and 20 Feb (China time, UTC+8)
    let t = A.julianDay(year, 1, 21, -8);
    const solve = (t0) => { let t1 = t0; for (let i = 0; i < 8; i++) { const e = norm(A.elong(t1) + 180) - 180; t1 -= e / 12.19; } return t1; };
    let nm = solve(t + 10); if (nm < t) nm = solve(nm + 29.53);
    const L = A.jdToLocal(nm, 8); return { y: L.y, m: L.m, d: L.d };
  }
  function chineseSign(y, m, d) {
    const cny = chineseNewYear(y), before = m < cny.m || (m === cny.m && d < cny.d), cy = before ? y - 1 : y;
    return { year: cy, animal: CN_ANIMALS[((cy - 4) % 12 + 12) % 12], index: ((cy - 4) % 12 + 12) % 12, element: CN_ELEM[((cy - 4) % 10 + 10) % 10], cny: chineseNewYear(cy) };
  }
  function chineseRelation(a, b) { // a: person index, b: year index
    if (a === b) return 'same';
    if ((a - b + 12) % 12 === 6) return 'clash';
    if ((a - b + 12) % 4 === 0) return 'trine';
    const SECRET = { 0: 1, 1: 0, 2: 11, 11: 2, 3: 10, 10: 3, 4: 9, 9: 4, 5: 8, 8: 5, 6: 7, 7: 6 };
    if (SECRET[a] === b) return 'friend';
    const HARM = { 0: 7, 7: 0, 1: 6, 6: 1, 2: 5, 5: 2, 3: 4, 4: 3, 8: 11, 11: 8, 9: 10, 10: 9 };
    if (HARM[a] === b) return 'harm';
    return 'neutral';
  }

  Object.assign(A, { VARGAS, varga, chalit, ashtakavarga, kpLords, kpChart, rulingPlanets, horaryTable, horaryChart, placidus, varshphal, gochar, GOOD_FROM_MOON,
    MUHURAT, muhuratMonth, yearTransits, lunations, eclipses, horas, monthCalendar, dayInfo, CN_ANIMALS, chineseSign, chineseNewYear, chineseRelation });
})(typeof window !== 'undefined' ? window : globalThis);
