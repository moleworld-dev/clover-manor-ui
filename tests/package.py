"""安装包实测：打包，解到一个空项目里，用 Vite 构建，在两种浏览器里打开；再做服务端渲染。"""
import http.server
import os
import re
import shutil
import subprocess
import tarfile
import tempfile
import threading
from functools import partial
from pathlib import Path

from common import Check, page


class Server(http.server.ThreadingHTTPServer):
    request_queue_size = 256  # 一页几十张图同时来取


ROOT = Path(__file__).resolve().parent.parent
c = Check('安装包实测')


def sh(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, shell=isinstance(cmd, str))
    if r.returncode:
        c.that(False, f'{cmd}\n{(r.stdout + r.stderr)[-900:]}')
    return r.stdout


APP = '''import { useState } from 'react'
import { createRoot } from 'react-dom/client'
import { Button, Card, Dialogue, ManorKit, Modal, Npc, Scene, Select, useToast } from 'clover-manor-ui'
import { MusicPlayer } from 'clover-manor-ui'
import { Item } from 'clover-manor-ui/items'
import { Creature } from 'clover-manor-ui/creatures'
import { Mole, suit } from 'clover-manor-ui/actors'
import { Crop, Livestock } from 'clover-manor-ui/farm'
import { Dish, Furniture, Room, Shoal } from 'clover-manor-ui/home'
import { NewsCover, Newspaper } from 'clover-manor-ui/news'
import { soundUrl, UiSounds } from 'clover-manor-ui/sounds'
import tune from 'clover-manor-ui/assets/music/page/BGM_005.mp3'
import 'clover-manor-ui/items.css'
import 'clover-manor-ui/creatures.css'
import 'clover-manor-ui/actors.css'
import 'clover-manor-ui/farm.css'
import 'clover-manor-ui/home.css'
import 'clover-manor-ui/news.css'
import 'clover-manor-ui/sounds.css'
window.soundUrl = soundUrl
import 'clover-manor-ui/%s.css'
function Demo() {
  const toast = useToast()
  const [open, setOpen] = useState(false)
  return <Card title="标题"><Button onClick={() => toast('已保存')}>保存</Button><Button tone="secondary" onClick={() => setOpen(true)}>打开</Button>
    <Select aria-label="作物" options={['南瓜', '番茄']} /><Npc name="meme" mood="happy" /><Item id={190022} /><Creature id={1720019} /><Mole wear={suit('圣诞老人')} action="walk" size={120} /><Crop id={1230001} /><Livestock id={1270012} walk /><Dish id={1340001} /><Room id={1633044} items={[{ key: 'a', id: 1633029, x: 300, y: 500 }]}><Shoal fish={[{ key: 'f', id: 1623000 }]} /></Room><Furniture id={160230} /><Newspaper pages={[{ title: '头版', content: '正文' }]} /><NewsCover no={25} width={90} /><UiSounds /><MusicPlayer tracks={[{ src: tune, title: "神秘湖" }]} /><Scene name="%s" height={120} /><Dialogue npc="puti" lines={['你好']} />
    <Modal open={open} onClose={() => setOpen(false)} title="对话框">内容</Modal></Card>
}
createRoot(document.getElementById('app')).render(<ManorKit edition="%s" ground><Demo /></ManorKit>)
'''
with tempfile.TemporaryDirectory(prefix='manor-pack-') as d:
    d = Path(d)
    name = sh(['npm', 'pack', '--silent', '--pack-destination', str(d)], ROOT).strip().splitlines()[-1]  # 会先自动构建
    size = (d / name).stat().st_size / 1048576
    nm = d / 'node_modules'
    nm.mkdir()
    for p in (ROOT / 'node_modules').iterdir():  # 借用本项目已装好的 React 与 Vite，不联网
        if not p.name.startswith('.'):
            os.symlink(p, nm / p.name)
    with tarfile.open(d / name) as t:
        t.extractall(d / 'x', filter='data')
    shutil.move(d / 'x/package', nm / 'clover-manor-ui')
    files = [p for p in (nm / 'clover-manor-ui').rglob('*') if p.is_file()]
    c.that(not [p for p in files if 'node_modules/clover-manor-ui/dist' not in str(p) and p.name not in ('package.json', 'README.md', 'README.en.md')], '包里混进了源码或演示')
    print(f'   安装包 {size:.1f}MB，{len(files)} 个文件')
    jobs = set()  # 用到的动画都要有定义：分版打包时漏掉过一份曲线，文档站里照动，装成包就不动了
    for f in sorted((nm / 'clover-manor-ui/dist').glob('*.css')):
        text = re.sub(r'url\([^)]*\)', '', f.read_text())
        made = set(re.findall(r'@keyframes ([\w-]+)', text))
        jobs |= {f'{f.name} 缺 {n}' for n in re.findall(r'(?<![\w-])mk-[\w-]+', ' '.join(re.findall(r'animation(?:-name)?:([^;}]+)', text))) if n not in made and f.stem in ('style', 'mobile')}
    c.that(not jobs, f'成品样式少了动画：{sorted(jobs)[:6]}')
    c.that('@keyframes mk-load-L' in (nm / 'clover-manor-ui/dist/mobile.css').read_text(), '成品里没有手游加载的曲线')
    for ed, css, scene in (('boxy', 'style', 'theater'), ('mobile', 'mobile', 'windmill')):
        w = d / ed
        w.mkdir()
        (w / 'index.html').write_text('<!doctype html><meta charset="utf-8"><div id="app"></div><script type="module" src="./main.jsx"></script>')
        (w / 'main.jsx').write_text(APP % (css, scene, ed))
        (w / 'vite.config.mjs').write_text("import react from '@vitejs/plugin-react'\nexport default { plugins: [react()], base: './' }")
        sh([str(ROOT / 'node_modules/.bin/vite'), 'build', '--logLevel', 'error'], w)
        srv = Server(('127.0.0.1', 0), partial(type('Q', (http.server.SimpleHTTPRequestHandler,), {'log_message': lambda *a: None}), directory=str(w / 'dist')))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        for browser in ('chromium', 'webkit'):
            with page(browser) as p:
                p.goto(f'http://127.0.0.1:{srv.server_port}/')
                p.get_by_role('button', name='保存').click()
                c.that(p.get_by_text('已保存').is_visible(), f'{ed} {browser}：提示没弹出')
                bad = p.evaluate('''async () => {
                  const urls = new Set()
                  for (const e of document.querySelectorAll('.mk-skin, .mk-art, .mk-scene, .mk-thing, .mk-creature, .mk-room-bg, .mk-news-f, .mk-newscover')) {
                    const s = getComputedStyle(e)
                    const u = [...(s.borderImageSource + s.backgroundImage).matchAll(/url\\("([^"]+)"\\)/g)].map((m) => m[1])
                    if (!u.length && (e.dataset.live !== undefined || e.querySelector(':scope > :is(.mk-felt, .mk-rig, .mk-motion)'))) continue // 静止图让给了叠在上面的动画或表情
                    if (!u.length) urls.add('缺图 ' + e.className); else u.forEach((x) => urls.add(x))
                  }
                  const out = []
                  for (const u of urls) { if (u.startsWith('缺图')) { out.push(u); continue }
                    const ok = await new Promise((r) => { const i = new Image(); i.onload = () => r(i.naturalWidth > 0); i.onerror = () => r(false); i.src = u }); if (!ok) out.push(u.slice(0, 90)) }
                  return out
                }''')
                c.that(not bad, f'{ed} {browser}：图片打不开 {bad[:3]}')
                c.that(p.locator('audio').evaluate('async (a) => { for (let i = 0; i < 40 && !a.duration; i++) await new Promise((r) => setTimeout(r, 50)); return a.duration }') > 10, f'{ed} {browser}：音乐放不出来')
                c.that(p.evaluate('async () => { const u = window.soundUrl("click", "page"); return u ? (await fetch(u)).ok : false }'), f'{ed} {browser}：音效地址读不出来')
                p.locator('.mk-actor[data-live] img').first.wait_for(timeout=9000)
                c.that(ed != 'mobile' or p.locator('.mk-art[data-live] > canvas').first.wait_for(timeout=9000) is None, f'{ed} {browser}：手游角色没动起来')
                p.get_by_role('button', name='打开', exact=True).click()
                c.that(p.get_by_role('dialog', name='对话框').is_visible(), f'{ed} {browser}：对话框没打开')
                c.that(not p.errors, f'{ed} {browser} 报错：{p.errors[:2]}')
        srv.shutdown()
    ssr = "const { renderToString } = require('react-dom/server'); const { createElement: h } = require('react'); const m = require('clover-manor-ui'); const { findItems } = require('clover-manor-ui/items'); if (!findItems('南瓜').length) throw 2; if (require('clover-manor-ui/creatures').evolution(1720016).length !== 4) throw 3; if (!require('clover-manor-ui/actors').suit('圣诞老人').length) throw 6; if (!require('clover-manor-ui/hero').spirits().length) throw 7; if (require('clover-manor-ui/farm').cropAt(1230001, 200) !== 'leaf') throw 8; if (require('clover-manor-ui/creatures').findAngels().length < 380) throw 9; if (require('clover-manor-ui/music').findMusic('神秘湖').length < 2) throw 4; if (require('clover-manor-ui/sounds').soundUrl('click') !== undefined) throw 5; const s = renderToString(h(m.ManorKit, { edition: 'round' }, h(m.Button, null, '保存'), h(m.Tabs, { items: ['甲', '乙'] }), h(m.Calendar, { value: '2026-12-27' }))); if (!s.includes('保存')) throw 1; process.stdout.write('ok' + s.length)"
    c.that(sh(['node', '-e', ssr], d).startswith('ok'), '服务端渲染（require）')
    (d / 'a.mjs').write_text("import { Button } from 'clover-manor-ui'; import { Item } from 'clover-manor-ui/items'; import { Creature } from 'clover-manor-ui/creatures'; import { useSound } from 'clover-manor-ui/sounds'; if (!Button || !Item || !Creature || !useSound) throw 1; process.stdout.write('ok')")
    c.that(sh(['node', 'a.mjs'], d) == 'ok', '服务端引入（import）')
c.done()
