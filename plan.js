// Baba ज्योतिष: decides which videos to make today and gathers the facts each one needs.
// Usage: node plan.js [YYYY-MM-DD]  → writes out/DATE/plan.json (and prints it)
require('./astro.js'); require('./astro2.js');
const A = globalThis.Astro, fs = require('fs'), path = require('path');
const PL = { lat: 28.6139, lon: 77.209, tz: 5.5 };
const TOPICS = require('./topics.json');
const RASHI_HI = ['मेष', 'वृषभ', 'मिथुन', 'कर्क', 'सिंह', 'कन्या', 'तुला', 'वृश्चिक', 'धनु', 'मकर', 'कुंभ', 'मीन'];
const PLANET_HI = { Sun: 'सूर्य', Moon: 'चंद्र', Mars: 'मंगल', Mercury: 'बुध', Jupiter: 'गुरु (बृहस्पति)', Venus: 'शुक्र', Saturn: 'शनि', Rahu: 'राहु', Ketu: 'केतु' };
const VARA = ['रविवार', 'सोमवार', 'मंगलवार', 'बुधवार', 'गुरुवार', 'शुक्रवार', 'शनिवार'];
const GM = ['जनवरी', 'फ़रवरी', 'मार्च', 'अप्रैल', 'मई', 'जून', 'जुलाई', 'अगस्त', 'सितंबर', 'अक्टूबर', 'नवंबर', 'दिसंबर'];
const NAK_HI = ['अश्विनी', 'भरणी', 'कृत्तिका', 'रोहिणी', 'मृगशिरा', 'आर्द्रा', 'पुनर्वसु', 'पुष्य', 'आश्लेषा', 'मघा', 'पूर्वा फाल्गुनी', 'उत्तरा फाल्गुनी', 'हस्त', 'चित्रा', 'स्वाती', 'विशाखा', 'अनुराधा', 'ज्येष्ठा', 'मूल', 'पूर्वाषाढ़ा', 'उत्तराषाढ़ा', 'श्रवण', 'धनिष्ठा', 'शतभिषा', 'पूर्वा भाद्रपद', 'उत्तरा भाद्रपद', 'रेवती'];
const TITHI_HI = ['प्रतिपदा', 'द्वितीया', 'तृतीया', 'चतुर्थी', 'पंचमी', 'षष्ठी', 'सप्तमी', 'अष्टमी', 'नवमी', 'दशमी', 'एकादशी', 'द्वादशी', 'त्रयोदशी', 'चतुर्दशी'];
const nakHi = (n) => NAK_HI[A.NAKSHATRAS.indexOf(n)] || n;
const tithiHi = (name) => { const [pk, nm] = name.split(' '); const i = A.TITHIS.indexOf(nm); return `${pk === 'Shukla' ? 'शुक्ल' : 'कृष्ण'} ${i >= 0 ? TITHI_HI[i] : nm === 'Purnima' ? 'पूर्णिमा' : 'अमावस्या'}`; };
const tt = (arr) => arr.slice(0, 2).map((t) => ({ name: tithiHi(t.name), ...(t.start ? { start: when(t.start) } : {}), end: when(t.end) }));
const CHOG = { Amrit: ['अमृत', 'best'], Shubh: ['शुभ', 'good'], Labh: ['लाभ', 'good'], Char: ['चर', 'ok'], Udveg: ['उद्वेग', 'bad'], Kaal: ['काल', 'bad'], Rog: ['रोग', 'bad'] };
const MAJOR = /^(Diwali|Deepavali|Lakshmi Puja|Dhanteras|Holi|Holika Dahan|Maha ?Shivaratri|Krishna Janmashtami|Janmashtami|Raksha Bandhan|Ganesh(a)? Chaturthi|Vijayadashami|Dussehra|Karva Chauth|Makar Sankranti|Ram Navami|Rama Navami|Hanuman Jayanti|Akshaya Tritiya|Guru Purnima|Chhath|Basant Panchami|Vasant Panchami|Sharad Navratri|Chaitra Navratri|Navratri|Govardhan|Bhai Dooj|Nag Panchami|Hartalika Teej|Hariyali Teej|Sharad Purnima|Dev Uthani Ekadashi|Nirjala Ekadashi|Vat Savitri|Mahalaya|Pitru Paksha|Kartik Purnima|Lohri|Pongal)/i;

