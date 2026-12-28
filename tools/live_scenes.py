"""页游和勇士的场景。会动的地图拆成三层——不动的背景、会动的部分、压在前面的东西，再用 CSS 多重背景叠回去；不动的就是一张图。

背景和前景照矢量画成 1600 宽的图，会动的那层是矢量动画（flash.py）。
产物：src/assets/scenes/<套>/<代号>-{back,live,front}.*、src/styles/scenes.<套>.css

用法：python3 tools/live_scenes.py            全部重做
      python3 tools/live_scenes.py hero       只做一套；也可以写几个代号
      python3 tools/live_scenes.py --css      图不动，只重写样式
      python3 tools/live_scenes.py --look     只统计，不出图
"""
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import flash  # noqa: E402
import kit_sources as src  # noqa: E402
from flash import IDENT, PLAIN, Clip, Painter, Put, corners, meet, mul, whole  # noqa: E402

ROOT = src.HERE
# 只给程序用的：热区、等候提示、对话框、弹板；还有别家的商标
SKIP = re.compile(r'Wait|Double_Game|^(btn|hit|tip|mask|test|type|space|block|area)|button_level|hitTest|wordbox|^chat\d*$|showTip|(info|super|help|rule|tips?|intro)_?(panel|board)|mianban|name_UI|^timeMc\d*$|^KFC|kinder', re.I)


def mix(a, b):
    """外层和里层的颜色变换合成一个。"""
    return tuple(x * y for x, y in zip(a[:4], b[:4])) + tuple(x * z + y for x, y, z in zip(a[:4], a[4:], b[4:]))


