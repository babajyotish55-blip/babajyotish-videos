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
jobs = [j for j in plan['jobs'] if not only or j['type'] in only]
hash_ = lambda s: zlib.crc32(s.encode())
import builtins; builtins.hash = lambda s: hash_(str(s))   # stable art seeds across runs

def content(t):
    p = os.path.join(OUT, 'content', f'{t}.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None

if '--check' in args:
    miss = [j['type'] for j in jobs if content(j['type']) is None]
    print('missing:', ' '.join(miss) if miss else 'none'); sys.exit(1 if miss else 0)

posts = []
pf = os.path.join(OUT, 'posts.json')
if os.path.exists(pf): posts = [p for p in json.load(open(pf, encoding='utf-8')) if p['type'] not in [j['type'] for j in jobs]]
specs = {}; REL = {}
for j in jobs:
    C = content(j['type'])
    if C is not None:
        REL[j['type']] = related(j['type'], DATE, json.dumps(C, ensure_ascii=False))
        specs[j['type']] = add_cta(BUILDERS[j['type']](j, D, C), REL[j['type']])
if '--frames' not in args and specs:   # ask GitHub for all of today's Google voice lines in one go
    prefetch([x for sp in specs.values() for x in (baba_lines(sp) if not sp.get('host') and not OLD else [x for sc in sp['scenes'] for x in ([g['text'] for g in sc['segs']] if 'segs' in sc else [sc.get('voice')])])], tag=f"{DATE}-{'-'.join(specs)}")
for j in jobs:
    t = j['type']; C = content(t)
    if C is None: print('skip (no content):', t); continue
    spec = specs[t]
    work = os.path.join(OUT, t); out = os.path.join(OUT, f'{t}.mp4')
    # Chanda Mama hosts the rashifal videos; Baba ji presents every other type (BJ_OLD_LOOK=1 brings back the 3D look)
    B = build_host if spec.get('host') else (build if OLD else build_baba)
    if '--frames' in args:
        B(spec, out, work, say, VSR, frames_only=True); print('frames:', work); continue
    secs = B(spec, out, work, say, VSR, speed=spec.get('speed', 1.0))
    rel = REL.get(t, [])
    watch = ''.join(f"\n{v['label']}: {v['youtube']}" for v in rel)
    desc = (C['yt_desc'].rstrip() + "\n\n🔔 ऐसी ही रोज़ की जानकारी के लिए बाबा ज्योतिष चैनल को सब्सक्राइब करें और घंटी दबाएँ।"
            + f"\n📞 कुंडली बनवाने, गुण मिलान और ज्योतिषी से सलाह के लिए संपर्क करें: 9729222224\n🌐 https://www.babajyotish.com (🔗 लिंक बायो में)"
            + (f"\n\n▶ यह भी देखें:{watch}" if rel else '')
            + f"\n\nशेयर करें: WhatsApp · Facebook · Instagram\n\nश्रेणी: {CATEGORY[t]}\n\n" + search_block())
    comment = ("🙏 वीडियो कैसा लगा? कमेंट में बताएँ और चैनल को सब्सक्राइब करें 🔔"
               + (f"\n▶ यह भी देखें: {rel[0]['label']} {rel[0]['youtube']}" if rel else '')
               + "\n📞 कुंडली · गुण मिलान · ज्योतिषी से सलाह: 9729222224 | www.babajyotish.com")
    ig_line = f"👉 हमारी प्रोफ़ाइल पर यह भी देखें: {rel[0]['label']}" if rel else ''
    posts.append(dict(type=t, time=j['post'], title=C['yt_title'][:100], description=desc[:4900], tags=yt_tags(C.get('tags', []), json.dumps(C, ensure_ascii=False), DATE), file=f'{t}.mp4', seconds=secs,
                      first_comment=comment, ig_line=ig_line, related=[dict(label=v['label'], youtube=v['youtube']) for v in rel]))
    print(f'{t}: {secs} s → {out}')
if '--frames' not in args:
    json.dump(sorted(posts, key=lambda p: p['time']), open(pf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('posts:', pf)
