"""Baba ज्योतिष video engine: turns a video spec (theme + scenes + narration) into a finished 1080×1920 MP4.

Per scene: the themed background drifts slowly (one continuous move across the whole video), an optional
"wheel" layer turns, soft particles float, and the scene's elements appear one group at a time (fade + rise)
in step with the Hindi voice-over. Music is generated per theme and ducks under the voice."""
import os, json, base64, subprocess, html, math, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from playwright.sync_api import sync_playwright
from engine.three.render3d import render3d
USE_3D = os.environ.get('BJ_3D', '1') != '0'   # set BJ_3D=0 to use the painted backgrounds only

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PHONE = '9729222224'   # contact number shown in every video
ASSETS = os.path.join(ROOT, 'assets')
A = 'file://' + ASSETS
W, H, FPS = 1080, 1920, 30
e = lambda s: html.escape(str(s))

# ---------- fonts ----------
def _ff(name, file, weights=(400,)):
    out = ''
    for w in weights:
        dev = f'{ASSETS}/fonts/{file}-devanagari-{w}-normal.woff2'; lat = f'{ASSETS}/fonts/{file}-latin-{w}-normal.woff2'
        if os.path.exists(dev):
            out += f"@font-face{{font-family:'{name}';src:url(file://{dev}) format('woff2');font-weight:{w};unicode-range:U+0900-097F,U+1CD0-1CFF,U+200C-200D,U+20B9,U+25CC,U+A830-A839,U+A8E0-A8FF}}"
        if os.path.exists(lat):
            out += f"@font-face{{font-family:'{name}';src:url(file://{lat}) format('woff2');font-weight:{w}}}"
    return out
FONTS = (f"@font-face{{font-family:Mukta;src:url({A}/Mukta-Devanagari-Regular.woff2) format('woff2'),url({A}/Mukta-Regular.ttf);font-weight:400}}"
         f"@font-face{{font-family:Mukta;src:url({A}/Mukta-Devanagari-SemiBold.woff2) format('woff2'),url({A}/Mukta-SemiBold.ttf);font-weight:600 700}}"
         f"@font-face{{font-family:Marcellus;src:url({A}/Marcellus-Regular.ttf)}}"
         + _ff('Yatra One', 'yatra-one') + _ff('Rozha One', 'rozha-one') + _ff('Tiro Devanagari Hindi', 'tiro-devanagari-hindi')
         + _ff('Khand', 'khand', (400, 600, 700)) + _ff('Eczar', 'eczar', (400, 600, 700)) + _ff('Martel', 'martel', (400, 600, 700))
         + _ff('Kalam', 'kalam', (400, 700)) + _ff('Amita', 'amita', (400, 700)) + _ff('Laila', 'laila', (400, 600, 700)))

# ---------- themes: look, layers, music ----------
THEMES = {
    # ink: text colour; card: card background; line: card border; acc: accent; head/body fonts
    'dawn':      dict(ink='#fff6e8', soft='#ffe2bf', acc='#ffb347', acc2='#ff7a59', card='rgba(32,12,40,.62)', line='rgba(255,196,120,.55)', head='Yatra One', body='Mukta', kick='#ffd08a', wheel=None, particles='dust', music='tanpura'),
    'cosmos':    dict(ink='#f3f0ff', soft='#cfc8ff', acc='#ffd479', acc2='#9b8cff', card='rgba(10,8,30,.72)', line='rgba(170,160,255,.45)', head='Rozha One', body='Mukta', kick='#b9b0ff', wheel='zodiac', particles='stars', music='cosmic'),
    'diya':      dict(ink='#fff3df', soft='#ffd9a8', acc='#ffb627', acc2='#ff6b35', card='rgba(45,8,6,.74)', line='rgba(255,182,72,.6)', head='Amita', body='Mukta', kick='#ffc76b', wheel='mandala', particles='embers', music='bells'),
    'temple':    dict(ink='#fbf1de', soft='#ead2a8', acc='#e8b54a', acc2='#c7742d', card='rgba(26,16,8,.66)', line='rgba(232,181,74,.55)', head='Tiro Devanagari Hindi', body='Tiro Devanagari Hindi', kick='#e8c983', wheel=None, particles='dust', music='bells'),
    'brass':     dict(ink='#f6f1e1', soft='#d9e7df', acc='#f0c75e', acc2='#4fd1b5', card='rgba(2,26,26,.82)', line='rgba(240,199,94,.55)', head='Khand', body='Mukta', kick='#f0c75e', wheel='astrolabe', wheel_alpha=0.38, wheel_size=1250, particles='dust', music='santoor'),
    'geometry':  dict(ink='#eef2ff', soft='#c9d4ff', acc='#ffd27a', acc2='#7aa2ff', card='rgba(6,12,40,.6)', line='rgba(255,210,122,.5)', head='Martel', body='Mukta', kick='#ffd27a', wheel='flower', particles='sparkle', music='cosmic'),
    'parchment': dict(ink='#3b2412', soft='#6b4a2c', acc='#9c3d10', acc2='#1f5f7a', card='rgba(255,248,230,.72)', line='rgba(120,70,30,.45)', head='Eczar', body='Martel', kick='#8a4a1c', wheel=None, particles='none', music='santoor', light=True),
    'garden':    dict(ink='#14301a', soft='#2c5a33', acc='#b4521a', acc2='#2f7d4a', card='rgba(255,255,240,.78)', line='rgba(47,125,74,.45)', head='Laila', body='Mukta', kick='#2f7d4a', wheel=None, particles='dust', music='santoor', light=True),
}

