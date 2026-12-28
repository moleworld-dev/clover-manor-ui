"""《摩尔时报》：历年的十几种版面，和每一期的头版。全部直接从 SWF 转（flash.py）。

产物：
  src/assets/news/<版面>.svg                  外框和报头，当期的内容、图标和字都拿掉
  src/assets/news/<版面>-front.svg            压在内容前面的那几件（有的版面才有）
  src/assets/news/<版面>-<键>[-o|-d].svg      页签 t1…、上一页 prev、下一页 next、关闭 close，平时、指着、按下（页签是选中）
  src/assets/news/no/<期号>.webp              每一期的头版，照矢量画成 1440 宽
  src/styles/news.css、src/news-data.ts

用法：python3 tools/newspaper.py            版面和头版全部重做
      python3 tools/newspaper.py looks      只做版面
      python3 tools/newspaper.py issues 60  只做头版，也可以写期号
      python3 tools/newspaper.py css        图不动，只重写样式和名单
原件：国服 resource/monthly/<年>/<期号>.swf，2008 到 2015 年共 337 期，其中 334、336、337 三期文件本身是坏的。
"""
import base64
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import kit_sources as src  # noqa: E402
from actors import load  # noqa: E402
from flash import Bits, Shape, mul, union  # noqa: E402
from home import free, one, rect, swap  # noqa: E402

ROOT = src.HERE
OUT = ROOT / 'src/assets/news'
STAGE = (0, 0, 960, 560)
DROP = {274, 237, 238, 239, 240, 288, 291, 294, 296, 307, 308}  # 不收的头版：奥特曼的广告，仿《喜羊羊》和仿洛基的几期，玩家投稿和截图（有两期露着玩家的号码）

# 各版面里：body 正文区，date 印日期的地方，hole 内容背后要垫的纸，都是「左 上 宽 高」；tilt 是报纸拿歪了几度；ink、tone 正文和日期的颜色；
# tabs 是页签上放图标还是文字，lean 是字歪几度
TEXT = {
    'sheet': dict(body=(16, 112, 384, 404), date=(14, 83, 392, 22), ink='#4a2a16'),
    'sheet-open': dict(body=(52, 50, 818, 450), cols=2),
    'spread': dict(body=(22, 118, 792, 396), date=(20, 86, 798, 22), ink='#4a2a16'),
    'spread-open': dict(body=(52, 50, 818, 450), cols=2),
    'snow': dict(body=(24, 118, 792, 396), date=(22, 88, 798, 22), ink='#1f3a63'),
    'snow-open': dict(body=(52, 48, 818, 446), cols=2),
    'leafy': dict(body=(268, 200, 470, 284), ink='#3f4a1c', tabs='text'),
    'satchel': dict(body=(146, 166, 736, 334), ink='#5a2503', tabs='icon'),
    'cream': dict(body=(150, 212, 704, 344), hole=(74, 176, 838, 408, '#fff7d5'), ink='#6b2b1c', tabs='icon'),
    'vine': dict(body=(118, 206, 600, 278), date=(376, 119, 316, 19), ink='#4b2f12', tabs='icon'),
    'backpack': dict(body=(118, 146, 722, 334), ink='#6d2a1c', tabs='icon'),
    'spooky': dict(body=(168, 150, 566, 302), date=(650, 70, 168, 34), hole=(70, 116, 758, 374, '#efe9b1'), ink='#3a2350', tabs='icon'),
    'cabin': dict(body=(164, 184, 594, 292), hole=(126, 116, 674, 424, '#fff7d5'), ink='#4d2412', tabs='icon'),
    'hands': dict(body=(132, 196, 650, 340), date=(438, 136, 200, 20), tilt=-4, ink='#5b2c0c', tabs='text', lean=-5),
    'album': dict(body=(62, 96, 632, 292), cols=2, ink='#5b2c0c', tabs='text', lean=-5),
    'board': dict(body=(28, 96, 532, 332), date=(497, 58, 180, 22), extra=(612, 414, 170, 46), ink='#ffffff', tabs='text'),
    'clip': dict(body=(126, 158, 566, 370), date=(138, 104, 166, 19), extra=(542, 104, 152, 42), ink='#4a2a16', tabs='text', lean=-8),
}

