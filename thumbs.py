#!/usr/bin/env python3
"""Cover pictures so every post shows clearly what the video is about (owner's wish, 8 Dec 2026).

  python3 thumbs.py DATE                 covers for out/DATE/<type>.mp4 → out/DATE/<type>_cover.jpg (1080x1920)
  python3 thumbs.py image IMG OUT "headline" "sub" [wide]   a cover from any picture (wide = 1280x720 YouTube)

A cover = the video's clearest frame (its title screen, after the entrance) with a big headline band:
the headline in large gold letters, the date/sub line under it, and the Baba ज्योतिष brand."""
import os, sys, json, subprocess, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine.video import FONTS, A
ROOT = os.path.dirname(os.path.abspath(__file__))
# where the title screen is fully visible in each look (seconds)
FRAME_AT = {'chanda': 2.5, 'baba': 2.5}   # the title is on screen from the first second (10 Dec 2026)
HEAD = {'panchang': 'आज का पंचांग', 'rashifal': 'आज का राशिफल', 'choghadiya': 'आज का चौघड़िया', 'weekly': 'साप्ताहिक राशिफल', 'monthly': 'मासिक राशिफल',
        'yearly': None, 'vrat': None, 'festival': None, 'gochar': None, 'eclipse': None, 'learn': None, 'nakshatra': None,
        'numerology': None, 'mantra': None, 'remedy': None, 'faq': None, 'problem': None, 'promo': None}

def page(bg, headline, sub, wide, fade=False, top=960):
    W, H = (1280, 720) if wide else (1080, 1920)
    e = html.escape
    if wide:
        body = (f'<img class="bg" src="{bg}"><div class="shade"></div><div class="t"><b>{e(headline)}</b><i>{e(sub).replace(chr(10), "<br>")}</i></div>'
                f'<div class="brand"><img src="{A}/favicon.svg">Baba ज्योतिष</div>')
        css = (".bg{position:absolute;left:0;top:0;height:720px;width:auto}.shade{position:absolute;inset:0;background:linear-gradient(90deg,rgba(0,0,0,0) 30%,rgba(18,4,30,.92) 58%)}"
               ".t{position:absolute;right:40px;top:120px;width:640px;text-align:center}"
               ".t b{display:block;font:400 150px/1.05 'Yatra One';background:linear-gradient(#fff3b0,#ffb020 50%,#e0400a);-webkit-background-clip:text;color:transparent;padding-bottom:20px;filter:drop-shadow(0 0 20px rgba(255,120,20,.8)) drop-shadow(0 6px 0 #2a0602)}"
               ".t i{display:block;font:700 46px/1.25 Mukta,'DejaVu Sans',sans-serif;font-style:normal;color:#fff;text-shadow:0 3px 10px #000;margin-top:6px}"
               ".brand{position:absolute;right:30px;bottom:24px;display:flex;align-items:center;gap:10px;font:700 34px Mukta,'DejaVu Sans',sans-serif;color:#fff}.brand img{width:52px}")
    else:
        body = (f'<img class="bg" src="{bg}">' + ('<div class="fade"></div>' if fade else '') + f'<div class="band"><b>{e(headline)}</b><i>{e(sub).replace(chr(10), "<br>")}</i></div>'
                f'<div class="brand"><img src="{A}/favicon.svg">Baba ज्योतिष</div>')
        css = (".bg{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover}.fade{position:absolute;left:0;right:0;top:"+str(top-140)+"px;bottom:0;background:linear-gradient(rgba(8,4,26,0),rgba(8,4,26,.97) 160px)}"
               ".band{position:absolute;left:40px;right:40px;top:"+str(top)+"px;text-align:center;background:linear-gradient(160deg,rgba(40,8,60,.94),rgba(10,4,24,.94));border:6px solid #f2c24e;border-radius:44px;padding:34px 20px 40px;box-shadow:0 0 60px rgba(255,170,60,.6)}"
               ".band b{display:block;font:400 128px/1.12 'Yatra One';background:linear-gradient(#fff3b0,#ffc030 55%,#ff7a1a);-webkit-background-clip:text;color:transparent;padding-bottom:14px}"
               ".band i{display:block;font:700 58px/1.2 Mukta,'DejaVu Sans',sans-serif;font-style:normal;color:#fff}"
               ".brand{position:absolute;left:0;right:0;top:"+str(min(1780, top+540))+"px;display:flex;justify-content:center;align-items:center;gap:14px;font:700 52px Mukta,'DejaVu Sans',sans-serif;color:#fff;text-shadow:0 3px 10px #000}.brand img{width:76px}")
    return W, H, f'<!doctype html><html><head><meta charset=utf-8><style>{FONTS}*{{margin:0;padding:0}}html,body{{width:{W}px;height:{H}px;overflow:hidden;background:#000}}{css}</style></head><body>{body}</body></html>'