ICONS = {  # share icons (white glyph on brand colour)
    'wa': ('#25d366', 'M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.3 14.1c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .1-3.3-.8-2.8-1.1-4.5-3.9-4.7-4.1-.1-.2-1.1-1.5-1.1-2.8s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.8 2c.1.1.1.3 0 .5l-.3.5-.4.4c-.1.1-.3.3-.1.6.2.3.7 1.2 1.5 1.9 1 .9 1.9 1.2 2.2 1.3.3.1.4.1.6-.1l.8-1c.2-.3.4-.2.6-.1l1.9.9c.3.1.5.2.5.3.1.1.1.7-.1 1.3z'),
    'fb': ('#1877f2', 'M14 8h3V4h-3c-2.8 0-4.5 1.8-4.5 4.6V11H7v4h2.5v8h4v-8h3l.5-4h-3.5V9c0-.6.4-1 1-1z'),
    'ig': ('linear-gradient(45deg,#f9a03f,#e1306c 55%,#833ab4)', 'M12 7.3A4.7 4.7 0 1 0 16.7 12 4.7 4.7 0 0 0 12 7.3zm0 7.7a3 3 0 1 1 3-3 3 3 0 0 1-3 3zm6-7.9a1.1 1.1 0 1 1-1.1-1.1A1.1 1.1 0 0 1 18 7.1zM21 7a5.4 5.4 0 0 0-1.5-3.6A5.4 5.4 0 0 0 16 2H8a5.4 5.4 0 0 0-3.6 1.4A5.4 5.4 0 0 0 3 7v10a5.4 5.4 0 0 0 1.4 3.6A5.4 5.4 0 0 0 8 22h8a5.4 5.4 0 0 0 3.6-1.4A5.4 5.4 0 0 0 21 17z'),
    'tg': ('#29a9eb', 'M21.4 4.1 18.3 19c-.2 1-.8 1.3-1.7.8l-4.6-3.4-2.2 2.1c-.3.3-.5.5-1 .5l.3-4.7 8.5-7.7c.4-.3-.1-.5-.6-.2L6.5 13 2 11.6c-1-.3-1-1 .2-1.5L20 3.3c.8-.3 1.6.2 1.4.8z'),
    'yt': ('#ff0000', 'M21.6 7.2a2.5 2.5 0 0 0-1.8-1.8C18.2 5 12 5 12 5s-6.2 0-7.8.4A2.5 2.5 0 0 0 2.4 7.2 26 26 0 0 0 2 12a26 26 0 0 0 .4 4.8 2.5 2.5 0 0 0 1.8 1.8C5.8 19 12 19 12 19s6.2 0 7.8-.4a2.5 2.5 0 0 0 1.8-1.8A26 26 0 0 0 22 12a26 26 0 0 0-.4-4.8zM10 15V9l5.2 3z'),
}
def icon(k, size=96):
    bg, d = ICONS[k]
    return f'<span class="ic" style="width:{size}px;height:{size}px;background:{bg}"><svg viewBox="0 0 24 24" width="{int(size*.58)}" height="{int(size*.58)}"><path fill="#fff" d="{d}"/></svg></span>'

TONE = {'शुभ': 'good', 'अति शुभ': 'best', 'मिश्रित': 'mix', 'सावधानी': 'warn', 'best': 'best', 'good': 'good', 'ok': 'mix', 'bad': 'warn'}
SIGN = '♈♉♊♋♌♍♎♏♐♑♒♓'
ELEM = ['#ff6b4a', '#7bc96f', '#ffd166', '#5ec8ff'] * 3   # fire, earth, air, water

