"""Chanda Mama host videos (daily, weekly, monthly and yearly rashifal).

Chanda Mama spins in fast (10 turns), then speaks every line with a smiling, lip-synced mouth and moving hands,
while planets revolve around him; the text appears on a card below him in step with his voice, with a short
pause before every heading and new line. At the end he waves bye with both hands.

spec = {name, tag, music?, scenes: [{html, acc?, segs: [{text, g, head?}]}]}"""
import os, json, html, subprocess, wave, math, re
import multiprocessing as mp
import numpy as np
import cv2
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'engine', 'host', 'host.html')
W, H, FPS = 1080, 1920, 24
SPIN = 1.2          # seconds of spinning at the start (was 3.0; viewers decide in the first 2 seconds)
LIMIT = 176         # stay under the 3-minute Shorts limit
e = lambda s: html.escape(str(s))
SIGN = '♈♉♊♋♌♍♎♏♐♑♒♓'
ELEM = ['#e8573a', '#3f9a52', '#d9a21b', '#2f8fd0'] * 3     # fire, earth, air, water
ICONS = {
    'wa': ('#25d366', 'M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.3 14.1c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .1-3.3-.8-2.8-1.1-4.5-3.9-4.7-4.1-.1-.2-1.1-1.5-1.1-2.8s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.8 2c.1.1.1.3 0 .5l-.3.5-.4.4c-.1.1-.3.3-.1.6.2.3.7 1.2 1.5 1.9 1 .9 1.9 1.2 2.2 1.3.3.1.4.1.6-.1l.8-1c.2-.3.4-.2.6-.1l1.9.9c.3.1.5.2.5.3.1.1.1.7-.1 1.3z'),
    'fb': ('#1877f2', 'M14 8h3V4h-3c-2.8 0-4.5 1.8-4.5 4.6V11H7v4h2.5v8h4v-8h3l.5-4h-3.5V9c0-.6.4-1 1-1z'),
    'ig': ('linear-gradient(45deg,#f9a03f,#e1306c 55%,#833ab4)', 'M12 7.3A4.7 4.7 0 1 0 16.7 12 4.7 4.7 0 0 0 12 7.3zm0 7.7a3 3 0 1 1 3-3 3 3 0 0 1-3 3zm6-7.9a1.1 1.1 0 1 1-1.1-1.1A1.1 1.1 0 0 1 18 7.1zM21 7a5.4 5.4 0 0 0-1.5-3.6A5.4 5.4 0 0 0 16 2H8a5.4 5.4 0 0 0-3.6 1.4A5.4 5.4 0 0 0 3 7v10a5.4 5.4 0 0 0 1.4 3.6A5.4 5.4 0 0 0 8 22h8a5.4 5.4 0 0 0 3.6-1.4A5.4 5.4 0 0 0 21 17z'),
    'tg': ('#29a9eb', 'M21.4 4.1 18.3 19c-.2 1-.8 1.3-1.7.8l-4.6-3.4-2.2 2.1c-.3.3-.5.5-1 .5l.3-4.7 8.5-7.7c.4-.3-.1-.5-.6-.2L6.5 13 2 11.6c-1-.3-1-1 .2-1.5L20 3.3c.8-.3 1.6.2 1.4.8z'),
    'yt': ('#ff0000', 'M21.6 7.2a2.5 2.5 0 0 0-1.8-1.8C18.2 5 12 5 12 5s-6.2 0-7.8.4A2.5 2.5 0 0 0 2.4 7.2 26 26 0 0 0 2 12a26 26 0 0 0 .4 4.8 2.5 2.5 0 0 0 1.8 1.8C5.8 19 12 19 12 19s6.2 0 7.8-.4a2.5 2.5 0 0 0 1.8-1.8A26 26 0 0 0 22 12a26 26 0 0 0-.4-4.8zM10 15V9l5.2 3z'),
}
def icon(k, size=92):
    bg, d = ICONS[k]
    return f'<span class="ic" style="width:{size}px;height:{size}px;background:{bg}"><svg viewBox="0 0 24 24" width="{int(size*.58)}" height="{int(size*.58)}"><path fill="#fff" d="{d}"/></svg></span>'

def sentences(t):
    """Split a paragraph into sentences, so each new line starts after a short pause."""
    parts = [p.strip() for p in re.split(r'(?<=[।!?])\s+', t.strip()) if p.strip()]
    return parts or [t]

