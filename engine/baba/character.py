"""Baba ज्योतिष mascot: a seated sage in flat-vector cartoon style, built as one SVG with switchable
groups for pose (arms), eyes and mouth. viewBox 0 0 600 800."""

OL = '#4a2310'      # outline
SKIN, SKIN_D, SKIN_L = '#e9a978', '#c97f50', '#f6c9a0'
ROBE, ROBE_D, ROBE_L = '#f08a24', '#c2560c', '#ffb052'
DRAPE, DRAPE_D = '#b8380c', '#8a2606'
HAIR, HAIR_D = '#fbfaf6', '#d8d2c6'
SW = 4  # outline width
SEAT = 'lotus'


def defs():
    return f'''<defs>
<linearGradient id="gRobe" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{ROBE_L}"/><stop offset="1" stop-color="{ROBE}"/></linearGradient>
<linearGradient id="gLeg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{ROBE}"/><stop offset="1" stop-color="{ROBE_D}"/></linearGradient>
<linearGradient id="gDrape" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#d2470f"/><stop offset="1" stop-color="{DRAPE_D}"/></linearGradient>
<radialGradient id="gFace" cx="45%" cy="38%" r="70%"><stop offset="0" stop-color="{SKIN_L}"/><stop offset="1" stop-color="{SKIN}"/></radialGradient>
<linearGradient id="gHair" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="{HAIR_D}"/></linearGradient>
<linearGradient id="gSeat" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9b1c31"/><stop offset="1" stop-color="#5e0f1e"/></linearGradient>
<radialGradient id="gAura" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#fff3c0" stop-opacity=".95"/><stop offset=".55" stop-color="#ffc94a" stop-opacity=".45"/><stop offset="1" stop-color="#ff9a2a" stop-opacity="0"/></radialGradient><linearGradient id="gPetal" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe0ee"/><stop offset=".6" stop-color="#f58ab6"/><stop offset="1" stop-color="#d14d85"/></linearGradient><linearGradient id="gPetalD" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffc2dc"/><stop offset="1" stop-color="#c2407a"/></linearGradient><linearGradient id="gBoard" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff6df"/><stop offset="1" stop-color="#f1dcae"/></linearGradient>
</defs>'''


def P(d, fill, sw=SW, extra=''):
    return f'<path d="{d}" fill="{fill}" stroke="{OL}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'


def seat_and_legs():
    s = []
    s.append(lotus_back() if SEAT == 'lotus' else f'<ellipse cx="300" cy="742" rx="272" ry="44" fill="url(#gSeat)" stroke="{OL}" stroke-width="{SW}"/>')
    # crossed legs (dhoti)
    s.append(P('M70 690 C60 640 120 600 200 598 L400 598 C480 600 540 640 530 690 C522 728 470 738 400 734 L200 734 C130 738 78 728 70 690 Z', 'url(#gLeg)'))
    # fold lines
    s.append(f'<path d="M150 660 C200 645 250 650 290 668 M450 660 C400 645 350 650 310 668" fill="none" stroke="{ROBE_D}" stroke-width="4" stroke-linecap="round"/>')
    # feet resting on the opposite knees
    for sx in (1, -1):
        g = f'<g transform="translate(300 0) scale({sx} 1) translate(-300 0)">'
        g += P('M176 674 C182 654 226 650 250 662 C262 668 262 688 244 692 C214 698 180 694 176 674 Z', 'url(#gFace)')
        for tx, ty, r in ((254, 664, 7), (258, 677, 6.5), (254, 689, 6)):
            g += f'<circle cx="{tx}" cy="{ty}" r="{r}" fill="{SKIN_L}" stroke="{OL}" stroke-width="2.5"/>'
        g += f'<ellipse cx="208" cy="674" rx="22" ry="9" fill="#e48c6a" opacity=".45"/></g>'
        s.append(g)
    if SEAT == 'lotus': s.append(lotus_front())
    return ''.join(s)