# 版面：取自哪一期；back 垫在内容下面，front 压在内容上面，over 连页签也压着，都是外层的第几层，写成 (层, n) 表示那个形状只要前 n 个图层；tabs 的写法同样，n 去掉画死的图标和字；
# spots 是页签画在底图里、按钮上只有字的，只记位置；open 是翻开以后的底，取自第二帧；back 写 '*' 是除了 drop 以外全要，cut 里的只留那几个图层
LOOKS = {
    'sheet': dict(no=25, name='单张旧报', back=[(5, 2)], next='next_btn', close='close_btn', open=[2]),
    'spread': dict(no=60, name='对开旧报', back=[2], next='next_btn', close='close_btn', open=[2]),
    'snow': dict(no=133, name='雪天版', back=[1, 10, 12, (20, (2, 3))], next='next1_btn', close='close_btn', open=[1]),
'leafy': dict(no=98, name='绿叶版', back='*', cut={4: [0, 2, 3]}, drop=[10, 11, 66, 67, 175, 176, 183, 190, 204, 207, 208, 236, 238, 240, 578, 593], spots=[5, 159, 155, 157], next='next_btn', close='close_btn'),
    'satchel': dict(no=145, name='皮筒报', back=[1, 2, 4, 6, 8, 10, 12, 14, 5538], over=[5553], tabs=[(5549, 1), (5547, 1), (5545, 1), (5543, 1), (5541, 1), (5539, 1)], prev='pre_btn', next='next_btn', close='close_btn'),
    'cream': dict(no=148, name='奶油版', back=[], front=[551, 553, 555, 557, 559, 562, 567, 569, 574], over=[593, 598], tabs=[(f'btn_{i}', 'first') for i in range(1, 7)], prev='pre_btn', next='next_btn', close='close_btn'),
    'vine': dict(no=161, name='藤蔓木牌', back=[2, 3, 14, 669, 672, 674], tabs=[(f'btn_{i}', 1) for i in range(1, 7)], prev='pre_btn', next='next_btn', close='close_btn'),
    'backpack': dict(no=170, name='粉书包', back=[1, 5, 6, 432, 435, 438, 475], tabs=[(f'btn_{i}', 1) for i in range(1, 8)], prev='pre_btn', next='next_btn', close='close_btn'),
    'spooky': dict(no=175, name='万圣版', back=[], front=[3, 5, 7, 11, 34, 37, 38, 41, 3340, 3342, 3410], tabs=[(f'btn_{i}', 2) for i in range(1, 7)], prev='pre_btn', next='next_btn', close='close_btn'),
    'cabin': dict(no=181, name='圣诞木屋', back=[], front=[422, 462, 464, 478, 491, 488, 504, 495, 513, 516, 519, 521, 524, 434, 443, 452, 461, 424], tabs=[(f'btn{i}', 'first') for i in range(1, 5)], prev='pre_btn', next='next_btn', close=525),
    'hands': dict(no=196, name='摩尔捧报', back=[(4, (3, 4)), 5, 14, 19, 44, 45, 56, 68, 69], spots=[f'btn_{i}' for i in range(1, 8)], prev='pre_btn', next='next_btn', close='close_btn'),
    'album': dict(no=201, name='画册版', back=[1, 5, 10, 384, 385], spots=[f'btn_{i}' for i in range(1, 8)], prev='pre_btn', next='next_btn', close='close_btn'),
    'board': dict(no=210, name='绿黑板', back=[3, 4, 11, 12, 437], front=[468, 471, 474, 477, 480, 483], tabs=[(f'btn_{i}', None) for i in (1, 2, 3, 4, 5, 7, 8)], prev='pre_btn', next='nex_btn', close='close_btn'),
    'clip': dict(no=250, name='金夹羊皮纸', back=[4, 16, 38, 72, 73], tabs=[(f'btn_{i}', 'first') for i in range(1, 8)], prev='pre_btn', next='nex_btn', close='close_btn'),
}