# ---------- cards ----------
def card_title(kicker, title, sub, chip, voice):
    h = f'<div class="g kick" data-g="1">{e(kicker)}</div><h1 class="g" data-g="1">{title}</h1><div class="g sub" data-g="2">{e(sub)}</div>' + (f'<div class="g chip" data-g="3">{e(chip)}</div>' if chip else '')
    return dict(html=h, segs=[dict(text=s, g=2 if i else 1) for i, s in enumerate(sentences(voice))], first=True)

def card_rashi(i, name, text, sub='', tone=None, meta=None, spoken_meta=None, spoken_name=None):
    TN = {'शुभ': 'good', 'मिश्रित': 'mix', 'सावधानी': 'warn'}
    h = (f'<div class="head g" data-g="1"><div class="gl">{SIGN[i]}&#xFE0E;</div><div class="nm">{e(name)}{f"<small>{e(sub)}</small>" if sub else ""}</div>'
         + (f'<div class="tone {TN.get(tone, "mix")}">{e(tone)}</div>' if tone else '') + '</div>'
         + f'<div class="tx g" data-g="2">{e(text)}</div>'
         + (f'<div class="meta g" data-g="3">{"".join(f"<span>{e(k)}: <b>{e(v)}</b></span>" for k, v in meta)}</div>' if meta else ''))
    segs = [dict(text=spoken_name or f'{name} राशि।', g=1, head=True)] + [dict(text=s, g=2) for s in sentences(text)]
    if spoken_meta: segs.append(dict(text=spoken_meta, g=3))
    return dict(html=h, acc=ELEM[i], segs=segs, cue=True)

def card_points(i, name, sub, items, spoken_name=None):
    """items: [(label, text)] — one rashi's year, point by point"""
    h = (f'<div class="head g" data-g="1"><div class="gl">{SIGN[i]}&#xFE0E;</div><div class="nm">{e(name)}<small>{e(sub)}</small></div></div><div class="pts">'
         + ''.join(f'<div class="pt g" data-g="{2 + k}"><i>{e(lb)}</i><span>{e(tx)}</span></div>' for k, (lb, tx) in enumerate(items)) + '</div>')
    segs = [dict(text=spoken_name or name, g=1, head=True)]
    for k, (lb, tx) in enumerate(items):
        segs.append(dict(text=f'{lb}।', g=2 + k, head=True)); segs += [dict(text=s, g=2 + k) for s in sentences(tx)]
    return dict(html=h, acc=ELEM[i], segs=segs, cue=True)

def card_text(heading, text, acc='#ffd479'):
    h = f'<h2 class="g" data-g="1">{e(heading)}</h2><div class="tx c g" data-g="2">{e(text)}</div>'
    return dict(html=h, acc=acc, segs=[dict(text=heading + '।', g=1, head=True)] + [dict(text=s, g=2) for s in sentences(text)], cue=True)

CONTACT_V = 'कुंडली और गुण मिलान के लिए स्क्रीन पर दिए नंबर पर संपर्क करें।'
def card_outro(heading='आज के लिए बस इतना ही!', share_v='वीडियो अच्छा लगा हो तो व्हाट्सऐप, फ़ेसबुक और इंस्टाग्राम पर शेयर करें, और चैनल को सब्सक्राइब करें।', bye='फिर मिलेंगे। बाय बाय!'):
    h = (f'<h2 class="g" data-g="1">{e(heading)}</h2>'
         f'<div class="share g" data-g="2"><figure>{icon("wa")}<figcaption>WhatsApp</figcaption></figure><figure>{icon("fb")}<figcaption>Facebook</figcaption></figure><figure>{icon("ig")}<figcaption>Instagram</figcaption></figure><figure>{icon("tg")}<figcaption>Telegram</figcaption></figure></div>'
         f'<div class="contact g" data-g="3"><b>कुंडली बनवाने, गुण मिलान और ज्योतिषी से सलाह के लिए</b><span>📞 9729222224</span><small>www.babajyotish.com</small></div>'
         f'<div class="subbtn g" data-g="2">{icon("yt", 58)} सब्सक्राइब करें</div>')
    return dict(html=h, segs=[dict(text=heading, g=1, head=True), dict(text=share_v, g=2), dict(text=CONTACT_V, g=3), dict(text=bye, g=4, bye=True)])