def css(t):
    th = THEMES[t]
    light = th.get('light')
    return FONTS + f"""
*{{box-sizing:border-box;margin:0;padding:0}} html,body{{width:{W}px;height:{H}px;overflow:hidden;background:transparent}}
body{{font-family:'{th['body']}',Mukta,sans-serif;color:{th['ink']};position:relative}}
.g{{visibility:hidden}} body.show-all .g{{visibility:visible}}
.brand{{position:absolute;top:92px;left:0;right:0;display:flex;align-items:center;justify-content:center;gap:18px}}
.brand img{{width:84px;height:84px;border-radius:50%;box-shadow:0 0 0 3px {th['acc']},0 6px 24px rgba(0,0,0,.45)}}
.brand b{{font-family:Marcellus,Mukta;font-weight:400;font-size:54px;color:{th['ink']};letter-spacing:1px;text-shadow:0 2px 14px rgba(0,0,0,{'.15' if light else '.6'})}}
.tag{{position:absolute;top:200px;left:0;right:0;text-align:center}}
.tag span{{display:inline-block;font-size:30px;letter-spacing:2px;padding:8px 26px;border-radius:99px;background:{'rgba(255,255,255,.55)' if light else 'rgba(0,0,0,.35)'};border:1px solid {th['line']};color:{th['kick']};font-weight:600}}
.foot{{position:absolute;bottom:300px;left:0;right:0;text-align:center;font-size:34px;color:{th['kick']};font-weight:600;letter-spacing:.5px;text-shadow:0 2px 10px rgba(0,0,0,{'.1' if light else '.6'})}}
.foot .ph{{display:inline-block;margin-bottom:8px;font-size:36px;color:#fff;background:{th['acc2']};padding:6px 22px;border-radius:99px;text-shadow:none;box-shadow:0 6px 20px rgba(0,0,0,.3)}}
.contact{{align-self:center;text-align:center;background:{th['card']};border:2px solid {th['acc']};border-radius:28px;padding:18px 34px}}
.contact b{{display:block;font-size:40px;color:{th['acc']}}} .contact span{{display:block;font-size:56px;font-weight:700;color:{th['ink']};letter-spacing:1px}} .contact small{{display:block;font-size:32px;color:{th['soft']}}}
.main{{position:absolute;left:72px;right:72px;top:290px;bottom:400px;display:flex;flex-direction:column;justify-content:center;gap:30px;transform-origin:50% 50%}}
.kick{{font-size:42px;text-align:center;color:{th['kick']};font-weight:600;letter-spacing:.5px;text-shadow:0 2px 12px rgba(0,0,0,{'.15' if light else '.75'})}}
h1{{font-family:'{th['head']}',Mukta;font-weight:400;font-size:132px;line-height:1.12;text-align:center;color:{th['ink']};text-shadow:{'0 0 16px rgba(255,255,255,.95),0 0 40px rgba(255,255,255,.8)' if light else '0 6px 40px rgba(0,0,0,.7),0 0 60px ' + th['acc'] + '55'}}}
h2{{font-family:'{th['head']}',Mukta;font-weight:400;font-size:76px;line-height:1.18;text-align:center;color:{th['acc']};text-shadow:{'0 0 14px rgba(255,255,255,.95),0 0 30px rgba(255,255,255,.8)' if light else '0 3px 18px rgba(0,0,0,.85),0 0 30px rgba(0,0,0,.5)'}}}
.sub{{font-size:48px;text-align:center;color:{th['soft']};line-height:1.35;text-shadow:0 2px 12px rgba(0,0,0,{'.15' if light else '.75'})}}
.chip{{align-self:center;display:inline-flex;gap:14px;align-items:center;font-size:40px;font-weight:600;padding:12px 34px;border-radius:99px;background:{th['acc']};color:{'#fff' if light else '#22140a'}}}
.card{{background:{th['card']};border:2px solid {th['line']};border-radius:34px;padding:30px 40px;backdrop-filter:blur(6px);box-shadow:0 20px 60px rgba(0,0,0,{'.12' if light else '.35'})}}
.row{{display:flex;justify-content:space-between;align-items:center;gap:24px;padding:18px 6px;border-bottom:1px solid {th['line']}}} .row:last-child{{border-bottom:0}}
.row .k{{font-size:44px;color:{th['kick']};white-space:nowrap;display:flex;align-items:center;gap:14px}}
.row .v{{font-size:48px;font-weight:600;text-align:right;line-height:1.2}} .row .v small{{display:block;font-size:34px;font-weight:400;color:{th['soft']}}}
.dot{{width:18px;height:18px;border-radius:50%;background:{th['acc']};flex:none}}
.row.good .k,.row.best .k{{color:{'#1f7a3d' if light else '#8ff0a4'}}} .row.good .dot,.row.best .dot{{background:#3ccf6e}}
.row.warn .k{{color:{'#b3261e' if light else '#ff9a85'}}} .row.warn .dot{{background:#ff5f4a}} .row.mix .dot{{background:#f2b84b}}
.text{{font-size:58px;line-height:1.5;text-align:center}}
.text.left{{text-align:left}}
.list{{display:flex;flex-direction:column;gap:22px}}
.li{{display:flex;gap:24px;align-items:flex-start;font-size:50px;line-height:1.4}}
.li .n{{flex:none;width:72px;height:72px;border-radius:50%;background:{th['acc']};color:{'#fff' if light else '#22140a'};font-weight:700;font-size:40px;display:grid;place-items:center;margin-top:2px}}
.big{{font-family:'{th['head']}',Mukta;font-size:330px;line-height:1;text-align:center;color:{th['acc']};text-shadow:0 0 80px {th['acc']}88}}
.glyph{{font-family:'DejaVu Sans',serif;font-size:210px;line-height:1;text-align:center}}
.mantra{{font-family:'Tiro Devanagari Hindi','{th['head']}',serif;font-size:70px;line-height:1.55;text-align:center;color:{th['acc']};text-shadow:0 0 30px {th['acc']}66}}
.meta{{display:flex;justify-content:center;gap:20px;flex-wrap:wrap}} .meta span{{font-size:38px;border-radius:20px;padding:12px 26px;background:{'rgba(255,255,255,.6)' if light else 'rgba(255,255,255,.09)'};border:1px solid {th['line']}}}
.tone{{align-self:center;font-size:42px;font-weight:600;padding:10px 34px;border-radius:99px;color:#fff}}
.tone.good,.tone.best{{background:#2f8a50}} .tone.mix{{background:#b07a14}} .tone.warn{{background:#a8322c}}
.slots{{display:grid;grid-template-columns:1fr 1fr;gap:16px}}
.slot{{border-radius:24px;padding:16px 22px;border:2px solid {th['line']};background:{th['card']}}}
.slot b{{display:block;font-size:46px}} .slot span{{font-size:36px;color:{th['soft']}}}
.slot.best,.slot.good{{border-color:#3ccf6e;box-shadow:inset 0 0 0 2px #3ccf6e55}} .slot.best b,.slot.good b{{color:{'#1f7a3d' if light else '#8ff0a4'}}}
.slot.warn b{{color:{'#b3261e' if light else '#ff9a85'}}} .slot.mix b{{color:{th['acc']}}}
.pair{{display:grid;grid-template-columns:1fr;gap:22px}}
.pr{{display:flex;gap:26px;align-items:center}} .pr .gl{{font-family:'DejaVu Sans';font-size:84px;width:110px;text-align:center;flex:none}}
.pr .tx b{{font-size:48px;display:block}} .pr .tx span{{font-size:42px;line-height:1.38;display:block}}
.share{{display:flex;justify-content:center;gap:30px;margin-top:8px}}
.ic{{border-radius:50%;display:grid;place-items:center;box-shadow:0 10px 30px rgba(0,0,0,.35)}}
.share figure{{display:flex;flex-direction:column;align-items:center;gap:12px;font-size:32px;color:{th['ink']};text-shadow:0 2px 10px rgba(0,0,0,{'.1' if light else '.7'})}}
.sub-btn{{align-self:center;display:flex;align-items:center;gap:18px;background:#ff0000;color:#fff;font-size:46px;font-weight:700;padding:18px 44px;border-radius:20px;box-shadow:0 12px 40px rgba(255,0,0,.35)}}
.url{{align-self:center;font-size:46px;font-weight:700;color:{'#fff' if not light else '#fff'};background:{th['acc2']};padding:14px 40px;border-radius:99px}}
"""