def render(bg_path, out, headline, sub, wide=False, fade=False, top=960):
    from playwright.sync_api import sync_playwright
    W, H, h = page('file://' + os.path.abspath(bg_path), headline, sub, wide, fade, top)
    hp = out + '.html'; open(hp, 'w', encoding='utf-8').write(h)
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--allow-file-access-from-files']); pg = b.new_page(viewport={'width': W, 'height': H})
        pg.goto('file://' + hp); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
        pg.screenshot(path=out, type='jpeg', quality=90); b.close()
    os.remove(hp); return out

def frame(video, t, out):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', video, '-frames:v', '1', '-q:v', '2', out], check=True)
    return out

def covers(date):
    od = os.path.join(ROOT, 'out', date); posts = json.load(open(os.path.join(od, 'posts.json'), encoding='utf-8'))
    plan = json.load(open(os.path.join(od, 'plan.json'), encoding='utf-8'))
    for p in posts:
        t = p['type']; base = p.get('base') or t; v = os.path.join(od, p['file'])
        if not os.path.exists(v): continue
        chanda = base in ('rashifal', 'weekly', 'monthly', 'yearly')
        title = p['title'].replace('#shorts', '').strip()
        import re
        if p.get('part'):   # rashifal in three parts: the four rashi names are the headline
            headline = title.split(' राशिफल')[0].replace(', ', ' · ')
        else:
            headline = HEAD.get(base) or title.split('|')[0].strip()
            headline = re.sub(r'\s*\d{1,2}\s+\S+\s+\d{4}', '', headline).strip()        # the date goes in the sub line
            if len(headline) > 30 and p.get('hook_text') and len(p['hook_text']) <= 34: headline = p['hook_text']   # a cut title reads badly (18 Dec 2026)
            if len(headline) > (34 if headline == p.get('hook_text') else 30): headline = headline[:30].rsplit(' ', 1)[0]   # a hook_text of up to 34 is kept whole (25 Dec 2026)
        sub = (plan.get('dateHi', '') + (' · आज का राशिफल' if p.get('part') else '')) if base in ('panchang', 'rashifal', 'choghadiya') else (title.split('|')[1].strip() if '|' in title else plan.get('dateHi', ''))
        bg = frame(v, FRAME_AT['chanda' if chanda else 'baba'], os.path.join(od, f'{t}_frame.jpg'))
        render(bg, os.path.join(od, f'{t}_cover.jpg'), headline, (sub if len(sub) <= 40 else (sub[:40].rsplit(',', 1)[0] if ',' in sub[:40] else sub[:40].rsplit(' ', 1)[0]).rstrip(',;:·| ')), fade=True, top=960 if chanda else 905); os.remove(bg)
        print('cover:', t, headline, '·', sub)

if __name__ == '__main__':
    if sys.argv[1] == 'image': render(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], len(sys.argv) > 6)
    else: covers(sys.argv[1])
