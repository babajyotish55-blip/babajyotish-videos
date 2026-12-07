"""Rahu: the crowned shadow-planet head with a smoky serpent tail (original illustration). viewBox 0 0 400 470."""
OL = '#0e1220'


def rahu_svg(width=400, cls='rahu', uid='r'):
    u = uid
    P = lambda d, fill, sw=4, extra='': f'<path d="{d}" fill="{fill}" stroke="{OL}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'
    defs = (f'<defs><radialGradient id="{u}aura" cx="50%" cy="48%" r="50%"><stop offset="0" stop-color="#6a3a9a" stop-opacity=".85"/><stop offset=".6" stop-color="#2a1640" stop-opacity=".55"/><stop offset="1" stop-color="#120a20" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="{u}skin" cx="42%" cy="38%" r="70%"><stop offset="0" stop-color="#6f86b8"/><stop offset=".6" stop-color="#43557f"/><stop offset="1" stop-color="#28324f"/></radialGradient>'
            f'<linearGradient id="{u}gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff0a8"/><stop offset=".45" stop-color="#f2b934"/><stop offset="1" stop-color="#9a5e0a"/></linearGradient>'
            f'<linearGradient id="{u}tail" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#4a3a7a"/><stop offset="1" stop-color="#1a1030"/></linearGradient></defs>')
    s = [defs, f'<circle cx="200" cy="230" r="200" fill="url(#{u}aura)"/>']
    # smoky serpent tail coiling under the head
    s.append(P('M150 330 C90 360 70 420 130 440 C190 460 260 440 300 410 C330 388 330 350 300 350 C270 352 280 390 240 400 C200 410 160 400 170 380 C180 362 200 360 210 350 Z', f'url(#{u}tail)', 4))
    s.append('<path d="M300 410 C330 430 352 452 372 446 C360 440 346 420 330 402" fill="#2a1a48" stroke="#0e1220" stroke-width="4" stroke-linejoin="round"/>')
    s.append('<path d="M120 420 C160 436 220 432 270 412 M150 380 C190 392 230 388 262 372" fill="none" stroke="#8a74c8" stroke-width="3" opacity=".55" stroke-linecap="round"/>')
    for x, y, r in ((110, 350, 26), (86, 300, 18), (300, 330, 22), (320, 290, 14), (200, 345, 30)):
        s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#3a2a5e" opacity=".3"/>')
    # neck (smoky cut)
    s.append(P('M160 300 L240 300 L246 346 C230 336 222 352 206 342 C190 354 178 336 154 346 Z', f'url(#{u}skin)', 4))
    # earrings + ears
    for sx in (1, -1):
        g = f'<g transform="translate(400 0) scale(-1 1)">' if sx < 0 else '<g>'
        g += P('M112 226 C92 214 86 260 108 270 Z', f'url(#{u}skin)', 4)
        g += f'<circle cx="104" cy="292" r="20" fill="none" stroke="url(#{u}gold)" stroke-width="8"/><circle cx="104" cy="312" r="7" fill="#d8202a" stroke="{OL}" stroke-width="2"/></g>'
        s.append(g)
    # face
    s.append(P('M110 220 C110 150 150 124 200 124 C250 124 290 150 290 220 C290 286 252 318 200 320 C148 318 110 286 110 220 Z', f'url(#{u}skin)', 5))
    # crown (mukut)
    s.append(P('M112 168 C140 150 260 150 288 168 L282 190 C250 178 150 178 118 190 Z', f'url(#{u}gold)', 4))
    s.append(P('M126 160 L134 96 L162 128 L178 60 L200 112 L222 60 L238 128 L266 96 L274 160 C240 146 160 146 126 160 Z', f'url(#{u}gold)', 4))
    s.append(P('M186 40 C186 20 214 20 214 40 C214 60 200 74 200 74 C200 74 186 60 186 40 Z', f'url(#{u}gold)', 3.5))
    for x, y, r, c in ((200, 128, 13, '#d8202a'), (156, 140, 7, '#2a9d4a'), (244, 140, 7, '#2a9d4a'), (200, 42, 7, '#3a7ad8'), (150, 176, 5, '#d8202a'), (200, 172, 6, '#d8202a'), (250, 176, 5, '#d8202a')):
        s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{OL}" stroke-width="2"/><circle cx="{x-r*.3:.1f}" cy="{y-r*.35:.1f}" r="{r*.3:.1f}" fill="#fff" opacity=".7"/>')
    s.append('<path d="M140 104 L150 150 M260 104 L250 150" stroke="#9a5e0a" stroke-width="3" opacity=".6"/>')
    # brows, eyes
    s.append(P('M138 214 C150 196 176 196 190 210 C176 208 156 210 142 222 Z', '#0e1220', 2))
    s.append(P('M262 214 C250 196 224 196 210 210 C224 208 244 210 258 222 Z', '#0e1220', 2))
    for cx in (166, 234):
        s.append(f'<path d="M{cx-22} 232 C{cx-12} 218 {cx+12} 218 {cx+22} 232 C{cx+12} 244 {cx-12} 244 {cx-22} 232 Z" fill="#fff6e0" stroke="{OL}" stroke-width="3"/>')
        s.append(f'<circle cx="{cx+2}" cy="231" r="9" fill="#e0641a"/><circle cx="{cx+2}" cy="231" r="4.5" fill="#120a0a"/><circle cx="{cx+5}" cy="228" r="2.2" fill="#fff"/>')
    # nose
    s.append('<path d="M200 236 C194 252 184 262 188 270 C194 276 206 276 212 270 C216 262 206 252 200 236" fill="none" stroke="#1e2640" stroke-width="4" stroke-linecap="round"/>')
    # mouth with small fangs
    s.append(P('M170 290 C184 304 216 304 230 290 C222 312 178 312 170 290 Z', '#6a1018', 3.5))
    s.append('<path d="M182 296 L186 308 L190 297 M210 297 L214 308 L218 296" fill="#fff" stroke="#0e1220" stroke-width="2" stroke-linejoin="round"/>')
    # big curled moustache
    s.append(P('M200 282 C186 272 160 270 140 280 C124 288 116 270 126 262 C112 266 108 292 130 298 C156 304 182 292 200 288 C218 292 244 304 270 298 C292 292 288 266 274 262 C284 270 276 288 260 280 C240 270 214 272 200 282 Z', '#0e1220', 2))
    return f'<svg xmlns="http://www.w3.org/2000/svg" class="{cls}" viewBox="0 0 400 470" width="{width}" height="{int(width*470/400)}">{"".join(s)}</svg>'


if __name__ == '__main__':
    print(rahu_svg()[:80])