def page(theme, tag, body, extra=''):
    return f"""<!doctype html><html lang="hi"><meta charset="utf-8"><style>{css(theme)}</style><body>
<div class="g" data-g="0"><div class="brand"><img src="{A}/favicon.svg"><b>Baba ज्योतिष</b></div>{f'<div class="tag"><span>{e(tag)}</span></div>' if tag else ''}<div class="foot"><span class="ph">📞 कुंडली · गुण मिलान: {PHONE}</span><br>www.babajyotish.com</div></div>
{extra}<div class="main">{body}</div>
<script>
// shrink the content block until it fits between the header and the footer
(async()=>{{await document.fonts.ready;const m=document.querySelector('.main');document.body.classList.add('show-all');let z=1;while((m.scrollHeight>m.clientHeight+2)&&z>0.55){{z-=0.03;m.style.zoom=z;}}document.body.classList.remove('show-all');window.__ready=1;}})();
</script></body></html>"""

# ---------- layouts: each returns html with data-g groups (1..n) in reading order ----------
def L_title(t, s):
    return (f'<div class="g kick" data-g="1">{e(s.get("kicker",""))}</div>' if s.get('kicker') else '') + \
        f'<h1 class="g" data-g="1">{s["title"]}</h1>' + \
        (f'<div class="g sub" data-g="2">{e(s["sub"])}</div>' if s.get('sub') else '') + \
        (f'<div class="g chip" data-g="3">{e(s["chip"])}</div>' if s.get('chip') else '')

def L_rows(t, s):
    rows = ''.join(f'<div class="row g {TONE.get(r[3], "") if len(r) > 3 else ""}" data-g="{2 + i}"><div class="k"><i class="dot"></i>{e(r[0])}</div><div class="v">{e(r[1])}{f"<small>{e(r[2])}</small>" if len(r) > 2 and r[2] else ""}</div></div>' for i, r in enumerate(s['rows']))
    return f'<h2 class="g" data-g="1">{e(s["heading"])}</h2><div class="card g" data-g="1">{rows}</div>'

def L_text(t, s):
    return (f'<h2 class="g" data-g="1">{e(s["heading"])}</h2>' if s.get('heading') else '') + \
        f'<div class="card g" data-g="2"><div class="text">{e(s["text"])}</div></div>' + \
        (f'<div class="meta g" data-g="3">{"".join(f"<span>{e(m)}</span>" for m in s["meta"])}</div>' if s.get('meta') else '')

def L_list(t, s):
    items = ''.join(f'<div class="li g" data-g="{2 + i}"><span class="n">{i + 1}</span><span>{e(x)}</span></div>' for i, x in enumerate(s['items']))
    return f'<h2 class="g" data-g="1">{e(s["heading"])}</h2><div class="card list g" data-g="1">{items}</div>'

def L_rashi(t, s):
    i = s['idx']; col = ELEM[i]
    return f'''<div class="g glyph" data-g="1" style="color:{col};text-shadow:0 0 60px {col}aa">{SIGN[i]}&#xFE0E;</div>
<h1 class="g" data-g="1" style="font-size:112px">{e(s["name"])}</h1>
{f'<div class="g tone {TONE.get(s["tone"], "mix")}" data-g="2">{e(s["toneLabel"])}</div>' if s.get("tone") else ''}
<div class="card g" data-g="2" style="border-color:{col}88"><div class="text" style="font-size:54px">{e(s["text"])}</div></div>
{f'<div class="meta g" data-g="3">{"".join(f"<span>{e(m)}</span>" for m in s["meta"])}</div>' if s.get("meta") else ''}'''

