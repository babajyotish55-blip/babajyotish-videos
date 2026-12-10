#!/usr/bin/env python3
"""Make today's videos.
  python3 make.py DATE --check           list the content files still missing
  python3 make.py DATE --frames [TYPE]   draw preview pictures (out/DATE/<type>/prev_*.jpg) to check the text fits
  python3 make.py DATE [TYPE ...]        render the videos and write out/DATE/posts.json
Needs out/DATE/plan.json (node plan.js), out/DATE/data.json (node data.js) and out/DATE/content/<type>.json."""
import json, os, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine.video import build
from engine.host import build_host
from engine.babavideo import build_baba, lines as baba_lines
from engine.builders import BUILDERS, CATEGORY, add_cta
from engine.related import pick as related
from engine.tags import yt_tags, search_block
from voice import say, SR as VSR, prefetch

ROOT = os.path.dirname(os.path.abspath(__file__))
OLD = os.environ.get('BJ_OLD_LOOK') == '1'
DATE = sys.argv[1]; args = sys.argv[2:]
OUT = os.path.join(ROOT, 'out', DATE)
plan = json.load(open(os.path.join(OUT, 'plan.json'), encoding='utf-8'))
D = json.load(open(os.path.join(OUT, 'data.json'), encoding='utf-8'))
only = [a for a in args if not a.startswith('--')]
# the daily rashifal is three short videos (मेष–कर्क, सिंह–वृश्चिक, धनु–मीन) unless BJ_RASHIFAL_FULL=1 (reach, 10 Dec 2026)
RPOST = ['06:30', '07:30', '08:30']
def expand(j):
    if j['type'] == 'rashifal' and os.environ.get('BJ_RASHIFAL_FULL') != '1':
        return [dict(j, part=k, key=f'rashifal-{k}', post=RPOST[k - 1]) for k in (1, 2, 3)]
    return [dict(j, key=j['type'])]
jobs = [x for j in plan['jobs'] for x in expand(j) if not only or j['type'] in only or x['key'] in only]
hash_ = lambda s: zlib.crc32(s.encode())
import builtins; builtins.hash = lambda s: hash_(str(s))   # stable art seeds across runs

def content(t):
    p = os.path.join(OUT, 'content', f'{t}.json')
    if os.path.exists(p): return json.load(open(p, encoding='utf-8'))
    if t == 'promo':   # written ahead in topics.json, nothing to write by hand
        return next((j['data']['topic'] for j in plan['jobs'] if j['type'] == 'promo'), None)
    return None

if '--check' in args:
    miss = sorted({j['type'] for j in jobs if content(j['type']) is None})
    print('missing:', ' '.join(miss) if miss else 'none'); sys.exit(1 if miss else 0)

posts = []
pf = os.path.join(OUT, 'posts.json')
if os.path.exists(pf): posts = [p for p in json.load(open(pf, encoding='utf-8')) if p['type'] not in [j['key'] for j in jobs] + [j['type'] for j in jobs]]
specs = {}; REL = {}
for j in jobs:
    C = content(j['type'])
    if C is not None:
        REL[j['key']] = related(j['type'], DATE, json.dumps(C, ensure_ascii=False))
        sp_ = BUILDERS[j['type']](j, D, C)
        if C.get('theme') and not sp_.get('host'): sp_['theme'] = C['theme']     # the writer may pick a look per video
        if C.get('music') and not sp_.get('host'): sp_['music'] = C['music']
        specs[j['key']] = add_cta(sp_, REL[j['key']], C)
if '--frames' not in args and specs:   # ask GitHub for all of today's Google voice lines in one go
    prefetch([x for sp in specs.values() for x in (baba_lines(sp) if not sp.get('host') and not OLD else [x for sc in sp['scenes'] for x in ([g['text'] for g in sc['segs']] if 'segs' in sc else [sc.get('voice')])])], tag=f"{DATE}-{'-'.join(specs)}")
RNAMES = [r['name'] for r in D['rashis']]
for j in jobs:
    t = j['key']; C = content(j['type'])
    if C is None: print('skip (no content):', t); continue
    spec = specs[t]
    work = os.path.join(OUT, t); out = os.path.join(OUT, f'{t}.mp4')
    # Chanda Mama hosts the rashifal videos; Baba ji presents every other type (BJ_OLD_LOOK=1 brings back the 3D look)
    B = build_host if spec.get('host') else (build if OLD else build_baba)
    if '--frames' in args:
        B(spec, out, work, say, VSR, frames_only=True); print('frames:', work); continue
    secs = B(spec, out, work, say, VSR, speed=spec.get('speed', 1.0))
    rel = REL.get(t, [])
    ask = spec.get('ask', '')
    title, ydesc = C['yt_title'], C['yt_desc'].rstrip()
    if j.get('part'):   # one of the three rashifal videos: the four rashi names lead the title (what people search for)
        nm = RNAMES[4 * (j['part'] - 1): 4 * j['part']]
        title = f"{', '.join(nm)} राशिफल {D['dateHi']} | आज का राशिफल #shorts"
        ydesc = f"{', '.join(nm)} राशि का आज का राशिफल, {D['vara']} {D['dateHi']}। चंदा मामा {D['moonSign']} राशि में: जानिए दिन कैसा रहेगा, शुभ रंग और शुभ अंक। " + \
                ('बाकी राशियाँ चैनल के अगले वीडियो में। ' if j['part'] < 3 else '') + 'यह सामान्य चंद्र राशिफल है, व्यक्तिगत फल के लिए अपनी कुंडली दिखाएँ।'
    watch = ''.join(f"\n{v['label']}: {v['youtube']}" for v in rel)
    # short and clean: the long keyword list was removed (YouTube treats keyword stuffing as spam)
    desc = (ydesc + (f"\n\n💬 {ask}" if ask else '')
            + "\n🔔 रोज़ के पंचांग, राशिफल और उपाय के लिए चैनल सब्सक्राइब करें।"
            + "\n📞 कुंडली, गुण मिलान और ज्योतिषी से सलाह: 9729222224\n🌐 https://www.babajyotish.com"
            + (f"\n\n▶ यह भी देखें:{watch}" if rel else '')
            + f"\n\n#{CATEGORY[j['type']].replace(' ', '')} #ज्योतिष #babajyotish")
    comment = ((f"💬 {ask}\n" if ask else '') + "🙏 वीडियो अच्छा लगा तो लाइक करें और परिवार में शेयर करें 🔔"
               + (f"\n▶ यह भी देखें: {rel[0]['label']} {rel[0]['youtube']}" if rel else '')
               + "\n📞 कुंडली · गुण मिलान: 9729222224 | www.babajyotish.com")
    ig_line = f"👉 प्रोफ़ाइल पर यह भी देखें: {rel[0]['label']}" if rel else ''
    tg = list(C.get('tags', []))
    if j.get('part'): tg = [f"{n} राशिफल" for n in nm] + ['aaj ka rashifal', 'आज का राशिफल'] + tg
    posts.append(dict(type=t, base=j['type'], part=j.get('part'), time=j['post'], title=title[:100], description=desc[:4900], tags=yt_tags(tg, json.dumps(C, ensure_ascii=False), DATE), file=f'{t}.mp4', seconds=secs,
                      first_comment=comment, ask=ask, hook_text=spec.get('hook_text', ''), ig_line=ig_line, related=[dict(label=v['label'], youtube=v['youtube']) for v in rel]))
    print(f'{t}: {secs} s → {out}')
if '--frames' not in args:
    json.dump(sorted(posts, key=lambda p: p['time']), open(pf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('posts:', pf)
