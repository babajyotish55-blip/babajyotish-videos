#!/usr/bin/env python3
"""Today's article: python3 blog.py DATE
Reads out/DATE/content/blog.json (written by Claude), draws a cover in the style of the video it is based on,
and puts both in inbox/ (inbox/index.json lists them). The website imports it at publish time (09:00 IST)."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zlib, builtins; builtins.hash = lambda s: zlib.crc32(str(s).encode())
from engine.builders import BUILDERS
from engine.cover import cover

ROOT = os.path.dirname(os.path.abspath(__file__)); DATE = sys.argv[1]; OUT = os.path.join(ROOT, 'out', DATE)
plan = json.load(open(os.path.join(OUT, 'plan.json'), encoding='utf-8')); D = json.load(open(os.path.join(OUT, 'data.json'), encoding='utf-8'))
B = json.load(open(os.path.join(OUT, 'content', 'blog.json'), encoding='utf-8'))
slug = B['slug'].lower(); assert re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', slug) and len(slug) <= 90, 'slug: lowercase English words joined by -'
assert 3 <= len(B['title']) <= 160 and len(B.get('excerpt', '')) <= 320 and len(B.get('meta_description', '')) <= 170, 'title/excerpt/meta too long'
words = len(re.findall(r'\S+', B['body'])); assert words >= 450, f'article too short ({words} words)'
# cover in the style of the video the article is based on
basis = plan['blog']['basedOn']; job = next((j for j in plan['jobs'] if j['type'] == basis), None)
C = json.load(open(os.path.join(OUT, 'content', f'{basis}.json'), encoding='utf-8')) if os.path.exists(os.path.join(OUT, 'content', f'{basis}.json')) else None
theme, art = 'parchment', {'seed': 7}
if job and C:
    try: spec = BUILDERS[basis](job, D, C); theme, art = spec['theme'], dict(spec.get('art', {}))
    except Exception as e: print('cover style fallback:', e)
os.makedirs(os.path.join(ROOT, 'inbox', 'blog'), exist_ok=True); os.makedirs(os.path.join(ROOT, 'inbox', 'covers'), exist_ok=True)
cv = f'inbox/covers/{DATE}-{slug}.jpg'; cover(theme, art, B['title'], B.get('kicker', 'Baba ज्योतिष'), os.path.join(ROOT, cv))
art_file = f'inbox/blog/{DATE}-{slug}.json'
doc = {k: B[k] for k in ('slug', 'title', 'excerpt', 'body', 'tags', 'category', 'meta_description', 'share_tagline') if k in B}
doc.update(slug=slug, lang='hi', cover=cv)
json.dump(doc, open(os.path.join(ROOT, art_file), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
idx_p = os.path.join(ROOT, 'inbox', 'index.json'); idx = json.load(open(idx_p, encoding='utf-8')) if os.path.exists(idx_p) else {'items': []}
idx['items'] = [x for x in idx['items'] if x['id'] != f'blog-{DATE}-{slug}'][-59:] + [{'id': f'blog-{DATE}-{slug}', 'type': 'blog', 'file': art_file, 'publish_at': f"{DATE}T{plan['blog']['publish']}:00+05:30", 'title': B['title']}]
json.dump(idx, open(idx_p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'article: {words} words → {art_file}, cover {cv}, publishes {DATE} {plan["blog"]["publish"]} IST')
