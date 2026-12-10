"""Baba ज्योतिष theme: Baba ji (an avatar on a floating lotus, rotating halo) presents the video.
Used for every type except the Chanda Mama rashifal videos (rashifal, weekly, monthly, yearly).

It takes the same spec as engine.video.build (from engine/builders.py) — scenes with layout title / rows / text /
list / slots / big / mantra / pairs / outro — so the content files and builders stay the same.

Look (approved by the owner on 7 Dec 2026):
  - miracle (chamatkaar) entrance: darkness, a pillar of light, a flash and sparkles, then Baba ji appears
  - halo rotates behind his head; he floats gently on a pink lotus with a golden aura; lip-synced mouth, blinking
  - a white-gold flash and a sparkle burst at every change of screen
  - backgrounds: revolving navagraha planets over teal / purple / orange / red, painted temples and trees at the bottom;
    the first and last screens are a dusk sky over the temples
  - Rahu appears wherever Rahu kaal is shown
  - Google voice (voice.py), light background music ducked under the voice, captions with the spoken word highlighted
"""
import os, re, json, math, subprocess, wave
import numpy as np
from html import escape as e
from playwright.sync_api import sync_playwright
from engine.video import FONTS, A, music
from engine.host import whoosh, chime, lipsync
from engine.baba.character import baba_svg
from engine.baba.rahu import rahu_svg

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1080, 1920, 30
SKY = 'file://' + os.path.join(ROOT, 'assets', 'baba_skyline.png')
INTRO, GAP, SGAP, FLASH0 = 0.3, 0.5, 0.2, 0.5   # hook from the first second (was a 2.6 s dark entrance; half the viewers swiped away)
COLS = {'teal': ('#1f8a8a', '#0b3b48'), 'purple': ('#7a3f9a', '#2e1240'), 'orange': ('#d9772a', '#7a2e0c'), 'red': ('#a8323a', '#4a0c16')}
CYCLE = ['teal', 'purple', 'orange', 'red']
START = {'dawn': 0, 'brass': 0, 'diya': 2, 'temple': 3, 'cosmos': 1, 'geometry': 1, 'parchment': 1, 'garden': 0}
MUSIC = {'dawn': 'tanpura', 'brass': 'santoor', 'diya': 'bells', 'temple': 'bells', 'cosmos': 'cosmic', 'geometry': 'santoor', 'parchment': 'santoor', 'garden': 'santoor'}
RASHI_G = '♈♉♊♋♌♍♎♏♐♑♒♓'


def sentences(text):
    return [x.strip() for x in re.findall(r'[^।?!]+[।?!]?', text or '') if x.strip()]


def lines(spec):
    """every sentence that will be spoken (for voice.prefetch)"""
    return [s for sc in spec['scenes'] for s in sentences(sc.get('voice'))]


# ---------- pieces of the page ----------
import random as _r
_r.seed(5)
STARS = ''.join(f'<circle cx="{_r.random()*1080:.0f}" cy="{_r.random()*1200:.0f}" r="{_r.random()*2.2+0.6:.1f}" fill="#fff" opacity="{_r.random()*0.5+0.2:.2f}"/>' for _ in range(140))


def land_bg():
    return ('<svg class="bgsvg" viewBox="0 0 1080 1920" preserveAspectRatio="xMidYMid slice">'
            '<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a1240"/><stop offset=".3" stop-color="#6a2a5a"/><stop offset=".55" stop-color="#c0566a"/><stop offset=".72" stop-color="#f4a261"/><stop offset="1" stop-color="#f6c98a"/></linearGradient></defs>'
            f'<rect width="1080" height="1920" fill="url(#sky)"/><g opacity=".7">{STARS}</g>'
            '<circle cx="540" cy="1330" r="230" fill="#ffd98a" opacity=".45"/><circle cx="540" cy="1330" r="140" fill="#ffe6a8" opacity=".95"/></svg>'
            '<canvas class="pl" data-a=".55" data-cy="470" data-k=".95" width="1080" height="1200"></canvas>'
            f'<img class="skyline" src="{SKY}">')


def planet_bg(name):
    c1, c2 = COLS[name]
    return (f'<svg class="bgsvg" viewBox="0 0 1080 1920"><defs><radialGradient id="rg{name}" cx="50%" cy="40%" r="75%"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></radialGradient></defs>'
            f'<rect width="1080" height="1920" fill="url(#rg{name})"/><g>{STARS}</g></svg>'
            '<canvas class="pl" data-a=".9" data-cy="600" data-k="1" width="1080" height="1200"></canvas>'
            f'<img class="skyline" src="{SKY}"><div class="mist" style="background:linear-gradient(rgba(0,0,0,0),{c2}88 40%,rgba(0,0,0,0))"></div>')


def fsize(text, sizes=((70, 64), (120, 58), (190, 54), (260, 49), (340, 45), (9999, 41))):
    n = len(text or '')
    return next(s for lim, s in sizes if n <= lim)


def anim(t, k='pop', extra=''):
    return f'class="anim {extra}" data-t="{t:.2f}" data-k="{k}"'


def words_html(text, cls='kw'):
    out = []
    for para in str(text).split('\n'):
        if not para.strip(): out.append('<br><br>'); continue
        out.append(' '.join(f'<span class="{cls}">{e(w)}</span>' for w in para.split()))
    return ' '.join(out)