def path(no):
    return next((p for y in range(2008, 2016) if (p := src.CN / f'monthly/{y}/{no}.swf').exists()), None)


def panel(swf, f=0):
    """报纸放在哪个剪辑里（第 f 帧），以及它在舞台上的位置。"""
    c = swf.find('RES_NewsPaper_Panel')
    if c:
        return swf.sprites[c].frames[0], (0, 0)
    top = swf.root.frames[0]
    if len(top) <= 2:  # 头几十期外面套着一层
        q = max(top.values(), key=lambda q: len(swf.sprites.get(q.char, ())))
        return swf.sprites[q.char].frames[f], (q.m[4] / 20, q.m[5] / 20)
    return swf.root.frames[f], (0, 0)


def peel(swf, q, n):
    """去掉画死在上面的东西：形状只要前 n 个图层（也可以给一段 (起, 止)，或者挑几个 [0, 2]），剪辑只要最底下那件。"""
    if n is None:
        return q
    if isinstance(n, int):
        n = 0, n
    if q.char in swf.sprites:
        f = swf.sprites[q.char].frames[0]
        low = f[min(f)]
        return swap(q, one(swf, {1: low if n == 'first' and low.char not in swf.sprites or n == 'first' and len(swf.sprites[low.char].frames[0]) == 1 else peel(swf, low, n)}))
    s = swf.shape(q.char)
    if n == 'first' or not s:
        return q
    no, keep = free(swf), [s.layers[i] for i in n if i < len(s.layers)] if isinstance(n, list) else s.layers[slice(*n)]
    dots = [p for _, _, edges in keep for g in edges for p in (g[3], g[5])]
    swf.shapes[no] = Shape((min(p[0] for p in dots), min(p[1] for p in dots), max(p[0] for p in dots), max(p[1] for p in dots)), keep)
    return swap(q, no)


def mark(swf, q, n):
    """被去掉的图标或字原来占多大：[左, 上, 右, 下]，和页签本身同一套坐标。"""
    f = swf.buttons[q.char]['up'].frames[0] if q.char in swf.buttons else swf.sprites[q.char].frames[0]
    while len(f) == 1 and next(iter(f.values())).char in swf.sprites:  # 剥到真正有东西的那层
        inner = next(iter(f.values()))
        q = q.copy()
        q.m = mul(q.m, inner.m)
        f = swf.sprites[inner.char].frames[0]
    low = min(f)
    rest = {d: x for d, x in f.items() if d != low}
    if not rest and isinstance(n, int) and (s := swf.shape(f[low].char)) and len(s.layers) > n:
        rest = {low: peel(swf, f[low], (n, 99))}
    return rect(draw(swf, {1: swap(q, one(swf, rest))})[1]) if rest else None


def looks_of(swf, q, n):
    """一个键的几个样子：按钮有平时、指着、按下；页签剪辑是没选中、选中。"""
    if q.char in swf.buttons:
        b = swf.buttons[q.char]
        rows = [b[k].frames[0] for k in ('up', 'over', 'down')]
    else:
        fr = swf.sprites[q.char].frames
        rows = [fr[0], fr[-1]]
    out = []
    for f in rows:
        low = min(f)
        out.append(swap(q, one(swf, {low: peel(swf, f[low], n)} if n else dict(f))))
    return out


def draw(swf, frame, box=None):
    return swf.still(one(swf, frame), 0, box=box)


def look(job):
    """做一种版面，返回它的尺寸表。"""
    name, spec = job
    swf = load(path(spec['no']), 24)
    top, at = panel(swf)
    info = dress(swf, top, at, name, spec)
    if 'open' in spec:
        info['open'] = dress(swf, panel(swf, 1)[0], at, f'{name}-open', dict(back=spec['open'], prev='pre*', next='next*', close='close_btn'))
    return name, info