class Map:
    skip = SKIP

    def __init__(self, path, fps, hide=()):
        self.swf = flash.Swf(path)
        self.swf.fps = fps
        self.hide = {str(h) for h in hide}
        self.drop = {int(h) for h in self.hide if h.isdigit()}  # 埋在动画里面的，画的时候按元件号跳过
        if not self.swf.root.frames or not self.swf.root.frames[0]:  # 后期的地图画面挂在链接名上，主时间轴是空的
            self.swf.root = self.swf.sprites[next(k for k, v in self.swf.names.items() if re.fullmatch(r'(RES_)?Map_?\d+', v))]
            self.swf.stage = (960.0, 560.0)
        self.free = -10
        self.memo = {}
        self.atoms = []
        self.pen = Painter(self.swf, self.drop, fps)

    def add(self, frame):
        c = Clip()
        c.frames = [frame]
        self.free -= 1
        self.swf.sprites[self.free] = c
        return self.free

    def moves(self, c):
        """这个元件自己会动，或者里面有会动的。"""
        if c in self.memo:
            return self.memo[c]
        self.memo[c] = False
        clip = self.swf.sprites.get(c)
        if clip:
            n = self.pen.limit(clip)[0]
            here = clip.frames[:n]
            alive = n > 1 and any(a.keys() != here[0].keys() or any(q.char != here[0][d].char or q.m != here[0][d].m or q.cx != here[0][d].cx for d, q in a.items()) for a in here[1:])
            self.memo[c] = alive or any(self.moves(q.char) for f in here for q in f.values())
        return self.memo[c]

    def flatten(self, clip, m=IDENT, cx=PLAIN):
        """只有一帧的套层全部拆开，得到从下到上的一串零件。"""
        rows, i = sorted(clip.frames[0].items()), 0
        while i < len(rows):
            depth, p = rows[i]
            i += 1
            if p.clip:  # 遮罩和它管的东西绑成一件
                pack = {depth: p}
                while i < len(rows) and rows[i][0] <= p.clip:
                    pack[rows[i][0]] = rows[i][1]
                    i += 1
                self.keep(self.add(pack), m, cx, (), 0)
                continue
            name = self.swf.names.get(p.char, '') or p.name
            if p.hidden or self.skip.search(p.name or '') or self.skip.search(name.split('.')[-1]) or {p.name, str(p.char)} & self.hide:
                continue
            child = self.swf.sprites.get(p.char)
            if self.bubble(p.char, child):
                continue
            at, tone = mul(m, p.m), mix(cx, p.cx)
            if tone[3] <= 0 and tone[7] <= 0:
                continue
            if child and (len(child) == 1 or 0 in child.stops) and not p.filters and not p.blend:
                self.flatten(child, at, tone)
            else:
                self.keep(p.char, at, tone, p.filters, p.blend)

    def bubble(self, c, child):
        """由程序填字的地方：文本框本身，或者只装着文本框和底板的小气泡。"""
        def blank(x):
            return x in self.swf.texts and self.swf.texts[x][0] == 37
        return blank(c) or bool(child) and len(child.frames[0]) <= 4 and any(blank(q.char) for q in child.frames[0].values())

    def keep(self, c, m, cx, fx, blend):
        q = Put(len(self.atoms), c)
        q.m, q.cx, q.filters, q.blend = m, cx, fx, blend
        self.atoms.append(q)

    def box(self, q):
        """这件东西一路动下来占的范围，裁到舞台里。"""
        f = Clip()
        f.frames = [{1: q}]
        pen = Painter(self.swf, self.drop, self.swf.fps)
        _, got = pen.group(f, flash.Clock(1, [0]))
        return meet(whole(got), (0, 0, *self.swf.stage))

    def split(self):
        """分三层。静止的东西只有压在会动的东西上面时才进前景；夹在两个会动的中间的，一起放进动画层。"""
        self.flatten(self.swf.root)
        back, live, front = [], [], []
        for q in self.atoms:
            b = self.box(q)
            if not b:
                continue
            if self.moves(q.char):
                low, pull = [b], []
                for x in reversed(front):
                    if any(meet(x[1], y) for y in low):
                        pull.append(x)
                        low.append(x[1])
                front = [x for x in front if x not in pull]
                live += [*reversed(pull), (q, b)]
            elif any(meet(b, x) for _, x in live) or any(meet(b, x) for _, x in front):
                front.append((q, b))
            else:
                back.append((q, b))
        return back, live, front

    def mixes(self, rows):
        """这些东西里有没有要和底下的画面混色的。"""
        def deep(c, seen):
            if c in seen:
                return False
            seen.add(c)
            return any(q.blend > 2 and q.blend not in flash.CUT or deep(q.char, seen) for f in getattr(self.swf.sprites.get(c), 'frames', ()) for q in f.values())
        return any(q.blend > 2 and q.blend not in flash.CUT or deep(q.char, set()) for q, _ in rows)

    def clip(self, rows):
        c = Clip()
        c.frames = [{i + 1: q for i, (q, _) in enumerate(rows)}]
        self.free -= 1
        self.swf.sprites[self.free] = c
        return self.free


def look(job):
    where, no, path, fps, hide = job
    try:
        m = Map(path, fps, hide)
        back, live, front = m.split()
        W, H = m.swf.stage
        area = sum((b[2] - b[0]) * (b[3] - b[1]) for _, b in live) / (W * H)
        size = len(m.swf.movie(m.clip(live), box=(0, 0, W, H))[0]) // 1024 if live else 0
        return where, no, len(m.atoms), len(live), len(front), round(area, 2), size
    except Exception as e:  # noqa: BLE001
        return where, no, type(e).__name__, str(e)[:60], 0, 0, 0


OUT = ROOT / 'src/assets/scenes'
WIDE = 1600
HEAVY = 1200  # 动画层最多多少 KB


def hold(svg):
    """地址后面加 #s 就停在第一帧：不要动画时用同一个文件，不用另存一张。"""
    return svg.replace('<svg ', '<svg id="s" ', 1).replace('<style>', '<style>#s:target *{animation-play-state:paused!important}', 1)


