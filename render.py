#!/usr/bin/env python3
"""Baba ज्योतिष daily Shorts renderer.
Usage: python3 render.py YYYY-MM-DD [--frames]
Needs out/DATE/data.json (from data.js) and out/DATE/content.json (written by Claude each day).
Writes out/DATE/panchang.mp4, out/DATE/rashifal.mp4 (1080x1920, 30 fps, H.264 + AAC).
--frames only writes the scene PNGs (for checking the look)."""
import json, os, sys, subprocess, html, wave, math
import numpy as np
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.abspath(__file__))
DATE = sys.argv[1]
ONLY_FRAMES = '--frames' in sys.argv
OUT = os.path.join(ROOT, 'out', DATE)
D = json.load(open(os.path.join(OUT, 'data.json'), encoding='utf-8'))
C = json.load(open(os.path.join(OUT, 'content.json'), encoding='utf-8'))
A = 'file://' + os.path.join(ROOT, 'assets')
e = html.escape
W, H, FPS = 1080, 1920, 30

CSS = f"""
@font-face{{font-family:Mukta;src:url({A}/Mukta-Devanagari-Regular.woff2) format('woff2'),url({A}/Mukta-Regular.ttf);font-weight:400}}
@font-face{{font-family:Mukta;src:url({A}/Mukta-Devanagari-SemiBold.woff2) format('woff2'),url({A}/Mukta-SemiBold.ttf);font-weight:600}}
@font-face{{font-family:Marcellus;src:url({A}/Marcellus-Regular.ttf)}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{W}px;height:{H}px;overflow:hidden}}
body{{font-family:Mukta,sans-serif;color:#fbefe0;background:
 radial-gradient(1200px 900px at 50% 18%,#7a1d33 0%,#4a0f1f 45%,#22060d 100%);position:relative}}
.stars{{position:absolute;inset:0;background-image:
 radial-gradient(2px 2px at 12% 8%,#ffe9b8 50%,transparent 51%),radial-gradient(2px 2px at 82% 12%,#fff 50%,transparent 51%),
 radial-gradient(3px 3px at 64% 4%,#ffd98a 50%,transparent 51%),radial-gradient(2px 2px at 30% 16%,#fff 50%,transparent 51%),
 radial-gradient(2px 2px at 92% 30%,#ffe9b8 50%,transparent 51%),radial-gradient(2px 2px at 6% 40%,#fff 50%,transparent 51%),
 radial-gradient(3px 3px at 48% 9%,#fff4d6 50%,transparent 51%),radial-gradient(2px 2px at 20% 88%,#ffe9b8 50%,transparent 51%),
 radial-gradient(2px 2px at 76% 94%,#fff 50%,transparent 51%);opacity:.8}}
.mandala{{position:absolute;left:50%;top:50%;width:1500px;height:1500px;margin:-750px 0 0 -750px;border-radius:50%;
 background:repeating-conic-gradient(from 0deg,rgba(248,220,152,.035) 0 7.5deg,transparent 7.5deg 15deg);
 -webkit-mask:radial-gradient(circle,transparent 30%,#000 31%,#000 70%,transparent 71%)}}
.frame{{position:absolute;inset:34px;border:2px solid rgba(232,190,110,.55);border-radius:36px}}
.frame:after{{content:"";position:absolute;inset:12px;border:1px solid rgba(232,190,110,.25);border-radius:28px}}
.brand{{position:absolute;top:96px;left:0;right:0;display:flex;align-items:center;justify-content:center;gap:20px}}
.brand img{{width:92px;height:92px;border-radius:50%;box-shadow:0 0 0 3px #e8be6e}}
.brand b{{font-family:Marcellus,Mukta;font-weight:400;font-size:58px;color:#f8dc98;letter-spacing:1px}}
.foot{{position:absolute;bottom:330px;left:0;right:0;text-align:center;font-size:36px;color:#f3c77a;letter-spacing:.5px}}
.main{{position:absolute;left:80px;right:80px;top:260px;bottom:420px;display:flex;flex-direction:column;justify-content:center;gap:28px}}
.kicker{{font-size:40px;color:#f3c77a;text-align:center;font-weight:600}}
h1{{font-size:118px;line-height:1.1;text-align:center;font-weight:600;color:#fff4de;text-shadow:0 4px 30px rgba(240,138,36,.45)}}
h2{{font-size:66px;text-align:center;font-weight:600;color:#f8dc98;line-height:1.15}}
.sub{{font-size:46px;text-align:center;color:#f6dcc4;line-height:1.35}}
.card{{background:rgba(255,244,222,.07);border:1.5px solid rgba(232,190,110,.45);border-radius:30px;padding:30px 40px}}
.row{{display:flex;justify-content:space-between;align-items:baseline;gap:24px;padding:16px 0;border-bottom:1px solid rgba(232,190,110,.2)}}
.row:last-child{{border-bottom:0}}
.row .k{{font-size:42px;color:#f3c77a;white-space:nowrap}}
.row .v{{font-size:46px;font-weight:600;text-align:right;color:#fff4de;line-height:1.2}}
.row .v small{{display:block;font-size:32px;font-weight:400;color:#e9cdb4}}
.bad .k{{color:#ff9b7a}} .good .k{{color:#9fe0a6}}
.pill{{align-self:center;font-size:38px;padding:10px 34px;border-radius:99px;background:#d9620c;color:#fff;font-weight:600}}
.big-sign{{font-family:"DejaVu Sans","Noto Sans Symbols",serif;font-size:170px;text-align:center;line-height:1;color:#f8dc98}}
.text{{font-size:56px;line-height:1.45;text-align:center;color:#fff4de}}
.tone{{align-self:center;font-size:40px;padding:8px 30px;border-radius:99px;font-weight:600}}
.t-good{{background:#2f7d4a}} .t-mix{{background:#a86b12}} .t-warn{{background:#9b2c2c}}
.meta{{display:flex;justify-content:center;gap:24px;font-size:38px;color:#f6dcc4}}
.meta span{{background:rgba(255,244,222,.08);border-radius:18px;padding:10px 24px}}
.idx{{position:absolute;top:220px;left:0;right:0;text-align:center;font-size:34px;color:#e9cdb4}}
"""
SIGN_GLYPH = ['♈', '♉', '♊', '♋', '♌', '♍', '♎', '♏', '♐', '♑', '♒', '♓']