def torso():
    s = []
    s.append(P('M190 392 C230 372 370 372 410 392 C450 420 478 520 486 620 L114 620 C122 520 150 420 190 392 Z', 'url(#gRobe)'))
    # angavastram drape over the left shoulder (viewer's right) across the chest
    s.append(P('M402 388 C430 420 452 470 470 520 L470 600 C420 560 300 500 214 470 C250 440 330 410 402 388 Z', 'url(#gDrape)'))
    s.append(f'<path d="M222 468 C300 496 380 536 466 596" fill="none" stroke="#f2c24e" stroke-width="7" stroke-linecap="round"/>')
    s.append(f'<path d="M226 476 C300 504 378 544 462 604" fill="none" stroke="#f2c24e" stroke-width="2.5" stroke-dasharray="3 7" stroke-linecap="round"/>')
    # neck
    s.append(P('M270 330 L330 330 L334 392 C318 404 282 404 266 392 Z', SKIN_D))
    return ''.join(s)


def halo():
    """divine chakra behind the head. Group #halo-rot turns around (300,230); #halo-rot2 turns the other way."""
    import math
    rays = ''.join(
        f'<path d="M{300+150*math.cos(math.radians(a-4)):.1f} {230+150*math.sin(math.radians(a-4)):.1f} L{300+192*math.cos(math.radians(a)):.1f} {230+192*math.sin(math.radians(a)):.1f} L{300+150*math.cos(math.radians(a+4)):.1f} {230+150*math.sin(math.radians(a+4)):.1f} Z" fill="#ffd970" opacity=".85"/>'
        for a in range(0, 360, 15))
    dots = ''.join(f'<circle cx="{300+138*math.cos(math.radians(a)):.1f}" cy="{230+138*math.sin(math.radians(a)):.1f}" r="4.5" fill="#fff3c4"/>' for a in range(0, 360, 20))
    return ('<circle cx="300" cy="230" r="215" fill="url(#gAura)"/>'
            f'<g id="halo-rot" transform="rotate(0 300 230)">{rays}'
            '<circle cx="300" cy="230" r="150" fill="none" stroke="#f2c24e" stroke-width="7"/></g>'
            f'<g id="halo-rot2" transform="rotate(0 300 230)">{dots}'
            '<circle cx="300" cy="230" r="126" fill="none" stroke="#ffe39a" stroke-width="3" stroke-dasharray="14 10"/></g>'
            '<circle cx="300" cy="230" r="118" fill="#fff1c2" opacity=".35"/>')


def petal(bx, by, L, w, ang, fill, stroke='#9a2f5a'):
    d = f'M0 0 C{-w} {-L*.35:.1f} {-w*.6:.1f} {-L*.85:.1f} 0 {-L} C{w*.6:.1f} {-L*.85:.1f} {w} {-L*.35:.1f} 0 0 Z'
    return (f'<g transform="translate({bx:.1f} {by}) rotate({ang:.1f})"><path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="3.5" stroke-linejoin="round"/>'
            f'<path d="M0 -8 L0 {-L*.8:.1f}" stroke="#ffd0e4" stroke-width="3" stroke-linecap="round" opacity=".8"/></g>')


def lotus_back():
    s = '<ellipse cx="300" cy="808" rx="290" ry="26" fill="#ffffff" opacity=".28"/>'
    for bx in (95, 505):   # leaves
        s += f'<ellipse cx="{bx}" cy="800" rx="80" ry="20" fill="#4f9a4a" stroke="#24561f" stroke-width="3.5"/>'
    n = 9
    for i in range(n):
        bx = 120 + i * 360 / (n - 1)
        s += petal(bx, 790, 160, 56, (bx - 300) / 180 * 58, 'url(#gPetalD)')
    return s


def lotus_front():
    s = ''
    for i in range(7):
        bx = 120 + i * 360 / 6
        s += petal(bx, 812, 92, 52, (bx - 300) / 180 * 38, 'url(#gPetal)')
    return s


