// Baba ज्योतिष daily video: computes today's Panchang (New Delhi) and Moon transit for each rashi.
// Usage: node data.js [YYYY-MM-DD]  → writes out/YYYY-MM-DD/data.json
require('./astro.js');
const A = globalThis.Astro, fs = require('fs'), path = require('path');
const PL = { lat: 28.6139, lon: 77.209, tz: 5.5, name: 'नई दिल्ली' };

const HI = {
  tithi: ['प्रतिपदा', 'द्वितीया', 'तृतीया', 'चतुर्थी', 'पंचमी', 'षष्ठी', 'सप्तमी', 'अष्टमी', 'नवमी', 'दशमी', 'एकादशी', 'द्वादशी', 'त्रयोदशी', 'चतुर्दशी'],
  nak: ['अश्विनी', 'भरणी', 'कृत्तिका', 'रोहिणी', 'मृगशिरा', 'आर्द्रा', 'पुनर्वसु', 'पुष्य', 'आश्लेषा', 'मघा', 'पूर्वा फाल्गुनी', 'उत्तरा फाल्गुनी', 'हस्त', 'चित्रा', 'स्वाती', 'विशाखा', 'अनुराधा', 'ज्येष्ठा', 'मूल', 'पूर्वाषाढ़ा', 'उत्तराषाढ़ा', 'श्रवण', 'धनिष्ठा', 'शतभिषा', 'पूर्वा भाद्रपद', 'उत्तरा भाद्रपद', 'रेवती'],
  yoga: ['विष्कंभ', 'प्रीति', 'आयुष्मान', 'सौभाग्य', 'शोभन', 'अतिगंड', 'सुकर्मा', 'धृति', 'शूल', 'गंड', 'वृद्धि', 'ध्रुव', 'व्याघात', 'हर्षण', 'वज्र', 'सिद्धि', 'व्यतीपात', 'वरीयान', 'परिघ', 'शिव', 'सिद्ध', 'साध्य', 'शुभ', 'शुक्ल', 'ब्रह्म', 'इंद्र', 'वैधृति'],
  karana: { Kimstughna: 'किंस्तुघ्न', Bava: 'बव', Balava: 'बालव', Kaulava: 'कौलव', Taitila: 'तैतिल', Garaja: 'गर', Vanija: 'वणिज', Vishti: 'विष्टि (भद्रा)', Shakuni: 'शकुनि', Chatushpada: 'चतुष्पद', Naga: 'नाग' },
  rashi: ['मेष', 'वृषभ', 'मिथुन', 'कर्क', 'सिंह', 'कन्या', 'तुला', 'वृश्चिक', 'धनु', 'मकर', 'कुंभ', 'मीन'],
  vara: ['रविवार', 'सोमवार', 'मंगलवार', 'बुधवार', 'गुरुवार', 'शुक्रवार', 'शनिवार'],
  month: ['चैत्र', 'वैशाख', 'ज्येष्ठ', 'आषाढ़', 'श्रावण', 'भाद्रपद', 'आश्विन', 'कार्तिक', 'मार्गशीर्ष', 'पौष', 'माघ', 'फाल्गुन'],
  gmonth: ['जनवरी', 'फ़रवरी', 'मार्च', 'अप्रैल', 'मई', 'जून', 'जुलाई', 'अगस्त', 'सितंबर', 'अक्टूबर', 'नवंबर', 'दिसंबर'],
  ritu: ['वसंत', 'ग्रीष्म', 'वर्षा', 'शरद', 'हेमंत', 'शिशिर'],
};
const EN_MONTHS = ['Chaitra', 'Vaishakha', 'Jyeshtha', 'Ashadha', 'Shravana', 'Bhadrapada', 'Ashwin', 'Kartika', 'Margashirsha', 'Pausha', 'Magha', 'Phalguna'];
const SIGNS = A.SIGNS;

const arg = process.argv[2];
const now = new Date(Date.now() + 5.5 * 3600e3);
const [y, m, d] = arg ? arg.split('-').map(Number) : [now.getUTCFullYear(), now.getUTCMonth() + 1, now.getUTCDate()];
const ymd = `${y}-${String(m).padStart(2, '0')}-${String(d).padStart(2, '0')}`;