def scene_html(sc, i, side, cue):
    """HTML of one scene's content (everything except background, Baba and captions)."""
    L = sc['layout']; h = []
    if sc.get('heading') and L not in ('title', 'outro', 'big', 'mantra'):
        h.append(f'<div {anim(0, "drop", "head")}>{e(sc["heading"])}</div>')
    if L == 'title':
        if sc.get('kicker'): h.append(f'<div {anim(0.05, "drop", "pill")}>{e(sc["kicker"])}</div>')
        tt = sc['title']; n = len(re.sub('<[^>]+>', '', tt))
        fs = 150 if n <= 12 else 124 if n <= 20 else 100 if n <= 32 else 84
        h.append(f'<div {anim(0.25, "pop", "title")} style="font-size:{fs}px">{tt}</div>')
        if sc.get('sub'): h.append(f'<div {anim(0.7, "fade", "tsub")}>{e(sc["sub"])}</div>')
        if sc.get('chip'): h.append(f'<div {anim(1.0, "pop", "chip")}>{e(sc["chip"])}</div>')
        if 'राहु' in (sc.get('voice') or '') + tt:
            h.append(f'<div {anim(cue("राहु", 1.2), "pop", "rahuside")}>{rahu_svg(260, uid=f"rt{i}")}<div class="rlabel">राहु</div></div>')
    elif L == 'rows':
        rows = []
        for k, r in enumerate(sc['rows']):
            lab, val, sub = r[0], r[1], (r[2] if len(r) > 2 else ''); tone = r[3] if len(r) > 3 else ''
            rahu = f'<span class="rmini">{rahu_svg(86, uid=f"rr{i}{k}")}</span>' if 'राहु' in lab else ''
            rows.append(f'<div {anim(0.35 + k * 0.4, "slide", "row " + tone)}><div class="rl">{rahu}{e(lab)}</div><div class="rv">{e(val)}{f"<small>{e(sub)}</small>" if sub else ""}</div></div>')
        h.append(f'<div class="card rows">{"".join(rows)}</div>')
    elif L == 'text':
        txt = sc.get('text', '')
        h.append(f'<div {anim(0.2, "rise", "card textc")} style="font-size:{fsize(txt)}px">{words_html(txt)}</div>')
    elif L == 'list':
        items = sc['items']
        fs = 52 if max(len(x) for x in items) < 40 else 47 if max(len(x) for x in items) < 60 else 43
        h.append('<div class="card listc">' + ''.join(
            f'<div {anim((sc.get("_itimes") or [None] * 99)[k] - 0.15 if (sc.get("_itimes") or [None] * 99)[k] is not None else 0.4 + k * 0.6, "slide", "li")} style="font-size:{fs}px"><b>{k + 1}</b><span>{e(it)}</span></div>' for k, it in enumerate(items)) + '</div>')
    elif L == 'slots':
        cells = ''.join(f'<div {anim(0.3 + k * 0.12, "pop", "slot " + s["tone"])}><b>{e(s["name"])}</b><span>{e(s["from"])}–{e(s["to"])}</span></div>' for k, s in enumerate(sc['slots']))
        h.append(f'<div class="slots">{cells}</div>')
        if sc.get('note'): h.append(f'<div {anim(1.4, "fade", "note")}>{e(sc["note"])}</div>')
    elif L == 'big':
        if sc.get('kicker'): h.append(f'<div {anim(0, "drop", "pill")}>{e(sc["kicker"])}</div>')
        h.append(f'<div {anim(0.2, "pop", "bignum")}><span>{e(sc["big"])}</span></div>')
        h.append(f'<div {anim(0.8, "fade", "bighead")}>{e(sc.get("heading", ""))}</div><div {anim(1.1, "fade", "bigtext")}>{e(sc.get("text", ""))}</div>')
    elif L == 'mantra':
        ml = [x.strip() for x in re.split(r'(?<=[।॥])', sc['mantra']) if x.strip()]
        h.append(f'<div {anim(0, "drop", "pill")}>{e(sc.get("heading", "मंत्र"))}</div>')
        h.append(f'<div {anim(0.2, "open", "scroll")}><div class="ph">॥ ॐ ॥</div>' + ''.join(f'<p class="ml" data-i="{k}" data-n="{len(ml)}">{e(x)}</p>' for k, x in enumerate(ml))
                 + (f'<div class="msub">{e(sc["sub"])}</div>' if sc.get('sub') else '') + '</div>')
    elif L == 'pairs':
        cards = ''.join(f'<div {anim(cue(it["name"], 0.3 + k * 1.5) - 0.2, "slide", "pair")}><div class="pg">{RASHI_G[it["idx"]]}</div><div><b>{e(it["name"])}</b><p>{e(it["text"])}</p></div></div>' for k, it in enumerate(sc['items']))
        h.append(f'<div class="pairs">{cards}</div>')
    elif L == 'outro':
        hd = sc.get("heading", "वीडियो अच्छा लगा?")
        h.append(f'<div {anim(0.1, "pop", "title small")}' + (' style="font-size:66px;top:198px;line-height:1.12"' if len(hd) > 18 else '') + f'>💬 {e(hd)}</div>' if len(hd) > 18 else f'<div {anim(0.1, "pop", "title small")}>{e(hd)}</div>')
        h.append(f'<div {anim(max(0.4, cue("सब्सक्राइब", 1.2) - 0.2), "pop", "sub")}>▶ सब्सक्राइब करें 🔔</div>')
        if sc.get('watch'):
            h.append(f'<div {anim(cue("हमारे", 3.5) - 0.2, "rise", "watch")}><small>▶ चैनल पर यह भी देखें</small><b>{e(sc["watch"])}</b></div>')
        h.append(f'<div {anim(cue("कुंडली", 2.2) - 0.2, "pop", "contact")}><div>कुंडली बनवाने, गुण मिलान और ज्योतिषी से सलाह</div><b>📞 9729222224</b><small>www.babajyotish.com</small></div>')
    return '\n'.join(h)


def baba_place(L, side):
    if L == 'title': return [190, 800, 700]
    if L == 'outro': return [250, 990, 580]
    if L == 'mantra': return [340, 1080, 400]
    return [10, 1050, 460] if side == 0 else [610, 1050, 460]


