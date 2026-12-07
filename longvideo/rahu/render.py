"""Render the Rahu long video (1920x1080, 24 fps). python3 render.py stills t1 t2 … | python3 render.py part K N"""
import os, sys, json, math, subprocess
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = '/home/claude/babajyotish-videos'
sys.path.insert(0, ROOT)
from engine.video import FONTS, A
from playwright.sync_api import sync_playwright
IMGDIR = os.path.join(os.path.dirname(HERE), 'assets')
J = json.load(open(os.path.join(HERE, 'timeline.json'))); TL = J['TL']; T = J['T']; NF = J['NF']; FPS = J['FPS']; HOOK = J['HOOK']; OPEN = J['OPEN']
W, H = 1920, 1080

# ---------- Rahu portrait rig at screen size ----------
S = H / 1448
IMG = cv2.resize(cv2.imread(os.path.join(IMGDIR, 'rahu.png')), None, fx=S, fy=S, interpolation=cv2.INTER_AREA).astype(np.float32) / 255
MASK = cv2.resize(cv2.imread(os.path.join(IMGDIR, 'rahu_mask.png'), 0), (IMG.shape[1], IMG.shape[0])).astype(np.float32) / 255
IH, IW = IMG.shape[:2]
yy, xx = np.mgrid[0:IH, 0:IW].astype(np.float32)
MASK_CUT = MASK * np.clip((IH - yy) / 250, 0, 1) ** 1.3 * np.clip(xx / 70, 0, 1) * np.clip((IW - xx) / 70, 0, 1)
sc = lambda p: (p[0] * S, p[1] * S)
EYES = [sc((495, 517)), sc((612, 517))]; MOUTH = sc((551, 629)); ORB = (615 * S, 885 * S, 178 * S); WHEEL = (548 * S, 500 * S, 480 * S)
def gauss(cx, cy, sx, sy): return np.exp(-(((xx - cx) / sx) ** 2 + ((yy - cy) / sy) ** 2)).astype(np.float32)
W_HAIR = ((gauss(220 * S, 560 * S, 200 * S, 170 * S) + .7 * gauss(740 * S, 560 * S, 60 * S, 120 * S)) * MASK * (1 - gauss(556 * S, 560 * S, 120 * S, 140 * S))).astype(np.float32)
W_COBRA = (np.clip((780 * S - yy) / (380 * S), 0, 1) * gauss(900 * S, 560 * S, 140 * S, 400 * S) * (xx > 760 * S)).astype(np.float32)
W_JAW = (gauss(MOUTH[0], 700 * S, 105 * S, 85 * S) * np.clip((yy - 627 * S) / (6 * S), 0, 1)).astype(np.float32)
W_CHEST = gauss(560 * S, 1150 * S, 420 * S, 280 * S)
EYEF = (gauss(*EYES[0], 26 * S, 13 * S) + gauss(*EYES[1], 26 * S, 13 * S))[..., None] * np.array([.15, .55, 1.0], np.float32)
EYEF_A = (gauss(*EYES[0], 40 * S, 20 * S) + gauss(*EYES[1], 40 * S, 20 * S))[..., None] * np.array([.1, .45, 1.0], np.float32)
ox, oy, R = ORB; ROI = (int(ox - R * 1.7), int(oy - R * 1.7), int(ox + R * 1.7), int(min(IH, oy + R * 1.7)))
ry, rx = np.mgrid[ROI[1]:ROI[3], ROI[0]:ROI[2]].astype(np.float32)
RING = (np.clip(1 - np.abs(np.sqrt((rx - ox) ** 2 + (ry - oy) ** 2) - R) / (14 * S), 0, 1))[..., None] * np.array([.2, .65, 1.0], np.float32)
rs = np.random.default_rng(7); FA = np.linspace(0, 2 * np.pi, 200, endpoint=False); FPH = rs.uniform(0, 6.28, 200); FSP = rs.uniform(1.5, 4, 200); FL = rs.uniform(.15, .5, 200)
GL = cv2.getGaussianKernel(81, 22); GL = (GL @ GL.T).astype(np.float32); GL /= GL.max(); GL = GL[..., None] * np.array([.5, .85, 1.0], np.float32)
FADE = np.ones((IH, IW, 1), np.float32); FADE[:, -230:, 0] = np.linspace(1, 0, 230) ** 1.4