const p = A.panchang(y, m, d, PL);
const t2 = (jd) => { const L = A.jdToLocal(jd, PL.tz); const h = L.hh ?? L.h, mi = L.mm ?? L.mi; return { L, s: `${String(h).padStart(2, '0')}:${String(mi).padStart(2, '0')}` }; };
const tm = (jd) => { if (!jd) return '—'; const { L, s } = t2(jd); return L.d !== d ? `${s}, ${L.d} ${HI.gmonth[L.m - 1].slice(0, 3)}` : s; };
const span = (o) => `${tm(o.start)} – ${tm(o.end)}`;
const tithiHi = (name) => { const [pk, nm] = name.split(' '); const pkH = pk === 'Shukla' ? 'शुक्ल' : 'कृष्ण'; const i = A.TITHIS.indexOf(nm); return `${pkH} ${i >= 0 ? HI.tithi[i] : nm === 'Purnima' ? 'पूर्णिमा' : 'अमावस्या'}`; };
const seq = (arr, f) => arr.slice(0, 2).map((x) => ({ name: f(x.name), till: tm(x.end) }));

const sr = p.sunrise, sid = A.sidereal(sr);
const moonSignIdx = A.signOf(sid.Moon);
const nakNow = A.nakOf(sid.Moon);
// Moon's house counted from each rashi (Chandra gochar) + key slow transits
const GOOD_MOON = { 1: 'शुभ', 3: 'शुभ', 6: 'शुभ', 7: 'शुभ', 10: 'शुभ', 11: 'शुभ', 2: 'मिश्रित', 5: 'मिश्रित', 9: 'मिश्रित', 4: 'सावधानी', 8: 'सावधानी', 12: 'सावधानी' };
const planets = {}; for (const k of ['Sun', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu']) planets[k] = SIGNS[A.signOf(sid[k])];
const rashis = HI.rashi.map((nm, i) => { const h = ((moonSignIdx - i + 12) % 12) + 1; return { idx: i, name: nm, en: A.RASHI[i], moonHouse: h, tone: GOOD_MOON[h], saturnHouse: ((A.signOf(sid.Saturn) - i + 12) % 12) + 1, jupiterHouse: ((A.signOf(sid.Jupiter) - i + 12) % 12) + 1 }; });

const cal = A.yearCalendar(y, PL).filter((e) => e.m === m && e.d === d && (e.c === 'hindu' || e.c === 'jain' || e.c === 'sikh'));
const pm = EN_MONTHS.indexOf(p.monthPurnimanta), am = EN_MONTHS.indexOf(p.month);
const data = {
  date: ymd, place: PL.name,
  dateHi: `${d} ${HI.gmonth[m - 1]} ${y}`, vara: HI.vara[p.weekday],
  samvat: `विक्रम संवत ${p.vikram}`, shaka: `शक ${p.shaka}`,
  month: `${HI.month[pm]} (पूर्णिमांत) / ${HI.month[am]} (अमांत)`, paksha: p.paksha === 'Shukla' ? 'शुक्ल पक्ष' : 'कृष्ण पक्ष',
  ritu: HI.ritu[Math.floor(((A.signOf(sid.Sun) + 1) % 12) / 2)],
  tithi: seq(p.tithi, tithiHi), nakshatra: seq(p.nakshatra, (n) => HI.nak[A.NAKSHATRAS.indexOf(n)]),
  yoga: seq(p.yoga, (n) => HI.yoga[A.YOGAS.indexOf(n)]), karana: seq(p.karana, (n) => HI.karana[n] || n),
  moonSign: HI.rashi[moonSignIdx], sunSign: HI.rashi[A.signOf(sid.Sun)], moonNak: HI.nak[nakNow.index],
  sunrise: tm(p.sunrise), sunset: tm(p.sunset), moonrise: tm(p.moonrise), moonset: tm(p.moonset),
  rahukaal: span(p.rahukaal), yamaganda: span(p.yamaganda), gulika: span(p.gulika), abhijit: p.weekday === 3 ? 'बुधवार को अभिजित वर्जित' : span(p.abhijit), brahma: span(p.brahma),
  festivals_en: cal.map((e) => ({ name: e.name, kind: e.kind, desc: e.desc || '' })),
  planets_en: planets, rashis,
};
const dir = path.join(__dirname, 'out', ymd); fs.mkdirSync(dir, { recursive: true });
fs.writeFileSync(path.join(dir, 'data.json'), JSON.stringify(data, null, 1));
console.log(JSON.stringify(data, null, 1));