def hair_back():
    # long white hair falling behind the shoulders
    return P('M196 220 C190 300 200 360 180 420 C230 430 260 400 268 370 L332 370 C340 400 370 430 420 420 C400 360 410 300 404 220 C400 150 200 150 196 220 Z', 'url(#gHair)')


def head(eyes='open', mouth='closed'):
    s = []
    # ears
    s.append(P('M218 252 C200 244 196 280 214 292 C222 296 226 290 226 282 Z', SKIN))
    s.append(P('M382 252 C400 244 404 280 386 292 C378 296 374 290 374 282 Z', SKIN))
    # face
    s.append(P('M222 236 C222 168 260 146 300 146 C340 146 378 168 378 236 C378 290 352 336 300 340 C248 336 222 290 222 236 Z', 'url(#gFace)'))
    # hair over the head + side locks, top knot (jata) with a rudraksha bead
    s.append(P('M218 240 C206 176 240 132 300 130 C360 132 394 176 382 240 C374 206 356 184 330 178 C318 174 282 174 270 178 C244 184 226 206 218 240 Z', 'url(#gHair)'))
    s.append(P('M270 138 C256 112 266 80 300 74 C334 80 344 112 330 138 C314 146 286 146 270 138 Z', 'url(#gHair)'))
    s.append(P('M280 84 C284 60 316 60 320 84 C312 92 288 92 280 84 Z', 'url(#gHair)'))
    s.append(f'<path d="M276 100 C292 92 314 94 326 104 M272 118 C290 108 314 110 330 122 M286 76 C296 70 306 72 314 80" fill="none" stroke="{HAIR_D}" stroke-width="4" stroke-linecap="round"/>')
    for bx in range(268, 336, 11):
        s.append(f'<circle cx="{bx}" cy="{136 - abs(bx-301)*0.12:.1f}" r="5.5" fill="#7a3b16" stroke="{OL}" stroke-width="2"/>')
    # tripundra (three lines of ash) with red bindu
    for i, y in enumerate((196, 207, 218)):
        s.append(f'<path d="M262 {y} C285 {y-5} 315 {y-5} 338 {y}" fill="none" stroke="#fff3dc" stroke-width="6" stroke-linecap="round"/>')
    s.append('<circle cx="300" cy="207" r="7" fill="#d8202a" stroke="#8a1016" stroke-width="2"/>')
    # eyebrows (bushy, white)
    s.append(P('M246 236 C256 224 276 222 290 232 C276 232 262 236 252 242 Z', '#ffffff', 3))
    s.append(P('M354 236 C344 224 324 222 310 232 C324 232 338 236 348 242 Z', '#ffffff', 3))
    # eyes
    s.append(f'<g id="eyes-open" style="display:{"inline" if eyes=="open" else "none"}">'
             f'<ellipse cx="270" cy="254" rx="13" ry="10" fill="#fff" stroke="{OL}" stroke-width="3"/>'
             f'<ellipse cx="330" cy="254" rx="13" ry="10" fill="#fff" stroke="{OL}" stroke-width="3"/>'
             f'<circle cx="272" cy="255" r="7" fill="#3b1e0e"/><circle cx="332" cy="255" r="7" fill="#3b1e0e"/>'
             f'<circle cx="274.5" cy="252" r="2.4" fill="#fff"/><circle cx="334.5" cy="252" r="2.4" fill="#fff"/>'
             f'<path d="M256 250 C264 242 278 242 284 249 M316 249 C322 242 336 242 344 250" fill="none" stroke="{OL}" stroke-width="3.5" stroke-linecap="round"/></g>')
    s.append(f'<g id="eyes-closed" style="display:{"inline" if eyes=="closed" else "none"}">'
             f'<path d="M257 254 C264 262 278 262 284 254 M316 254 C322 262 336 262 343 254" fill="none" stroke="{OL}" stroke-width="4" stroke-linecap="round"/></g>')
    s.append(f'<g id="eyes-happy" style="display:{"inline" if eyes=="happy" else "none"}">'
             f'<path d="M257 258 C264 248 278 248 284 258 M316 258 C322 248 336 248 343 258" fill="none" stroke="{OL}" stroke-width="4" stroke-linecap="round"/></g>')
    s.append(f'<path d="M246 262 C242 266 242 270 244 274 M354 262 C358 266 358 270 356 274" fill="none" stroke="{SKIN_D}" stroke-width="3" stroke-linecap="round"/>')
    # cheeks
    s.append('<ellipse cx="252" cy="282" rx="12" ry="7" fill="#e8806a" opacity=".35"/><ellipse cx="348" cy="282" rx="12" ry="7" fill="#e8806a" opacity=".35"/>')
    # nose
    s.append(f'<path d="M300 258 C296 272 290 282 292 288 C296 293 306 293 310 288" fill="none" stroke="{SKIN_D}" stroke-width="4" stroke-linecap="round"/>')
    # beard (long, white, slightly wavy) — drawn before the mouth so the mouth sits on it
    s.append(P('M226 270 C226 330 236 380 262 420 C276 444 290 470 300 488 C310 470 324 444 338 420 C364 380 374 330 374 270 '
               'C362 300 344 316 330 318 C316 306 284 306 270 318 C256 316 238 300 226 270 Z', 'url(#gHair)'))
    s.append(f'<path d="M262 352 C268 380 280 406 292 430 M338 352 C332 380 320 406 308 430 M300 338 L300 448" fill="none" stroke="{HAIR_D}" stroke-width="4" stroke-linecap="round"/>')
    # mouth variants
    s.append(f'<g id="mouth-closed" style="display:{"inline" if mouth=="closed" else "none"}"><path d="M286 316 C294 321 306 321 314 316" fill="none" stroke="#7a2e1a" stroke-width="4" stroke-linecap="round"/></g>')
    s.append(f'<g id="mouth-open" style="display:{"inline" if mouth=="open" else "none"}"><path d="M284 312 C292 308 308 308 316 312 C314 330 286 330 284 312 Z" fill="#7a2416" stroke="{OL}" stroke-width="3"/><path d="M290 323 C296 327 304 327 310 323" fill="none" stroke="#e06a5a" stroke-width="4" stroke-linecap="round"/></g>')
    s.append(f'<g id="mouth-mid" style="display:{"inline" if mouth=="mid" else "none"}"><path d="M287 313 C294 311 306 311 313 313 C311 322 289 322 287 313 Z" fill="#7a2416" stroke="{OL}" stroke-width="3"/></g>')
    s.append(f'<g id="mouth-smile" style="display:{"inline" if mouth=="smile" else "none"}"><path d="M282 310 C292 324 308 324 318 310" fill="#7a2416" stroke="{OL}" stroke-width="3.5" stroke-linecap="round"/></g>')
    # moustache over the mouth
    s.append(P('M300 300 C288 292 266 292 250 306 C244 312 248 318 256 314 C270 306 286 306 300 310 C314 306 330 306 344 314 C352 318 356 312 350 306 C334 292 312 292 300 300 Z', '#ffffff', 3))
    return ''.join(s)


