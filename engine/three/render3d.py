"""Render a 3D world (engine/three/world.js) to a video, or to still pictures for checking."""
import os, subprocess, json
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); A = 'file://' + os.path.join(os.path.dirname(HERE), '..', 'assets')

def _page(w, h):
    return f"""<!doctype html><meta charset=utf-8><style>@font-face{{font-family:Mukta;src:url({A}/Mukta-Devanagari-SemiBold.woff2)}}@font-face{{font-family:Martel;src:url({A}/fonts/martel-devanagari-700-normal.woff2)}}
html,body{{margin:0;width:{w}px;height:{h}px;overflow:hidden;background:#000}}</style><body><div style="font-family:Mukta;position:absolute;opacity:0">क</div><div style="font-family:Martel;position:absolute;opacity:0">१</div>
<script src="file://{HERE}/three.min.js"></script><script src="file://{HERE}/world.js"></script>"""

def render3d(theme, opts, T, out, fps=24, size=(720, 1280), stills=None):
    w, h = size; hp = out + '.html'; open(hp, 'w').write(_page(w, h))
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--allow-file-access-from-files', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = b.new_page(viewport={'width': w, 'height': h}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('file://' + hp); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
        pg.evaluate('([t,o])=>setup(t,o)', [theme, opts])
        if errs: raise RuntimeError('3D: ' + '; '.join(errs))
        if stills:
            for i, t in enumerate(stills): pg.evaluate(f'renderAt({t},{T})'); pg.screenshot(path=f'{out}_{i}.jpg', type='jpeg', quality=90)
        else:
            tmp = out[:-4] + '.tmp.mp4'
            ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(fps), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
            for f in range(int(T * fps) + 1):
                pg.evaluate(f'renderAt({f / fps},{T})'); ff.stdin.write(pg.screenshot(type='jpeg', quality=90))
            ff.stdin.close(); ff.wait()
            if ff.returncode: raise RuntimeError('3D encode failed')
            os.replace(tmp, out)
        if errs: raise RuntimeError('3D: ' + '; '.join(errs))
        b.close()
    os.remove(hp)