def L_pairs(t, s):  # two or three rashis per scene (gochar, weekly)
    items = ''.join(f'<div class="pr card g" data-g="{2 + k}"><div class="gl" style="color:{ELEM[p["idx"]]}">{SIGN[p["idx"]]}&#xFE0E;</div><div class="tx"><b style="color:{ELEM[p["idx"]]}">{e(p["name"])}</b><span>{e(p["text"])}</span></div></div>' for k, p in enumerate(s['items']))
    return (f'<h2 class="g" data-g="1">{e(s["heading"])}</h2>' if s.get('heading') else '') + f'<div class="pair">{items}</div>'

def L_slots(t, s):
    sl = ''.join(f'<div class="slot g {TONE.get(x["tone"], "")}" data-g="{2 + i // 2}"><b>{e(x["name"])}</b><span>{e(x["from"])} – {e(x["to"])}</span></div>' for i, x in enumerate(s['slots']))
    return f'<h2 class="g" data-g="1">{e(s["heading"])}</h2><div class="slots">{sl}</div>' + (f'<div class="sub g" data-g="6">{e(s["note"])}</div>' if s.get('note') else '')

def L_big(t, s):
    return (f'<div class="g kick" data-g="1">{e(s["kicker"])}</div>' if s.get('kicker') else '') + f'<div class="g big" data-g="1">{e(s["big"])}</div>' + \
        (f'<h2 class="g" data-g="2">{e(s["heading"])}</h2>' if s.get('heading') else '') + (f'<div class="card g" data-g="3"><div class="text">{e(s["text"])}</div></div>' if s.get('text') else '')

def L_mantra(t, s):
    return f'<h2 class="g" data-g="1">{e(s["heading"])}</h2><div class="card g" data-g="2"><div class="mantra">{e(s["mantra"])}</div></div>' + (f'<div class="sub g" data-g="3">{e(s["sub"])}</div>' if s.get('sub') else '')

def L_outro(t, s):
    return f'''<h2 class="g" data-g="1">{e(s.get("heading", "वीडियो अच्छा लगा?"))}</h2>
<div class="sub g" data-g="2">{e(s.get("sub", "परिवार और दोस्तों के साथ शेयर करें"))}</div>
<div class="share g" data-g="3"><figure>{icon("wa")}<figcaption>WhatsApp</figcaption></figure><figure>{icon("fb")}<figcaption>Facebook</figcaption></figure><figure>{icon("ig")}<figcaption>Instagram</figcaption></figure><figure>{icon("tg")}<figcaption>Telegram</figcaption></figure></div>
<div class="contact g" data-g="4"><b>कुंडली बनवाने, गुण मिलान और ज्योतिषी से सलाह के लिए</b><span>📞 {PHONE}</span><small>www.babajyotish.com</small></div>
<div class="sub-btn g" data-g="5">{icon("yt", 64)} सब्सक्राइब करें</div>'''

LAYOUTS = dict(title=L_title, rows=L_rows, text=L_text, list=L_list, rashi=L_rashi, pairs=L_pairs, slots=L_slots, big=L_big, mantra=L_mantra, outro=L_outro)

# ---------- particles (a seamless 6-second loop, drawn at half size) ----------
def particles(path, kind, seed):
    if kind == 'none': return None
    w, h, n_fr = 540, 960, 180
    rng = np.random.default_rng(seed)
    cfg = {'dust': (70, (255, 225, 170), 2, 6, 'drift'), 'stars': (90, (255, 250, 235), 1, 3, 'twinkle'), 'embers': (60, (255, 170, 70), 2, 5, 'rise'), 'sparkle': (60, (255, 220, 140), 1, 4, 'twinkle')}[kind]
    N, col, rmin, rmax, mode = cfg
    xs, ys = rng.uniform(0, w, N), rng.uniform(0, h, N); rs = rng.uniform(rmin, rmax, N); ph = rng.uniform(0, 2 * math.pi, N); sp = rng.integers(1, 3, N)
    sprites = {}
    def spr(r):
        r = int(round(r))
        if r not in sprites:
            s = r * 6; im = Image.new('L', (s, s), 0); d = ImageDraw.Draw(im); d.ellipse((s / 2 - r, s / 2 - r, s / 2 + r, s / 2 + r), fill=255); im = im.filter(ImageFilter.GaussianBlur(r * 0.9))
            sprites[r] = im
        return sprites[r]
    tmp = path + '.tmp.mov'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-', '-c:v', 'qtrle', tmp], stdin=subprocess.PIPE)
    for f in range(n_fr):
        t = f / n_fr; alpha = Image.new('L', (w, h), 0)
        for i in range(N):
            if mode == 'drift': x = (xs[i] + 40 * sp[i] * t * 2 * math.pi / (2 * math.pi)) % w; y = (ys[i] - 60 * sp[i] * t) % h; a = 0.55 + 0.45 * math.sin(2 * math.pi * t + ph[i])
            elif mode == 'rise': x = (xs[i] + 14 * math.sin(2 * math.pi * t * sp[i] + ph[i])) % w; y = (ys[i] - h * t * sp[i] / 2) % h; a = 0.6 + 0.4 * math.sin(4 * math.pi * t + ph[i])
            else: x, y = xs[i], ys[i]; a = max(0, math.sin(2 * math.pi * t * sp[i] + ph[i])) ** 2
            s = spr(rs[i]); m = s.point(lambda v, a=a: int(v * a * 0.9)); alpha.paste(m, (int(x - s.width / 2), int(y - s.height / 2)), m)
        frame = Image.merge('RGBA', (Image.new('L', (w, h), col[0]), Image.new('L', (w, h), col[1]), Image.new('L', (w, h), col[2]), alpha))
        p.stdin.write(frame.tobytes())
    p.stdin.close(); p.wait(); os.replace(tmp, path); return path

