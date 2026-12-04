"""1200×630 article cover in the same painted style as the day's video."""
import os, base64, html
from playwright.sync_api import sync_playwright
from engine.video import FONTS, THEMES, ROOT, A

def cover(theme, art, title, kicker, out_path):
    th = THEMES[theme]; light = th.get('light')
    page = f"""<!doctype html><meta charset=utf-8><style>{FONTS}
*{{margin:0;box-sizing:border-box}} body{{width:1200px;height:630px;overflow:hidden;position:relative;font-family:Mukta}}
#bg{{position:absolute;inset:0;background-size:cover;background-position:center 84%}}
.shade{{position:absolute;inset:0;background:linear-gradient(90deg,rgba(0,0,0,{'.05' if light else '.62'}) 0%,rgba(0,0,0,{'.0' if light else '.25'}) 70%)}}
.box{{position:absolute;left:70px;top:60px;bottom:60px;width:760px;display:flex;flex-direction:column;justify-content:center;gap:22px}}
.k{{font-size:32px;font-weight:600;color:{th['kick']}}}
h1{{font-family:'{th['head']}',Mukta;font-weight:400;font-size:76px;line-height:1.15;color:{th['ink']};text-shadow:0 4px 30px rgba(0,0,0,{'.15' if light else '.6'})}}
.b{{display:flex;align-items:center;gap:14px;font-family:Marcellus,Mukta;font-size:34px;color:{th['ink']}}} .b img{{width:56px;height:56px;border-radius:50%;box-shadow:0 0 0 3px {th['acc']}}}
</style><body><div id="bg"></div><div class="shade"></div><div class="box"><div class="k">{html.escape(kicker)}</div><h1>{html.escape(title)}</h1><div class="b"><img src="{A}/favicon.svg">Baba ज्योतिष · babajyotish.com</div></div>
<script src="file://{ROOT}/engine/art.js"></script>"""
    hp = out_path + '.html'; open(hp, 'w', encoding='utf-8').write(page)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--allow-file-access-from-files']); pg = b.new_page(viewport={'width': 1200, 'height': 630})
        pg.goto('file://' + hp)
        r = pg.evaluate('([t,o])=>paint(t,o)', [art.pop('paint', theme), {**art, 'wheel': None}])
        pg.evaluate('(u)=>{document.getElementById("bg").style.backgroundImage=`url(${u})`}', r['bg'])
        pg.wait_for_timeout(300); pg.evaluate('document.fonts.ready')
        h = pg.evaluate('document.querySelector("h1").scrollHeight')
        if h > 330: pg.evaluate('document.querySelector("h1").style.fontSize="58px"')
        pg.screenshot(path=out_path, type='jpeg', quality=86); b.close()
    os.remove(hp)