const arg = process.argv[2];
const nowIst = new Date(Date.now() + 5.5 * 3600e3);
const [Y, M, D] = arg ? arg.split('-').map(Number) : [nowIst.getUTCFullYear(), nowIst.getUTCMonth() + 1, nowIst.getUTCDate()];
const ymd = (y, m, d) => `${y}-${String(m).padStart(2, '0')}-${String(d).padStart(2, '0')}`;
const add = (n) => { const t = new Date(Date.UTC(Y, M - 1, D + n)); return [t.getUTCFullYear(), t.getUTCMonth() + 1, t.getUTCDate()]; };
const DATE = ymd(Y, M, D);
const hiDate = (y, m, d) => `${d} ${GM[m - 1]} ${y}`;
const L = (jd) => A.jdToLocal(jd, PL.tz);
const hm = (jd) => { const t = L(jd); return `${String(t.h).padStart(2, '0')}:${String(t.mi).padStart(2, '0')}`; };
const when = (jd) => { const t = L(jd); return { date: ymd(t.y, t.m, t.d), dateHi: hiDate(t.y, t.m, t.d), vara: VARA[t.wd], time: hm(jd) }; };
const jdOf = (y, m, d, h = 0) => { const t = Date.UTC(y, m - 1, d, h) - 5.5 * 3600e3; return t / 864e5 + 2440587.5; };
const weekNo = Math.floor((Date.UTC(Y, M - 1, D) - Date.UTC(2026, 0, 4)) / (7 * 864e5)); // weeks since a Sunday
const wd = new Date(Date.UTC(Y, M - 1, D)).getUTCDay();

const jobs = [];
const job = (type, time, extra = {}) => jobs.push({ type, post: time, ...extra });

// 1) every day
job('panchang', '06:00'); job('rashifal', '06:30');
const p = A.panchang(Y, M, D, PL);
const slot = (s) => ({ name: CHOG[s.name][0], tone: CHOG[s.name][1], from: hm(s.start), to: hm(s.end) });
job('choghadiya', '07:00', { data: { dateHi: hiDate(Y, M, D), vara: VARA[wd], sunrise: hm(p.sunrise), sunset: hm(p.sunset), day: p.choghadiya.day.map(slot), night: p.choghadiya.night.map(slot) } });