def make(job):
    """拆一张地图，把三层的 SVG 写好（背景、前景的先放临时目录，等浏览器画成图）。"""
    from kit_spec import MAP_CROP
    where, no, path, fps, hide = job
    return layers(Map(path, fps, hide), where, no, MAP_CROP.get(no))


def layers(m, where, no, box=None):
    back, live, front = m.split()
    look = dict(box=box or (0, 0, *m.swf.stage), hide=m.drop)
    run = m.swf.movie(m.clip(live), **look)[0] if live else ''
    d = OUT / where
    d.mkdir(parents=True, exist_ok=True)
    for f in d.glob(f'{no}-*'):
        if re.fullmatch(re.escape(no) + r'-(back|front|live)', f.stem):
            f.unlink()
    if '@keyframes' not in run or len(run) > HEAVY * 1024:  # 没有动画，或者重得划不来：整张画成一张图
        back, live, front = sorted(back + live + front, key=lambda x: x[0].inst), [], []
    else:
        (d / f'{no}-live.svg').write_text(hold(run))
    tmp = src.CACHE / 'scenes' / where
    tmp.mkdir(parents=True, exist_ok=True)
    crisp = lambda rows: m.swf.still(m.clip(rows), **look)[0].replace('<svg ', '<svg shape-rendering="crispEdges" ', 1)  # noqa: E731
    (tmp / f'{no}-back.svg').write_text(crisp(back))
    blend = bool(front) and m.mixes(front)
    if front:
        (tmp / f'{no}-front.svg').write_text(crisp(front))
        if blend:  # 前景压在什么上面：背景加上动画的第一帧
            (tmp / f'{no}-under.svg').write_text(crisp(sorted(back + live, key=lambda x: x[0].inst)))
    (tmp / f'{no}-true.svg').write_text(crisp(sorted(back + live + front, key=lambda x: x[0].inst)))  # 不分层的整张，前景反推颜色和对账用
    return where, no, bool(front), blend