def portrait(t, open_=0., anger=0.):
    dx = W_HAIR * (6 * S * math.sin(0) + 7 * S * np.sin(t * 2.1 + yy / (45 * S))) + W_COBRA * (16 * S * math.sin(t * 1.3))
    dy = W_HAIR * (3 * S * np.sin(t * 1.6 + xx / (60 * S))) - W_JAW * (open_ * 26 * S) - W_CHEST * (2.2 * S * math.sin(t * 1.8)) + W_COBRA * (5 * S * math.sin(t * 1.3 + 1))
    out = cv2.remap(IMG, (xx - dx).astype(np.float32), (yy - dy).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if open_ > .06:
        drop = open_ * 24 * S; cy = MOUTH[1] + drop / 2; ax, ay = int(36 * S), max(1, int(drop / 2))
        cav = np.zeros((IH, IW), np.float32); cv2.ellipse(cav, (int(MOUTH[0]), int(cy)), (ax, ay), 0, 0, 360, 1, -1)
        cav = cv2.GaussianBlur(cav, (5, 5), 0)[..., None]; out = out * (1 - cav * .95) + np.array([.05, .03, .26], np.float32) * cav * .95
        lip = np.zeros((IH, IW), np.float32); cv2.ellipse(lip, (int(MOUTH[0]), int(cy)), (ax, ay), 0, 25, 155, 1, 2)
        out += cv2.GaussianBlur(lip, (5, 5), 0)[..., None] * np.array([.2, .45, .85], np.float32) * .45 * open_
    out += EYEF * (.55 + .25 * math.sin(t * 3.2)) + EYEF_A * anger * 1.4
    fire = np.zeros((ROI[3] - ROI[1], ROI[2] - ROI[0]), np.float32)
    Ls = R * (FL * (.6 + .4 * np.sin(t * FSP + FPH)) + .05)
    for a, l in zip(FA + t * .15, Ls):
        c, s_ = math.cos(a), math.sin(a)
        cv2.line(fire, (int(ox + c * R - ROI[0]), int(oy + s_ * R - ROI[1])), (int(ox + c * (R + l) - ROI[0]), int(oy + s_ * (R + l) - ROI[1])), 1.0, 2)
    fire = cv2.GaussianBlur(fire, (0, 0), 3)[..., None]
    out[ROI[1]:ROI[3], ROI[0]:ROI[2]] += fire * .6 * np.array([.2, .65, 1.0], np.float32) + RING * (.5 + .25 * math.sin(t * 5))
    a = math.pi * (1.15 + .7 * ((t * .25) % 1)); gx, gy = int(WHEEL[0] + math.cos(a) * WHEEL[2]), int(WHEEL[1] + math.sin(a) * WHEEL[2])
    x0, y0 = gx - 40, gy - 40
    if 0 <= x0 and x0 + 81 <= IW and 0 <= y0 and y0 + 81 <= IH: out[y0:y0 + 81, x0:x0 + 81] += GL * .9
    if anger > 0: out = out * (1 + np.array([-.25, -.2, .35], np.float32) * anger)
    return np.clip(out, 0, 1)

# ---------- space background (slow drift) ----------
rb = np.random.default_rng(11); BW, BH = 2300, 1200
SPACE = np.zeros((BH, BW, 3), np.float32); SPACE[:] = (.07, .02, .05)
for _ in range(60):
    cx, cy, r = rb.uniform(0, BW), rb.uniform(0, BH), rb.uniform(150, 420); col = np.array([[.6, .2, .45], [.7, .2, .35], [.45, .1, .5], [.3, .25, .8]][rb.integers(0, 4)], np.float32)
    blob = np.zeros((BH, BW), np.float32); cv2.circle(blob, (int(cx), int(cy)), int(r), 1, -1); SPACE += cv2.GaussianBlur(blob, (0, 0), r / 2)[..., None] * col * .11
for _ in range(1100):
    cv2.circle(SPACE, (int(rb.uniform(0, BW)), int(rb.uniform(0, BH))), int(rb.uniform(1, 2.6)), (1, 1, 1) if rb.random() < .8 else (.6, .85, 1), -1)
SPACE = np.clip(SPACE, 0, 1)
def space(t):
    x = int(190 + 180 * math.sin(t * .013)); y = int(60 + 50 * math.sin(t * .017)); return SPACE[y:y + H, x:x + W].copy()

ease = lambda x: 0 if x <= 0 else 1 if x >= 1 else 1 - (1 - x) ** 3
def cut_rgba(img, scale):
    rgba = np.dstack([img, MASK_CUT]); return rgba if scale == 1 else cv2.resize(rgba, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
def warp_y(rgba, ang):
    h, w = rgba.shape[:2]; c, s_ = math.cos(ang), math.sin(ang); f = 1600
    def pr(x, y): return [w / 2 + (x * c) * f / (f + x * s_), h / 2 + y * f / (f + x * s_)]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32([pr(-w / 2, -h / 2), pr(w / 2, -h / 2), pr(w / 2, h / 2), pr(-w / 2, h / 2)]))
    return cv2.warpPerspective(rgba, M, (w, h), borderValue=(0, 0, 0, 0))
def paste(dst, rgba, cx, cy, alpha=1.):
    h, w = rgba.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb: return
    s_ = rgba[ya - y0:yb - y0, xa - x0:xb - x0]; a = s_[..., 3:4] * alpha; dst[ya:yb, xa:xb] = dst[ya:yb, xa:xb] * (1 - a) + s_[..., :3] * a

PX, PCX, PCY = 10, 10 + IW / 2, H / 2    # where the portrait sits
re = np.random.default_rng(91); EN = 50; ELIFE = re.uniform(3, 7, EN); EPH = re.uniform(0, 7, EN); EX = re.uniform(0, W, EN); ES = re.uniform(2, 5, EN)
def embers(fr, t):
    ph = ((t + EPH) % ELIFE) / ELIFE; x = EX + np.sin(t * 1.5 + np.arange(EN)) * 30; y = H - ph * H * 1.1
    lay = np.zeros((H // 2, W // 2), np.float32)
    for xi, yi, p, s_ in zip(x, y, ph, ES): cv2.circle(lay, (int(xi / 2), int(yi / 2)), int(s_ / 2) + 1, float(math.sin(p * math.pi)), -1)
    lay = cv2.resize(cv2.GaussianBlur(lay, (0, 0), 1.5), (W, H))[..., None]; fr += lay * np.array([.2, .6, 1.0], np.float32) * 1.1

def beat_at(t):
    ch = TL[0]
    for c in TL:
        if t >= c['t0']: ch = c
    b = None
    for x in ch['beats']:
        if t >= x['t0'] - .1: b = x
    return ch, b

def base(f):
    t = f / FPS; op = 0.0   # no lip movement (owner prefers a still mouth)
    fr = space(t); ch, b = beat_at(t)
    anger = 0.
    if b and b['vis'].get('anger') and b['t0'] <= t <= b['t1'] + .4: anger = min(1, (t - b['t0']) / .5) * (.75 + .25 * math.sin(t * 12))
    if t < HOOK:   # Rahu spins in from deep space and lands on the left
        k = min(1, t / (HOOK - .25)); e = ease(k); ang = (1 - e) * 5 * math.pi; s_ = .15 + .85 * e
        rad = (1 - e) * 520; pa = (1 - e) * 7 + 1; cx, cy = PCX + 400 * (1 - e) + math.cos(pa) * rad, PCY + math.sin(pa) * rad * .5
        cut = cut_rgba(portrait(t), s_)
        if math.cos(ang) < 0: cut = cut[:, ::-1].copy(); cut[..., :3] *= .35
        cut = warp_y(cut, ang)
        trail = np.zeros((H // 2, W // 2), np.float32)
        for j in range(1, 12):
            ej = ease(max(0, k - j * .02)); rj = (1 - ej) * 520; pj = (1 - ej) * 7 + 1
            cv2.circle(trail, (int((PCX + 400 * (1 - ej) + math.cos(pj) * rj) / 2), int((PCY + math.sin(pj) * rj * .5) / 2)), int(28 * (.15 + .85 * ej)), 1 - j / 12, -1)
        fr += cv2.resize(cv2.GaussianBlur(trail, (0, 0), 9), (W, H))[..., None] * np.array([.6, .35, 1.0], np.float32) * .9
        paste(fr, cut, cx, cy, ease(t / .3))
    else:
        spin = next((c for c in TL[1:] if c['t0'] <= t < c['t0'] + 1.0), None)
        p = portrait(t, op, anger)
        if spin:      # Rahu turns once around at every new chapter
            k = (t - spin['t0']) / 1.0; ang = ease(k) * 2 * math.pi
            cut = cut_rgba(p, 1)
            if math.cos(ang) < 0: cut = cut[:, ::-1].copy(); cut[..., :3] *= .4
            paste(fr, warp_y(cut, ang), PCX, PCY)
        else:
            z = 1 + .035 * math.sin(t * .11)
            if abs(z - 1) > 1e-3: p = cv2.warpAffine(p, np.float32([[z, 0, IW / 2 * (1 - z)], [0, z, IH * .42 * (1 - z)]]), (IW, IH), borderMode=cv2.BORDER_REFLECT)
            if anger > 0:
                sh = int(5 * math.sin(t * 47)); p = np.roll(p, sh, axis=1)
            reg = fr[0:IH, PX:PX + IW]; fr[0:IH, PX:PX + IW] = reg * (1 - FADE) + p * FADE
    embers(fr, t)
    return np.clip(fr, 0, 1)

# ---------- the panel page (text, cards, diagrams) ----------
PAGE = os.path.join(HERE, 'panel.html')
def build_page():
    data = json.dumps(dict(TL=TL, T=T, HOOK=HOOK), ensure_ascii=False)
    html = open(os.path.join(HERE, 'panel_tpl.html'), encoding='utf-8').read().replace('/*FONTS*/', FONTS).replace('/*DATA*/', 'const D = ' + data + ';').replace('{A}', A)
    open(PAGE, 'w', encoding='utf-8').write(html)

def run(frames, out_path=None, still_dir=None):
    build_page()
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--allow-file-access-from-files']); pg = br.new_page(viewport={'width': W, 'height': H})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        cur = {}
        pg.route('**/base/*', lambda route: route.fulfill(status=200, content_type='image/jpeg', body=cur['jpg']))
        pg.goto('file://' + PAGE); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(500)
        ff = None
        if out_path:
            ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', out_path], stdin=subprocess.PIPE)
        for i, f in enumerate(frames):
            cur['jpg'] = cv2.imencode('.jpg', (base(f) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])[1].tobytes()
            pg.evaluate(f'render({f / FPS:.4f}, "base/{f}.jpg")')
            shot = pg.screenshot(type='jpeg', quality=90)
            if ff: ff.stdin.write(shot)
            else: open(os.path.join(still_dir, f's_{f / FPS:06.1f}.jpg'), 'wb').write(shot)
            if out_path and i % 240 == 0: print(os.path.basename(out_path), i, '/', len(frames), flush=True)
        if ff: ff.stdin.close(); ff.wait()
        br.close()
        if errs: print('PAGE ERRORS', errs[:5])

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        d = os.path.join(HERE, 'stills'); os.makedirs(d, exist_ok=True); run([int(float(x) * FPS) for x in sys.argv[2:]], still_dir=d)
    else:
        k, n = int(sys.argv[2]), int(sys.argv[3]); a, b = NF * k // n, NF * (k + 1) // n
        run(range(a, b), out_path=os.path.join(HERE, f'part{k}.mp4'))