def dress(swf, top, at, name, spec):
    ox, oy = at
    pick = lambda k: top[k] if isinstance(k, int) else next((q for q in top.values() if q.name and re.fullmatch(k.replace('*', r'\w*'), q.name)), None)  # noqa: E731
    fit = lambda k: k if isinstance(k, tuple) else (k, None)  # noqa: E731

    def layer(rows):
        return {i + 1: peel(swf, pick(k), n) for i, (k, n) in enumerate(map(fit, rows))}
    back = layer(spec['back'] if spec['back'] != '*' else [(k, spec.get('cut', {}).get(k)) for k in sorted(set(top) - set(spec['drop']))])
    front, over = layer(spec.get('front', [])), layer(spec.get('over', []))
    area = None
    for f in (back, front, over):
        if f:
            area = union(area, rect(draw(swf, f)[1]))
    area = (max(area[0], STAGE[0] - ox - 20), max(area[1], STAGE[1] - oy - 40), min(area[2], STAGE[2] - ox + 20), min(area[3], STAGE[3] - oy + 20))  # 有的底图画到舞台外老远
    keys = {f't{i + 1}': fit(t) for i, t in enumerate(spec.get('tabs', []))}
    keys.update({k: (spec[k], None) for k in ('prev', 'next', 'close') if spec.get(k) and pick(spec[k])})
    boxes, arts, marks = {}, {}, {}
    for k, (where, n) in keys.items():
        arts[k] = looks_of(swf, pick(where), n)
        if k[0] == 't' and (m := mark(swf, pick(where), n)):
            marks[k] = m
        boxes[k] = None
        for q in arts[k]:
            boxes[k] = union(boxes[k], rect(draw(swf, {1: q})[1]))
        area = union(area, boxes[k])
    for part, frame in (('', back), ('-front', front), ('-over', over)):
        if frame:
            (OUT / f'{name}{part}.svg').write_text(draw(swf, frame, area)[0])
    for k, states in arts.items():
        for q, s in zip(states, ('', '-o', '-d') if len(states) == 3 else ('', '-d')):
            (OUT / f'{name}-{k}{s}.svg').write_text(draw(swf, {1: q}, boxes[k])[0])
    for i, k in enumerate(spec.get('spots', [])):
        boxes[f't{i + 1}'] = rect(draw(swf, {1: pick(k)})[1])
    return dict(size=[round(area[2] - area[0]), round(area[3] - area[1])], back=bool(back), front=bool(front), over=bool(over),
                keys={k: [round(b[0] - area[0]), round(b[1] - area[1]), round(b[2] - b[0]), round(b[3] - b[1])] for k, b in boxes.items()}, drawn=sorted(arts),
                marks={k: [round(m[0] - boxes[k][0]), round(m[1] - boxes[k][1]), round(m[2] - m[0]), round(m[3] - m[1])] for k, m in marks.items()})


# ---------- 各期头版 ----------
# 印成图形、读不出字的日期，照着报头抄的；头一百九十三期和 200、201、300 没印日期
DATES = """194 2012-03-16|195 2012-03-23|196 2012-03-30|197 2012-04-06|198 2012-04-13|199 2012-04-20|202 2012-05-11|203 2012-05-18|204 2012-05-25|205 2012-06-01
206 2012-06-08|207 2012-06-15|208 2012-06-21|209 2012-06-28|210 2012-07-06|211 2012-07-13|212 2012-07-20|213 2012-07-27|214 2012-08-03|215 2012-08-10|216 2012-08-17
217 2012-08-24|218 2012-08-31|219 2012-09-07|220 2012-09-14|221 2012-09-21|222 2012-09-28|223 2012-10-12|224 2012-10-19|225 2012-10-26|226 2012-11-02|227 2012-11-09
228 2012-11-16|229 2012-11-23|230 2012-11-30|231 2012-12-07|232 2012-12-14|233 2012-12-21|234 2012-12-28|235 2013-01-11|236 2013-01-18|237 2013-01-25|238 2013-02-01
239 2013-02-07|240 2013-02-22|241 2013-03-01|242 2013-03-08|243 2013-03-15|244 2013-03-22|245 2013-03-29|246 2013-04-03|247 2013-04-12|248 2013-04-19|249 2013-04-26
252 2013-05-17|254 2013-05-31|255 2013-06-07|256 2013-06-14|257 2013-06-21|258 2013-06-28|259 2013-07-05|260 2013-07-12|261 2013-07-19|262 2013-07-26|263 2013-08-02
264 2013-08-09|265 2013-08-16|266 2013-08-23|267 2013-08-30|268 2013-09-06|269 2013-09-13|270 2013-09-18|271 2013-09-27|272 2013-10-11|273 2013-10-18|281 2013-12-13
319 2014-09-12|320 2014-09-19|322 2014-09-30"""


