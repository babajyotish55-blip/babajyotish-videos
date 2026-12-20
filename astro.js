/* Baba Jyotish astro engine: planetary positions (Schlyter elements), Lahiri ayanamsa,
   lagna, nakshatra, Vimshottari dasha, panchang, Ashtakoot matching, doshas & yogas. */
(function (root) {
  'use strict';
  const D2R = Math.PI / 180, R2D = 180 / Math.PI;
  const norm = (x) => ((x % 360) + 360) % 360;
  const sind = (x) => Math.sin(x * D2R), cosd = (x) => Math.cos(x * D2R);
  const atan2d = (y, x) => Math.atan2(y, x) * R2D;

  const SIGNS = ['Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo', 'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces'];
  const RASHI = ['Mesha', 'Vrishabha', 'Mithuna', 'Karka', 'Simha', 'Kanya', 'Tula', 'Vrishchika', 'Dhanu', 'Makara', 'Kumbha', 'Meena'];
  const NAKSHATRAS = ['Ashwini', 'Bharani', 'Krittika', 'Rohini', 'Mrigashira', 'Ardra', 'Punarvasu', 'Pushya', 'Ashlesha', 'Magha', 'Purva Phalguni', 'Uttara Phalguni', 'Hasta', 'Chitra', 'Swati', 'Vishakha', 'Anuradha', 'Jyeshtha', 'Mula', 'Purva Ashadha', 'Uttara Ashadha', 'Shravana', 'Dhanishta', 'Shatabhisha', 'Purva Bhadrapada', 'Uttara Bhadrapada', 'Revati'];
  const PLANETS = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu'];
  const PABBR = { Sun: 'Su', Moon: 'Mo', Mars: 'Ma', Mercury: 'Me', Jupiter: 'Ju', Venus: 'Ve', Saturn: 'Sa', Rahu: 'Ra', Ketu: 'Ke', Ascendant: 'As' };
  const SIGN_LORD = ['Mars', 'Venus', 'Mercury', 'Moon', 'Sun', 'Mercury', 'Venus', 'Mars', 'Jupiter', 'Saturn', 'Saturn', 'Jupiter'];
  const DASHA_ORDER = ['Ketu', 'Venus', 'Sun', 'Moon', 'Mars', 'Rahu', 'Jupiter', 'Saturn', 'Mercury'];
  const DASHA_YEARS = { Ketu: 7, Venus: 20, Sun: 6, Moon: 10, Mars: 7, Rahu: 18, Jupiter: 16, Saturn: 19, Mercury: 17 };
  const EXALT = { Sun: 0, Moon: 1, Mars: 9, Mercury: 5, Jupiter: 3, Venus: 11, Saturn: 6, Rahu: 1, Ketu: 7 };
  const DEBIL = { Sun: 6, Moon: 7, Mars: 3, Mercury: 11, Jupiter: 9, Venus: 5, Saturn: 0, Rahu: 7, Ketu: 1 };
  const OWN = { Sun: [4], Moon: [3], Mars: [0, 7], Mercury: [2, 5], Jupiter: [8, 11], Venus: [1, 6], Saturn: [9, 10], Rahu: [10], Ketu: [7] };
  const TITHIS = ['Pratipada', 'Dwitiya', 'Tritiya', 'Chaturthi', 'Panchami', 'Shashthi', 'Saptami', 'Ashtami', 'Navami', 'Dashami', 'Ekadashi', 'Dwadashi', 'Trayodashi', 'Chaturdashi'];
  const YOGAS = ['Vishkambha', 'Priti', 'Ayushman', 'Saubhagya', 'Shobhana', 'Atiganda', 'Sukarma', 'Dhriti', 'Shula', 'Ganda', 'Vriddhi', 'Dhruva', 'Vyaghata', 'Harshana', 'Vajra', 'Siddhi', 'Vyatipata', 'Variyana', 'Parigha', 'Shiva', 'Siddha', 'Sadhya', 'Shubha', 'Shukla', 'Brahma', 'Indra', 'Vaidhriti'];
  const KARANA_MOV = ['Bava', 'Balava', 'Kaulava', 'Taitila', 'Garaja', 'Vanija', 'Vishti'];
  const VARA = ['Ravivara (Sunday)', 'Somavara (Monday)', 'Mangalavara (Tuesday)', 'Budhavara (Wednesday)', 'Guruvara (Thursday)', 'Shukravara (Friday)', 'Shanivara (Saturday)'];
  const MONTHS = ['Chaitra', 'Vaishakha', 'Jyeshtha', 'Ashadha', 'Shravana', 'Bhadrapada', 'Ashwin', 'Kartika', 'Margashirsha', 'Pausha', 'Magha', 'Phalguna'];
  const RITU = ['Vasanta (Spring)', 'Grishma (Summer)', 'Varsha (Monsoon)', 'Sharad (Autumn)', 'Hemanta (Pre-winter)', 'Shishira (Winter)'];

  /* ---------- time ---------- */
  function julianDay(y, m, d, hUT) {
    if (m <= 2) { y -= 1; m += 12; }
    const A = Math.floor(y / 100), B = 2 - A + Math.floor(A / 4);
    return Math.floor(365.25 * (y + 4716)) + Math.floor(30.6001 * (m + 1)) + d + B - 1524.5 + hUT / 24;
  }
  // local civil date/time + tz offset (hours) -> JD (UT)
  function jdFromLocal(y, m, d, hh, mm, tz) { return julianDay(y, m, d, hh + mm / 60 - tz); }
  function jdToDate(jd) { return new Date((jd - 2440587.5) * 86400000); }
  function dateToJd(date) { return date.getTime() / 86400000 + 2440587.5; }
  // JD -> {y,m,d,h,mi} in local tz
  function jdToLocal(jd, tz) {
    const dt = new Date((jd - 2440587.5) * 86400000 + tz * 3600000);
    return { y: dt.getUTCFullYear(), m: dt.getUTCMonth() + 1, d: dt.getUTCDate(), h: dt.getUTCHours(), mi: dt.getUTCMinutes(), s: dt.getUTCSeconds(), wd: dt.getUTCDay() };
  }

  function ayanamsa(jd) { // Lahiri (Chitrapaksha), good to ~1'
    const T = (jd - 2451545.0) / 36525;
    return 23.85306 + 1.396971278 * T + 0.000308889 * T * T;
  }
  function obliquity(jd) { return 23.4393 - 3.563e-7 * (jd - 2451543.5); }

  /* ---------- planets (Schlyter) ---------- */
  function elements(p, d) {
    switch (p) {
      case 'Sun': return { N: 0, i: 0, w: 282.9404 + 4.70935e-5 * d, a: 1, e: 0.016709 - 1.151e-9 * d, M: 356.0470 + 0.9856002585 * d };
      case 'Moon': return { N: 125.1228 - 0.0529538083 * d, i: 5.1454, w: 318.0634 + 0.1643573223 * d, a: 60.2666, e: 0.0549, M: 115.3654 + 13.0649929509 * d };
      case 'Mercury': return { N: 48.3313 + 3.24587e-5 * d, i: 7.0047 + 5e-8 * d, w: 29.1241 + 1.01444e-5 * d, a: 0.387098, e: 0.205635 + 5.59e-10 * d, M: 168.6562 + 4.0923344368 * d };
      case 'Venus': return { N: 76.6799 + 2.4659e-5 * d, i: 3.3946 + 2.75e-8 * d, w: 54.891 + 1.38374e-5 * d, a: 0.72333, e: 0.006773 - 1.302e-9 * d, M: 48.0052 + 1.6021302244 * d };
      case 'Mars': return { N: 49.5574 + 2.11081e-5 * d, i: 1.8497 - 1.78e-8 * d, w: 286.5016 + 2.92961e-5 * d, a: 1.523688, e: 0.093405 + 2.516e-9 * d, M: 18.6021 + 0.5240207766 * d };
      case 'Jupiter': return { N: 100.4542 + 2.76854e-5 * d, i: 1.303 - 1.557e-7 * d, w: 273.8777 + 1.64505e-5 * d, a: 5.20256, e: 0.048498 + 4.469e-9 * d, M: 19.895 + 0.0830853001 * d };
      case 'Saturn': return { N: 113.6634 + 2.3898e-5 * d, i: 2.4886 - 1.081e-7 * d, w: 339.3939 + 2.97661e-5 * d, a: 9.55475, e: 0.055546 - 9.499e-9 * d, M: 316.967 + 0.0334442282 * d };
    }
  }
  function kepler(M, e) {
    let E = M + e * R2D * sind(M) * (1 + e * cosd(M));
    for (let k = 0; k < 8; k++) { const dE = (E - e * R2D * sind(E) - M) / (1 - e * cosd(E)); E -= dE; if (Math.abs(dE) < 1e-7) break; }
    return E;
  }
  function orbitXYZ(el) {
    const M = norm(el.M), E = kepler(M, el.e);
    const xv = el.a * (cosd(E) - el.e), yv = el.a * Math.sqrt(1 - el.e * el.e) * sind(E);
    const v = atan2d(yv, xv), r = Math.sqrt(xv * xv + yv * yv);
    const N = el.N, i = el.i, vw = v + el.w;
    return {
      x: r * (cosd(N) * cosd(vw) - sind(N) * sind(vw) * cosd(i)),
      y: r * (sind(N) * cosd(vw) + cosd(N) * sind(vw) * cosd(i)),
      z: r * sind(vw) * sind(i), r
    };
  }
  function sunPos(d) {
    const el = elements('Sun', d), o = orbitXYZ(el);
    return { lon: norm(atan2d(o.y, o.x)), r: o.r, M: norm(el.M), w: el.w };
  }
  function moonPos(d) {
    const el = elements('Moon', d), o = orbitXYZ(el);
    let lon = atan2d(o.y, o.x), lat = atan2d(o.z, Math.sqrt(o.x * o.x + o.y * o.y));
    const s = sunPos(d), Ms = s.M, Mm = norm(el.M), Ls = norm(Ms + s.w), Lm = norm(Mm + el.w + el.N);
    const D = Lm - Ls, F = Lm - el.N;
    lon += -1.274 * sind(Mm - 2 * D) + 0.658 * sind(2 * D) - 0.186 * sind(Ms) - 0.059 * sind(2 * Mm - 2 * D) - 0.057 * sind(Mm - 2 * D + Ms)
      + 0.053 * sind(Mm + 2 * D) + 0.046 * sind(2 * D - Ms) + 0.041 * sind(Mm - Ms) - 0.035 * sind(D) - 0.031 * sind(Mm + Ms)
      - 0.015 * sind(2 * F - 2 * D) + 0.011 * sind(Mm - 4 * D);
    lat += -0.173 * sind(F - 2 * D) - 0.055 * sind(Mm - F - 2 * D) - 0.046 * sind(Mm + F - 2 * D) + 0.033 * sind(F + 2 * D) + 0.017 * sind(2 * Mm + F);
    const dist = o.r - 0.58 * cosd(Mm - 2 * D) - 0.46 * cosd(2 * D);
    return { lon: norm(lon), lat, dist, node: norm(el.N) };
  }
  function planetGeo(p, d) {
    const el = elements(p, d), h = orbitXYZ(el);
    let lonh = atan2d(h.y, h.x), lath = atan2d(h.z, Math.sqrt(h.x * h.x + h.y * h.y)), r = h.r;
    if (p === 'Jupiter' || p === 'Saturn') {
      const Mj = norm(elements('Jupiter', d).M), Msa = norm(elements('Saturn', d).M);
      if (p === 'Jupiter') lonh += -0.332 * sind(2 * Mj - 5 * Msa - 67.6) - 0.056 * sind(2 * Mj - 2 * Msa + 21) + 0.042 * sind(3 * Mj - 5 * Msa + 21) - 0.036 * sind(Mj - 2 * Msa) + 0.022 * cosd(Mj - Msa) + 0.023 * sind(2 * Mj - 3 * Msa + 52) - 0.016 * sind(Mj - 5 * Msa - 69);
      else { lonh += 0.812 * sind(2 * Mj - 5 * Msa - 67.6) - 0.229 * cosd(2 * Mj - 4 * Msa - 2) + 0.119 * sind(Mj - 2 * Msa - 3) + 0.046 * sind(2 * Mj - 6 * Msa - 69) + 0.014 * sind(Mj - 3 * Msa + 32); lath += -0.02 * cosd(2 * Mj - 4 * Msa - 2) + 0.018 * sind(2 * Mj - 6 * Msa - 49); }
    }
    const xh = r * cosd(lonh) * cosd(lath), yh = r * sind(lonh) * cosd(lath);
    const s = sunPos(d), xs = s.r * cosd(s.lon), ys = s.r * sind(s.lon);
    return norm(atan2d(yh + ys, xh + xs));
  }
  // tropical longitudes for all grahas
  function tropical(jd) {
    const d = jd - 2451543.5, mo = moonPos(d);
    const out = { Sun: sunPos(d).lon, Moon: mo.lon, Rahu: mo.node, Ketu: norm(mo.node + 180) };
    ['Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn'].forEach((p) => { out[p] = planetGeo(p, d); });
    return out;
  }
  const AYAN_OFF = { lahiri: 0, kp: -0.0967, raman: -1.4483 };
  function ayanamsaOf(jd, sys) { return sys === 'sayan' ? 0 : ayanamsa(jd) + (AYAN_OFF[sys] || 0); }
  function sidereal(jd, sys) {
    const t = tropical(jd), ay = ayanamsaOf(jd, sys), o = {};
    for (const k in t) o[k] = norm(t[k] - ay);
    return o;
  }

  /* ---------- sidereal time, ascendant, horizon ---------- */
  function gmst(jd) { const T = (jd - 2451545) / 36525; return norm(280.46061837 + 360.98564736629 * (jd - 2451545) + 0.000387933 * T * T); }
  function ascendantTropical(jd, lat, lon) {
    const ramc = norm(gmst(jd) + lon), eps = obliquity(jd);
    let asc = atan2d(cosd(ramc), -(sind(ramc) * cosd(eps) + Math.tan(lat * D2R) * sind(eps)));
    return norm(asc);
  }
  function mcTropical(jd, lon) { const ramc = norm(gmst(jd) + lon), eps = obliquity(jd); return norm(atan2d(sind(ramc), cosd(ramc) * cosd(eps))); }
  function eclToEq(lon, lat, eps) {
    const ra = atan2d(sind(lon) * cosd(eps) - Math.tan(lat * D2R) * sind(eps), cosd(lon));
    const dec = Math.asin(sind(lat) * cosd(eps) + cosd(lat) * sind(eps) * sind(lon)) * R2D;
    return { ra: norm(ra), dec };
  }
  function altitude(jd, body, lat, lon) {
    const d = jd - 2451543.5, eps = obliquity(jd);
    let eq;
    if (body === 'Sun') eq = eclToEq(sunPos(d).lon, 0, eps);
    else { const m = moonPos(d); eq = eclToEq(m.lon, m.lat, eps); }
    const H = norm(gmst(jd) + lon - eq.ra);
    return Math.asin(sind(lat) * sind(eq.dec) + cosd(lat) * cosd(eq.dec) * cosd(H)) * R2D;
  }
  // find rise/set between jd0 and jd0+1: returns jd or null
  function riseSet(jd0, body, lat, lon, rise) {
    const h0 = body === 'Sun' ? -0.833 : 0.125, step = 1 / 144; // 10 min
    let prev = altitude(jd0, body, lat, lon) - h0;
    for (let t = jd0 + step; t <= jd0 + 1 + 1e-9; t += step) {
      const cur = altitude(t, body, lat, lon) - h0;
      if ((rise && prev < 0 && cur >= 0) || (!rise && prev > 0 && cur <= 0)) {
        let a = t - step, b = t;
        for (let k = 0; k < 30; k++) { const m = (a + b) / 2, v = altitude(m, body, lat, lon) - h0; if ((v >= 0) === rise) b = m; else a = m; }
        return (a + b) / 2;
      }
      prev = cur;
    }
    return null;
  }

  /* ---------- derived helpers ---------- */
  function signOf(lon) { return Math.floor(norm(lon) / 30); }
  function nakOf(lon) { const x = norm(lon) / (360 / 27); const n = Math.floor(x); return { index: n, name: NAKSHATRAS[n], pada: Math.floor((x - n) * 4) + 1, lord: DASHA_ORDER[n % 9], frac: x - n }; }
  function dms(lon) { const x = norm(lon) % 30; const dd = Math.floor(x), mf = (x - dd) * 60, mm = Math.floor(mf), ss = Math.floor((mf - mm) * 60); return `${dd}°${String(mm).padStart(2, '0')}′${String(ss).padStart(2, '0')}″`; }
  function dignity(p, sign) {
    if (EXALT[p] === sign) return 'Exalted';
    if (DEBIL[p] === sign) return 'Debilitated';
    if (OWN[p] && OWN[p].includes(sign)) return 'Own sign';
    const fr = FRIENDS[p];
    if (fr) { const l = SIGN_LORD[sign]; if (fr.f.includes(l)) return 'Friendly'; if (fr.e.includes(l)) return 'Enemy'; return 'Neutral'; }
    return '—';
  }
  const FRIENDS = {
    Sun: { f: ['Moon', 'Mars', 'Jupiter'], e: ['Venus', 'Saturn'] },
    Moon: { f: ['Sun', 'Mercury'], e: [] },
    Mars: { f: ['Sun', 'Moon', 'Jupiter'], e: ['Mercury'] },
    Mercury: { f: ['Sun', 'Venus'], e: ['Moon'] },
    Jupiter: { f: ['Sun', 'Moon', 'Mars'], e: ['Mercury', 'Venus'] },
    Venus: { f: ['Mercury', 'Saturn'], e: ['Sun', 'Moon'] },
    Saturn: { f: ['Mercury', 'Venus'], e: ['Sun', 'Moon', 'Mars'] }
  };
  function relation(a, b) { if (a === b) return 'f'; const r = FRIENDS[a]; return r.f.includes(b) ? 'f' : r.e.includes(b) ? 'e' : 'n'; }

  /* ---------- Kundli ---------- */
  function kundli(inp) { // {y,m,d,hh,mm,tz,lat,lon}
    const jd = jdFromLocal(inp.y, inp.m, inp.d, inp.hh, inp.mm, inp.tz);
    const sys = inp.ayan || 'lahiri', sid = sidereal(jd, sys), sidNext = sidereal(jd + 1 / 24, sys), ay = ayanamsaOf(jd, sys);
    const asc = norm(ascendantTropical(jd, inp.lat, inp.lon) - ay);
    const mc = norm(mcTropical(jd, inp.lon) - ay);
    const lagnaSign = signOf(asc);
    const planets = PLANETS.map((p) => {
      const lon = sid[p], sign = signOf(lon), nk = nakOf(lon);
      let dl = sidNext[p] - lon; if (dl > 180) dl -= 360; if (dl < -180) dl += 360;
      const retro = (p === 'Rahu' || p === 'Ketu') ? true : dl < 0;
      return { name: p, abbr: PABBR[p], lon, sign, deg: lon % 30, dms: dms(lon), nak: nk, house: ((sign - lagnaSign + 12) % 12) + 1, retro, dignity: dignity(p, sign), navamsa: Math.floor(lon / (10 / 3)) % 12, speed: dl * 24 };
    });
    // combustion
    const sunLon = sid.Sun, COMB = { Moon: 12, Mars: 17, Mercury: 13, Jupiter: 11, Venus: 9, Saturn: 15 };
    planets.forEach((p) => { if (COMB[p.name]) { let dd = Math.abs(p.lon - sunLon); if (dd > 180) dd = 360 - dd; p.combust = dd < COMB[p.name]; } });
    const ascObj = { name: 'Ascendant', abbr: 'As', lon: asc, sign: lagnaSign, deg: asc % 30, dms: dms(asc), nak: nakOf(asc), house: 1, navamsa: Math.floor(asc / (10 / 3)) % 12 };
    const moon = planets[1];
    const res = { input: inp, jd, ayanamsa: ay, ayanSys: sys, asc: ascObj, mc, planets, lagnaSign, moonSign: moon.sign, sunSign: planets[0].sign, nakshatra: moon.nak };
    res.dasha = vimshottari(moon.lon, jd);
    res.avakhada = avakhada(moon, ascObj, planets[0]);
    res.manglik = manglik(res);
    res.kaalsarp = kaalSarp(res);
    res.yogas = yogas(res);
    res.sadesati = sadeSati(moon.sign, jd);
    res.pitra = pitraDosha(res);
    res.gemstone = GEMS[SIGN_LORD[lagnaSign]];
    return res;
  }

  function vimshottari(moonLon, jdBirth) {
    const nk = nakOf(moonLon), startIdx = nk.index % 9;
    const YEAR = 365.2425;
    const firstLord = DASHA_ORDER[startIdx];
    const balanceYears = (1 - nk.frac) * DASHA_YEARS[firstLord];
    // start of first mahadasha (virtual, before birth)
    let t = jdBirth - (DASHA_YEARS[firstLord] - balanceYears) * YEAR;
    const list = [];
    for (let k = 0; k < 9; k++) {
      const lord = DASHA_ORDER[(startIdx + k) % 9], yrs = DASHA_YEARS[lord];
      const md = { lord, start: t, end: t + yrs * YEAR, years: yrs, sub: [] };
      let s = t;
      for (let j = 0; j < 9; j++) {
        const al = DASHA_ORDER[(startIdx + k + j) % 9], dur = yrs * DASHA_YEARS[al] / 120 * YEAR;
        md.sub.push({ lord: al, start: s, end: s + dur }); s += dur;
      }
      list.push(md); t += yrs * YEAR;
    }
    return { balance: { lord: firstLord, years: balanceYears }, periods: list };
  }

  const VARNA_N = ['Brahmin', 'Kshatriya', 'Vaishya', 'Shudra'];
  const VARNA_OF = [1, 2, 3, 0, 1, 2, 3, 0, 1, 2, 3, 0]; // index into VARNA_N
  const VASHYA_N = ['Chatushpad', 'Manav', 'Jalchar', 'Vanchar', 'Keet'];
  const VASHYA_OF = [0, 0, 1, 2, 3, 1, 1, 4, 1, 2, 1, 2];
  const YONI_N = ['Horse', 'Elephant', 'Sheep', 'Serpent', 'Dog', 'Cat', 'Rat', 'Cow', 'Buffalo', 'Tiger', 'Deer', 'Monkey', 'Mongoose', 'Lion'];
  const YONI_OF = [0, 1, 2, 3, 3, 4, 5, 2, 5, 6, 6, 7, 8, 9, 8, 9, 10, 10, 4, 11, 12, 11, 13, 0, 13, 7, 1];
  const GANA_N = ['Deva', 'Manushya', 'Rakshasa'];
  const GANA_OF = [0, 1, 2, 1, 0, 1, 0, 0, 2, 2, 1, 1, 0, 2, 0, 2, 0, 2, 2, 1, 1, 0, 2, 2, 1, 1, 0];
  const NADI_N = ['Adi', 'Madhya', 'Antya'];
  const NADI_OF = (i) => [0, 1, 2, 2, 1, 0][i % 6];
  const PAYA = ['Gold', 'Silver', 'Copper', 'Iron'];
  const TATVA = ['Fire', 'Earth', 'Air', 'Water'];

  function avakhada(moon, asc, sun) {
    const n = moon.nak.index, s = moon.sign;
    return {
      Ascendant: SIGNS[asc.sign] + ' (' + RASHI[asc.sign] + ')',
      'Moon sign (Rashi)': SIGNS[s] + ' (' + RASHI[s] + ')',
      'Sun sign (Vedic)': SIGNS[sun.sign],
      Nakshatra: moon.nak.name + ', Pada ' + moon.nak.pada,
      'Nakshatra lord': moon.nak.lord,
      'Rashi lord': SIGN_LORD[s],
      Varna: VARNA_N[VARNA_OF[s]],
      Vashya: VASHYA_N[VASHYA_OF[s]],
      Yoni: YONI_N[YONI_OF[n]],
      Gana: GANA_N[GANA_OF[n]],
      Nadi: NADI_N[NADI_OF(n)],
      Tatva: TATVA[s % 4],
      Paya: PAYA[[0, 1, 2, 3, 1, 0, 2, 3, 1, 2, 0, 3][moon.house - 1]],
      'Name letters': NAME_SYL[n * 4 + moon.nak.pada - 1]
    };
  }
  const NAME_SYL = ['Chu', 'Che', 'Cho', 'La', 'Li', 'Lu', 'Le', 'Lo', 'A', 'I', 'U', 'E', 'O', 'Va', 'Vi', 'Vu', 'Ve', 'Vo', 'Ka', 'Ki', 'Ku', 'Gha', 'Ng', 'Chha', 'Ke', 'Ko', 'Ha', 'Hi', 'Hu', 'He', 'Ho', 'Da', 'Di', 'Du', 'De', 'Do', 'Ma', 'Mi', 'Mu', 'Me', 'Mo', 'Ta', 'Ti', 'Tu', 'Te', 'To', 'Pa', 'Pi', 'Pu', 'Sha', 'Na', 'Tha', 'Pe', 'Po', 'Ra', 'Ri', 'Ru', 'Re', 'Ro', 'Ta', 'Ti', 'Tu', 'Te', 'To', 'Na', 'Ni', 'Nu', 'Ne', 'No', 'Ya', 'Yi', 'Yu', 'Ye', 'Yo', 'Bha', 'Bhi', 'Bhu', 'Dha', 'Pha', 'Dha', 'Be', 'Bo', 'Ja', 'Ji', 'Ju', 'Je', 'Jo', 'Gha', 'Ga', 'Gi', 'Gu', 'Ge', 'Go', 'Sa', 'Si', 'Su', 'Se', 'So', 'Da', 'Di', 'Du', 'Tha', 'Jha', 'Na', 'De', 'Do', 'Cha', 'Chi'];

  function manglik(k) {
    const mars = k.planets[2], fromLagna = mars.house, fromMoon = ((mars.sign - k.moonSign + 12) % 12) + 1;
    const H = [1, 2, 4, 7, 8, 12];
    const L = H.includes(fromLagna), M = H.includes(fromMoon);
    // classical cancellations (subset)
    const cancel = [];
    if (OWN.Mars.includes(mars.sign)) cancel.push('Mars is in its own sign');
    if (EXALT.Mars === mars.sign) cancel.push('Mars is exalted');
    const jup = k.planets[4]; if (jup.sign === mars.sign) cancel.push('Jupiter is conjunct Mars');
    let level = 'None';
    if (L && M) level = 'High'; else if (L || M) level = 'Low (Anshik)';
    if (level !== 'None' && cancel.length) level += ', partly cancelled';
    return { present: L || M, fromLagna, fromMoon, byLagna: L, byMoon: M, level, cancel };
  }
  function kaalSarp(k) {
    const r = k.planets[7].lon;
    const rest = k.planets.slice(0, 7).map((p) => norm(p.lon - r));
    const allOne = rest.every((x) => x < 180), allOther = rest.every((x) => x > 180);
    const names = ['Anant', 'Kulik', 'Vasuki', 'Shankhpal', 'Padma', 'Mahapadma', 'Takshak', 'Karkotak', 'Shankhachud', 'Ghatak', 'Vishdhar', 'Sheshnag'];
    const rh = k.planets[7].house;
    return { present: allOne || allOther, type: (allOne || allOther) ? names[rh - 1] : null };
  }
  function yogas(k) {
    const P = {}; k.planets.forEach((p) => { P[p.name] = p; });
    const out = [];
    const houseFrom = (a, b) => ((b - a + 12) % 12) + 1;
    const kendra = [1, 4, 7, 10];
    if (kendra.includes(houseFrom(P.Moon.sign, P.Jupiter.sign))) out.push({ name: 'Gaja Kesari Yoga', desc: 'Jupiter is in a kendra from the Moon. It gives wisdom, reputation and the ability to overcome opponents.' });
    if (P.Sun.sign === P.Mercury.sign) out.push({ name: 'Budhaditya Yoga', desc: 'Sun and Mercury share a sign. It sharpens intellect, communication and administrative skill.' });
    if (P.Moon.sign === P.Mars.sign) out.push({ name: 'Chandra-Mangal Yoga', desc: 'Moon joins Mars. It brings drive for earning and an enterprising temperament.' });
    const mahapurusha = { Mars: 'Ruchaka', Mercury: 'Bhadra', Jupiter: 'Hamsa', Venus: 'Malavya', Saturn: 'Shasha' };
    for (const p in mahapurusha) {
      const x = P[p]; if (kendra.includes(x.house) && (x.dignity === 'Exalted' || x.dignity === 'Own sign')) out.push({ name: mahapurusha[p] + ' Yoga (Pancha Mahapurusha)', desc: p + ' is strong in a kendra, giving the qualities of ' + p + ' in abundance.' });
    }
    const occ = (s) => k.planets.some((p) => !['Moon', 'Sun', 'Rahu', 'Ketu'].includes(p.name) && p.sign === s);
    const s2 = (P.Moon.sign + 1) % 12, s12 = (P.Moon.sign + 11) % 12;
    if (occ(s2) && occ(s12)) out.push({ name: 'Durudhara Yoga', desc: 'Planets flank the Moon on both sides, giving comforts and a generous nature.' });
    else if (occ(s2)) out.push({ name: 'Sunapha Yoga', desc: 'A planet occupies the 2nd from the Moon, supporting self-earned wealth.' });
    else if (occ(s12)) out.push({ name: 'Anapha Yoga', desc: 'A planet occupies the 12th from the Moon, giving a pleasant personality and good health.' });
    else out.push({ name: 'Kemadruma Yoga', desc: 'No planets on either side of the Moon. It can bring phases of emotional isolation; aspects from benefics reduce it.', bad: true });
    const lord9 = SIGN_LORD[(k.lagnaSign + 8) % 12], lord10 = SIGN_LORD[(k.lagnaSign + 9) % 12];
    if (lord9 !== lord10 && P[lord9].sign === P[lord10].sign) out.push({ name: 'Dharma-Karmadhipati Yoga', desc: 'Lords of the 9th and 10th houses are together, a strong Raja Yoga for career and status.' });
    const lord5 = SIGN_LORD[(k.lagnaSign + 4) % 12], lord11 = SIGN_LORD[(k.lagnaSign + 10) % 12], lord2 = SIGN_LORD[(k.lagnaSign + 1) % 12];
    if (P[lord2].sign === P[lord11].sign && lord2 !== lord11) out.push({ name: 'Dhana Yoga', desc: 'Lords of the 2nd and 11th houses combine, supporting accumulation of wealth.' });
    if (P[lord5].sign === P[lord9].sign && lord5 !== lord9) out.push({ name: 'Lakshmi-type Raja Yoga', desc: 'Lords of the 5th and 9th (trikona) houses join, bringing fortune and merit.' });
    return out;
  }
  function pitraDosha(k) {
    const P = {}; k.planets.forEach((p) => { P[p.name] = p; });
    const why = [];
    if (P.Sun.sign === P.Rahu.sign) why.push('Sun is conjunct Rahu');
    if (P.Sun.sign === P.Ketu.sign) why.push('Sun is conjunct Ketu');
    if (P.Rahu.house === 9) why.push('Rahu occupies the 9th house of ancestors');
    if (P.Saturn.sign === P.Sun.sign) why.push('Saturn is conjunct the Sun');
    const lord9 = SIGN_LORD[(k.lagnaSign + 8) % 12];
    if (P[lord9].sign === P.Rahu.sign || P[lord9].sign === P.Ketu.sign) why.push('the 9th lord ' + lord9 + ' is with a node');
    return { present: why.length > 0, why };
  }
  function saturnSign(jd) { return signOf(sidereal(jd).Saturn); }
  function sadeSati(moonSign, jdRef) {
    // scan 100 years from birth in 10-day steps
    const phases = [], start = jdRef, end = jdRef + 100 * 365.25;
    let cur = null;
    for (let t = start; t <= end; t += 10) {
      const rel = (saturnSign(t) - moonSign + 12) % 12; // 11 = 12th, 0 = 1st, 1 = 2nd
      const ph = rel === 11 ? 'Rising (12th from Moon)' : rel === 0 ? 'Peak (over Moon)' : rel === 1 ? 'Setting (2nd from Moon)' : rel === 3 ? 'Kantak/Dhaiya (4th)' : rel === 7 ? 'Ashtam Dhaiya (8th)' : null;
      if (ph !== (cur && cur.phase)) {
        if (cur) { cur.end = t; phases.push(cur); }
        cur = ph ? { phase: ph, start: t } : null;
      }
    }
    if (cur) { cur.end = end; phases.push(cur); }
    const now = dateToJd(new Date());
    const active = phases.find((p) => p.start <= now && now < p.end);
    // merge contiguous 12th/1st/2nd phases into Sade Sati cycles
    const cycles = [];
    phases.forEach((p) => {
      if (!/Rising|Peak|Setting/.test(p.phase)) return;
      const last = cycles[cycles.length - 1];
      if (last && Math.abs(last.end - p.start) < 11) last.end = p.end; else cycles.push({ start: p.start, end: p.end });
    });
    const dhaiya = phases.filter((p) => /Dhaiya/.test(p.phase));
    return { phases, active, cycles, dhaiya };
  }
  const GEMS = { Sun: 'Ruby (Manik)', Moon: 'Pearl (Moti)', Mars: 'Red Coral (Moonga)', Mercury: 'Emerald (Panna)', Jupiter: 'Yellow Sapphire (Pukhraj)', Venus: 'Diamond or White Sapphire (Heera)', Saturn: 'Blue Sapphire (Neelam)', Rahu: 'Hessonite (Gomed)', Ketu: "Cat's Eye (Lehsunia)" };

  /* ---------- Ashtakoot (Guna Milan) ---------- */
  const VASHYA_T = [[2, 1, 1, 0, 1], [1, 2, 0.5, 0, 1], [1, 0.5, 2, 1, 1], [0.5, 0, 1, 2, 0], [1, 1, 1, 0, 2]];
  const YONI_T = [
    [4, 2, 2, 3, 2, 2, 2, 1, 0, 1, 3, 3, 2, 1], [2, 4, 3, 3, 2, 2, 2, 2, 3, 1, 2, 3, 2, 0], [2, 3, 4, 2, 1, 2, 1, 3, 3, 1, 2, 0, 3, 1],
    [3, 3, 2, 4, 2, 1, 1, 1, 1, 2, 2, 2, 0, 2], [2, 2, 1, 2, 4, 2, 1, 2, 2, 1, 0, 2, 1, 1], [2, 2, 2, 1, 2, 4, 0, 2, 2, 1, 3, 3, 2, 1],
    [2, 2, 1, 1, 1, 0, 4, 2, 2, 2, 2, 2, 1, 2], [1, 2, 3, 1, 2, 2, 2, 4, 3, 0, 3, 2, 2, 1], [0, 3, 3, 1, 2, 2, 2, 3, 4, 1, 2, 2, 2, 1],
    [1, 1, 1, 2, 1, 1, 2, 0, 1, 4, 1, 1, 2, 1], [3, 2, 2, 2, 0, 3, 2, 3, 2, 1, 4, 2, 2, 1], [3, 3, 0, 2, 2, 3, 2, 2, 2, 1, 2, 4, 3, 2],
    [2, 2, 3, 0, 1, 2, 1, 2, 2, 2, 2, 3, 4, 2], [1, 0, 1, 2, 1, 1, 2, 1, 1, 1, 1, 2, 2, 4]];
  const GANA_T = [[6, 5, 1], [6, 6, 0], [1, 0, 6]]; // boy row, girl col
  function gunaMilan(boy, girl) { // each {moonLon}
    const bn = nakOf(boy.moonLon).index, gn = nakOf(girl.moonLon).index, bs = signOf(boy.moonLon), gs = signOf(girl.moonLon);
    const rows = [];
    // Varna: boy rank >= girl rank (Brahmin highest)
    const varnaRank = (s) => [4, 3, 2, 1][VARNA_OF[s]]; // Brahmin 4 ... Shudra 1
    rows.push({ koota: 'Varna', area: 'Work & ego compatibility', max: 1, boy: VARNA_N[VARNA_OF[bs]], girl: VARNA_N[VARNA_OF[gs]], got: varnaRank(bs) >= varnaRank(gs) ? 1 : 0 });
    rows.push({ koota: 'Vashya', area: 'Mutual attraction & control', max: 2, boy: VASHYA_N[VASHYA_OF[bs]], girl: VASHYA_N[VASHYA_OF[gs]], got: VASHYA_T[VASHYA_OF[bs]][VASHYA_OF[gs]] });
    const t1 = ((bn - gn + 27) % 27) % 9, t2 = ((gn - bn + 27) % 27) % 9; // counts from girl to boy (0-based)
    const good = (x) => ![2, 4, 6].includes(x); // 3rd,5th,7th taras (1-based) are bad
    rows.push({ koota: 'Tara', area: 'Destiny & health', max: 3, boy: NAKSHATRAS[bn], girl: NAKSHATRAS[gn], got: (good(t1) ? 1.5 : 0) + (good(t2) ? 1.5 : 0) });
    rows.push({ koota: 'Yoni', area: 'Physical & intimate compatibility', max: 4, boy: YONI_N[YONI_OF[bn]], girl: YONI_N[YONI_OF[gn]], got: YONI_T[YONI_OF[bn]][YONI_OF[gn]] });
    const lb = SIGN_LORD[bs], lg = SIGN_LORD[gs];
    let gm; if (lb === lg) gm = 5; else { const a = relation(lb, lg), b = relation(lg, lb), k2 = [a, b].sort().join(''); gm = { ff: 5, fn: 4, nn: 3, ef: 1, en: 0.5, ee: 0 }[k2]; }
    rows.push({ koota: 'Graha Maitri', area: 'Mental wavelength & friendship', max: 5, boy: lb, girl: lg, got: gm });
    rows.push({ koota: 'Gana', area: 'Temperament', max: 6, boy: GANA_N[GANA_OF[bn]], girl: GANA_N[GANA_OF[gn]], got: GANA_T[GANA_OF[bn]][GANA_OF[gn]] });
    const dist = ((bs - gs + 12) % 12) + 1, dist2 = ((gs - bs + 12) % 12) + 1, pair = [dist, dist2].sort((a, b) => a - b).join('/');
    const bhakootBad = ['2/12', '5/9', '6/8'].includes(pair);
    rows.push({ koota: 'Bhakoot', area: 'Love, family & finances', max: 7, boy: SIGNS[bs], girl: SIGNS[gs], got: bhakootBad ? 0 : 7, note: bhakootBad ? 'Bhakoot dosha (' + pair + ')' : '' });
    const nb = NADI_OF(bn), ng = NADI_OF(gn);
    rows.push({ koota: 'Nadi', area: 'Health & progeny', max: 8, boy: NADI_N[nb], girl: NADI_N[ng], got: nb === ng ? 0 : 8, note: nb === ng ? 'Nadi dosha' : '' });
    const total = rows.reduce((s, r) => s + r.got, 0);
    return { rows, total, verdict: total >= 28 ? 'Excellent match' : total >= 24 ? 'Very good match' : total >= 18 ? 'Acceptable match' : 'Not recommended without remedies' };
  }

  /* ---------- Panchang ---------- */
  function elong(jd) { const d = jd - 2451543.5; return norm(moonPos(d).lon - sunPos(d).lon); }
  function tithiAt(jd) { return Math.floor(elong(jd) / 12); } // 0..29
  function nakAt(jd) { return nakOf(sidereal(jd).Moon).index; }
  function yogaAt(jd) { const s = sidereal(jd); return Math.floor(norm(s.Sun + s.Moon) / (360 / 27)); }
  function karanaAt(jd) { return Math.floor(elong(jd) / 6); }
  function karanaName(k) { if (k === 0) return 'Kimstughna'; if (k >= 57) return ['Shakuni', 'Chatushpada', 'Naga'][k - 57]; return KARANA_MOV[(k - 1) % 7]; }
  function tithiName(t) { const paksha = t < 15 ? 'Shukla' : 'Krishna'; const i = t % 15; return { paksha, name: i === 14 ? (t < 15 ? 'Purnima' : 'Amavasya') : TITHIS[i] }; }
  // find end time of the current value of fn starting at jd (searches up to 2 days)
  function endOf(fn, jd) {
    const v0 = fn(jd); let a = jd, step = 1 / 48, b = jd + step;
    while (fn(b) === v0 && b - jd < 2.5) { a = b; b += step; }
    for (let k = 0; k < 25; k++) { const m = (a + b) / 2; if (fn(m) === v0) a = m; else b = m; }
    return b;
  }
  function newMoonBefore(jd) { // last moment elongation crossed 0
    let t = jd - elong(jd) / 12.19;
    for (let k = 0; k < 6; k++) { let e = elong(t); if (e > 180) e -= 360; t -= e / 12.19; }
    return t;
  }
  function lunarMonth(jd) {
    const nm = newMoonBefore(jd), nm2 = newMoonBefore(nm + 32);
    const s1 = signOf(sidereal(nm).Sun), s2 = signOf(sidereal(nm2 > jd ? nm2 : nm + 29.53).Sun);
    const adhik = s1 === s2;
    return { name: MONTHS[(s1 + 1) % 12], index: (s1 + 1) % 12, adhik, start: nm };
  }

  function panchang(y, m, d, place) { // place {lat,lon,tz}
    const midnight = jdFromLocal(y, m, d, 0, 0, place.tz);
    const sunrise = riseSet(midnight, 'Sun', place.lat, place.lon, true) || midnight + 0.25;
    const sunset = riseSet(sunrise, 'Sun', place.lat, place.lon, false) || midnight + 0.75;
    const nextSunrise = riseSet(sunrise + 0.5, 'Sun', place.lat, place.lon, true) || sunrise + 1;
    const moonrise = riseSet(midnight, 'Moon', place.lat, place.lon, true);
    const moonset = riseSet(midnight, 'Moon', place.lat, place.lon, false);
    const wd = jdToLocal(sunrise, place.tz).wd;
    const t = tithiAt(sunrise), tn = tithiName(t);
    const sid = sidereal(sunrise);
    const dayLen = sunset - sunrise, nightLen = nextSunrise - sunset, part = dayLen / 8;
    const RK = [8, 2, 7, 5, 6, 4, 3], YG = [5, 4, 3, 2, 1, 7, 6], GK = [7, 6, 5, 4, 3, 2, 1];
    const seg = (n) => ({ start: sunrise + (n - 1) * part, end: sunrise + n * part });
    const mid = sunrise + dayLen / 2, muh = dayLen / 15;
    // sequence of tithis etc. during the day (sunrise to next sunrise)
    function seq(fn, nameFn) {
      const out = []; let cur = sunrise;
      for (let k = 0; k < 4 && cur < nextSunrise; k++) { const v = fn(cur), e = endOf(fn, cur); out.push({ name: nameFn(v), end: e }); cur = e + 1e-6; }
      return out;
    }
    const lm = lunarMonth(sunrise);
    const CH = ['Udveg', 'Char', 'Labh', 'Amrit', 'Kaal', 'Shubh', 'Rog'];
    const dayStart = [0, 3, 6, 2, 5, 1, 4], nightStart = [5, 1, 4, 0, 3, 6, 2];
    const chog = { day: [], night: [] };
    for (let i = 0; i < 8; i++) {
      chog.day.push({ name: CH[(dayStart[wd] + i) % 7], start: sunrise + i * part, end: sunrise + (i + 1) * part });
      chog.night.push({ name: CH[(nightStart[wd] - 2 * i + 70) % 7], start: sunset + i * nightLen / 8, end: sunset + (i + 1) * nightLen / 8 });
    }
    const sunSid = sid.Sun;
    return {
      date: { y, m, d }, weekday: wd, vara: VARA[wd], sunrise, sunset, moonrise, moonset,
      tithi: seq(tithiAt, (v) => { const x = tithiName(v); return x.paksha + ' ' + x.name; }),
      nakshatra: seq(nakAt, (v) => NAKSHATRAS[v]),
      yoga: seq(yogaAt, (v) => YOGAS[v]),
      karana: seq(karanaAt, karanaName),
      paksha: tn.paksha, tithiIndex: t,
      moonSign: SIGNS[signOf(sid.Moon)], sunSign: SIGNS[signOf(sunSid)],
      month: lm.name, adhik: lm.adhik, monthPurnimanta: MONTHS[(lm.index + (t >= 15 ? 1 : 0)) % 12],
      ritu: RITU[Math.floor(((signOf(sunSid) + 1) % 12) / 2)],
      ayana: (signOf(sunSid) >= 9 || signOf(sunSid) <= 2) ? 'Uttarayana' : 'Dakshinayana',
      vikram: y + 57 - ((m <= 4 && lm.index >= 9) ? 1 : 0),
      shaka: y - 78 - ((m <= 4 && lm.index >= 9) ? 1 : 0),
      rahukaal: seg(RK[wd]), yamaganda: seg(YG[wd]), gulika: seg(GK[wd]),
      abhijit: { start: mid - muh / 2, end: mid + muh / 2 },
      brahma: { start: sunrise - 2 * nightLen / 15, end: sunrise - nightLen / 15 },
      choghadiya: chog, dayLength: dayLen
    };
  }

  /* ---------- festivals & vrat for a year ---------- */
  // Lunar festivals. m = Amanta lunar month (0 Chaitra … 11 Phalguna), t = tithi (0–14 Shukla Pratipada–Purnima, 15–29 Krishna Pratipada–Amavasya),
  // at = moment whose tithi decides the day, c = tradition, r = region where it is mainly observed, d = one-line note.
  const F = (m, t, name, o) => Object.assign({ m, t, name, c: 'hindu' }, o || {});
  const FEST = [
    F(0, 0, 'Chaitra Navratri begins', { d: 'Nine nights of Durga worship in spring; Ghatasthapana in the morning.' }), F(0, 0, 'Ugadi', { r: 'Andhra Pradesh, Telangana, Karnataka', d: 'Telugu and Kannada New Year.' }),
    F(0, 0, 'Gudi Padwa', { r: 'Maharashtra, Goa', d: 'Marathi New Year; a gudi is raised at the door.' }), F(0, 0, 'Navreh', { r: 'Kashmir', d: 'Kashmiri Pandit New Year.' }), F(0, 0, 'Hindu New Year (Vikram Samvat)', { d: 'The lunar year begins with Chaitra Shukla Pratipada.' }),
    F(0, 1, 'Cheti Chand (Jhulelal Jayanti)', { r: 'Sindhi community', d: 'Sindhi New Year.' }), F(0, 2, 'Gangaur', { r: 'Rajasthan, Madhya Pradesh', d: 'Women worship Gauri for marital happiness.' }),
    F(0, 5, 'Yamuna Chhath'), F(0, 7, 'Chaitra Durga Ashtami'), F(0, 8, 'Ram Navami', { at: 'midday', d: 'Birth of Lord Rama at noon.' }), F(0, 12, 'Mahavir Jayanti', { c: 'jain', d: 'Birth of Bhagwan Mahavir, the 24th Tirthankara.' }),
    F(0, 14, 'Hanuman Jayanti', { d: 'Birth of Hanuman (north and west India; south India keeps other dates).' }),
    F(1, 2, 'Akshaya Tritiya', { d: 'An unbroken auspicious day for new beginnings, gold and charity.' }), F(1, 2, 'Parshuram Jayanti'), F(1, 4, 'Adi Shankaracharya Jayanti'), F(1, 6, 'Ganga Saptami'),
    F(1, 8, 'Sita Navami'), F(1, 13, 'Narasimha Jayanti', { at: 'sunset' }), F(1, 14, 'Buddha Purnima', { c: 'buddhist', d: 'Birth, enlightenment and passing of the Buddha (Vesak).' }), F(1, 14, 'Kurma Jayanti'),
    F(1, 29, 'Shani Jayanti', { d: 'Birth of Shani Dev; Jyeshtha Amavasya in the north Indian calendar.' }), F(1, 29, 'Vat Savitri Vrat', { r: 'North India', d: 'Married women fast and worship the banyan tree.' }),
    F(2, 9, 'Ganga Dussehra', { d: 'Descent of the Ganga to earth.' }), F(2, 14, 'Vat Purnima', { r: 'Maharashtra, Gujarat, Karnataka' }), F(2, 14, 'Kabir Jayanti'),
    F(3, 1, 'Jagannath Rath Yatra', { r: 'Odisha (Puri) and across India', d: 'The chariot festival of Lord Jagannath.' }), F(3, 14, 'Guru Purnima', { d: 'Day to honour one’s guru; Vyasa Purnima.' }), F(3, 14, 'Asalha Puja (Dhamma Day)', { c: 'buddhist', d: 'The Buddha’s first sermon.' }),
    F(4, 2, 'Hariyali Teej', { r: 'Rajasthan, Uttar Pradesh, Bihar, Haryana' }), F(4, 4, 'Nag Panchami'), F(4, 6, 'Tulsidas Jayanti'), F(4, 14, 'Raksha Bandhan', { d: 'Sisters tie rakhi; avoid Bhadra kaal for the ritual.' }),
    F(4, 14, 'Narali Purnima', { r: 'Maharashtra, Konkan coast' }), F(4, 14, 'Avani Avittam (Upakarma)', { r: 'Tamil Nadu, Kerala' }), F(4, 17, 'Kajari Teej'), F(4, 22, 'Krishna Janmashtami', { at: 'midnight', d: 'Birth of Lord Krishna at midnight.' }),
    F(4, 23, 'Dahi Handi', { r: 'Maharashtra' }), F(4, 26, 'Paryushan begins (Shwetambar)', { c: 'jain', d: 'Eight days of fasting and reflection.' }),
    F(5, 2, 'Hartalika Teej'), F(5, 3, 'Ganesh Chaturthi', { at: 'midday', d: 'Ganesha is installed for 10 days, ending on Anant Chaturdashi.' }), F(5, 3, 'Samvatsari', { c: 'jain', d: 'Last day of Paryushan; day of forgiveness (Micchami Dukkadam).' }),
    F(5, 4, 'Rishi Panchami'), F(5, 4, 'Nuakhai', { r: 'Odisha', d: 'Harvest festival of the new rice.' }), F(5, 4, 'Das Lakshana Parva begins (Digambar)', { c: 'jain' }), F(5, 7, 'Radha Ashtami'),
    F(5, 13, 'Anant Chaturdashi', { d: 'Ganesh visarjan.' }), F(5, 14, 'Bhadrapada Purnima / Pitru Paksha begins', { d: 'Shraddha fortnight for the ancestors begins.' }),
    F(5, 29, 'Mahalaya Amavasya (Sarva Pitru Amavasya)', { d: 'Shraddha for all ancestors; Mahalaya in Bengal.' }), F(5, 29, 'Bathukamma begins', { r: 'Telangana' }),
    F(6, 0, 'Sharad Navratri begins', { d: 'Ghatasthapana; nine nights of the Goddess.' }), F(6, 5, 'Durga Puja: Maha Shashthi', { r: 'West Bengal, Assam, Odisha, Tripura' }), F(6, 6, 'Durga Puja: Maha Saptami', { r: 'West Bengal, Assam, Odisha, Tripura' }),
    F(6, 7, 'Durga Ashtami (Maha Ashtami)'), F(6, 8, 'Maha Navami'), F(6, 9, 'Dussehra (Vijayadashami)', { at: 'afternoon', d: 'Victory of Rama over Ravana and of Durga over Mahishasura.' }),
    F(6, 9, 'Mysuru Dasara', { r: 'Karnataka' }), F(6, 9, 'Dhammachakra Pravartan Din', { c: 'buddhist', d: 'Dr Ambedkar’s embrace of Buddhism (Ashoka Vijayadashami).' }), F(6, 14, 'Sharad Purnima'),
    F(6, 14, 'Kojagari Lakshmi Puja', { r: 'West Bengal, Odisha, Assam' }), F(6, 14, 'Valmiki Jayanti'), F(6, 18, 'Karwa Chauth', { at: 'moonrise', d: 'Married women fast until moonrise.' }),
    F(6, 22, 'Ahoi Ashtami'), F(6, 26, 'Govatsa Dwadashi (Vasu Baras)'), F(6, 27, 'Dhanteras', { at: 'sunset', d: 'Dhanvantari and Lakshmi puja; buying metal is auspicious.' }), F(6, 28, 'Narak Chaturdashi (Choti Diwali)'),
    F(6, 29, 'Diwali (Lakshmi Puja)', { at: 'sunset', d: 'Festival of lights; Lakshmi puja in the Pradosh kaal.' }), F(6, 29, 'Kali Puja', { at: 'midnight', r: 'West Bengal, Assam, Odisha' }),
    F(6, 29, 'Bandi Chhor Divas', { c: 'sikh', at: 'sunset', d: 'Release of Guru Hargobind Ji from Gwalior fort.' }), F(6, 29, 'Mahavir Nirvan Diwas', { c: 'jain', at: 'sunset' }),
    F(7, 0, 'Govardhan Puja (Annakut)'), F(7, 0, 'Gujarati New Year (Bestu Varas)', { r: 'Gujarat' }), F(7, 0, 'Bali Pratipada', { r: 'Maharashtra, Karnataka' }), F(7, 1, 'Bhai Dooj', { d: 'Sisters pray for their brothers (Bhau Beej, Bhai Phonta).' }),
    F(7, 3, 'Chhath Puja: Nahay Khay', { r: 'Bihar, Jharkhand, eastern Uttar Pradesh' }), F(7, 5, 'Chhath Puja (evening arghya)', { r: 'Bihar, Jharkhand, eastern Uttar Pradesh', d: 'Offerings to the setting Sun; morning arghya the next day.' }),
    F(7, 4, 'Gyan Panchami', { c: 'jain' }), F(7, 7, 'Gopashtami'), F(7, 8, 'Akshaya Navami'), F(7, 8, 'Jagaddhatri Puja', { r: 'West Bengal' }), F(7, 11, 'Tulsi Vivah'),
    F(7, 14, 'Kartik Purnima / Dev Deepawali', { d: 'Holy dip; lamps on the ghats of Varanasi.' }), F(7, 14, 'Guru Nanak Jayanti (Gurpurab)', { c: 'sikh', d: 'Prakash Purab of Guru Nanak Dev Ji.' }), F(7, 14, 'Pushkar Fair (main day)', { r: 'Rajasthan' }),
    F(7, 22, 'Kalabhairav Jayanti'), F(8, 4, 'Vivah Panchami'), F(8, 4, 'Guru Tegh Bahadur Shaheedi Divas', { c: 'sikh', d: 'Martyrdom of the ninth Guru (lunar date; the Nanakshahi date is 24 November).' }),
    F(8, 10, 'Gita Jayanti'), F(8, 10, 'Mauna Agyaras', { c: 'jain' }), F(8, 14, 'Dattatreya Jayanti'),
    F(9, 6, 'Guru Gobind Singh Jayanti', { c: 'sikh', d: 'Prakash Purab of the tenth Guru.' }), F(9, 14, 'Paush Purnima / Shakambhari Purnima'), F(9, 29, 'Mauni Amavasya', { d: 'Silent fast and holy dip, especially at Prayagraj.' }),
    F(10, 4, 'Vasant Panchami (Saraswati Puja)', { d: 'Worship of Saraswati; spring begins.' }), F(10, 6, 'Ratha Saptami'), F(10, 7, 'Bhishma Ashtami'), F(10, 14, 'Magha Purnima'), F(10, 14, 'Guru Ravidas Jayanti'),
    F(10, 14, 'Magha Puja', { c: 'buddhist' }), F(10, 28, 'Maha Shivaratri', { at: 'midnight', d: 'The great night of Shiva; night-long worship.' }),
    F(11, 1, 'Phulera Dooj'), F(11, 14, 'Holika Dahan', { at: 'sunset', d: 'Bonfire after sunset, outside Bhadra.' }), F(11, 14, 'Chaitanya Mahaprabhu Jayanti'), F(11, 14, 'Dol Jatra (Dol Purnima)', { r: 'West Bengal, Odisha, Assam' }),
    F(11, 15, 'Holi', { d: 'Festival of colours.' }), F(11, 16, 'Hola Mohalla', { c: 'sikh', r: 'Anandpur Sahib, Punjab' }), F(11, 19, 'Rang Panchami', { r: 'Maharashtra, Madhya Pradesh' }), F(11, 22, 'Sheetala Ashtami (Basoda)')
  ];
  // Ekadashi names: [Shukla, Krishna] for each Amanta month
  const EKADASHI = [['Kamada', 'Varuthini'], ['Mohini', 'Apara'], ['Nirjala', 'Yogini'], ['Devshayani', 'Kamika'], ['Shravana Putrada', 'Aja'], ['Parivartini', 'Indira'], ['Papankusha', 'Rama'], ['Dev Uthani (Prabodhini)', 'Utpanna'], ['Mokshada', 'Saphala'], ['Pausha Putrada', 'Shattila'], ['Jaya', 'Vijaya'], ['Amalaki', 'Papmochani']];
  const BIG_EKADASHI = ['Nirjala', 'Devshayani', 'Dev Uthani (Prabodhini)', 'Mokshada'];
  // Festivals fixed by solar month + nakshatra (south India) and solar month + tithi
  const NAK_FEST = [{ s: 4, n: 21, name: 'Onam (Thiruvonam)', r: 'Kerala', d: 'Harvest festival welcoming King Mahabali.' }, { s: 7, n: 2, name: 'Karthigai Deepam', r: 'Tamil Nadu', d: 'Festival of lamps; the beacon at Tiruvannamalai.' },
    { s: 9, n: 7, name: 'Thaipusam', r: 'Tamil Nadu, Kerala, Malaysia, Singapore', d: 'Kavadi offerings to Lord Murugan.' }, { s: 8, n: 5, name: 'Thiruvathira (Arudra Darshan)', r: 'Tamil Nadu, Kerala' }, { s: 11, n: 11, name: 'Panguni Uthiram', r: 'Tamil Nadu' }];
  const SOLAR_TITHI = [{ s: 8, t: 10, name: 'Vaikuntha Ekadashi', r: 'South India', d: 'The gates of Vaikuntha open; major day at Srirangam and Tirupati.' }, { s: 6, t: 5, name: 'Skanda Sashti (Soorasamharam)', r: 'Tamil Nadu' }];
  const VDAY = ['Ravi', 'Som', 'Bhaum', 'Budh', 'Guru', 'Shukra', 'Shani'];
  function yearCalendar(year, place) {
    const events = [];
    let prevSunSign = null;
    const seenMonthTithi = new Set(), seenSolar = new Set();
    for (let doy = 0; doy < 366; doy++) {
      const dt = new Date(Date.UTC(year, 0, 1 + doy)); if (dt.getUTCFullYear() !== year) break;
      const y = year, m = dt.getUTCMonth() + 1, d = dt.getUTCDate();
      const midnight = jdFromLocal(y, m, d, 0, 0, place.tz);
      const sunrise = riseSet(midnight, 'Sun', place.lat, place.lon, true) || midnight + 0.25;
      const sunset = riseSet(sunrise, 'Sun', place.lat, place.lon, false) || sunrise + 0.5;
      const t = tithiAt(sunrise), lm = lunarMonth(sunrise), wd = dt.getUTCDay();
      // tithis observed today: the sunrise tithi plus any kshaya (skipped) tithi since yesterday's sunrise
      const nsr = riseSet(sunrise + 0.5, 'Sun', place.lat, place.lon, true) || sunrise + 1, tN = tithiAt(nsr);
      const today = [t]; if (tN !== t) for (let x = (t + 1) % 30; x !== tN && today.length < 3; x = (x + 1) % 30) today.push(x);
      const has = (x) => today.includes(x);
      const ss = signOf(sidereal(sunrise).Sun);
      const ev = (name, kind, o) => events.push(Object.assign({ y, m, d, name, kind, c: 'hindu' }, o || {}));
      if (prevSunSign !== null && ss !== prevSunSign) { const ing = nextIngress('Sun', sunrise - 1.01, 2); const L = ing ? jdToLocal(ing.jd, place.tz) : { y, m, d }; events.push({ y: L.y, m: L.m, d: L.d, name: RASHI[ss] + ' Sankranti', kind: 'sankranti', c: 'hindu', sign: ss, jd: ing ? ing.jd : sunrise }); }
      prevSunSign = ss;
      const mi = lm.index, sfx = lm.adhik ? ' (Adhik)' : '';
      if (has(10) || has(25)) { const nm = lm.adhik ? (has(10) ? 'Padmini' : 'Parama') : EKADASHI[mi][has(10) ? 0 : 1]; ev(nm + ' Ekadashi', BIG_EKADASHI.includes(nm) ? 'festival' : 'vrat', { desc: 'Fast from grains; parana (breaking the fast) next morning after sunrise.' }); }
      if (has(14)) ev(MONTHS[mi] + ' Purnima' + sfx, 'vrat', { desc: 'Full Moon; Satyanarayan puja and Purnima vrat.' });
      if (has(29)) ev((wd === 1 ? 'Somvati ' : wd === 6 ? 'Shani ' : wd === 2 ? 'Bhaumvati ' : '') + MONTHS[mi] + ' Amavasya' + sfx, 'vrat', { desc: 'New Moon; tarpan for the ancestors.' });
      const tPk = tithiAt(sunset + 0.05); // Pradosh: trayodashi in the Pradosh kaal (after sunset), not at sunrise
      if (tPk === 12 || tPk === 27) { const w = jdToLocal(sunset, place.tz).wd; ev((w === 1 || w === 2 || w === 6 ? VDAY[w] + ' ' : '') + 'Pradosh Vrat', 'vrat', { at: 'sunset', desc: 'Shiva worship at twilight (Pradosh kaal).' }); }
      if (has(18)) ev((wd === 2 ? 'Angaraki ' : '') + 'Sankashti Chaturthi', 'vrat', { desc: 'Ganesha fast broken after moonrise.' });
      if (has(3)) ev('Vinayaka Chaturthi', 'vrat', { monthly: 1 });
      if (has(5)) ev('Skanda Sashti', 'vrat', { monthly: 1 });
      if (has(7)) ev('Masik Durgashtami', 'vrat', { monthly: 1 });
      if (has(22)) ev('Kalashtami', 'vrat', { monthly: 1 });
      if (has(28) && !(mi === 10 && !lm.adhik)) ev('Masik Shivaratri', 'vrat', { monthly: 1 });
      // south Indian solar-month festivals
      if (doy < 365) {
        const nk = nakAt(sunrise);
        NAK_FEST.forEach((f) => { const k = f.name; if (ss === f.s && nk === f.n && !seenSolar.has(k)) { seenSolar.add(k); ev(f.name, 'festival', { r: f.r, desc: f.d }); } });
        SOLAR_TITHI.forEach((f) => { const k = f.name; if (ss === f.s && has(f.t) && !seenSolar.has(k)) { seenSolar.add(k); ev(f.name, 'festival', { r: f.r, desc: f.d }); } });
      }
      if (lm.adhik && !(today.length > 1)) continue;
      const timeOf = { sunrise, sunset, midnight: midnight + 1, moonrise: sunset + 0.06, midday: (sunrise + sunset) / 2, afternoon: sunrise + (sunset - sunrise) * 0.65 };
      const lmLate = today.length > 1 ? lunarMonth(nsr - 0.02) : lm;
      FEST.forEach((f) => {
        const skipped = today.indexOf(f.t) > 0;
        if (f.m !== (skipped ? lmLate.index : lm.index) || (skipped && lmLate.adhik)) return;
        const tt = f.at ? tithiAt(timeOf[f.at]) : t;
        const key = year + '-' + f.name;
        if ((tt === f.t || (!f.at && has(f.t))) && !seenMonthTithi.has(key)) { seenMonthTithi.add(key); events.push({ y, m, d, name: f.name, kind: 'festival', c: f.c, r: f.r, desc: f.d }); }
      });
    }
    // de-dup vrat duplicates on consecutive days (kshaya/vriddhi tithis)
    const out = []; const last = {};
    events.forEach((e) => { const k = e.name; const jd = julianDay(e.y, e.m, e.d, 0); if (e.kind !== 'festival' && last[k] && jd - last[k] < 2) return; last[k] = jd; out.push(e); });
    return out;
  }

  /* ---------- transits (for horoscope engine) ---------- */
  function transits(jd) {
    const s = sidereal(jd), out = {};
    for (const k in s) out[k] = { lon: s[k], sign: signOf(s[k]) };
    const s2 = sidereal(jd + 1);
    for (const k in s) { let dl = s2[k] - s[k]; if (dl > 180) dl -= 360; if (dl < -180) dl += 360; out[k].retro = k === 'Rahu' || k === 'Ketu' ? true : dl < 0; }
    return out;
  }
  // when does planet next change sign after jd (search up to maxDays)
  function nextIngress(planet, jd, maxDays) {
    const s0 = signOf(sidereal(jd)[planet]); let step = planet === 'Moon' ? 0.05 : 0.5;
    for (let t = jd + step; t < jd + maxDays; t += step) {
      if (signOf(sidereal(t)[planet]) !== s0) {
        let a = t - step, b = t;
        for (let k = 0; k < 30; k++) { const m = (a + b) / 2; if (signOf(sidereal(m)[planet]) === s0) a = m; else b = m; }
        return { jd: b, sign: signOf(sidereal(b + 1e-4)[planet]) };
      }
    }
    return null;
  }

  root.Astro = {
    SIGNS, RASHI, NAKSHATRAS, PLANETS, PABBR, SIGN_LORD, DASHA_ORDER, DASHA_YEARS, GEMS, YONI_N, GANA_N, NADI_N, MONTHS,
    moonPos, sunPos, gmst, obliquity, newMoonBefore, ayanamsaOf, eclToEq, altitude, FRIENDS, relation, EXALT, DEBIL, OWN, VARA, TITHIS, YOGAS,
    julianDay, jdFromLocal, jdToLocal, jdToDate, dateToJd, ayanamsa, tropical, sidereal, ascendantTropical,
    signOf, nakOf, dms, kundli, vimshottari, gunaMilan, panchang, yearCalendar, transits, nextIngress, riseSet, sadeSati, tithiName, tithiAt, elong
  };
})(typeof window !== 'undefined' ? window : globalThis);