# ---------- music per theme ----------
def music(dur, style, seed, sr=44100):
    t = np.arange(int(sr * dur)) / sr; rng = np.random.default_rng(seed); sig = np.zeros_like(t)
    base = {'tanpura': 130.81, 'cosmic': 110.0, 'bells': 146.83, 'santoor': 130.81}[style]
    def pluck(f0, start, dec=1.6, amp=0.4, harm=8):
        st = int(start * sr); n = min(len(t) - st, int(sr * dec * 4))
        if n <= 0: return
        tt = np.arange(n) / sr; env = np.exp(-tt / dec * 2.2) * (1 - np.exp(-tt * 300))
        sig[st:st + n] += amp * env * sum(np.sin(2 * np.pi * f0 * k * tt + rng.uniform(0, 6)) / k ** 1.4 for k in range(1, harm))
    drone = sum(np.sin(2 * np.pi * base * k * t) * .05 / k for k in (1, 2, 3, 4)) * (0.7 + 0.3 * np.sin(2 * np.pi * t / 11))
    drone += np.sin(2 * np.pi * base * 1.5 * t) * .03 * (0.6 + 0.4 * np.sin(2 * np.pi * t / 7 + 1))
    sig += drone
    if style == 'tanpura':
        for k, (f, off) in enumerate([(base * .75, 0), (base, .65), (base, 1.3), (base / 2, 1.95)]):
            for s0 in np.arange(off, dur, 2.6): pluck(f, s0, 1.8, .45)
    elif style == 'cosmic':
        chords = [[1, 1.25, 1.5], [0.889, 1.125, 1.333], [0.8, 1, 1.2], [0.889, 1.111, 1.333]]
        for i, s0 in enumerate(np.arange(0, dur, 6)):
            st = int(s0 * sr); n = min(len(t) - st, int(sr * 7)); tt = np.arange(n) / sr; env = np.sin(np.pi * np.clip(tt / 7, 0, 1)) ** 2
            for r in chords[i % 4]: sig[st:st + n] += .06 * env * (np.sin(2 * np.pi * base * 2 * r * tt) + .3 * np.sin(2 * np.pi * base * 4 * r * tt + .5))
        for s0 in np.arange(1.5, dur, 3.1): pluck(base * 4 * [1, 1.125, 1.5, 1.667, 2][rng.integers(0, 5)], s0, 1.2, .05, 3)
    elif style == 'bells':
        for s0 in np.arange(0.3, dur, 4.2):
            f = base * 4 * [1, 1.5, 1.335][rng.integers(0, 3)]; st = int(s0 * sr); n = min(len(t) - st, int(sr * 4)); tt = np.arange(n) / sr
            sig[st:st + n] += .18 * np.exp(-tt * 1.1) * (np.sin(2 * np.pi * f * tt) + .6 * np.sin(2 * np.pi * f * 2.76 * tt) + .4 * np.sin(2 * np.pi * f * 5.4 * tt) * np.exp(-tt * 3))
        for k, (f, off) in enumerate([(base * .75, 0), (base, .65), (base, 1.3), (base / 2, 1.95)]):
            for s0 in np.arange(off, dur, 2.6): pluck(f, s0, 1.8, .3)
    elif style == 'santoor':
        scale = [1, 1.125, 1.25, 1.5, 1.667, 2, 2.25, 2.5]  # Bhupali-like pentatonic
        i = 0
        for s0 in np.arange(0.2, dur, 0.42):
            if rng.random() < 0.82: pluck(base * 2 * scale[(i + rng.integers(-1, 2)) % len(scale)], s0, 0.6, .12, 5)
            i = (i + rng.integers(-1, 3)) % len(scale)
    sig += np.exp(-t * 1.5) * .35 * (np.sin(2 * np.pi * base * 4 * t) + .5 * np.sin(2 * np.pi * base * 8 * t))
    fade = np.minimum(1, np.minimum(t / 1.5, (dur - t) / 2.0)); sig = sig * fade
    return (sig / max(1e-6, np.max(np.abs(sig))) * 0.32).astype(np.float32)