// 2) weekly rashifal on Sunday
if (wd === 0) {
  const days = [];
  for (let i = 0; i < 7; i++) { const [y, m, d] = add(i); const q = A.panchang(y, m, d, PL); const s = A.sidereal(q.sunrise); days.push({ dateHi: hiDate(y, m, d), vara: VARA[(wd + i) % 7], moonSign: RASHI_HI[A.signOf(s.Moon)] }); }
  const s0 = A.sidereal(p.sunrise); const planets = {}; for (const k of ['Sun', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu']) planets[PLANET_HI[k]] = RASHI_HI[A.signOf(s0[k])];
  const [y6, m6, d6] = add(6);
  job('weekly', '07:30', { data: { from: hiDate(Y, M, D), to: hiDate(y6, m6, d6), days, planets } });
}

// 2b) monthly rashifal on the 1st of every month, and the next year's rashifal one rashi a day from 20 to 31 December
const ORD = ['पहले', 'दूसरे', 'तीसरे', 'चौथे', 'पाँचवें', 'छठे', 'सातवें', 'आठवें', 'नौवें', 'दसवें', 'ग्यारहवें', 'बारहवें'];
const SLOW = ['Jupiter', 'Saturn', 'Rahu', 'Ketu'];
const evList = (y0, m0, y1, m1) => { const a = jdOf(y0, m0, 1, 0), b = jdOf(y1, m1, 1, 0);
  return [...A.yearTransits(y0), ...(y1 !== y0 ? A.yearTransits(y1) : [])].filter((e) => e.jd >= a && e.jd < b && e.planet !== 'Moon')
    .map((e) => ({ planet: PLANET_HI[e.planet], kind: e.kind === 'ingress' ? 'राशि परिवर्तन' : e.kind === 'retro' ? 'वक्री' : 'मार्गी', sign: RASHI_HI[e.kind === 'ingress' ? e.sign : A.signOf(A.sidereal(e.jd)[e.planet])], at: when(e.jd).dateHi, slow: SLOW.includes(e.planet) })); };
const signsAt = (jd) => { const s = A.sidereal(jd), o = {}; for (const k of ['Sun', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu']) o[k] = A.signOf(s[k]); return o; };
if (D === 1) {
  const s0 = signsAt(jdOf(Y, M, 1, 6)); const [ny, nm] = M === 12 ? [Y + 1, 1] : [Y, M + 1];
  const ecl = [...A.eclipses(Y)].filter((e) => { const t = L(e.jd); return t.y === Y && t.m === M; }).map((e) => ({ kind: e.kind === 'Solar' ? 'सूर्य ग्रहण' : 'चंद्र ग्रहण', at: when(e.jd).dateHi }));
  job('monthly', '07:45', { data: { monthHi: `${GM[M - 1]} ${Y}`, planets: Object.fromEntries(Object.entries(s0).map(([k, v]) => [PLANET_HI[k], RASHI_HI[v]])), events: evList(Y, M, ny, nm), eclipses: ecl,
    houses: RASHI_HI.map((n, i) => ({ rashi: n, ...Object.fromEntries(SLOW.concat(['Sun']).map((k) => [PLANET_HI[k], ORD[(s0[k] - i + 12) % 12]])) })) } });
}
if (M === 12 && D >= 20) {
  const i = D - 20, YY = Y + 1, s0 = signsAt(jdOf(YY, 1, 1, 6));
  const ev = evList(YY, 1, YY + 1, 1).filter((e) => e.slow).map((e) => ({ ...e, house: ORD[(RASHI_HI.indexOf(e.sign) - i + 12) % 12] }));
  const ecl = A.eclipses(YY).map((e) => ({ kind: e.kind === 'Solar' ? 'सूर्य ग्रहण' : 'चंद्र ग्रहण', at: when(e.jd).dateHi, sign: RASHI_HI[A.signOf(A.sidereal(e.jd).Moon)] }));
  job('yearly', '16:00', { data: { idx: i, rashi: RASHI_HI[i], year: YY, start: Object.fromEntries(SLOW.map((k) => [PLANET_HI[k], { sign: RASHI_HI[s0[k]], house: ORD[(s0[k] - i + 12) % 12] }])), events: ev, eclipses: ecl,
    sadeSati: [((s0.Saturn - i + 12) % 12) + 1].map((h) => h === 12 ? 'साढ़ेसाती का पहला चरण' : h === 1 ? 'साढ़ेसाती का दूसरा चरण' : h === 2 ? 'साढ़ेसाती का अंतिम चरण' : h === 4 || h === 8 ? 'शनि की ढैय्या' : '')[0] } });
}

// 3) evening series by weekday (Sunday has the weekly video instead)
const SERIES = { 1: 'learn', 2: 'nakshatra', 3: 'numerology', 4: 'mantra', 5: 'remedy', 6: 'faq' };
if (SERIES[wd]) {
  const t = SERIES[wd], list = TOPICS[t], i = ((weekNo % list.length) + list.length) % list.length;
  job(t, '19:00', { data: { index: i, topic: list[i] } });   // 19:00 IST: evening prime time (was 18:00; best-time data, Dec 2026)
}

// 3a) 17:00 daily: visit the website and contact Baba ज्योतिष (owner's wish, 10 Dec 2026), a different service each weekday
if (TOPICS.promo) job('promo', '17:00', { data: { index: wd, topic: TOPICS.promo[wd % TOPICS.promo.length] } });

// 3b) "क्या आपकी…?" everyday problem + astrology, daily at 21:00 (from 10 Dec 2026; topics.json "problem", in order of demand)
{
  const list = TOPICS.problem || [], k = Math.floor((Date.UTC(Y, M - 1, D) - Date.UTC(2026, 11, 10)) / 864e5);
  if (list.length && k >= 0) job('problem', '21:00', { data: { index: k % list.length, topic: list[k % list.length] } });
}

// 4) vrat / festival tomorrow (evening reminder)
const calY = (y) => A.yearCalendar(y, PL);
const cal = [...calY(Y), ...(M === 12 ? calY(Y + 1) : [])];
const evOn = (y, m, d) => cal.filter((e) => e.y ? (e.y === y && e.m === m && e.d === d) : (e.m === m && e.d === d && y === Y + (M === 12 && m === 1 ? 1 : 0))).filter((e) => e.c === 'hindu');
const [ty, tm, td] = add(1); const tomorrow = evOn(ty, tm, td);
if (tomorrow.length) {
  const q = A.panchang(ty, tm, td, PL);
  job('vrat', '19:30', { data: { dateHi: hiDate(ty, tm, td), vara: VARA[(wd + 1) % 7], events: tomorrow.map((e) => ({ name: e.name, kind: e.kind, desc: e.desc || '' })), sunrise: hm(q.sunrise), sunset: hm(q.sunset),
    tithi: tt(q.tithi), nakshatra: nakHi(q.nakshatra[0].name), rahukaal: `${hm(q.rahukaal.start)}–${hm(q.rahukaal.end)}`, abhijit: `${hm(q.abhijit.start)}–${hm(q.abhijit.end)}` } });
}
// 5) major festival in 3 days (a fuller special)
const [fy, fm, fd] = add(3); const big = evOn(fy, fm, fd).filter((e) => MAJOR.test(e.name));
if (big.length) { const q = A.panchang(fy, fm, fd, PL); job('festival', '12:00', { data: { dateHi: hiDate(fy, fm, fd), vara: VARA[(wd + 3) % 7], events: big.map((e) => ({ name: e.name, kind: e.kind, desc: e.desc || '' })), tithi: tt(q.tithi), sunrise: hm(q.sunrise), sunset: hm(q.sunset) } }); }

// 6) planet changes sign / turns retrograde or direct between today 12:00 and tomorrow 12:00
const tr = [...A.yearTransits(Y), ...(M === 12 ? A.yearTransits(Y + 1) : [])];
const lo = jdOf(Y, M, D, 12), hi = lo + 1;
const ev = tr.filter((e) => e.jd >= lo && e.jd < hi && e.planet !== 'Moon' && e.planet !== 'Ketu');
for (const e of ev) {
  const s = A.sidereal(e.jd - 0.5), from = A.signOf(s[e.planet]);
  const toSign = e.kind === 'ingress' ? e.sign : A.signOf(A.sidereal(e.jd)[e.planet]);
  const houses = RASHI_HI.map((n, i) => ({ rashi: n, house: ((toSign - i + 12) % 12) + 1 }));
  const extra = e.planet === 'Rahu' ? { ketu: { to: RASHI_HI[(toSign + 6) % 12], houses: RASHI_HI.map((n, i) => ({ rashi: n, house: (((toSign + 6) % 12 - i + 12) % 12) + 1 })) } } : {};
  job('gochar', '12:00', { data: { planet: e.planet, planetHi: PLANET_HI[e.planet], kind: e.kind, kindHi: e.kind === 'ingress' ? 'राशि परिवर्तन' : e.kind === 'retro' ? 'वक्री' : 'मार्गी', from: RASHI_HI[from], to: RASHI_HI[toSign], retro: !!e.retro, at: when(e.jd), houses, ...extra } });
}
// 7) eclipse in 3 days
const ecl = [...A.eclipses(Y), ...(M === 12 ? A.eclipses(Y + 1) : [])].filter((e) => { const t = L(e.jd); return ymd(t.y, t.m, t.d) === ymd(fy, fm, fd); });
for (const e of ecl) {
  const t = L(e.jd), q = A.panchang(t.y, t.m, t.d, PL), night = e.jd < q.sunrise || e.jd > q.sunset;
  job('eclipse', '12:30', { data: { kind: e.kind, kindHi: e.kind === 'Solar' ? 'सूर्य ग्रहण' : 'चंद्र ग्रहण', type: e.type, typeHi: { Total: 'पूर्ण', Partial: 'आंशिक', Annular: 'वलयाकार (कंकणाकृति)', Penumbral: 'उपच्छाया' }[e.type], max: when(e.jd),
    sutakHours: e.type === 'Penumbral' ? 0 : e.kind === 'Solar' ? 12 : 9, sutakFrom: e.type === 'Penumbral' ? null : when(e.jd - (e.kind === 'Solar' ? 12 : 9) / 24),
    visibleDelhi: e.kind === 'Lunar' ? night : (night ? false : null), sign: RASHI_HI[A.signOf(A.sidereal(e.jd).Moon)], nakshatra: NAK_HI[A.nakOf(A.sidereal(e.jd).Moon).index] } });
}

// 8) one article a day, on the most interesting subject of the day
const PRI = ['festival', 'gochar', 'eclipse', 'vrat', 'monthly', 'yearly', 'weekly', 'learn', 'nakshatra', 'numerology', 'mantra', 'remedy', 'faq'];
const basis = PRI.map((t) => jobs.find((j) => j.type === t)).find(Boolean) || jobs.find((j) => j.type === 'panchang');
const blog = { publish: '09:00', basedOn: basis.type, slugHint: `${basis.type}-${DATE}` };
const plan = { date: DATE, dateHi: hiDate(Y, M, D), vara: VARA[wd], weekNo, jobs, blog };
const dir = path.join(__dirname, 'out', DATE); fs.mkdirSync(dir, { recursive: true });
fs.writeFileSync(path.join(dir, 'plan.json'), JSON.stringify(plan, null, 1));
console.log(JSON.stringify({ date: DATE, jobs: jobs.map((j) => `${j.post} ${j.type}${j.data && j.data.topic ? ' · ' + (j.data.topic.title || j.data.topic) : ''}${j.data && j.data.planet ? ' · ' + j.data.planet + ' ' + j.data.kind : ''}${j.data && j.data.events ? ' · ' + j.data.events.map((e) => e.name).join(', ') : ''}`) }, null, 1));