def page(body, extra=''):
    return f"""<!doctype html><html lang="hi"><meta charset="utf-8"><style>{CSS}</style><body>
<div class="stars"></div><div class="mandala"></div><div class="frame"></div>
<div class="brand"><img src="{A}/favicon.svg"><b>Baba ज्योतिष</b></div>{extra}
<div class="main">{body}</div><div class="foot">www.babajyotish.com</div></body></html>"""


def rows(items, cls=''):
    return '<div class="card">' + ''.join(
        f'<div class="row {c or cls}"><div class="k">{e(k)}</div><div class="v">{v}</div></div>' for k, v, c in items) + '</div>'


def seqv(arr):
    a = arr[0]
    out = f"{e(a['name'])}<small>{e(a['till'])} तक</small>"
    return out


P = C['panchang']
fest = P.get('festivals_hi') or []
panchang_scenes = [
    (4.0, page(f"""<div class="kicker">{e(D['place'])} के अनुसार</div><h1>आज का<br>पंचांग</h1>
<h2>{e(D['dateHi'])}</h2><div class="sub">{e(D['vara'])} · {e(D['paksha'])}</div>""")),
    (7.0, page('<h2>पंचांग के पाँच अंग</h2>' + rows([
        ('तिथि', seqv(D['tithi']), ''), ('नक्षत्र', seqv(D['nakshatra']), ''), ('योग', seqv(D['yoga']), ''),
        ('करण', seqv(D['karana']), ''), ('वार', e(D['vara']), '')]))),
    (6.5, page('<h2>सूर्य · चंद्र · मास</h2>' + rows([
        ('सूर्योदय / सूर्यास्त', f"{e(D['sunrise'])} / {e(D['sunset'])}", ''),
        ('चंद्रोदय / चंद्रास्त', f"{e(D['moonrise'])} / {e(D['moonset'])}", ''),
        ('चंद्र राशि', e(D['moonSign']), ''), ('सूर्य राशि', e(D['sunSign']), ''),
        ('मास', e(D['month']).replace(' / ', '<small>') + '</small>', ''),
        ('संवत · ऋतु', f"{e(D['samvat'])}<small>{e(D['shaka'])} · {e(D['ritu'])} ऋतु</small>", '')]))),
    (7.0, page('<h2>शुभ और अशुभ समय</h2>' + rows([
        ('अभिजित मुहूर्त', e(D['abhijit']), 'good'), ('ब्रह्म मुहूर्त', e(D['brahma']), 'good'),
        ('राहु काल', e(D['rahukaal']), 'bad'), ('यमगंड', e(D['yamaganda']), 'bad'), ('गुलिक काल', e(D['gulika']), 'bad')]))),
    (7.0, page((f'<h2>आज का पर्व / व्रत</h2><div class="card"><div class="text">{"<br>".join(e(x) for x in fest)}</div></div>' if fest else '<h2>आज का संदेश</h2>')
               + f'<div class="card"><div class="text">{e(P["tip"])}</div></div>')),
    (4.5, page("""<h2>पूरा पंचांग, चौघड़िया<br>और मुफ़्त कुंडली</h2><div class="pill">www.babajyotish.com</div>
<div class="sub">रोज़ के वीडियो के लिए<br>चैनल सब्सक्राइब करें 🙏</div>""")),
]