def words(swf, c):
    """静态文字里写了什么：字形号去字体的编码表里查。"""
    t, i, _ = swf.texts[c]
    if t not in (11, 33):
        return ''
    b = Bits(swf.d, i)
    b.rect()
    b.matrix()
    gb, ab, codes, out = b.u8(), b.u8(), [], ''
    while (fl := b.u8()):
        if fl & 8:
            codes = letters(swf, b.u16())
        if fl & 4:
            b.rgb(t == 33)
        for k in (1, 2):
            if fl & k:
                b.s16()
        if fl & 8:
            b.u16()
        for _ in range(b.u8()):
            g = b.ub(gb)
            b.sb(ab)
            out += codes[g] if g < len(codes) else '?'
    return out


def letters(swf, c):
    tab = swf.__dict__.setdefault('_codes', {})
    if c not in tab:
        b = Bits(swf.d, swf.font_at[c])
        fl = b.u8()
        b.u8()
        b.seek(b.byte() + 1 + swf.d[b.byte()])
        n, base, wide = b.u16(), b.byte(), 4 if fl & 8 else 2
        at = base + int.from_bytes(swf.d[base + n * wide:base + n * wide + wide], 'little')
        w = 2 if fl & 4 else 1
        tab[c] = [chr(int.from_bytes(swf.d[at + k * w:at + k * w + w], 'little')) for k in range(n)]
    return tab[c]


def undim(swf, q, stage):
    """去掉铺满整个舞台的压暗层和背后的办公室：形状里又大又简单的那几个图层。"""
    s = swf.shape(q.char) if q.char in swf._raw else None
    if not s or not hasattr(s, 'layers'):
        return q

    def cover(edges):
        if not 4 <= len(edges) <= 8:
            return False
        xs, ys = [p[0] for g in edges for p in (g[3], g[5])], [p[1] for g in edges for p in (g[3], g[5])]
        a, b, c, d, e, f = q.m
        x0, y0, x1, y1 = (a * min(xs) + e) / 20, (d * min(ys) + f) / 20, (a * max(xs) + e) / 20, (d * max(ys) + f) / 20
        return min(x0, x1) <= stage[0] + 6 and min(y0, y1) <= stage[1] + 6 and max(x0, x1) >= stage[2] - 6 and max(y0, y1) >= stage[3] - 6
    keep = [x for x in s.layers if not cover(x[2])]
    if len(keep) == len(s.layers):
        return q
    if not keep:
        return None
    no = free(swf)
    swf.shapes[no] = Shape(s.bounds, keep)
    return swap(q, no)