def mala():
    beads = []
    import math
    for i in range(23):
        t = math.pi * (0.04 + 0.92 * i / 22)
        x = 300 - 104 * math.cos(t); y = 396 + 110 * math.sin(t)
        beads.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7.5" fill="#7a3b16" stroke="{OL}" stroke-width="2"/>')
    return ''.join(beads)


# ---------- arms ----------
def sleeve(pts, w=58):
    d = 'M' + ' L'.join(f'{x} {y}' for x, y in pts)
    (ax, ay), (bx, by) = pts[-2], pts[-1]
    import math
    L = math.hypot(bx-ax, by-ay); ux, uy = (bx-ax)/L, (by-ay)/L
    cx, cy = bx - ux*18, by - uy*18
    cuff = f'<path d="M{cx-uy*w/2:.1f} {cy+ux*w/2:.1f} L{cx+uy*w/2:.1f} {cy-ux*w/2:.1f}" stroke="#f2c24e" stroke-width="8" stroke-linecap="butt"/>'
    return cuff_wrap(d, w, cuff)


def cuff_wrap(d, w, cuff):
    return (f'<path d="{d}" fill="none" stroke="{OL}" stroke-width="{w+2*SW}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{ROBE}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>' + cuff)


def palm(x, y, ang=0, s=1.0, flip=False):
    """open palm facing the viewer, fingers up, rotated by ang degrees."""
    sx = -s if flip else s
    g = (f'<g transform="translate({x} {y}) rotate({ang}) scale({sx} {s})">'
         + P('M-26 4 C-28 -18 -22 -30 -14 -30 L14 -30 C22 -30 28 -18 26 4 C24 26 12 34 0 34 C-12 34 -24 26 -26 4 Z', 'url(#gFace)', 3.5))
    for fx, fl in ((-17, 30), (-6, 38), (6, 38), (17, 32)):
        g += P(f'M{fx-5.5} -24 L{fx-5.5} {-24-fl+6} C{fx-5.5} {-24-fl-2} {fx+5.5} {-24-fl-2} {fx+5.5} {-24-fl+6} L{fx+5.5} -24 Z', 'url(#gFace)', 3)
    g += P('M-22 6 C-34 -2 -44 -14 -40 -20 C-36 -24 -28 -16 -20 -8 Z', 'url(#gFace)', 3)
    g += f'<ellipse cx="0" cy="4" rx="9" ry="7" fill="{SKIN_D}" opacity=".35"/></g>'
    return g