# ---------- timeline ----------
def timeline(scenes, durs, pause=1.0):
    """durs[i][j] = seconds of segment j of scene i. Returns segment start times and scene windows."""
    t = 0.35; starts, win, cues, bye = [], [], [], None   # he speaks the hook while he spins in
    for i, sc in enumerate(scenes):
        if i: t += 0.95 * pause                      # pause between cards
        st = []; s0 = t
        for j, sg in enumerate(sc['segs']):
            if j:
                prev = sc['segs'][j - 1]
                t += (0.75 if prev.get('head') else 0.55 if prev['g'] != sg['g'] else 0.32) * pause
            if sg.get('bye'): bye = t - 0.25
            st.append(t); t += durs[i][j]
        starts.append(st); win.append(s0)
        if sc.get('cue'): cues.append(s0)
    T = t + 2.2
    scn = []
    for i, sc in enumerate(scenes):
        t0 = -0.5 if i == 0 else win[i] - 0.4
        t1 = (win[i + 1] - 0.4) if i + 1 < len(scenes) else T + 1
        g = {}
        for sg, st in zip(sc['segs'], starts[i]): g.setdefault(str(sg['g']), st - 0.12)
        if i == 0: g['1'] = -0.6; g['2'] = min(g.get('2', 0), -0.6)   # the title card is fully on screen from the first frame
        scn.append(dict(html=sc['html'], cls='', t0=round(t0, 3), t1=round(t1, 3), g={k: round(v, 3) for k, v in g.items()}, acc=sc.get('acc')))
    return starts, scn, cues, (bye if bye else T - 3), T

# ---------- sound ----------
def whoosh(sr, dur=SPIN):
    n = int(sr * dur); t = np.arange(n) / sr; rng = np.random.default_rng(5)
    noise = rng.normal(0, 1, n).astype(np.float32); out = np.zeros(n, np.float32); y = 0.0
    k = 0.02 + 0.25 * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2          # a moving low-pass = rising, falling rush
    for i in range(n): y += k[i] * (noise[i] - y); out[i] = y
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5 * (1 + .5 * np.sin(2 * np.pi * t * (3 + 8 * t / dur)))
    return out / (np.abs(out).max() + 1e-6) * env * 0.35

def chime(sr):
    t = np.arange(int(sr * 2.5)) / sr
    return (sum(np.sin(2 * np.pi * f * t) * a for f, a in ((1318.5, .5), (1975.5, .3), (2637, .15))) * np.exp(-t * 2.2) * 0.3).astype(np.float32)