# 原版高画质就是 4×4 采样：先按四倍大小画成硬边，再缩回来，相邻色块之间不会透出底色
PAGE = """
const make = async (text) => { const i = new Image(); i.src = URL.createObjectURL(new Blob([text], { type: 'image/svg+xml' })); await i.decode(); return i }
const W = %d
function shot(img, under) {
  const w = W, h = Math.round(W * img.naturalHeight / img.naturalWidth), k = 4
  const big = new OffscreenCanvas(w * k, h * k), g = big.getContext('2d')
  if (under) { g.fillStyle = under; g.fillRect(0, 0, w * k, h * k) }
  g.drawImage(img, 0, 0, w * k, h * k)
  const half = new OffscreenCanvas(w * 2, h * 2), a = half.getContext('2d')
  a.imageSmoothingQuality = 'low'; a.drawImage(big, 0, 0, w * 2, h * 2)
  const out = new OffscreenCanvas(w, h), b = out.getContext('2d', { willReadFrequently: true })
  b.imageSmoothingQuality = 'low'; b.drawImage(half, 0, 0, w, h)
  return [out, b]
}
const pack = async (page, quality) => {
  const buf = new Uint8Array(await (await page.convertToBlob({ type: 'image/webp', quality })).arrayBuffer())
  let s = ''
  for (let i = 0; i < buf.length; i += 32768) s += String.fromCharCode(...buf.subarray(i, i + 32768))
  return btoa(s)
}
async function draw({ back, front, under, whole }) {
  const [bc] = shot(await make(back), '#fff'), out = { back: await pack(bc, .82) }
  if (!front) return out
  if (!under) return { ...out, front: await pack(shot(await make(front))[0], .86) }
  // 要和底下混色的前景：看它在黑底、白底上各是什么样，得出遮住多少；再按底下真实的画面反推颜色，叠回去就和整张画的一样
  const f = await make(front), w = bc.width, h = bc.height, px = (c) => c.getImageData(0, 0, w, h).data
  const lay = async (under) => px(shot(await make(front.replace(/(<svg[^>]*>)/, `$1<rect width="100%%" height="100%%" fill="${under}"/>`)), under)[1])
  const lo = await lay('#000'), hi = await lay('#fff'), B = px(shot(await make(under), '#fff')[1]), A = px(shot(await make(whole), '#fff')[1])
  const [oc, ox] = shot(f), O = ox.getImageData(0, 0, w, h), o = O.data
  for (let i = 0; i < o.length; i += 4) {
    let a = 1 - (hi[i] - lo[i] + hi[i + 1] - lo[i + 1] + hi[i + 2] - lo[i + 2]) / 765
    for (let k = 0; k < 3; k++) { const d = A[i + k] - B[i + k]; if (Math.abs(d) > 1) a = Math.max(a, d > 0 ? d / (255 - B[i + k]) : -d / B[i + k]) }
    a = Math.min(1, Math.max(0, a))
    if (a < .006) { o[i + 3] = 0; continue }
    for (let k = 0; k < 3; k++) o[i + k] = Math.round(Math.min(255, Math.max(0, (A[i + k] - (1 - a) * B[i + k]) / a)))
    o[i + 3] = Math.round(a * 255)
  }
  ox.putImageData(O, 0, 0)
  return { ...out, front: await pack(oc, .9) }
}
// 对账：三层叠回去和不分层的整张比，返回平均差和差得明显的面积（千分之几）
async function audit({ whole, back, still, front }) {
  const load = async (u) => { const i = new Image(); i.src = u; await i.decode(); return i }
  const [t, tx] = shot(await make(whole), '#fff'), w = t.width, h = t.height
  const c = new OffscreenCanvas(w, h), g = c.getContext('2d', { willReadFrequently: true })
  for (const u of [back, still, front]) if (u) g.drawImage(await load(u), 0, 0, w, h)
  const a = tx.getImageData(0, 0, w, h).data, b = g.getImageData(0, 0, w, h).data
  let sum = 0, far = 0
  for (let i = 0; i < a.length; i += 4) { const d = Math.max(Math.abs(a[i] - b[i]), Math.abs(a[i + 1] - b[i + 1]), Math.abs(a[i + 2] - b[i + 2])); sum += d; if (d > 48) far++ }
  return [sum / (w * h), far / (w * h) * 1000]
}
""" % WIDE


def shoot(jobs):
    """在浏览器里把矢量画成图，顺便对账。返回 [(套, 代号, 平均差, 明显不同的面积千分比)]。"""
    import base64

    from playwright.sync_api import sync_playwright
    tmp, out = src.CACHE / 'scenes', []
    uri = lambda p: f'data:image/{"svg+xml" if p.suffix == ".svg" else "webp"};base64,' + base64.b64encode(p.read_bytes()).decode() if p.exists() else ''  # noqa: E731
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for i in range(0, len(jobs), 12):
            pg = b.new_page()
            pg.set_content('<body></body>')
            pg.add_script_tag(content=PAGE)
            for where, no, front, blend in jobs[i:i + 12]:
                read = lambda k: (tmp / where / f'{no}-{k}.svg').read_text()  # noqa: E731, B023
                got = pg.evaluate('(x) => draw(x)', dict(back=read('back'), front=read('front') if front else '', under=read('under') if blend else '', whole=read('true') if blend else ''))
                for k, v in got.items():
                    (OUT / where / f'{no}-{k}.webp').write_bytes(base64.b64decode(v))
                d = OUT / where
                out.append((where, no, *pg.evaluate('(x) => audit(x)', dict(whole=read('true'), back=uri(d / f'{no}-back.webp'), still=(uri(d / f'{no}-live.svg') + '#s') if (d / f'{no}-live.svg').exists() else '', front=uri(d / f'{no}-front.webp') if front else ''))))
            pg.close()
        b.close()
    return out