def front(no):
    """第 no 期的头版：返回 (期号, 宽, 高, 上面写的日期)，矢量先放临时目录。"""
    try:
        swf = load(path(no), 24)
    except Exception:  # noqa: BLE001 有三期文件是坏的
        return None
    swf.font_at = {c: v[1] for c, v in swf.fonts.items()}  # 画过以后这里就换成字形了，先记下在哪儿
    top, (ox, oy) = panel(swf)
    wide = 1000 if swf.stage[0] >= 1000 else 960
    stage = (-ox, -oy, wide - ox, 560 - oy)
    frame = {d: k for d, q in top.items() if (k := undim(swf, q, stage))}
    x, y, w, h = draw(swf, frame)[1]
    box = (max(x, stage[0]), max(y, stage[1]), min(x + w, stage[2]), min(y + h, stage[3]))
    paper = next((b for q in frame.values() if q.char in swf._raw and (b := draw(swf, {1: q})[1]) and abs(b[3] - 546) < 3 and min(abs(b[2] - 447), abs(b[2] - 865)) < 3), None)
    if paper:  # 旧报纸外头偶尔落着碎图，只留出一点边
        x, y, w, h = paper
        box = (max(box[0], x - 14), max(box[1], y - 8), min(box[2], x + w + 14), min(box[3], y + h + 8))
    svg, (_, _, w, h) = draw(swf, frame, box)
    tmp = src.CACHE / 'news'
    tmp.mkdir(parents=True, exist_ok=True)
    (tmp / f'{no}.svg').write_text(svg.replace('<svg ', '<svg shape-rendering="crispEdges" ', 1))
    said = ''.join(words(swf, q.char) for q in top.values() if q.char in swf.texts) if no > 232 else ''  # 更早的报头上没有日期，读到的是活动日期
    m = re.search(r'(20\d\d)年(\d+)月(\d+)日', said)
    return no, round(w), round(h), '-'.join(f'{int(v):02d}' for v in m.groups()) if m else ''


def shoot(jobs):
    from playwright.sync_api import sync_playwright

    import live_scenes as ls
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for i in range(0, len(jobs), 12):
            pg = b.new_page()
            pg.set_content('<body></body>')
            pg.add_script_tag(content=ls.PAGE.replace('const W = 1600', 'let W = 1600'))
            for no, w, *_ in jobs[i:i + 12]:
                got = pg.evaluate('async ([t, w]) => { W = w; return pack(shot(await make(t))[0], .82) }', [(src.CACHE / f'news/{no}.svg').read_text(), round(w * 1600 / 960)])
                (OUT / f'no/{no}.webp').write_bytes(base64.b64decode(got))
            pg.close()
        b.close()


def spot(kind, b, m, drawn):
    """页签里图标或字放哪儿：原来有就放原处，字留够地方；原来没有的放中间。"""
    _, _, w, h = b
    if not drawn:  # 只记了字的位置，整块都是；木牌四边留点
        return [16, 9, w - 34, h - 18] if h > 50 else [0, 0, w, h]
    if not m or m[2] > w * .85:
        return [12, 5, w - 24, h - 12] if kind == 'text' else [round(w * .24), round(h * .24), round(w * .52), round(h * .52)]
    return [m[0], m[1], max(m[2], 96), m[3]] if kind == 'text' else m