def fist_knee(x, y, flip=False):
    sx = -1 if flip else 1
    return (f'<g transform="translate({x} {y}) scale({sx} 1)">'
            + P('M-28 -10 C-28 -26 26 -28 30 -10 C34 8 18 22 0 22 C-18 22 -30 8 -28 -10 Z', 'url(#gFace)', 3.5)
            + f'<path d="M-14 -4 L-14 10 M0 -2 L0 14 M14 -4 L14 10" stroke="{SKIN_D}" stroke-width="3" stroke-linecap="round"/>'
            + P('M8 -18 C16 -28 30 -22 26 -12', 'none', 3) + '</g>')


def pointing(x, y, ang=0):
    return (f'<g transform="translate({x} {y}) rotate({ang})">'
            + P('M-24 -16 C-10 -26 14 -24 20 -12 L64 -12 C74 -12 74 2 64 2 L22 4 C20 18 4 26 -14 22 C-30 18 -34 -6 -24 -16 Z', 'url(#gFace)', 3.5)
            + f'<path d="M-6 6 L16 6 M-8 14 L12 14" stroke="{SKIN_D}" stroke-width="3" stroke-linecap="round"/>'
            + P('M-4 -18 C2 -30 18 -30 16 -16', 'url(#gFace)', 3) + '</g>')


def kundli_board(cx, cy, w=190):
    h = w / 2
    x0, y0, x1, y1 = cx - h, cy - h, cx + h, cy + h
    s = f'<rect x="{x0-8}" y="{y0-8}" width="{w+16}" height="{w+16}" rx="10" fill="#8a3a12" stroke="{OL}" stroke-width="{SW}"/>'
    s += f'<rect x="{x0}" y="{y0}" width="{w}" height="{w}" rx="4" fill="url(#gBoard)" stroke="#b0602a" stroke-width="2"/>'
    st = 'stroke="#a8321a" stroke-width="5" stroke-linecap="round"'
    s += f'<path d="M{x0} {y0} L{x1} {y1} M{x1} {y0} L{x0} {y1} M{cx} {y0} L{x1} {cy} L{cx} {y1} L{x0} {cy} Z" fill="none" {st}/>'
    s += f'<circle cx="{cx}" cy="{cy - h/2}" r="9" fill="#d8202a"/>'
    return s