def every():
    """全部地图：(套, 代号, 文件, 帧率, 要去掉的元件)。"""
    from kit_spec import MAP_HIDE, _maps
    hero = re.findall(r'^\["(\d+)"', (ROOT / 'src/hero-data.ts').read_text().split('maps:')[1].split('folks:')[0], re.M)
    return ([('page', code, src.CN / f'map/{ref[6:]}.swf', 24, MAP_HIDE.get(code, '').split()) for code, (ref, _) in _maps().items()]
            + [('hero', no, src.HERO / f'res/map/{no}.swf', 25, ()) for no in hero])


def sheet(where, pre):
    """一套场景的样式，一处一行。"""
    css = []
    for f in sorted((OUT / where).glob('*-back.webp')):
        n = f.name[:-10]
        at = f'../assets/scenes/{where}/{n}'
        top = f'url({at}-front.webp),' if (f.parent / f'{n}-front.webp').exists() else ''
        more = f';--l:{top}url({at}-live.svg),url({at}-back.webp);--q:{top}url({at}-live.svg?s#s),url({at}-back.webp)' if (f.parent / f'{n}-live.svg').exists() else ''
        css.append(f'.{pre}-{n}{{--i:url({at}-back.webp){more}}}')
    return css


def main():
    import shutil
    only = [a for a in sys.argv[1:] if not a.startswith('-')]
    todo = [j for j in every() if not only or j[1] in only or j[0] in only]
    for w in {j[0] for j in todo} if '--css' not in sys.argv and (not only or set(only) <= {'page', 'hero'}) else ():
        shutil.rmtree(OUT / w, ignore_errors=True)
    done, check = [], []
    if '--css' not in sys.argv:  # --css 只按现有的图重写样式
        with ProcessPoolExecutor(4) as pool:
            done = [r for r in pool.map(make, todo, chunksize=2) if r]
        with ProcessPoolExecutor(3) as pool:
            check = [r for part in pool.map(shoot, [done[i::3] for i in range(3)]) for r in part]
    rows = []
    for w, pre in (('page', 'mkp-s'), ('hero', 'mkh-s')):  # 两套分开写，只用一版时不用带上另一版
        css = sheet(w, pre)
        rows += css
        (ROOT / f'src/styles/scenes.{w}.css').write_text('/* 由 tools/live_scenes.py 生成，勿手改。--i 是整张图；会动的场景 --i 只有背景，--l 会动的、--q 定住的都是「前景、动画、背景」三层；定住的地址多一个 ?s，因为浏览器对同一地址只留一份播放状态 */\n' + '\n'.join(css) + '\n')
    mb = sum(p.stat().st_size for p in OUT.rglob('*') if p.is_file()) / 1048576
    print(f'这次做了 {len(done)} 处；场景共 {len(rows)} 处，其中会动的 {sum("--l" in r for r in rows)} 处，{mb:.1f}MB')
    print('对账最差的', [(w, n, round(a, 1), round(f, 1)) for w, n, a, f in sorted(check, key=lambda r: -r[3])[:12]])


if __name__ == '__main__':
    if '--look' not in sys.argv:
        main()
        sys.exit()
    with ProcessPoolExecutor(5) as pool:
        rows = list(pool.map(look, every(), chunksize=4))
    for w in ('page', 'hero'):
        r = [x for x in rows if x[0] == w]
        bad = [x for x in r if isinstance(x[2], str)]
        some = sorted((x for x in r if not isinstance(x[2], str) and x[3]), key=lambda x: x[6])
        print(w, '共', len(r), '有动画', len(some), '出错', len(bad), bad[:4])
        print('  动画层 KB 分布', [some[int(len(some) * q)][6] for q in (0, .25, .5, .75, .9)], '最大', some[-1] if some else '', '合计 MB', sum(x[6] for x in some) // 1024)
        print('  小于 600KB 的', len([x for x in some if x[6] < 600]), '合计', sum(x[6] for x in some if x[6] < 600) // 1024, 'MB')
        print('  例', some[:3], some[len(some) // 2:len(some) // 2 + 6])