def write():
    """样式和名单。"""
    looks = json.loads((src.CACHE / 'news.json').read_text())
    looks.update({f'{k}-open': v['open'] for k, v in list(looks.items()) if v.get('open')})
    css, rows = [], []
    at = '../assets/news/'
    for k, v in looks.items():
        for part, on in (('', v['back']), ('-front', v['front']), ('-over', v['over'])):
            if on:
                css.append(f'.mk-news-{k}{part}{{--i:url({at}{k}{part}.svg)}}')
        for key in v['drawn']:
            more = ''.join(f';--{s}:url({at}{k}-{key}-{s}.svg)' for s in 'od' if (OUT / f'{k}-{key}-{s}.svg').exists())
            css.append(f'.mk-news-{k}-{key}{{--i:url({at}{k}-{key}.svg){more}}}')
        spec = TEXT[k]
        box = {q: v['keys'][q] for q in ('prev', 'next', 'close') if q in v['keys']}
        tabs = [[*v['keys'][q], *spot(spec.get('tabs'), v['keys'][q], v['marks'].get(q), q in v['drawn'])] for q in sorted((q for q in v['keys'] if q[0] == 't'), key=lambda q: int(q[1:]))]
        rows.append(f"  {json.dumps(k)}: " + json.dumps({'name': LOOKS[k.replace('-open', '')]['name'], 'size': v['size'], 'back': v['back'], 'front': v['front'], 'over': v['over'], **box, 'tabs': tabs, 'drawn': any(q[0] == 't' for q in v['drawn']),
                                                    'body': spec['body'], **{q: spec[q] for q in ('date', 'extra', 'tilt', 'lean', 'cols') if q in spec}, **({'hole': spec['hole'][:4], 'paper': spec['hole'][4]} if 'hole' in spec else {}),
                                                    'ink': spec.get('ink') or TEXT[k.replace('-open', '')]['ink'], **({'kind': spec['tabs']} if 'tabs' in spec else {})}, ensure_ascii=False))
    when = dict(x.split(' ') for x in re.split(r'[|\n]', DATES))
    issues = [r for r in json.loads((src.CACHE / 'news-no.json').read_text()) if r[0] not in DROP]
    css += [f'.mk-issue-{no}{{--i:url({at}no/{no}.webp);--iw:{w};--ih:{h}}}' for no, w, h, _ in issues]
    (ROOT / 'src/styles/news-art.css').write_text('/* 由 tools/newspaper.py 生成，勿手改 */\n' + '\n'.join(css) + '\n')
    (ROOT / 'src/news-data.ts').write_text(
        '// 由 tools/newspaper.py 生成，勿手改。\ntype Box = readonly [x: number, y: number, w: number, h: number]\n'
        '/** 一种版面：大小、正文、日期、页签和按键各在哪儿，都是原件坐标；页签后四个数是图标或字放在里面哪儿。 */\n'
        "export interface Layout { name: string; size: readonly [number, number]; back: boolean; front: boolean; over: boolean; prev?: Box; next?: Box; close?: Box; tabs: readonly (readonly number[])[]; drawn: boolean; body: Box; date?: Box; extra?: Box; hole?: Box; paper?: string; tilt?: number; ink: string; kind?: 'icon' | 'text'; lean?: number; cols?: number }\n"
        'export const layouts = {\n' + ',\n'.join(rows) + '\n} as const satisfies Record<string, Layout>\n'
        '/** 各期头版：期号、宽、高、报头上印的日期 */\n'
        'export const issues: readonly (readonly [no: number, w: number, h: number, date: string])[] = [\n' + ',\n'.join(json.dumps([no, w, h, when.get(str(no), d)]) for no, w, h, d in issues) + '\n]\n')
    for f in (OUT / 'no').glob('*.webp'):
        if int(f.stem) not in {r[0] for r in issues}:
            f.unlink()
    print(f'样式 {len(css)} 条，头版 {len(issues)} 期，写了日期的 {sum(bool(when.get(str(r[0]), r[3])) for r in issues)}，共 {sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file()) / 1048576:.1f}MB')


def main():
    want = [a for a in sys.argv[1:] if not a.startswith('-')]
    OUT.mkdir(parents=True, exist_ok=True)
    if not want or 'looks' in want:
        for f in OUT.glob('*.svg'):
            f.unlink()
        pick = [(k, v) for k, v in LOOKS.items()]
        with ProcessPoolExecutor(4) as pool:
            done = dict(pool.map(look, pick))
        (src.CACHE / 'news.json').write_text(json.dumps(done))
        print('版面', len(done))
    if not want or 'issues' in want:
        some = [int(a) for a in want if a.isdigit()]
        (OUT / 'no').mkdir(exist_ok=True)
        with ProcessPoolExecutor(4) as pool:
            rows = [r for r in pool.map(front, some or range(1, 339), chunksize=2) if r]
        with ProcessPoolExecutor(3) as pool:
            list(pool.map(shoot, [rows[i::3] for i in range(3)]))
        memo = src.CACHE / 'news-no.json'
        old = {r[0]: r for r in json.loads(memo.read_text())} if some and memo.exists() else {}
        memo.write_text(json.dumps(sorted({**old, **{r[0]: r for r in rows}}.values())))
    write()


if __name__ == '__main__':
    main()