def grip(x, y, flip=False):
    sx = -1 if flip else 1
    return (f'<g transform="translate({x} {y}) scale({sx} 1)">'
            + P('M-30 -26 C-14 -34 14 -32 22 -22 L22 24 C14 34 -14 34 -30 26 C-38 10 -38 -10 -30 -26 Z', 'url(#gFace)', 3.5)
            + f'<path d="M4 -24 L22 -24 M4 -8 L22 -8 M4 8 L22 8 M4 22 L20 22" stroke="{SKIN_D}" stroke-width="3" stroke-linecap="round"/></g>')


def namaste_hands():
    return ('<g>' + P('M300 360 C286 372 276 410 278 452 C280 470 292 478 300 476 C308 478 320 470 322 452 C324 410 314 372 300 360 Z', 'url(#gFace)', 3.5)
            + f'<path d="M300 368 L300 474 M289 390 L289 452 M311 390 L311 452" stroke="{SKIN_D}" stroke-width="3" stroke-linecap="round"/></g>')


POSES = {
    # name: callable -> svg
    'rest': lambda: sleeve([(200, 402), (156, 520), (166, 626)]) + sleeve([(400, 402), (444, 520), (434, 626)])
                    + fist_knee(168, 640) + fist_knee(432, 640, True),
    'namaste': lambda: sleeve([(200, 402), (196, 532), (282, 478)]) + sleeve([(400, 402), (404, 532), (318, 478)]) + namaste_hands(),
    'teach': lambda: sleeve([(200, 402), (156, 520), (166, 626)]) + fist_knee(168, 640)
                     + sleeve([(400, 402), (470, 500), (480, 420)]) + palm(482, 372, 8, 1.15),
    'kundli': lambda: sleeve([(200, 402), (182, 560), (214, 548)]) + sleeve([(400, 402), (418, 560), (386, 548)])
                      + kundli_board(300, 540, 200) + grip(208, 548) + grip(392, 548, True),
    'bless': lambda: sleeve([(200, 402), (132, 350), (118, 262)]) + sleeve([(400, 402), (468, 350), (482, 262)])
                     + palm(116, 222, -10, 1.15, True) + palm(484, 222, 10, 1.15),
    'point': lambda: sleeve([(200, 402), (156, 520), (166, 626)]) + fist_knee(168, 640)
                     + sleeve([(400, 402), (470, 470), (516, 410)]) + pointing(520, 400, -40),
}


def baba_svg(pose='rest', eyes='open', mouth='closed', all_poses=False, width=600, halo_on=True):
    """One SVG. With all_poses=True every pose/eyes/mouth group is present (ids pose-<name>), for animation."""
    body = hair_back() + torso() + seat_and_legs() + mala().replace('<circle', '<circle', 0)
    # legs over the robe hem, then mala, then head
    body = (f'<g id="halo">{halo()}</g>' if halo_on else '') + f'<g id="bodyg">' + hair_back() + torso() + seat_and_legs() + mala() + head(eyes, mouth)
    arms = ''
    for name, fn in POSES.items():
        if all_poses or name == pose:
            arms += f'<g id="pose-{name}" style="display:{"inline" if name == pose else "none"}">{fn()}</g>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 830" width="{width}" height="{int(width*830/600)}" overflow="visible">{defs()}'
            f'<g id="baba">{body}{arms}</g></g></svg>')


if __name__ == '__main__':
    import sys, os
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    for p in POSES:
        open(os.path.join(out, f'baba_{p}.svg'), 'w').write(baba_svg(p, 'open', 'smile' if p in ('bless', 'namaste') else 'closed'))
