"""静态站实测：打包文档站，用普通静态服务打开，看字体、图片、各版页面是否齐全。"""
import http.server
import subprocess
import threading
from functools import partial
from pathlib import Path

from common import Check, page

ROOT = Path(__file__).resolve().parent.parent
c = Check('静态站实测')
r = subprocess.run(['npm', 'run', 'build:demo'], cwd=ROOT, capture_output=True, text=True)
c.that(r.returncode == 0, f'打包失败：{(r.stdout + r.stderr)[-600:]}')


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Server(http.server.ThreadingHTTPServer):
    request_queue_size = 256  # 一页几十张图同时来取


web = Server(('127.0.0.1', 0), partial(Quiet, directory=ROOT / 'dist-demo'))
threading.Thread(target=web.serve_forever, daemon=True).start()
base = f'http://127.0.0.1:{web.server_port}'
BLANK = "[...document.querySelectorAll('.mk-skin,.mk-art,.mk-scene,.mk-thing,.mk-creature,.mk-banner,.mk-flip-side:not([data-side])')].filter(e => { const s = getComputedStyle(e); return s.borderImageSource === 'none' && s.backgroundImage === 'none' && e.dataset.live === undefined && !e.querySelector(':scope > :is(.mk-felt, .mk-rig, .mk-motion)') }).length"
with page('chromium') as p:
    lost = []
    p.on('response', lambda r: lost.append(f'{r.status} {r.url[-60:]}') if r.status >= 400 and 'not-here' not in r.url else None)
    for edition in ('boxy', 'round', 'mobile', 'hero'):
        for route in ('', 'npc', 'button', 'scene', 'item', 'creature', 'collect-card', 'banner', 'flip-card', 'book', 'wheel', 'overview'):
            p.goto(f'{base}/index.html?edition={edition}#/{route}')
            p.locator('main').wait_for()
            p.wait_for_timeout(250)
            c.that(p.evaluate(BLANK) == 0, f'{edition} {route or "首页"} 有空白图形')
    p.goto(f'{base}/index.html?edition=boxy#/music-player')
    p.locator('button[data-main]:not([disabled])').first.wait_for()
    c.that(p.locator('audio').first.evaluate('a => a.duration') > 10, '打包后音乐放不出来')
    p.goto(f'{base}/index.html?edition=mobile#/sound')
    c.that(p.evaluate("(async () => { const box = document.body.appendChild(Object.assign(document.createElement('i'), { className: 'mk-snd-mobile-click' })); const u = getComputedStyle(box).backgroundImage.slice(5, -2); box.remove(); const a = new Audio(u); await new Promise((ok, no) => { a.onloadedmetadata = ok; a.onerror = no }); return a.duration })()") > 0, '打包后音效放不出来')
    if (ROOT / 'playground/local-fonts/haibao-w12.ttf').exists():
        c.that(p.evaluate("document.fonts.load('20px DFHaiBaoW12-GB', '摩尔').then((f) => f.length)") == 1, '海报体没有加载')
    c.that(not lost, f'有文件取不到：{lost[:4]}')
    c.that(not p.errors, f'控制台报错：{p.errors[:3]}')
c.done()