R = C['rashifal']
TONE = {'शुभ': 't-good', 'मिश्रित': 't-mix', 'सावधानी': 't-warn'}
rashi_scenes = [(4.0, page(f"""<div class="kicker">चंद्र गोचर पर आधारित</div><h1>आज का<br>राशिफल</h1>
<h2>{e(D['dateHi'])}</h2><div class="sub">{e(D['vara'])} · चंद्रमा {e(D['moonSign'])} राशि में</div>"""))]
for i, rs in enumerate(D['rashis']):
    L = R['lines'][i]
    rashi_scenes.append((5.0, page(f"""<div class="big-sign">{SIGN_GLYPH[i]}&#xFE0E;</div><h1 style="font-size:104px">{e(rs['name'])}</h1>
<div class="tone {TONE[rs['tone']]}">आज का दिन: {e(rs['tone'])}</div>
<div class="card"><div class="text">{e(L['text'])}</div></div>
<div class="meta"><span>शुभ रंग: {e(L['color'])}</span><span>शुभ अंक: {e(str(L['number']))}</span></div>""",
        f'<div class="idx">{i + 1} / 12</div>')))
rashi_scenes.append((4.5, page("""<h2>अपनी जन्म कुंडली से<br>सटीक फल जानें</h2><div class="pill">www.babajyotish.com</div>
<div class="sub">यह सामान्य चंद्र राशिफल है।<br>रोज़ के वीडियो के लिए सब्सक्राइब करें 🙏</div>""")))


def music(path, dur, seed):
    """Soft tanpura-like drone (Sa–Pa–Sa) with a gentle bell at the start; made here, no outside audio."""
    sr = 44100; t = np.arange(int(sr * dur)) / sr; rng = np.random.default_rng(seed)
    base = 130.81  # C3
    sig = np.zeros_like(t)
    for f0, amp, ph in [(base * 1.5 / 2, .5, 0), (base, .55, 1.3), (base, .5, 2.6), (base / 2, .6, 3.9)]:  # Pa, Sa, Sa, low Sa
        cyc = 2.6  # one string pluck every 2.6 s, staggered
        env = np.exp(-((t - ph) % cyc) * 0.9) * (t >= ph)
        tone = sum(np.sin(2 * np.pi * f0 * k * t + rng.uniform(0, 6)) / k ** 1.3 for k in range(1, 9))
        sig += amp * env * tone
    pad = sum(np.sin(2 * np.pi * base * k * t) * .04 / k for k in (1, 2, 3)) * (0.6 + 0.4 * np.sin(2 * np.pi * t / 9))
    sig += pad
    bell = np.exp(-t * 1.6) * (np.sin(2 * np.pi * 523.25 * t) + .5 * np.sin(2 * np.pi * 1046.5 * t) + .25 * np.sin(2 * np.pi * 1568 * t))
    sig += .6 * bell
    fade = np.minimum(1, np.minimum(t / 1.5, (dur - t) / 2.0))
    sig = sig * fade; sig = sig / np.max(np.abs(sig)) * 0.32
    with wave.open(path, 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((sig * 32767).astype(np.int16).tobytes())


def render(name, scenes, seed):
    work = os.path.join(OUT, name); os.makedirs(work, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--allow-file-access-from-files'])
        pg = b.new_page(viewport={'width': W, 'height': H})
        for i, (_, htm) in enumerate(scenes):
            f = os.path.join(work, f's{i:02d}.html'); open(f, 'w', encoding='utf-8').write(htm)
            pg.goto('file://' + f); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(150)
            pg.screenshot(path=os.path.join(work, f's{i:02d}.png'))
        b.close()
    if ONLY_FRAMES: return
    lst = []
    for i, (dur, _) in enumerate(scenes):
        src, tmp, fin = [os.path.join(work, f's{i:02d}{x}') for x in ('.png', '.tmp.mp4', '.mp4')]
        vf = (f"format=yuv420p,loop=-1:1,trim=duration={dur},"
              f"scale=w='trunc(1080*(1+0.035*t/{dur})/2)*2':h=-2:eval=frame,crop=1080:1920,"
              f"fade=t=in:st=0:d=0.35,fade=t=out:st={dur - 0.35}:d=0.35,format=yuv420p")
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', src, '-vf', vf, '-r', str(FPS),
                        '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], check=True)
        os.replace(tmp, fin); lst.append(f"file '{fin}'")
    open(os.path.join(work, 'list.txt'), 'w').write('\n'.join(lst))
    total = sum(d for d, _ in scenes)
    wav = os.path.join(work, 'music.wav'); music(wav, total, seed)
    silent = os.path.join(work, 'video.mp4'); final = os.path.join(OUT, f'{name}.mp4'); tmp = final[:-4] + '.tmp.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', os.path.join(work, 'list.txt'), '-c', 'copy', silent], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', silent, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, final)
    print(final, round(total, 1), 's')


render('panchang', panchang_scenes, 1)
render('rashifal', rashi_scenes, 2)