# ---------- render ----------
def build(spec, out_path, work, say, VSR, speed=1.0, limit=170, frames_only=False, page_cb=None):
    """spec: {theme, tag, art:{...}, scenes:[{layout, voice, min, ...}], music?, particles?}"""
    os.makedirs(work, exist_ok=True)
    th = THEMES[spec['theme']]
    scenes = spec['scenes']
    # 1) art + scene pictures
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--allow-file-access-from-files'])
        pg = b.new_page(viewport={'width': W, 'height': H})
        art_html = os.path.join(work, 'art.html')
        open(art_html, 'w').write(f'<!doctype html><meta charset=utf-8><style>{FONTS}</style><body><div style="font-family:Martel;position:absolute;opacity:0">क ♈</div><script src="file://{ROOT}/engine/art.js"></script>')
        pg.goto('file://' + art_html)
        art = dict(spec.get('art', {})); wheel = art.pop('wheel', th['wheel'])
        r = pg.evaluate('([t,o])=>paint(t,o)', [art.pop('paint', spec['theme']), {**art, 'wheel': wheel, 'wheelSize': th.get('wheel_size', 1500)}])
        open(os.path.join(work, 'bg.jpg'), 'wb').write(base64.b64decode(r['bg'].split(',')[1]))
        if r['wheel']: open(os.path.join(work, 'wheel.png'), 'wb').write(base64.b64decode(r['wheel'].split(',')[1]))
        groups = []
        for i, s in enumerate(scenes):
            hp = os.path.join(work, f's{i:02d}.html')
            open(hp, 'w', encoding='utf-8').write(page(spec['theme'], spec.get('tag', ''), LAYOUTS[s['layout']](spec['theme'], s)))
            pg.goto('file://' + hp); pg.wait_for_function('window.__ready === 1', timeout=15000)
            n = pg.evaluate('Math.max(...[...document.querySelectorAll(".g")].map(x=>+x.dataset.g))')
            gl = []
            for g in range(0, n + 1):
                pg.evaluate(f'document.querySelectorAll(".g").forEach(x=>x.style.visibility=(+x.dataset.g==={g})?"visible":"hidden")')
                f = os.path.join(work, f's{i:02d}_g{g}.png'); pg.screenshot(path=f, omit_background=True); gl.append((g, f))
            groups.append(gl)
            if frames_only:  # a full preview of the scene on its background
                pg.evaluate('document.querySelectorAll(".g").forEach(x=>x.style.visibility="visible")')
                pg.screenshot(path=os.path.join(work, f'prev_{i:02d}.png'), omit_background=True)
        b.close()
    world = (spec['theme'], {k: v for k, v in dict(spec.get('art', {})).items() if k in ('planet', 'eclipse', 'hue', 'seed')})
    if frames_only:
        bgp = os.path.join(work, 'bg.jpg')
        if USE_3D:
            try: render3d(world[0], world[1], 60, os.path.join(work, 'w3d'), stills=[12]); bgp = os.path.join(work, 'w3d_0.jpg')
            except Exception as ex: print('3D preview failed, painted background:', ex)
        bg = Image.open(bgp).convert('RGB').resize((W, H), Image.LANCZOS).convert('RGBA')
        for i in range(len(scenes)):
            fg = Image.open(os.path.join(work, f'prev_{i:02d}.png')); im = bg.copy()
            if bgp.endswith('bg.jpg') and os.path.exists(os.path.join(work, 'wheel.png')):
                wl = Image.open(os.path.join(work, 'wheel.png')); wl.putalpha(wl.getchannel('A').point(lambda v: int(v * th.get('wheel_alpha', 0.75)))); im.alpha_composite(wl, ((W - wl.width) // 2, int(H * 0.5 - wl.height / 2)))
            im.alpha_composite(fg); im.convert('RGB').save(os.path.join(work, f'prev_{i:02d}.jpg'), quality=88)
        return None
    # 2) voice (decides each scene's length); stay under the Shorts limit
    for attempt in range(3):
        clips, durs = [], []
        for s in scenes:
            a = say(s['voice'], speed) if s.get('voice') else np.zeros(0, np.float32)
            clips.append(a); durs.append(round(max(s.get('min', 3.5), 0.6 + len(a) / VSR + 0.55), 2))
        if sum(durs) <= limit: break
        speed = round(speed * sum(durs) / (limit - 6), 3); print(spec.get('name'), 'too long', round(sum(durs), 1), 's → speed', speed)
    T = sum(durs)
    if T > 178: raise SystemExit(f'{spec.get("name")}: {T:.0f} s is over the Shorts limit; shorten the texts')
    # 3) shared layers
    pk = spec.get('particles', th['particles']); cache = os.path.join(ROOT, 'cache'); os.makedirs(cache, exist_ok=True)
    part = os.path.join(cache, f'particles-{pk}.mov') if pk != 'none' else None
    if part and not os.path.exists(part): particles(part, pk, 7)
    has_wheel = os.path.exists(os.path.join(work, 'wheel.png'))
    # 4) one continuous background: the type's 3D world (or, if that fails, the painted art drifting), then one file per scene
    base = os.path.join(work, 'base.mp4'); tmpb = base[:-4] + '.tmp.mp4'; done3d = False
    if USE_3D:
        try: render3d(world[0], world[1], T, base); done3d = True
        except Exception as ex: print('3D background failed, using the painted one:', ex)
    BW, BH = 720, 1280
    if not done3d:
        BW, BH = 720, 1280   # the soft, moving background is drawn at 720p and scaled up under the sharp text
        Image.open(os.path.join(work, 'bg.jpg')).resize((BW, BH), Image.LANCZOS).save(os.path.join(work, 'bg720.jpg'), quality=95)
        inp = ['-loop', '1', '-framerate', str(FPS), '-t', f'{T:.2f}', '-i', os.path.join(work, 'bg720.jpg')]
        fc = [f"[0:v]scale=w='trunc({BW}*(1.10+0.07*t/{T:.3f})/2)*2':h=-2:eval=frame:flags=bilinear,crop={BW}:{BH}:x='(iw-{BW})/2+19*sin(t/6)':y='(ih-{BH})/2+13*cos(t/8)'[v0]"]
        last, k = 'v0', 1
        if has_wheel:  # the wheel turns very slowly, so 10 pictures a second are drawn here and reused
            wl = Image.open(os.path.join(work, 'wheel.png')).convert('RGBA'); wl = wl.resize((wl.width * 2 // 3, wl.height * 2 // 3), Image.LANCZOS)
            a = th.get('wheel_alpha', 0.75); wl.putalpha(wl.getchannel('A').point(lambda v: int(v * a)))
            wmov = os.path.join(work, 'wheel.mov'); pw = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{wl.width}x{wl.height}', '-r', '10', '-i', '-', '-c:v', 'qtrle', wmov], stdin=subprocess.PIPE)
            for f in range(int(T * 10) + 2): pw.stdin.write(wl.rotate(-math.degrees(f / 10 * 0.035), resample=Image.BILINEAR).tobytes())
            pw.stdin.close(); pw.wait()
            inp += ['-i', wmov]
            fc.append(f"[{last}][{k}:v]overlay=x=(W-w)/2:y=H*0.5-h/2:eof_action=repeat[v{k}]"); last = f'v{k}'; k += 1
        if part:
            inp += ['-stream_loop', '-1', '-i', part]
            fc.append(f"[{k}:v]scale={BW}:{BH}:flags=bilinear,format=rgba[pt]"); fc.append(f"[{last}][pt]overlay=0:0:shortest=0[v{k}]"); last = f'v{k}'; k += 1
        fc.append(f"[{last}]trim=duration={T:.2f},format=yuv420p[out]")
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *inp, '-filter_complex', ';'.join(fc), '-map', '[out]', '-r', str(FPS), '-t', f'{T:.2f}',
                        '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmpb], check=True)
        os.replace(tmpb, base)
    lst, start = [], 0.0
    for i, (dur, gl) in enumerate(zip(durs, groups)):
        fin = os.path.join(work, f'scene{i:02d}.mp4'); tmp = fin[:-4] + '.tmp.mp4'
        inp = ['-ss', f'{start:.3f}', '-t', f'{dur:.3f}', '-i', base]
        fc, last, k = [f"[0:v]scale={W}:{H}:flags=lanczos,format=yuv420p[b0]"], 'b0', 1
        for j, (g, f) in enumerate(gl):
            im = Image.open(f); bb = im.getchannel('A').getbbox()
            if not bb: continue
            x0, y0 = max(0, bb[0] - 4), max(0, bb[1] - 4); crop = f[:-4] + '_c.png'; im.crop((x0, y0, min(W, bb[2] + 4), min(H, bb[3] + 4))).save(crop)
            inp += ['-loop', '1', '-framerate', str(FPS), '-t', f'{dur:.3f}', '-i', crop]
            a0 = 0.0 if g == 0 else 0.18 + (g - 1) * 0.42
            fo = '' if g == 0 else f",fade=t=out:st={dur - 0.32:.2f}:d=0.3:alpha=1"
            fi = f"fade=t=in:st={a0:.2f}:d=0.45:alpha=1," if (g != 0 or i == 0) else ''
            fc.append(f"[{k}:v]format=rgba,{fi}null{fo}[g{k}]")
            yexpr = f'{y0}' if g == 0 else f"{y0}+if(lt(t,{a0:.2f}),46,if(lt(t,{a0 + 0.55:.2f}),46*pow(1-(t-{a0:.2f})/0.55,2),0))"
            fc.append(f"[{last}][g{k}]overlay=x={x0}:y='{yexpr}':eval=frame[v{k}]"); last = f'v{k}'; k += 1
        fc.append(f"[{last}]format=yuv420p[out]")
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *inp, '-filter_complex', ';'.join(fc), '-map', '[out]', '-r', str(FPS), '-t', f'{dur:.3f}',
                        '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], check=True)
        os.replace(tmp, fin); lst.append(f"file '{fin}'"); start += dur
    # 5) sound: voice + ducked music
    sr = 44100; voice = np.zeros(int(T * sr) + sr, np.float32); pos = 0.0
    for a, d in zip(clips, durs):
        if len(a):
            v = np.interp(np.arange(int(len(a) * sr / VSR)) / sr, np.arange(len(a)) / VSR, a).astype(np.float32)
            st = int((pos + 0.6) * sr); voice[st:st + len(v)] += v
        pos += d
    mus = music(T + 1, spec.get('music', th['music']), 3)[:len(voice)]
    env = np.convolve((np.abs(voice) > 0.02).astype(np.float32), np.ones(int(sr * .25), np.float32) / int(sr * .25), 'same')
    env = np.convolve(np.minimum(1, env * 4), np.ones(int(sr * .3), np.float32) / int(sr * .3), 'same')
    mixd = mus * (1 - 0.72 * np.minimum(1, env)) + voice * 0.85; mixd = mixd / max(1, np.max(np.abs(mixd)) / 0.97)
    wav = os.path.join(work, 'mix.wav')
    with wave.open(wav, 'w') as w_: w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(sr); w_.writeframes((mixd * 32767).astype(np.int16).tobytes())
    open(os.path.join(work, 'list.txt'), 'w').write('\n'.join(lst))
    silent = os.path.join(work, 'video.mp4'); tmp = out_path[:-4] + '.tmp.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', os.path.join(work, 'list.txt'), '-c', 'copy', silent], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', silent, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
                    '-ar', '48000', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, out_path)
    return round(T, 1)