def baba_poses(sc, side, words, wt):
    L = sc['layout']
    def at(word, default):
        try: return wt[words.index(word)]
        except ValueError: return default
    t0 = wt[0] if wt else 0
    if L == 'title': return [[0, 'teach']] + ([[wt[len(wt) * 2 // 3], 'bless']] if len(wt) > 6 else [])
    if L == 'outro': return [[0, 'namaste'], [at('कुंडली', t0 + 4), 'kundli']]
    if L == 'mantra': return [[0, 'namaste']]
    if L in ('rows', 'slots', 'big', 'pairs'): return [[0, 'point' if side == 0 else 'teach']]
    if L == 'list': return [[0, 'teach'], [t0 + 3.5, 'rest'], [t0 + 7, 'teach']]
    return [[0, 'teach'], [t0 + 4.5, 'rest']] if len(wt) > 12 else [[0, 'teach']]


CSS = """
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1080px;height:1920px;overflow:hidden;background:#000;font-family:Mukta,'DejaVu Sans',sans-serif}
.scene{position:absolute;inset:0;opacity:0}
.bgsvg{position:absolute;inset:0;width:100%;height:100%}
.pl{position:absolute;left:0;top:0;width:1080px;height:1200px}
.skyline{position:absolute;left:0;top:1020px;width:1080px;height:900px}
.mist{position:absolute;left:0;right:0;top:1300px;height:360px}
.brand{position:absolute;top:52px;left:0;right:0;display:flex;justify-content:center;align-items:center;gap:14px;z-index:20;color:#fff;font:600 40px Mukta,'DejaVu Sans',sans-serif;text-shadow:0 2px 8px rgba(0,0,0,.4)}
.brand img{width:64px;height:64px}
#babawrap{position:absolute;z-index:6;transform-origin:50% 60%}
.baba{width:100%;height:auto;display:block;overflow:visible}
#dim{position:absolute;inset:0;background:#0a0410;z-index:5;opacity:0}
#pillar{position:absolute;top:-40px;z-index:7;opacity:0;transform-origin:50% 0}
#pillar i{display:block;width:100%;height:100%;border-radius:0 0 50% 50%;background:linear-gradient(90deg,rgba(255,220,120,0),rgba(255,246,210,.95) 35%,#fff 50%,rgba(255,246,210,.95) 65%,rgba(255,220,120,0));filter:blur(6px)}
#fx{position:absolute;inset:0;z-index:8;pointer-events:none}
#flash{position:absolute;inset:0;z-index:40;background:radial-gradient(circle at 50% 55%,#fff 0,#fff6d8 45%,#ffd77a 100%);opacity:0}
.anim{opacity:0}
.head{position:absolute;top:198px;left:50px;right:50px;text-align:center;font:400 80px/1.15 'Yatra One';color:#ffd23f;text-shadow:0 5px 0 rgba(0,0,0,.35);z-index:3}
.pill{position:absolute;top:213px;left:50%;transform:translateX(-50%);background:rgba(40,10,30,.72);color:#ffe2a8;font:700 42px Mukta,'DejaVu Sans',sans-serif;padding:12px 34px;border-radius:50px;border:3px solid #f2c24e;white-space:nowrap;z-index:3}
.title{position:absolute;top:338px;left:40px;right:40px;text-align:center;font:400 140px/1.08 'Yatra One';color:#fff;text-shadow:0 6px 0 #7a2e0c,0 10px 30px rgba(0,0,0,.5);z-index:3}
.title span{color:#ffd23f}
.title.small{font-size:92px;top:268px}
.tsub{position:absolute;top:688px;left:0;right:0;text-align:center;font:700 50px Mukta,'DejaVu Sans',sans-serif;color:#fff3dc;text-shadow:0 3px 10px rgba(0,0,0,.6);z-index:3}
.chip{position:absolute;top:768px;left:50%;transform:translateX(-50%);white-space:nowrap;background:#ffd23f;color:#5a1a0a;font:700 40px Mukta,'DejaVu Sans',sans-serif;padding:8px 30px;border-radius:40px;z-index:3}
.rahuside{position:absolute;top:198px;right:20px;width:260px;z-index:2}
.rahu{display:block;filter:drop-shadow(0 0 22px rgba(150,90,255,.6))}
.rlabel{text-align:center;margin-top:-26px;font:700 40px Mukta,'DejaVu Sans',sans-serif;color:#fff;text-shadow:0 3px 10px #000}
.card{position:absolute;top:348px;left:50px;right:50px;background:rgba(255,248,232,.96);border:5px solid #5a2a0c;border-radius:34px;box-shadow:0 14px 0 rgba(0,0,0,.25),0 0 40px rgba(255,210,120,.35);z-index:3}
.rows{padding:14px 30px}
.row{display:flex;justify-content:space-between;align-items:center;gap:20px;padding:20px 6px;border-bottom:3px dashed rgba(90,42,12,.25)}
.row:last-child{border-bottom:0}
.rl{display:flex;align-items:center;gap:12px;font:700 44px Mukta,'DejaVu Sans',sans-serif;color:#7a2e0c;white-space:nowrap}
.rl:before{content:'';width:18px;height:18px;border-radius:50%;background:#e8a23a;flex:none}
.row.good .rl:before{background:#2a9d4a} .row.bad .rl:before{background:#e63946}
.row.bad{background:rgba(230,57,70,.08)} .row.good{background:rgba(42,157,74,.08)}
.rmini{display:inline-block;width:86px;margin:-30px 0 -30px -8px}
.rv{text-align:right;font:700 48px Mukta,'DejaVu Sans',sans-serif;color:#2a1408;line-height:1.15}
.rv small{display:block;font:600 30px Mukta,'DejaVu Sans',sans-serif;color:#8a5a3a}
.textc{padding:40px 44px;font-weight:600;line-height:1.5;color:#3a1c0a;text-align:center}
.kw.on{color:#c2410c;text-shadow:0 0 1px #c2410c}
.kw.done{color:#6a3a1a}
.listc{padding:24px 30px}
.li{display:flex;gap:22px;align-items:flex-start;padding:16px 4px;font-weight:600;color:#3a1c0a;line-height:1.35}
.li b{flex:none;width:66px;height:66px;border-radius:50%;background:#f08a24;color:#fff;font:700 40px/66px Mukta,'DejaVu Sans',sans-serif;text-align:center;border:4px solid #fff3dc;box-shadow:0 4px 0 #7a2e0c}
.slots{position:absolute;top:378px;left:50px;right:50px;display:grid;grid-template-columns:1fr 1fr;gap:20px;z-index:3}
.slot{background:#fff6e3;border:5px solid #5a2a0c;border-radius:26px;padding:10px 20px;box-shadow:0 8px 0 rgba(0,0,0,.25)}
.slot b{display:block;font:700 46px Mukta,'DejaVu Sans',sans-serif;color:#5a2a0c}
.slot span{font:700 40px Mukta,'DejaVu Sans',sans-serif;color:#3a1c0a}
.slot.best{background:#ffe08a;border-color:#a8700a} .slot.good{background:#c8f0c0;border-color:#2a7d3a} .slot.ok{background:#d8e8ff;border-color:#3a5a9a} .slot.bad{background:#ffd0cc;border-color:#b8303a}
.note{position:absolute;top:298px;left:50%;transform:translateX(-50%);white-space:nowrap;background:#fff;color:#2a6d3a;font:700 38px Mukta,'DejaVu Sans',sans-serif;padding:10px 30px;border-radius:40px;z-index:3}
.bignum{position:absolute;top:308px;left:50%;margin-left:-230px;width:460px;height:460px;border-radius:50%;background:radial-gradient(circle at 40% 35%,#fff3c0,#f2b934 60%,#a8640a);border:8px solid #fff3dc;box-shadow:0 0 80px rgba(255,200,80,.8);text-align:center;z-index:3}
.bignum span{font:400 300px/460px 'Yatra One';color:#5a1a0a}
.bighead{position:absolute;top:818px;left:0;right:0;text-align:center;font:400 72px 'Yatra One';color:#ffd23f;text-shadow:0 4px 0 rgba(0,0,0,.35);z-index:3}
.bigtext{position:absolute;top:928px;left:0;right:0;text-align:center;font:700 46px Mukta,'DejaVu Sans',sans-serif;color:#fff;z-index:3}
.scroll{position:absolute;top:338px;left:70px;right:70px;background:linear-gradient(#fff8e6,#f3dcab);border:6px solid #a8641a;border-radius:20px;padding:40px 36px;text-align:center;box-shadow:0 20px 50px rgba(0,0,0,.45),0 0 50px rgba(255,210,120,.5);z-index:3}
.scroll .ph{font:700 52px 'Tiro Devanagari Hindi';color:#a8321a;margin-bottom:20px}
.scroll p{font:400 52px/1.4 'Tiro Devanagari Hindi';color:#4a2a10;margin-bottom:14px}
.scroll p.on{color:#c2410c;text-shadow:0 0 2px #ffb347}
.msub{font:700 36px Mukta,'DejaVu Sans',sans-serif;color:#7a4a2a;margin-top:16px}
.pairs{position:absolute;top:338px;left:50px;right:50px;z-index:3}
.pair{display:flex;gap:22px;align-items:flex-start;background:rgba(255,248,232,.96);border:4px solid #5a2a0c;border-radius:28px;padding:20px 24px;margin-bottom:20px;box-shadow:0 8px 0 rgba(0,0,0,.25)}
.pg{flex:none;width:90px;height:90px;border-radius:50%;background:#7a3f9a;color:#ffd23f;font:400 58px/90px 'DejaVu Sans';text-align:center}
.pair b{font:700 46px Mukta,'DejaVu Sans',sans-serif;color:#7a2e0c}
.pair p{font:600 40px/1.3 Mukta,'DejaVu Sans',sans-serif;color:#3a1c0a}
.share{position:absolute;top:478px;left:0;right:0;text-align:center;font:700 40px Mukta,'DejaVu Sans',sans-serif;color:#fff3dc;text-shadow:0 3px 8px rgba(0,0,0,.6);z-index:3}
.sub{position:absolute;top:408px;left:50%;transform:translateX(-50%);white-space:nowrap;background:#e62117;color:#fff;font:700 50px Mukta,'DejaVu Sans',sans-serif;padding:16px 44px;border-radius:18px;box-shadow:0 8px 0 #8a0f0a;z-index:3}
.watch{position:absolute;top:548px;left:90px;right:90px;background:rgba(255,248,232,.97);border:5px solid #e62117;border-radius:28px;text-align:center;padding:14px 20px 18px;z-index:3;box-shadow:0 10px 0 rgba(0,0,0,.25)}
.watch small{display:block;font:700 34px Mukta,'DejaVu Sans',sans-serif;color:#e62117}
.watch b{display:block;font:700 50px/1.2 Mukta,'DejaVu Sans',sans-serif;color:#3a1c0a}
#subb{position:absolute;top:48px;right:26px;z-index:31;background:#e62117;color:#fff;font:700 32px Mukta,'DejaVu Sans',sans-serif;padding:8px 20px;border-radius:14px;box-shadow:0 5px 0 #8a0f0a;transform-origin:100% 0;opacity:0}
.contact{position:absolute;top:748px;left:110px;right:110px;background:rgba(40,10,30,.8);border:4px solid #f2c24e;border-radius:30px;text-align:center;color:#ffe2a8;padding:22px;font:600 34px Mukta,'DejaVu Sans',sans-serif;z-index:3}
.contact b{display:block;font:700 76px Mukta,'DejaVu Sans',sans-serif;color:#fff;margin:6px 0}
.contact small{font:600 34px Mukta,'DejaVu Sans',sans-serif;color:#ffd27a}
.cap{position:absolute;left:40px;right:150px;bottom:872px;text-align:center;z-index:30;font:700 56px/1.25 Mukta,'DejaVu Sans',sans-serif;color:#fff;text-shadow:0 0 10px rgba(0,0,0,.9),0 4px 0 rgba(0,0,0,.7)}
.cap .w.on{color:#ffd23f}
.cap>span.box{display:inline-block;background:rgba(20,6,16,.58);border-radius:26px;padding:8px 26px 14px}
.foot{display:none}
#hook{position:absolute;left:30px;right:140px;top:930px;z-index:32;text-align:center;font:400 84px/1.12 'Yatra One';color:#ffe14a;background:linear-gradient(160deg,rgba(120,12,20,.93),rgba(40,4,30,.93));border:5px solid #ffd25a;border-radius:36px;padding:22px 26px 30px;text-shadow:0 5px 0 #3a0606,0 0 24px rgba(255,120,30,.7);box-shadow:0 0 50px rgba(255,150,40,.65);opacity:0}
.foot span{background:#f08a24;color:#fff;font:700 38px Mukta,'DejaVu Sans',sans-serif;padding:10px 30px;border-radius:40px;border:3px solid #fff3dc}
#wm{position:absolute;left:50%;top:106px;transform:translateX(-50%);white-space:nowrap;padding:3px 26px 6px;border-radius:99px;background:rgba(20,6,30,.66);border:3px solid #ffd25a;font:700 34px/1.15 Mukta,'DejaVu Sans',sans-serif;letter-spacing:1.5px;z-index:31}#wm b{font-weight:700;background:linear-gradient(100deg,#ffc83a 0%,#ffd86a 40%,#fffdf0 50%,#ffd86a 60%,#ffc83a 100%);background-size:250% 100%;-webkit-background-clip:text;background-clip:text;color:transparent}
.prog{position:absolute;top:22px;left:60px;right:60px;height:10px;border-radius:5px;background:rgba(255,255,255,.25);z-index:30}
.prog i{display:block;height:100%;border-radius:5px;background:#ffd23f;width:0}
"""

JS = r"""
const GRAHA = [
  ['बुध',150,13,'#e6e1d8','#a8a29a','#4a4640',0.62,0.5,''], ['शुक्र',205,19,'#fff4d6','#e8c98a','#7a5a2a',0.48,2.4,''],
  ['चंद्र',255,15,'#ffffff','#d8d8e0','#5a5a6a',0.40,4.1,''], ['मंगल',305,16,'#ffb08a','#d2552a','#5a1a0a',0.33,1.2,''],
  ['गुरु',370,34,'#fff0d0','#d8a46a','#6a3a1a',0.24,3.3,'bands'], ['शनि',440,27,'#fff3c8','#d9bf7a','#6a5a2a',0.18,5.4,'ring'],
  ['राहु',500,20,'#8a7ab8','#3a2a5a','#0a0612',0.11,0.9,'shadow'], ['केतु',500,17,'#b89a8a','#5a3a3a','#120808',0.11,0.9+Math.PI,'shadow']];
function drawPlanets(cv, t){
  const g = cv.getContext('2d'), A = parseFloat(cv.dataset.a), CY = parseFloat(cv.dataset.cy), K = parseFloat(cv.dataset.k);
  g.clearRect(0,0,cv.width,cv.height); const CX = 540, TILT = 0.34; g.globalAlpha = A;
  g.strokeStyle = 'rgba(255,230,160,.22)'; g.lineWidth = 2;
  for (const p of GRAHA.slice(0,6)) { g.beginPath(); g.ellipse(CX,CY,p[1]*K,p[1]*K*TILT,0,0,7); g.stroke(); }
  g.setLineDash([6,10]); g.beginPath(); g.ellipse(CX,CY,500*K,500*K*TILT,0,0,7); g.stroke(); g.setLineDash([]);
  const pos = GRAHA.map(p => { const a = p[7] + t*p[6]*0.5; return {p, x: CX+Math.cos(a)*p[1]*K, y: CY+Math.sin(a)*p[1]*K*TILT, d: Math.sin(a)}; });
  const one = (o) => { const [name,,sz,li,ba,da,,,kind] = o.p, r = sz*K*(1+0.28*o.d), x = o.x, y = o.y;
    const dx = CX-x, dy = CY-y, L = Math.hypot(dx,dy)||1, hx = x+dx/L*r*0.45, hy = y+dy/L*r*0.45;
    if (kind==='shadow') { const gl = g.createRadialGradient(x,y,0,x,y,r*2.6); gl.addColorStop(0,'rgba(120,80,200,.55)'); gl.addColorStop(1,'rgba(60,20,90,0)'); g.fillStyle = gl; g.beginPath(); g.arc(x,y,r*2.6,0,7); g.fill(); }
    if (kind==='ring') { g.strokeStyle='rgba(230,205,140,.55)'; g.lineWidth=r*0.35; g.beginPath(); g.ellipse(x,y,r*2.1,r*0.62,-0.3,Math.PI,2*Math.PI); g.stroke(); }
    const gr = g.createRadialGradient(hx,hy,r*0.1,x,y,r*1.05); gr.addColorStop(0,li); gr.addColorStop(0.55,ba); gr.addColorStop(1,da);
    g.fillStyle = gr; g.beginPath(); g.arc(x,y,r,0,7); g.fill();
    if (kind==='bands') { g.save(); g.beginPath(); g.arc(x,y,r,0,7); g.clip(); g.fillStyle='rgba(140,70,30,.35)'; for (const k of [-0.45,-0.1,0.3,0.6]) g.fillRect(x-r,y+k*r,2*r,r*0.13); g.restore(); }
    if (kind==='ring') { g.strokeStyle='rgba(240,215,150,.75)'; g.lineWidth=r*0.35; g.beginPath(); g.ellipse(x,y,r*2.1,r*0.62,-0.3,0,Math.PI); g.stroke(); }
    g.font = '600 '+Math.round(24*K)+'px Mukta'; g.textAlign='center'; g.fillStyle='rgba(255,245,220,.85)'; g.fillText(name,x,y+r+26*K); };
  pos.filter(o=>o.d<0).sort((a,b)=>a.d-b.d).forEach(one);
  const sg = g.createRadialGradient(CX,CY,0,CX,CY,170*K); sg.addColorStop(0,'rgba(255,240,180,.95)'); sg.addColorStop(0.25,'rgba(255,190,80,.55)'); sg.addColorStop(1,'rgba(255,140,40,0)');
  g.fillStyle = sg; g.beginPath(); g.arc(CX,CY,170*K,0,7); g.fill();
  const sc = g.createRadialGradient(CX-14,CY-14,4,CX,CY,52*K); sc.addColorStop(0,'#fffbe0'); sc.addColorStop(0.6,'#ffc23a'); sc.addColorStop(1,'#f07a10');
  g.fillStyle = sc; g.beginPath(); g.arc(CX,CY,52*K*(1+0.03*Math.sin(t*3)),0,7); g.fill();
  g.font='600 '+Math.round(24*K)+'px Mukta'; g.fillStyle='rgba(255,245,220,.9)'; g.fillText('सूर्य',CX,CY+82*K);
  pos.filter(o=>o.d>=0).sort((a,b)=>a.d-b.d).forEach(one); g.globalAlpha = 1;
}
const ease = x => x<0?0:x>1?1:1-Math.pow(1-x,3);
const back = x => { if(x<=0) return 0; if(x>=1) return 1; const c=1.9; return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2); };
function show(id,on){ const el=document.getElementById(id); if(el) el.style.display = on?'inline':'none'; }
const R = n => { const x = Math.sin(n*127.1+311.7)*43758.5453; return x-Math.floor(x); };
function render(t, f){
  document.getElementById('pg').style.width = (100*t/TOTAL)+'%';
  { const wm = document.getElementById('wm'); if (wm) { const ph = (t % 4.5) / 4.5; wm.firstChild.style.backgroundPosition = (130 - 160 * ph) + '% 0'; const gl = 0.5 + 0.5 * Math.sin(t * 2.2); wm.style.boxShadow = '0 0 ' + Math.round(14 + 18 * gl) + 'px rgba(255,200,70,' + (0.35 + 0.35 * gl).toFixed(2) + '), 0 6px 18px rgba(0,0,0,.45)'; wm.style.borderColor = 'rgba(255,' + Math.round(200 + 40 * gl) + ',90,.95)'; } }
  { const sb = document.getElementById('subb'); let bump = 0;
    for (const s of SUBT) if (t >= s-0.2 && t < s+2.6) bump = Math.max(bump, Math.sin(Math.PI*Math.min(1,(t-s+0.2)/2.8)));
    const tick = (t % 9) < 0.6 ? Math.sin(Math.PI*(t % 9)/0.6)*0.12 : 0;
    sb.style.opacity = (t > F0+1.2 && t < OUT0) ? 1 : 0;
    sb.style.transform = 'scale('+(1+tick+0.45*bump)+')'; sb.style.boxShadow = '0 5px 0 #8a0f0a, 0 0 '+Math.round(40*bump)+'px rgba(255,80,60,'+(0.9*bump).toFixed(2)+')'; }
  let cur = TL[0]; for (const s of TL) if (t >= s.t0) cur = s;
  for (const s of TL) {
    const el = document.getElementById('s-'+s.i); const on = s === cur; el.style.opacity = on ? 1 : 0; if (!on) continue;
    const lt = t - s.v0 + (s === TL[0] ? 1.6 : 0);   // the first screen is complete from the first frame
    el.querySelectorAll('.anim').forEach(a => {
      const x = (lt - parseFloat(a.dataset.t))/0.4, k = a.dataset.k, base = /\b(pill|chip|note|sub)\b/.test(a.className) ? 'translateX(-50%) ' : '';
      if (k==='pop') { a.style.opacity = ease(x*1.5); a.style.transform = base+'scale('+(0.4+0.6*back(x))+')'; }
      else if (k==='drop') { a.style.opacity = ease(x); a.style.transform = base+'translateY('+(-60*(1-ease(x)))+'px)'; }
      else if (k==='slide') { a.style.opacity = ease(x); a.style.transform = 'translateX('+(-80*(1-ease(x)))+'px)'; }
      else if (k==='rise') { a.style.opacity = ease(x); a.style.transform = 'translateY('+(70*(1-ease(x)))+'px)'; }
      else if (k==='fade') { a.style.opacity = ease(x); }
      else if (k==='open') { a.style.opacity = ease(x*2); a.style.transform = 'scaleY('+(0.2+0.8*ease(x))+')'; }
    });
    if (s.karaoke) { const ws = el.querySelectorAll('.kw'); let wi = -1; for (let i=0;i<s.wt.length;i++) if (t >= s.wt[i]) wi = i;
      ws.forEach((w,i) => { w.classList.toggle('on', i===wi); w.classList.toggle('done', i<wi); }); }
    el.querySelectorAll('.ml').forEach(p => { const n = parseInt(p.dataset.n), d = Math.max(1, s.vd); p.classList.toggle('on', lt >= 0 && Math.min(n-1, Math.floor(lt/d*n)) === parseInt(p.dataset.i)); });
    el.querySelectorAll('canvas.pl').forEach(cv => drawPlanets(cv, t));
  }
  // Baba
  const L = cur.place, bw = document.getElementById('babawrap'), cx = L[0]+L[2]/2, hy = L[1]+L[2]*230/600;
  bw.style.left = L[0]+'px'; bw.style.width = L[2]+'px'; bw.style.top = L[1]+'px';
  const ent = (t-F0)/0.7, pf = (cur===TL[0]) ? 9 : (t-cur.t0)/0.4;
  let sc = 1, bright = 1, op = 1;
  if (t < F0) op = 0; else if (ent < 1) { sc = 0.25+0.75*back(ent); bright = 1+3.5*(1-ease(ent)); op = ease(ent*2); }
  if (pf < 1) { sc *= 0.82+0.18*back(pf); bright = Math.max(bright, 1+1.8*(1-ease(pf))); }
  bw.style.opacity = op; bw.style.transform = 'translateY('+(10*Math.sin(t*1.7))+'px) scale('+sc+')';
  const glow = 26+14*Math.sin(t*2.4)+(bright-1)*30;
  bw.style.filter = 'brightness('+bright.toFixed(2)+') drop-shadow(0 0 '+glow.toFixed(0)+'px rgba(255,200,90,.85))';
  const spin = t*22 + (ent<1.5 && ent>0 ? 240*(1-ease(ent/1.5)) : 0);
  document.getElementById('halo-rot').setAttribute('transform','rotate('+(spin%360).toFixed(2)+' 300 230)');
  document.getElementById('halo-rot2').setAttribute('transform','rotate('+((-t*34)%360).toFixed(2)+' 300 230)');
  let pose = cur.poses[0][1]; for (const [pt,p] of cur.poses) if (t >= pt) pose = p;
  for (const p of ['rest','namaste','teach','kundli','bless','point']) show('pose-'+p, p===pose);
  const lvl = RMS[f] || 0, blink = (t % 3.7) < 0.13, end = t > TOTAL-2.0;
  const eyes = cur.eyes==='closed' ? 'closed' : (blink ? 'closed' : (end ? 'happy' : 'open'));
  for (const e of ['open','closed','happy']) show('eyes-'+e, e===eyes);
  const mouth = lvl > 0.42 ? 'open' : lvl > 0.1 ? 'mid' : (end ? 'smile' : 'closed');
  for (const m of ['closed','open','mid','smile']) show('mouth-'+m, m===mouth);
  // entrance: darkness, pillar of light, flash; flashes at every change of screen
  const dim = document.getElementById('dim'), pil = document.getElementById('pillar'), fl = document.getElementById('flash');
  dim.style.opacity = t < F0 ? 0.3 : Math.max(0, 0.3*(1-(t-F0)/0.6));   // light: the first frame must show the hook
  const pw = L[2]*0.42, pg = ease((t-0.15)/0.9);
  pil.style.left = (cx-pw/2)+'px'; pil.style.width = pw+'px'; pil.style.height = (hy+120)+'px';
  pil.style.opacity = t < 0.15 ? 0 : t < F0 ? pg : Math.max(0, 1-(t-F0)/0.8);
  pil.style.transform = 'scaleY('+(t<F0?pg:1)+') scaleX('+(t<F0?0.35+0.65*pg:1+(t-F0)*1.5)+')';
  let fo = 0.5*Math.max(0, 1-Math.abs(t-F0)/0.22); for (const s of TL.slice(1)) fo = Math.max(fo, 0.88*Math.max(0, 1-Math.abs(t-s.t0)/0.16));
  fl.style.opacity = fo;
  // sparkles
  const cv = document.getElementById('fx'), g = cv.getContext('2d'); g.clearRect(0,0,1080,1920);
  const star = (x,y,r,a) => { if (a<=0.01) return; g.globalAlpha = Math.min(1,a); g.fillStyle = '#fff7d6';
    g.beginPath(); g.moveTo(x,y-r); g.quadraticCurveTo(x,y,x+r,y); g.quadraticCurveTo(x,y,x,y+r); g.quadraticCurveTo(x,y,x-r,y); g.quadraticCurveTo(x,y,x,y-r); g.fill();
    g.globalAlpha = Math.min(1,a)*0.35; g.fillStyle = '#ffd25a'; g.beginPath(); g.arc(x,y,r*0.9,0,7); g.fill(); };
  const burst = (t0,n,seed,spd,x0,y0) => { const d = t-t0; if (d<0 || d>1.6) return;
    for (let i=0;i<n;i++) { const a = R(seed+i)*6.283, v = spd*(0.3+R(seed+i+.5)*0.9), life = 0.8+R(seed+i+.7)*0.8, k = d/life; if (k>1) continue;
      const dist = v*(1-Math.pow(1-k,2)); star(x0+Math.cos(a)*dist, y0+Math.sin(a)*dist+40*k*k, 6+14*R(seed+i+.3)*(1-k), 1-k); } };
  burst(F0,140,1,520,TL[0].place[0]+TL[0].place[2]/2,TL[0].place[1]+TL[0].place[2]*230/600+60);
  if (t < F0) for (let i=0;i<26;i++) { const k = ((t*0.9+R(i+9))%1); star(cx+(R(i+3)-0.5)*pw*0.8, k*(hy+80), 5+7*R(i+4), Math.sin(k*3.14)*pg); }
  TL.slice(1).forEach((s,j) => burst(s.t0,46,50+j*97,300,s.place[0]+s.place[2]/2,s.place[1]+s.place[2]*230/600+120));
  if (t > F0) for (let i=0;i<14;i++) { const ph = (t*0.35+R(i+21))%1, ang = R(i+22)*6.283, rr = L[2]*(0.38+0.22*R(i+23));
    star(cx+Math.cos(ang)*rr, hy+120+Math.sin(ang)*rr*0.9-ph*60, 4+6*R(i+24), Math.sin(ph*3.14)*0.9); }
  g.globalAlpha = 1;
  // the hook in huge letters while the first sentence is spoken
  const hk = document.getElementById('hook'); let hookOn = false;
  if (hk) { const k = 1, out = 1 - Math.max(0, Math.min(1, (t-HK)/0.3)); hookOn = t < HK + 0.3;
    hk.style.opacity = Math.min(k, out); hk.style.transform = 'scale(' + (0.6 + 0.4*back(k) + 0.03*Math.sin(t*5)) + ')'; }
  // captions (not on text cards, which light up word by word themselves)
  const cap = document.getElementById('cap');
  if (hookOn) { cap.innerHTML = ''; return; }
  if (cur.karaoke || cur.nocap) { cap.innerHTML = ''; return; }
  let wi = -1; for (let i=0;i<cur.words.length;i++) if (t >= cur.wt[i]) wi = i;
  if (wi < 0 || t > cur.vend + 0.6) { cap.innerHTML = ''; return; }
  const c0 = Math.floor(wi/4)*4;
  cap.innerHTML = '<span class="box">' + cur.words.slice(c0,c0+4).map((w,i)=>'<span class="w'+(c0+i===wi?' on':'')+'">'+w+'</span>').join(' ') + '</span>';
}
"""


def build_baba(spec, out_path, work, say, VSR, speed=1.0, frames_only=False, limit=178):
    os.makedirs(work, exist_ok=True)
    SR = VSR
    scenes = spec['scenes']
    # ---- voice, sentence by sentence (better caption timing) ----
    if not frames_only:
        from voice import prefetch
        prefetch(lines(spec), tag=f"{os.path.basename(os.path.dirname(work))}-{spec.get('name', 'baba')}")
    t = INTRO; audio = []; TLs = []
    start = START.get(spec.get('theme'), 0)
    side = 0; ci = 0
    for i, sc in enumerate(scenes):
        sents = sentences(sc.get('voice'))
        v0 = t; words, wt = [], []
        for k, s in enumerate(sents):
            if frames_only: d = max(1.0, len(s.split()) * 0.42); a = None
            else: a = say(s, speed); d = len(a) / SR
            ws = s.split(); lens = np.array([len(w) + 1.5 + (2.5 if w[-1] in ',—:' else 0) for w in ws], float)
            st = np.concatenate([[0], np.cumsum(lens)[:-1]]) / lens.sum() * d * 0.97
            words += ws; wt += [round(t + x, 3) for x in st]
            if a is not None: audio.append((t, a))
            t += d + (SGAP if k < len(sents) - 1 else 0)
        vend = t
        t = max(t, v0 + sc.get('min', 0)) + GAP
        L = sc['layout']
        bg = 'land' if L in ('title', 'outro') else CYCLE[(start + ci) % 4]
        if L not in ('title', 'outro'): ci += 1
        sd = side if L not in ('title', 'outro', 'mantra') else 0
        if L not in ('title', 'outro', 'mantra'): side = 1 - side
        def cue(word, default, words=words, wt=wt, v0=v0):
            for wi, w in enumerate(words):
                if w.strip('।,?!:') == word.strip('।,?!:') or w.startswith(word): return round(wt[wi] - v0, 2)
            return default
        if L == 'list':   # when each item starts being spoken
            pos, its = 0, []
            for it in sc['items']:
                first = it.split()[:2]; hit = None
                for wi in range(pos, len(words) - len(first) + 1):
                    if [w.strip('।,?!:') for w in words[wi:wi + len(first)]] == [w.strip('।,?!:') for w in first]: hit = wi; break
                if hit is None: its.append(None)
                else: its.append(round(wt[hit] - v0, 2)); pos = hit + 1
            sc = dict(sc, _itimes=its)
        karaoke = L == 'text' and sc.get('text', '').split() == words
        TLs.append(dict(i=i, v0=round(v0, 3), t0=0 if i == 0 else round(v0 - GAP / 2, 3), vend=round(vend, 3), vd=round(vend - v0, 3),
                        place=baba_place(L, sd), poses=baba_poses(sc, sd, words, wt), eyes='closed' if L == 'mantra' else 'open',
                        words=words, wt=wt, karaoke=karaoke, nocap=L in ('outro', 'pairs'), html=scene_html(sc, i, sd, cue), bg=bg))
    TOTAL = t + 1.0
    if TOTAL > limit and not frames_only and speed < 1.25:
        print(f"{spec.get('name')} too long {TOTAL:.1f} s → speed {speed*TOTAL/limit:.3f}")
        return build_baba(spec, out_path, work, say, VSR, speed=speed * TOTAL / limit, frames_only=False, limit=limit + 30)
    nf = int(TOTAL * FPS)
    # ---- sound: voice, ducked music, miracle shimmer + chime, swish at each change of screen ----
    if not frames_only:
        N = int(TOTAL * SR) + SR
        vo = np.zeros(N, np.float32)
        for t0, a in audio: vo[int(t0 * SR):int(t0 * SR) + len(a)] += a
        mus = music(TOTAL + 1, spec.get('music') or MUSIC.get(spec.get('theme'), 'santoor'), 11, sr=SR)[:N]; mus = np.pad(mus, (0, N - len(mus)))
        env = np.convolve((np.abs(vo) > 0.02).astype(np.float32), np.ones(int(SR * .25)) / int(SR * .25), 'same')
        mix = vo * 0.92 + mus * 0.5 * (1 - 0.55 * np.clip(env * 3, 0, 1))
        def add(sig, at, g):
            s0 = int(at * SR); n = min(len(sig), N - s0)
            if n > 0 and s0 >= 0: mix[s0:s0 + n] += sig[:n] * g
        add(whoosh(SR, 1.3), 0, 0.9); add(chime(SR), FLASH0, 1.3)
        for s in TLs[1:]:
            add(whoosh(SR, 0.45), s['t0'] - 0.25, 0.45)
            add(chime(SR)[:int(SR * .8)] * np.linspace(1, 0, int(SR * .8)), s['t0'], 0.35)
        mix = mix / max(1.0, np.abs(mix).max() / 0.97)
        wav = os.path.join(work, 'audio.wav')
        with wave.open(wav, 'wb') as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((np.clip(mix, -1, 1) * 32000).astype(np.int16).tobytes())
        rms = lipsync(vo, SR, nf)[0]
    else:
        rms = np.zeros(nf)
    # ---- page ----
    BG = {'land': land_bg()}; BG.update({k: planet_bg(k) for k in COLS})
    tl = [{k: v for k, v in s.items() if k != 'html'} for s in TLs]
    # the small subscribe badge (top right) jumps out whenever "सब्सक्राइब" is spoken, and hides on the end screen
    SUBT = [s['wt'][k] for s in TLs for k, w in enumerate(s['words']) if w.startswith('सब्सक्राइब')]
    OUT0 = next((s['t0'] for s in TLs if scenes[s['i']]['layout'] == 'outro'), TOTAL + 1)
    page = (f'<!doctype html><html><head><meta charset="utf-8"><style>{FONTS}{CSS}</style></head><body>'
            '<div class="prog"><i id="pg"></i></div>'
            f'<div class="brand"><img src="{A}/favicon.svg">Baba ज्योतिष</div>'
            '<div id="subb">▶ सब्सक्राइब</div>'
            + ''.join(f'<div class="scene" id="s-{s["i"]}">{BG[s["bg"]]}{s["html"]}</div>' for s in TLs)
            + '<div id="dim"></div><div id="pillar"><i></i></div>'
            f'<div id="babawrap">{baba_svg("rest", all_poses=True, width=600).replace("<svg ", "<svg class=\"baba\" ", 1)}</div>'
            '<canvas id="fx" width="1080" height="1920"></canvas><div id="flash"></div>'
            + (f'<div id="hook">{e(spec["hook_text"])}</div>' if spec.get('hook_text') else '') +
            '<div class="cap" id="cap"></div><div class="foot"><span>📞 कुंडली · गुण मिलान: 9729222224</span></div><div id="wm"><b>🌐 www.babajyotish.com</b></div>'
            f'<script>const TL = {json.dumps(tl, ensure_ascii=False)}; const TOTAL = {TOTAL:.3f}; const F0 = {FLASH0};'
            f'const SUBT = {json.dumps(SUBT)}; const OUT0 = {OUT0:.3f}; const HK = {(TLs[0]["vend"] if TLs else 0):.3f};'
            f'const RMS = {json.dumps([round(float(x), 3) for x in rms])};{JS}</script></body></html>')
    hp = os.path.join(work, 'baba.html'); open(hp, 'w', encoding='utf-8').write(page)
    with sync_playwright() as p:
        try: b = p.chromium.launch(args=['--allow-file-access-from-files'])
        except Exception: b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--allow-file-access-from-files'])
        pg = b.new_page(viewport={'width': W, 'height': H}); errs = []; pg.on('pageerror', lambda x: errs.append(str(x)))
        pg.goto('file://' + hp); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(600)
        if frames_only:
            for k, s in enumerate(TLs):
                tt = max(s['t0'] + 0.5, s['vend'] - 0.2) if k else max(FLASH0 + 1.0, s['vend'] - 0.2)
                pg.evaluate(f'render({tt}, {int(tt * FPS)})'); pg.screenshot(path=os.path.join(work, f'prev_{k:02d}.jpg'), type='jpeg', quality=82)
            b.close()
            if errs: raise RuntimeError('baba page: ' + '; '.join(errs))
            return None
        tmp = out_path[:-4] + '.tmp.mp4'
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(FPS), '-i', '-', '-i', wav,
                               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
                               '-shortest', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
        for f in range(nf):
            pg.evaluate(f'render({f / FPS:.4f}, {f})'); ff.stdin.write(pg.screenshot(type='jpeg', quality=88))
        ff.stdin.close(); ff.wait(); b.close()
        if ff.returncode: raise RuntimeError('encode failed')
        if errs: raise RuntimeError('baba page: ' + '; '.join(errs))
    os.replace(tmp, out_path)
    return round(TOTAL, 1)