def lipsync(v, sr, n):
    """per frame: how open the mouth is (loudness) and how round (low, dark sounds = round)"""
    hop = sr / FPS; win = int(.045 * sr); op = np.zeros(n); cen = np.zeros(n)
    f = np.fft.rfftfreq(win, 1 / sr); hw = np.hanning(win)
    for i in range(n):
        c = int(i * hop); seg = v[max(0, c - win // 2): c + win // 2]
        if len(seg) < win: seg = np.pad(seg, (0, win - len(seg)))
        op[i] = np.sqrt(np.mean(seg ** 2)); sp = np.abs(np.fft.rfft(seg * hw)); cen[i] = (sp * f).sum() / (sp.sum() + 1e-9)
    ref = np.percentile(op[op > 0.01], 95) if (op > 0.01).any() else 1
    op = np.clip(op / ref - 0.12, 0, 1) * 1.1; rd = np.clip((2300 - cen) / 1500, 0, 1) * (op > .1)
    sm, rs = np.zeros(n), np.zeros(n)
    for i in range(n):
        p = sm[i - 1] if i else 0; sm[i] = p + (op[i] - p) * (0.75 if op[i] > p else 0.5)
        q = rs[i - 1] if i else 0; rs[i] = q + (rd[i] - q) * 0.4
    return np.where(sm < 0.07, 0, np.minimum(sm, 0.95)), rs

def om_bed(dur, sr=44100, f0=136.1):
    """Soft chanted 'ॐ' (A-U-M) every 9 seconds over a quiet tanpura-like drone, with a long reverb."""
    from scipy.signal import butter, sosfilt
    n = int(dur * sr); out = np.zeros(n, np.float32); rng = np.random.default_rng(3)
    def bp(lo, hi): return butter(2, [lo, hi], 'bandpass', fs=sr, output='sos')
    FORM = {'a': [(650, 1, 0), (1080, .6, 0), (2450, .15, 0)], 'u': [(380, 1, 0), (720, .45, 0), (2300, .06, 0)], 'm': [(250, 1, 0)]}
    L = int(sr * 6.6); t = np.arange(L) / sr
    def chant(f, amp):
        ph = 2 * np.pi * np.cumsum(f * (1 + .004 * np.sin(2 * np.pi * 5.1 * t) + .002 * rng.normal(0, 1, L).cumsum() / np.sqrt(L))) / sr
        src = sum(np.sin(k * ph) / k ** 1.2 for k in range(1, 30)).astype(np.float32) + .02 * rng.normal(0, 1, L).astype(np.float32)
        v = {}
        for k, fs in FORM.items():
            v[k] = sum(g * sosfilt(bp(c * .85, c * 1.15), src) for c, g, _ in fs)
            if k == 'm': v[k] = sosfilt(butter(4, 320, 'lowpass', fs=sr, output='sos'), src) * 1.4
        def w(a, b, c, d): return np.clip(np.minimum((t - a) / (b - a + 1e-9), (d - t) / (d - c + 1e-9)), 0, 1)
        y = v['a'] * w(0, .45, 1.1, 1.7) + v['u'] * w(1.1, 1.7, 2.6, 3.2) + v['m'] * w(2.6, 3.2, 5.0, 6.6)
        return (y / (np.abs(y).max() + 1e-6) * amp).astype(np.float32)
    one = chant(f0, .55) + chant(f0 * .5, .35) + chant(f0 * 1.003, .25)
    for st in np.arange(0.5, dur, 9.0):
        a = int(st * sr); b = min(n, a + L); out[a:b] += one[:b - a]
    tt = np.arange(n) / sr     # drone: Sa and Pa, gently breathing
    drone = sum(np.sin(2 * np.pi * f * tt + p) * g for f, g, p in ((f0 / 2, .3, 0), (f0, .18, 1), (f0 * 1.5, .12, 2), (f0 * 2, .06, 3)))
    out += (drone * (.6 + .4 * np.sin(2 * np.pi * tt / 9.0) ** 2) * .35).astype(np.float32)
    ir = (rng.normal(0, 1, int(sr * 2.2)) * np.exp(-np.arange(int(sr * 2.2)) / sr * 2.6)).astype(np.float32)
    from scipy.signal import fftconvolve
    wet = fftconvolve(out, ir)[:n]; y = out * .6 + wet / (np.abs(wet).max() + 1e-6) * np.abs(out).max() * .7
    fade = np.minimum(1, np.minimum(tt / 2.0, (dur - tt) / 2.0)); y = y * fade
    return (y / (np.abs(y).max() + 1e-6) * .5).astype(np.float32)

# ---------- render ----------
def _render_part(spec_json, frames, path, sub_until):
    """Render frames [(i, t, open, round)] into one MP4 part."""
    tmp = path[:-4] + '.tmp.mp4'
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--allow-file-access-from-files', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = b.new_page(viewport={'width': W, 'height': H}); pg.add_init_script(f'window.SPEC={spec_json};')
        pg.goto('file://' + PAGE); pg.wait_for_function('window.__ready === 1', timeout=60000)
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-r', str(FPS), tmp], stdin=subprocess.PIPE)
        for i, t, a, r in frames:
            if t < sub_until:   # motion blur while he spins: average three moments
                acc = None
                for k in range(3):
                    pg.evaluate(f'frame({t + k / (3 * FPS):.4f},{a:.3f},{r:.3f})')
                    im = np.frombuffer(pg.screenshot(type='png'), np.uint8)
                    arr = cv2.imdecode(im, cv2.IMREAD_COLOR).astype(np.float32); acc = arr if acc is None else acc + arr
                ok, buf = cv2.imencode('.jpg', (acc / 3).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92]); ff.stdin.write(buf.tobytes())
            else:
                pg.evaluate(f'frame({t:.4f},{a:.3f},{r:.3f})'); ff.stdin.write(pg.screenshot(type='jpeg', quality=92))
        ff.stdin.close(); rc = ff.wait(); b.close()
    if rc: raise RuntimeError('ffmpeg failed for ' + path)
    os.replace(tmp, path)

def _star(a): return _render_part(*a)

def build_host(spec, out_path, work, say, VSR, speed=1.0, frames_only=False, stills=None):
    os.makedirs(work, exist_ok=True)
    scenes = spec['scenes']
    pause = 1.0
    for attempt in range(4):
        durs = [[len(say(sg['text'], speed)) / VSR for sg in sc['segs']] for sc in scenes]
        starts, scn, cues, bye, T = timeline(scenes, durs, pause)
        if T <= LIMIT: break
        if speed < 1.16: speed = round(min(1.16, speed * T / (LIMIT - 4)), 3)
        else: pause = max(0.55, pause * 0.8)
        print(spec.get('name'), 'too long', round(T, 1), 's → speed', speed, 'pause', round(pause, 2))
    if T > 178: raise SystemExit(f"{spec.get('name')}: {T:.0f} s is over the Shorts limit; shorten the texts")
    sj = json.dumps(dict(tag=spec['tag'], scenes=scn, spinEnd=SPIN, byeStart=round(bye, 3), T=round(T, 3), cues=[round(c, 3) for c in cues]), ensure_ascii=False)
    open(os.path.join(work, 'spec.json'), 'w', encoding='utf-8').write(sj)
    if frames_only:   # still pictures at chosen moments, to check the look
        ts = stills or [1.5, SPIN + 1] + [s['t0'] + 3.5 for s in scn[1:]] + [bye + 1.0]
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--allow-file-access-from-files', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
            pg = b.new_page(viewport={'width': W, 'height': H}); pg.add_init_script(f'window.SPEC={sj};'); pg.goto('file://' + PAGE); pg.wait_for_function('window.__ready === 1', timeout=60000)
            for k, t in enumerate(ts):
                pg.evaluate(f'frame({t:.3f},{0.5 if k % 2 else 0.0},0.2)'); pg.screenshot(path=os.path.join(work, f'prev_{k:02d}.jpg'), type='jpeg', quality=88)
            b.close()
        return round(T, 1)
    # sound: voice placed with its pauses, the spin whoosh and chime, music ducked under the voice
    sr = 44100; n = int(T * sr) + sr; voice = np.zeros(n, np.float32)
    for i, sc in enumerate(scenes):
        for j, sg in enumerate(sc['segs']):
            a = say(sg['text'], speed); v = np.interp(np.arange(int(len(a) * sr / VSR)) / sr, np.arange(len(a)) / VSR, a).astype(np.float32)
            st = int(starts[i][j] * sr); voice[st:st + len(v)] += v[:n - st]
    from engine.video import music
    mus = om_bed(T + 1, sr)[:n] * 0.85 if spec.get('music', 'om') == 'om' else music(T + 1, spec['music'], 9)[:n]
    mus = np.pad(mus, (0, n - len(mus)))
    env = np.convolve((np.abs(voice) > 0.02).astype(np.float32), np.ones(int(sr * .25), np.float32) / int(sr * .25), 'same')
    env = np.convolve(np.minimum(1, env * 4), np.ones(int(sr * .3), np.float32) / int(sr * .3), 'same')
    fx = np.zeros(n, np.float32); w = whoosh(sr); fx[:len(w)] += w; c = chime(sr); s0 = int(SPIN * sr); fx[s0:s0 + len(c)] += c[:n - s0]
    mixd = mus * (1 - 0.72 * np.minimum(1, env)) + voice * 0.85 + fx
    mixd = mixd / max(1, np.max(np.abs(mixd)) / 0.97)
    wav = os.path.join(work, 'mix.wav')
    with wave.open(wav, 'w') as w_: w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(sr); w_.writeframes((mixd * 32767).astype(np.int16).tobytes())
    # lip sync from the voice alone
    N = int(T * FPS); op, rd = lipsync(voice, sr, N)
    frames = [(i, i / FPS, float(op[i]), float(rd[i])) for i in range(N)]
    # 10-second chunks, two at a time (one per processor); finished chunks are kept, so a stopped render resumes
    CH = FPS * 10; parts = []; todo = []
    import hashlib; key = hashlib.sha1((sj + str(T) + open(PAGE).read()).encode()).hexdigest()[:8]
    for k in range(0, N, CH):
        pth = os.path.join(work, f'chunk_{key}_{k // CH:03d}.mp4'); parts.append(pth)
        if not os.path.exists(pth): todo.append((sj, frames[k:k + CH], pth, SPIN + 0.15))
    print(spec.get('name'), f'{len(parts) - len(todo)}/{len(parts)} chunks already done', flush=True)
    with mp.get_context('fork').Pool(2) as pool:
        for _ in pool.imap_unordered(_star, todo): print('.', end='', flush=True)
    print()
    open(os.path.join(work, 'list.txt'), 'w').write('\n'.join(f"file '{p}'" for p in parts))
    silent = os.path.join(work, 'video.mp4'); tmp = out_path[:-4] + '.tmp.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', os.path.join(work, 'list.txt'), '-c', 'copy', silent], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', silent, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
                    '-ar', '48000', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, out_path)
    return round(T, 1)
