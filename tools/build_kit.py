"""把三套原件加工成组件库素材。

产出：
  src/assets/<套>/<部件>.svg|png     加工后的图
  src/styles/parts.<套>.css          每个部件一条样式（图、尺寸、切边、状态）
  src/parts.ts                       每套有哪些部件、图标、表情、插画（组件判断有没有原件用）
  playground/manifest.json           每个部件的出处与加工方式（文档站展示用）

用法：python3 tools/build_kit.py            全部重建
      python3 tools/build_kit.py --check    只核对产物是否与清单一致，不写文件
五套分区：page 两版页游共用，boxy 方正，round 圆润，mobile 手游，hero 摩尔勇士。
"""
import base64
import colorsys
import hashlib
import inspect
import io
import json
import math
import re
import shutil
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from decimal import Decimal
from pathlib import Path

from PIL import Image, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
from flash import Clip, Put, Shape  # noqa: E402
import kit_sources as src  # noqa: E402
from redraw import DRAW  # noqa: E402
from kit_spec import SPEC, FACE, ICONS, EMOTES, ILLUS, SCENES, NPCS, MOODS, HEAD, PUPPETS, PUPPET_HEAD, STICKERS, POSTCARDS, COVERS, IDCARDS, CARDS_PAGE, MEDALS, MOBILE_ITEMS, TAROT, PHOTOS, BANNERS, FALLS, CLIPS, CLIP_GROUPS, DIGIT_FONTS, THROWS, LETTERS  # noqa: E402

ROOT = src.HERE
ASSETS = ROOT / 'src' / 'assets'
STYLES = ROOT / 'src' / 'styles'
TRIMS = json.loads((Path(__file__).parent / 'trims.json').read_text()) if (Path(__file__).parent / 'trims.json').exists() else {}
INLINE_MAX = 7000  # 小于这个字节数的矢量直接写进样式表，悬停换图时不会闪
PREFIX = {'page': 'mkp', 'boxy': 'mkb', 'round': 'mkr', 'mobile': 'mkm', 'hero': 'mkh'}
PLAIN_TEXT = {'boxy': 32.8, 'round': 59.3, 'mobile': 105, 'hero': 32.6}  # 图字按钮：每版最普通那种有多高
STATES = (('i', 'up'), ('o', 'over'), ('d', 'down'), ('x', 'off'))


# ---------- 矢量加工 ----------
def _inner(svg):
    return re.search(r'<svg[^>]*>(.*)</svg>', svg, re.S).group(1)


def _prefix(svg, tag):
    """多张图拼进一个文件时，渐变编号要错开。"""
    ids = set(re.findall(r'\bid="([^"]+)"', svg))
    for i in ids:
        svg = svg.replace(f'id="{i}"', f'id="{tag}{i}"').replace(f'url(#{i})', f'url(#{tag}{i})').replace(f'href="#{i}"', f'href="#{tag}{i}"')
    return svg


def _wrap(w, h, body, view=None):
    v = view or (0, 0, w, h)
    par = '' if view is None else ' preserveAspectRatio="none"'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w:g}" height="{h:g}" '
            f'viewBox="{v[0]:g} {v[1]:g} {v[2]:g} {v[3]:g}"{par}>{body}</svg>')


def _prune(svg):
    """删掉没有被引用的定义，并去掉标签之间的空白与换行（换行会让写进样式表的图整条失效）。"""
    ns, xl = 'http://www.w3.org/2000/svg', 'http://www.w3.org/1999/xlink'
    ET.register_namespace('', ns)
    ET.register_namespace('xlink', xl)
    root = ET.fromstring(svg)
    parent = {c: p for p in root.iter() for c in p}
    while True:
        used = set()
        for e in root.iter():
            for k, v in e.attrib.items():
                used |= set(re.findall(r'url\(#([^)]+)\)', v))
                if k.endswith('href') and v.startswith('#'):
                    used.add(v[1:])
        dead = [e for e in root.iter() if 'id' in e.attrib and e.attrib['id'] not in used and e in parent
                and parent[e].tag == f'{{{ns}}}defs']
        if not dead:
            break
        for e in dead:
            parent[e].remove(e)
    for e in root.iter():
        e.text = None
        e.tail = None
        if 'id' in e.attrib and e.attrib['id'] not in used:
            del e.attrib['id']
        e.attrib.pop('class', None)
        if e.attrib.get('transform', '').replace('.0', '').replace(' ', '') == 'matrix(1,0,0,1,0,0)':
            del e.attrib['transform']
    for e in [e for e in root.iter() if e.tag == f'{{{ns}}}defs' and not len(e)]:
        parent[e].remove(e)
    return ET.tostring(root, encoding='unicode').replace(' />', '/>')


def _slim(svg):
    svg = _prune(svg)
    svg = svg.replace(' stroke="none"', '').replace(' spreadMethod="pad"', '').replace(' fill-opacity="1.0"', '')
    svg = re.sub(r'(\d)\.0(?=[ ",)])', r'\1', svg)
    if 'xlink:href' not in svg:
        svg = svg.replace(' xmlns:xlink="http://www.w3.org/1999/xlink"', '')
    return svg


def _twips(svg):
    """角色图瘦身，约减四成五：图形组改用整数坐标（原单位的二十分之一）加相对路径。

    不能直接写带小数的相对路径：浏览器用单精度逐段累加，本来重合的边会错开一丝，冒出杂点；
    整数在单精度里是精确的，所以这样写画面不变。组里有位图花纹的不动。
    """
    if '<pattern' in svg:
        return svg

    def path(d):
        out, last, cmd, buf = [], None, None, []
        x = y = sx = sy = 0

        def put(c, *v):
            nonlocal last
            if c != last or c == 'm':
                out.append(c)
            for q in v:
                out.append(str(q) if q < 0 or out[-1].isalpha() else f' {q}')
            last = 'l' if c == 'm' else c  # 起点后面紧跟的数对就是直线，不用再写字母
        for tok in re.findall(r'[A-Za-z]|-?\d+(?:\.\d+)?', d):
            if tok.isalpha():
                if tok not in 'MLQZ':
                    raise ValueError(f'没见过的路径命令 {tok}')
                cmd, buf = tok, []
                if tok == 'Z':
                    put('z')
                    x, y = sx, sy
                continue
            n = Decimal(tok) * 20
            if n != int(n):
                raise ValueError(f'坐标 {tok} 不是二十分之一的整数倍')
            buf.append(int(n))
            if cmd == 'M' and len(buf) == 2:
                put('m', buf[0] - x, buf[1] - y)
                (x, y), cmd, buf = buf, 'L', []
                sx, sy = x, y
            elif cmd == 'L' and len(buf) == 2:
                dx, dy = buf[0] - x, buf[1] - y
                put(*(('l', dx, dy) if dx and dy else ('h', dx) if dx else ('v', dy)))
                (x, y), buf = buf, []
            elif cmd == 'Q' and len(buf) == 4:
                put('q', buf[0] - x, buf[1] - y, buf[2] - x, buf[3] - y)
                x, y, buf = buf[2], buf[3], []
        return ''.join(out)

    def group(m):
        gid, body = m.groups()
        body = re.sub(r'\bd="([^"]*)"', lambda q: f'd="{path(q[1])}"', body)
        paths = re.findall(r'<path[^>]*>', body)
        body = ''.join(p if 'non-scaling-stroke' in p else re.sub(r'stroke-width="([\d.]+)"', lambda q: f'stroke-width="{round(float(q[1]) * 20, 2):g}"', p) for p in paths)
        shared = ''
        for attr, skip in ((' fill-rule="evenodd"', 'fill="none"'), (' stroke-linecap="round"', None), (' stroke-linejoin="round"', None)):
            owed = [p for p in paths if (skip not in p if skip else ' stroke=' in p)]
            if len(owed) > 1 and all(attr in p for p in owed):  # 组里都一样的写在组上
                shared, body = shared + attr, body.replace(attr, '')
        return f'<g id="{gid}" transform="scale(.05)"{shared}>{body}</g>'
    out = re.sub(r'<g id="(shape\d+)">((?:<path [^>]*/>)+)</g>', group, svg)
    if len(re.findall(r'<path ', out)) != sum(g.count('<path ') for g in re.findall(r'<g id="shape\d+" transform[^>]*>.*?</g>', out)):
        return svg  # 还有路径不在图形组里，渐变就不能统一换算，整张不动
    return re.sub(r'gradientTransform="matrix\(([^)]*)\)"', lambda m: 'gradientTransform="matrix(' + ' '.join(format((Decimal(v) * 20).normalize(), 'f') for v in m[1].split(',')) + ')"', out)


def twips(svg):
    """_twips 的结果按内容存在 .cache/kit/twips，角色图几百张，每次重算要十秒。"""
    p = src.CACHE / 'twips' / (hashlib.sha1((TWIPS_CODE + svg).encode()).hexdigest() + '.svg')
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(_twips(svg))
    return p.read_text()


TWIPS_CODE = inspect.getsource(_twips)
KEY = json.loads((Path(__file__).parent / 'mobile_key.json').read_text())
KEY['colors']['cream'] = ['#fceec7', '#f3e2b8']


def key_svg(color):
    """手游标准键：半透明白边、色面、三叶草暗纹。"""
    face, mark = KEY['colors'][color]
    x, y, w, h, r = KEY['face']
    ex, ey, ew, eh, er = KEY['edge']
    box = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"'
    return _wrap(120, 69, f'<clipPath id="c">{box}/></clipPath><rect x="{ex}" y="{ey}" width="{ew}" height="{eh}" rx="{er}" fill="#fff" fill-opacity=".55"/>'
                          f'{box} fill="{face}"/><path d="{KEY["mark"]}" fill="{mark}" clip-path="url(#c)"/>')


RADIUS = {}


def rect_svg(ref, solid=None):
    """把「圆角矩形加竖向渐变」的贴图转成矢量：量出可见范围、圆角半径、逐行颜色和描边。
    位图切成九块后，在 1.25 倍这类非整数缩放下会露细缝，矢量没有这个问题。"""
    im = Image.open(src.path_of(ref)).convert('RGBA')
    w, h = im.size
    a = im.getchannel('A')
    core = a.getpixel((w // 2, h // 2))
    x0, y0, x1, y1 = a.point(lambda v: 255 if v > core * .6 else 0).getbbox()
    mx, bw, bh = (x0 + x1) // 2, x1 - x0, y1 - y0

    def left(y):  # 这一行左边缘的位置（亚像素）
        for x in range(x0, mx):
            v = a.getpixel((x, y))
            if v > core * .5:
                prev = a.getpixel((x - 1, y)) if x else 0
                return x - x0 + (core * .5 - prev) / max(v - prev, 1) - .5 if prev else x - x0
        return 0
    rows = range(y0, y0 + max(2, min(bh // 2, 34)))
    edge = [left(y) for y in rows]
    r = min((sum((e - (q - math.sqrt(max(0, q * q - max(0, q - i - .5) ** 2)))) ** 2 for i, e in enumerate(edge)), q) for q in [n / 2 for n in range(0, min(bw, bh) + 1)])[1]
    col = [im.getpixel((mx, y)) for y in range(y0, y1)]
    side = [im.getpixel((x, (y0 + y1) // 2)) for x in range(x0, x0 + min(8, bw // 3))]
    mid = side[-1]
    gap = [max(abs(p[k] - mid[k]) for k in range(3)) + abs(p[3] - mid[3]) for p in side]
    line = 0
    if gap[min(1, len(gap) - 1)] > 24 or (len(gap) > 2 and gap[2] > 24):  # 有描边
        line = next((i for i, g in enumerate(gap) if i > 0 and g < 24), 2)
        ink = max(side[:line], key=lambda p: p[3] * 3 - sum(p[:3]))
        col = col[line:-line]

    def hexa(p):
        return '#%02x%02x%02x' % p[:3]
    keep = [0]  # 渐变只留必要的色标
    for i in range(1, len(col) - 1):
        j = keep[-1]
        nxt = col[i + 1]
        if any(abs(col[k][c] - (col[j][c] + (nxt[c] - col[j][c]) * (k - j) / (i + 1 - j))) > 3.2 for k in range(j + 1, i + 1) for c in range(4)):
            keep.append(i)
    keep.append(len(col) - 1)
    stops = ''.join(f'<stop offset="{(k + .5) / len(col):.3f}" stop-color="{hexa(col[k])}"' + (f' stop-opacity="{col[k][3] / 255:.2f}"' if col[k][3] < 250 else '') + '/>' for k in keep)
    flat = all(max(abs(p[c] - col[0][c]) for c in range(4)) < 4 for p in col)
    fill = f'fill="{hexa(col[len(col) // 2])}"' + (f' fill-opacity="{col[len(col) // 2][3] / 255:.2f}"' if col[len(col) // 2][3] < 250 else '') if flat else 'fill="url(#g)"'
    grad = '' if flat else f'<linearGradient id="g" x1="0" y1="0" x2="0" y2="1">{stops}</linearGradient>'
    half = line / 2
    pen = f' stroke="{hexa(ink)}" stroke-width="{line}"' + (f' stroke-opacity="{ink[3] / 255:.2f}"' if ink[3] < 250 else '') if line else ''
    RADIUS['rect:' + ref] = r
    out = _wrap(bw, bh, f'{grad}<rect x="{half:g}" y="{half:g}" width="{bw - line:g}" height="{bh - line:g}" rx="{max(0, r - half):g}" {fill}{pen}/>')
    if solid:  # 原件为深色场景设计，太透；放到浅色网页上要压实才看得清字
        out = re.sub(r'(fill|stop)-opacity="[^"]*"', lambda m: f'{m.group(1)}-opacity="{solid}"', out)
    return out, bw, bh


def ring_svg(ref):
    """把圆环贴图转成矢量：量内外半径、描边宽度和上下渐变。"""
    im = Image.open(src.path_of(ref)).convert('RGBA')
    w, h = im.size
    cx, cy = (w - 1) / 2, (h - 1) / 2

    def at(rad, deg):
        t = math.radians(deg)
        return im.getpixel((min(w - 1, max(0, round(cx + rad * math.cos(t)))), min(h - 1, max(0, round(cy + rad * math.sin(t))))))

    def mean(rad, degs):
        c = [at(rad, d) for d in degs]
        return tuple(round(sum(q[k] for q in c) / len(c)) for k in range(4))
    around = range(0, 360, 15)
    solid = [i / 4 for i in range(int(min(w, h) * 2) + 1) if mean(i / 4, around)[3] > 128]
    inner, outer = solid[0], solid[-1]
    mid = (inner + outer) / 2
    body = mean(mid, around)
    pen = next(k / 4 for k in range(2, 40) if max(abs(a - b) for a, b in zip(mean(outer - k / 4, around)[:3], body[:3])) < 46)
    line = mean(outer - pen / 2, around)

    def hexa(p):
        return '#%02x%02x%02x' % p[:3]
    top, low = mean(mid, range(-110, -69, 8)), mean(mid, range(70, 111, 8))
    c = f'cx="{w / 2:g}" cy="{h / 2:g}" fill="none"'
    return _wrap(w, h, f'<linearGradient id="g" gradientUnits="userSpaceOnUse" x1="0" y1="{h / 2 - mid:g}" x2="0" y2="{h / 2 + mid:g}"><stop offset="0" stop-color="{hexa(top)}"/><stop offset="1" stop-color="{hexa(low)}"/></linearGradient>'
                       f'<circle {c} r="{mid:g}" stroke="url(#g)" stroke-width="{outer - inner - pen:g}"/>'
                       f'<circle {c} r="{outer - pen / 2:g}" stroke="{hexa(line)}" stroke-width="{pen:g}"/><circle {c} r="{inner + pen / 2:g}" stroke="{hexa(line)}" stroke-width="{pen:g}"/>'), w, h


def wheel_svg(what):
    """页游转盘（DrawBigWhellNewYearPanel）。盘面不转：跑到哪一格就换到哪一帧，那一格的两块颜色变白、中心的指针指过去。

    plate 一格都没点亮的盘面；lit 点亮的十格横排成一条；btn:up / over / down 灯泡圈和抽奖键；stand 底座和招牌。"""
    swf = src.flash('wheel')
    roll, panel = swf.sprites[55].frames, swf.sprites[90].frames[0]
    first, second = swf.shape(roll[0][1].char), swf.shape(roll[1][1].char)
    spots = [*range(4, 21, 2), 2]  # 每一格上奖品底下那块圆在第几层

    def white(f):
        return f is not None and f.kind == 'solid' and tuple(f.color) in {(255, 255, 204, 255), (255, 204, 153, 255)}

    def shape(no, parts):
        swf.shapes[no] = Shape(first.bounds, [])
        swf.shapes[no]._parts = parts
        return no

    def sector(d):
        """一块颜色的中心落在第几格；盘心那一圈算 None。"""
        x = y = 0
        pts = []
        for c, nums in re.findall(r'([a-zA-Z])([^a-zA-Z]*)', d):
            n = [float(v) for v in re.findall(r'-?\d*\.?\d+', nums)]
            if c == 'h':
                n = [v for a in n for v in (a, 0)]
            if c == 'v':
                n = [v for a in n for v in (0, a)]
            step = 4 if c == 'q' else 2
            for k in range(0, len(n) - step + 1, step):
                x, y = (n[k], n[k + 1]) if c == 'M' else (x + n[k + step - 2], y + n[k + step - 1])
                pts.append((x, y))
        cx, cy = ((min(p[i] for p in pts) + max(p[i] for p in pts)) / 2 for i in (0, 1))
        dx, dy = cx - 3407, cy - 3130
        return None if math.hypot(dx, dy) < 700 else int(math.degrees(math.atan2(dx, -dy)) % 360 // 36)

    def at(put, dx=0, char=None):
        q = put.copy()
        q.m = (*q.m[:4], q.m[4] + dx, q.m[5])
        q.char = q.char if char is None else char
        return q

    x0, y0, x1, y1 = (v / 20 for v in first.bounds)
    box = None
    if what == 'plate':  # 第一格从第二格点亮的那一帧里拿，其余用第一帧的
        swap = [q for q in second.parts() if q[1] and not white(q[1]) and sector(q[0]) == 0]
        parts = [q for q in first.parts() if q[1] and not white(q[1])]
        puts = {1: at(roll[0][1], char=shape(-7100, parts + swap + [q for q in first.parts() if not q[1]]))}
        puts |= {d: at(roll[0][d]) for d in spots}
        box = (x0, y0, x1, y1)
    elif what == 'lit':
        puts, w = {}, first.bounds[2] - first.bounds[0]
        for i, f in enumerate(roll):
            parts = [q for q in swf.shape(f[1].char).parts() if white(q[1]) or (q[1] is None and q[2])]
            puts |= {i * 9 + 1: at(f[1], i * w, shape(-7110 - i, parts)), i * 9 + 2: at(f[spots[i]], i * w), i * 9 + 3: at(f[157], i * w)}
        box = (x0, y0, x0 + 10 * w / 20, y1)
    elif what == 'stand':
        puts = {d: at(panel[d]) for d in (99, 108)}
    else:
        swf.sprites[-7103] = swf.buttons[panel[359].char][what[4:]]
        puts = {d: at(panel[d]) for d in range(323, 359) if d in panel} | {359: at(panel[359], char=-7103)}
    clip = Clip()
    clip.frames = [puts]
    swf.sprites[-7104] = clip
    svg, (x, y, w, h) = swf.still(-7104, pad=0, box=box)
    return _wrap(w, h, _inner(svg), (x, y, w, h)), w, h


def paint_images(svg, hue):
    """换色要连内嵌位图一起换：有些原件整块是贴图，只改 #rrggbb 不起作用。"""
    deg, sat, val = (list(hue) + [1.0, 1.0])[:3]

    def one(m):
        im = Image.open(io.BytesIO(base64.b64decode(m[2]))).convert('RGBA')
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px[x, y]
                if not a:
                    continue
                h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
                if s < .09:
                    continue
                r, g, b = colorsys.hsv_to_rgb((h + deg / 360) % 1, min(1, s * sat), min(1, v * val))
                px[x, y] = (round(r * 255), round(g * 255), round(b * 255), a)
        buf = io.BytesIO()
        im.save(buf, 'PNG', optimize=True)
        return f'{m[1]}data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}"'
    return re.sub(r'(href=")data:image/\w+;base64,([^"]+)"', one, svg)


def vector(ref, o):
    """取一张矢量并按选项加工，返回 (svg, 宽, 高)。room=(左,上,右,下) 在四周留空，让几个状态的画布一样大。"""
    svg, w, h = _vector(ref, o)
    if 'swap' in o:
        for a, b in o['swap'].items():
            svg = svg.replace(f'"{a}"', f'"{b}"')
    if 'room' in o:
        a, b, c, d = o['room']
        view = [float(v) for v in re.search(r'viewBox="([^"]+)"', svg)[1].split()]
        w, h = w + a + c, h + b + d
        svg = _wrap(w, h, _inner(svg), (view[0] - a, view[1] - b, view[2] + a + c, view[3] + b + d))
    return svg, w, h


def _vector(ref, o):
    if isinstance(ref, str) and ref.startswith('draw:'):
        return DRAW[ref.split(':')[1]]()
    if isinstance(ref, str) and ref.startswith('key:'):
        return key_svg(ref[4:]), 120, 69
    if isinstance(ref, str) and ref.startswith('rect:'):
        s, w, h = rect_svg(ref[5:], o.get('solid'))
        if 'hue' in o:
            shift = src.hue_shift(*o['hue'])
            s = re.sub(r'#[0-9a-f]{6}\b', lambda m: shift(m.group(0)), s)
        return _slim(s), w, h
    if isinstance(ref, str) and ref.startswith('ring:'):
        s, w, h = ring_svg(ref[5:])
        return _slim(s), w, h
    if isinstance(ref, str) and ref.startswith('wheel:'):
        return wheel_svg(ref[6:])
    if isinstance(ref, str) and ref.startswith('S:'):  # 形状只要前几层：官方按钮的字和底板画在同一个形状里，字在后面几层
        _, alias, cid, keep = ref.split(':')
        swf = src.flash(alias)
        whole = swf.shape(int(cid))
        swf.shapes[-7001] = Shape(whole.bounds, whole.layers[:int(keep)])
        clip = Clip()
        clip.frames = [{1: Put(0, -7001)}]
        swf.sprites[-7002] = clip
        svg, (x, y, w, h) = swf.still(-7002, pad=0)
        svg = _wrap(w, h, _inner(svg), (x, y, w, h))
        if 'hue' in o:
            shift = src.hue_shift(*o['hue'])
            svg = re.sub(r'#[0-9a-f]{6}\b', lambda m: shift(m[0]), svg)
        return svg, w, h
    if isinstance(ref, str) and ref.startswith('F:'):  # 整个面板去掉里面的按钮、文字，只留边框
        _, alias, cid, gone = ref.split(':')
        cid, _, frame = cid.partition('@')
        swf = src.flash(alias)
        svg, (x, y, w, h) = swf.still(None if cid == 'root' else int(cid) if cid.isdigit() else swf.find(cid), int(frame or 1) - 1, pad=0, hide=[int(v) for v in gone.split(',')])
        return _wrap(w, h, _inner(svg), (x, y, w, h)), w, h
    if isinstance(ref, str) and ref.startswith('K:'):  # 元件里只要这几层；画死在形状里的字按色块剔掉
        _, alias, cid, keep, *cuts = ref.split(':')
        cid, _, frame = cid.partition('@')
        swf = src.flash(alias)
        redo = {}
        for cut in cuts:
            no, _, drop = cut.partition('=')
            whole = swf.shape(int(no))
            gone = {i for a, _, b in (v.partition('-') for v in drop.split(',')) for i in range(int(a), int(b or a) + 1)}
            swf.shapes[-7200 - int(no)] = Shape(whole.bounds, [])
            swf.shapes[-7200 - int(no)]._parts = [q for i, q in enumerate(whole.parts()) if i not in gone]
            redo[int(no)] = -7200 - int(no)
        no = int(cid) if cid.isdigit() else swf.find(cid)
        want = [range(int(a), int(b or a) + 1) for a, _, b in (v.partition('-') for v in keep.split(','))]
        clip = Clip()
        clip.frames = [{d: q.copy() for d, q in swf.clip(no).frames[int(frame or 1) - 1].items() if any(d in r for r in want)}]
        for q in clip.frames[0].values():
            q.char = redo.get(q.char, q.char)
        swf.sprites[-7003] = clip
        for memo in ('_still', '_filtered'):
            swf.__dict__.get(memo, {}).pop(-7003, None)
        svg, (x, y, w, h) = swf.still(-7003, pad=0)
        svg = _wrap(w, h, _inner(svg), (x, y, w, h))
        if 'hue' in o:
            shift = src.hue_shift(*o['hue'])
            svg = re.sub(r'#[0-9a-f]{6}\b', lambda m: shift(m[0]), svg)
        return svg, w, h
    if isinstance(ref, str) and ref.startswith('P:'):  # 形状里的某几块颜色，按绘制顺序数
        _, alias, cid, keep = ref.split(':')
        parts = src.flash(alias).shape(int(cid)).parts()
        body, xs, ys = '', [], []
        for i in map(int, keep.split(',')):
            d, fill, _line, _rim = parts[i]
            body += f'<path fill="#{fill.color[0]:02x}{fill.color[1]:02x}{fill.color[2]:02x}" fill-rule="evenodd" d="{d}"/>'
            x = y = 0
            for c, args in re.findall(r'([a-z])([^a-z]*)', d):
                v = [int(q) for q in re.findall(r'-?\d+', args)]
                steps = [(v[0], 0)] if c == 'h' else [(0, v[0])] if c == 'v' else [(v[2], v[3])] if c == 'q' else [(v[0], v[1])] if v else []
                for dx, dy in steps:
                    x, y = x + dx, y + dy
                    xs.append(x), ys.append(y)
        x, y, w, h = min(xs) / 20, min(ys) / 20, (max(xs) - min(xs)) / 20, (max(ys) - min(ys)) / 20
        return _wrap(w, h, f'<g transform="scale(.05)">{body}</g>', (x, y, w, h)), w, h
    if isinstance(ref, str) and ref.startswith('B:'):  # 按钮的某一态，直接从 SWF 转
        svg, (_, _, w, h) = button(ref)
        if 'fit' in o:
            fw, fh = o['fit']
            svg, w, h = _wrap(fw, fh, f'<svg width="{fw:g}" height="{fh:g}" viewBox="{re.search("viewBox=.([^\"]*)", svg)[1]}" preserveAspectRatio="none">{_inner(svg)}</svg>'), fw, fh
        return svg, w, h
    if isinstance(ref, (list, tuple)):  # 多层叠放：[(来源, x, y[, 宽, 高]), ...]，以第一层为画布
        layers = []
        for n, item in enumerate(ref):
            r, x, y = (item[0], item[1], item[2]) if isinstance(item, tuple) else (item, 0, 0)
            s, w, h = vector(r, o.get('layer', {}).get(n, {}))
            lw, lh = (item[3], item[4]) if isinstance(item, tuple) and len(item) > 4 else (w, h)
            if n == 0:
                W, H = lw, lh
            view = re.search(r'viewBox="([^"]*)"', s)
            layers.append(f'<svg x="{x:g}" y="{y:g}" width="{lw:g}" height="{lh:g}" viewBox="{view[1] if view else f"0 0 {w:g} {h:g}"}" preserveAspectRatio="none">{_inner(_prefix(s, f"l{n}"))}</svg>')
        svg, w, h = _wrap(W, H, ''.join(layers)), W, H
    else:
        p = src.path_of(ref)
        if not p or not p.exists():
            raise FileNotFoundError(ref)
        raw = p.read_text()
        for c in o.get('without', ()):
            raw = re.sub(rf'<use [^>]*ffdec:characterId="{c}"[^>]*/>', '', raw)
        if 'hue' in o and '<image' in raw:
            raw = paint_images(raw, o['hue'])
        svg, w, h = src.clean_svg(raw, drop_text=o.get('notext', False), drop=o.get('drop', ()), keep=o.get('keep'),
                                  recolor=src.hue_shift(*o['hue']) if 'hue' in o else None)
    if 'same' in o or 'drop_paths' in o:
        items = re.findall(r'<path [^>]*/>', svg)
        fill = [re.search(r'fill="([^"]*)"', x).group(1) for x in items]
        for n, x in enumerate(items):
            if n in o.get('drop_paths', ()):
                svg = svg.replace(x, '', 1)
            elif n in o.get('same', {}):
                svg = svg.replace(x, x.replace(f'fill="{fill[n]}"', f'fill="{fill[o["same"][n]]}"'), 1)
        svg = src.merge_seams(svg)
        if 'under' in o:  # 在这两块下面垫一块同色底，接口处的头发丝空隙就看不见了
            x, y, rw, rh, rr = o['under']
            move = re.search(r'<g transform="matrix\(1\.0, 0\.0, 0\.0, 1\.0, ([-\d.]+), ([-\d.]+)\)"', svg)  # 路径坐标是组内的，换算过去
            x, y = round(x - float(move.group(1)), 2), round(y - float(move.group(2)), 2)
            m = next(iter(o['same'].values()))
            first = next(q for q in re.findall(r'<path [^>]*/>', svg) if f'fill="{fill[m]}"' in q)
            svg = svg.replace(first, f'<rect x="{x}" y="{y}" width="{rw}" height="{rh}" rx="{rr}" fill="{fill[m]}"/>' + first, 1)
    if 'paint' in o:
        c = iter(o['paint'])
        svg = re.sub(r'stop-color="[^"]*"', lambda m: f'stop-color="{next(c, None)}"', svg)
    if o.get('soft'):
        svg = re.sub(r'fill="#333333"(?! fill-opacity)', 'fill="#333333" fill-opacity="0.5"', svg)
    if o.get('flip'):
        svg = _wrap(w, h, f'<g transform="matrix(-1 0 0 1 {w:g} 0)">{_inner(svg)}</g>')
    if o.get('mirror'):  # 原图只画了左半边，右半边由程序镜像
        body = _inner(svg)
        svg = _wrap(w * 2 - o.get('lap', 0), h, f'<g>{body}</g><g transform="matrix(-1 0 0 1 {w * 2 - o.get("lap", 0):g} 0)">{body}</g>')
        w = w * 2 - o.get('lap', 0)
    if 'crop' in o:
        x, y, cw, ch = o['crop']
        svg, w, h = _wrap(cw, ch, _inner(svg), (x, y, cw, ch)), cw, ch
    if 'fit' in o:  # 悬停态常比常态大一圈，统一成常态的尺寸
        fw, fh = o['fit']
        svg = _wrap(fw, fh, f'<svg width="{fw:g}" height="{fh:g}" viewBox="0 0 {w:g} {h:g}" preserveAspectRatio="none">{_inner(svg)}</svg>')
        w, h = fw, fh
    return _slim(svg), w, h


def button(ref):
    """「B:别名:元件号:状态[:去掉的元件号]」→ (svg, (左, 上, 宽, 高))，坐标从注册点量起。"""
    _, alias, cid, state, *gone = ref.split(':')
    swf = src.flash(alias)
    swf.sprites[-9001] = swf.buttons[int(cid)][state]
    swf.__dict__.pop('_still', None)
    return swf.still(-9001, pad=.3, hide=[int(v) for v in gone[0].split(',')] if gone else ())


def swell(o):
    """原版按钮指上去会鼓起一圈、按下去会往下沉：直接从 SWF 量三态的大小，写成 --oz（悬停放大）、--dz（按下放大）、--dy（按下下移，占高度的百分之几）。"""
    if not all(isinstance(o.get(k), str) and o[k].startswith(('b:', 'B:')) for k in ('up', 'over', 'down')):
        return []
    box = {}
    for k in ('up', 'over', 'down'):
        _, alias, cid, state = o[k].split(':')[:4]
        box[k] = button(f'B:{alias}:{cid}:{state}')[1]
    (_, y, w, h), out = box['up'], []
    if box['over'][2] / w > 1.02:
        out.append(f"--oz:{box['over'][2] / w:.3f}")
    dw, dh = box['down'][2] / w, box['down'][3] / h
    drop = (box['down'][1] + box['down'][3] / 2 - y - h / 2) / h * 100
    if abs(dw - 1) > .02 or abs(dh - 1) > .02:
        out.append(f'--dz:{dw:.3f}' if abs(dw - dh) < .02 else f'--dz:{dw:.3g} {dh:.3f}')
    if abs(drop) > 2:
        out.append(f'--dy:{drop:.1f}%')
    return out


def strip(refs, o):
    """逐帧动画拼成一条。"""
    fr = [vector(r, o) for r in refs]
    w, h = max(f[1] for f in fr), max(f[2] for f in fr)
    at = [tuple(map(float, re.search(r'viewBox="([-\d.]+) ([-\d.]+)', s).groups())) for s, _, _ in fr]  # 有的画不从原点开始
    body = ''.join(f'<svg x="{n * w:g}" width="{w:g}" height="{h:g}" viewBox="{x - (w - fw) / 2:g} {y - (h - fh):g} {w:g} {h:g}">{_inner(_prefix(s, f"f{n}"))}</svg>' for n, ((s, fw, fh), (x, y)) in enumerate(zip(fr, at)))
    return _wrap(w * len(fr), h, body), w, h


# ---------- 位图加工 ----------
def piece(im, nth):
    """整张图里画了好几片互不相连的东西时，只留第 nth 大的一片。"""
    w, h = im.size
    a = im.getchannel('A').load()
    seen, parts = set(), []
    for y in range(h):
        for x in range(w):
            if (x, y) in seen or a[x, y] < 26:
                continue
            todo, own = [(x, y)], []
            seen.add((x, y))
            while todo:
                px, py = todo.pop()
                own.append((px, py))
                for q in ((px + 1, py), (px - 1, py), (px, py + 1), (px, py - 1), (px + 1, py + 1), (px - 1, py - 1), (px + 1, py - 1), (px - 1, py + 1)):
                    if 0 <= q[0] < w and 0 <= q[1] < h and q not in seen and a[q] >= 26:
                        seen.add(q)
                        todo.append(q)
            parts.append(own)
    own = sorted(parts, key=len, reverse=True)[nth]
    out, src_px = Image.new('RGBA', im.size), im.load()
    px = out.load()
    for q in own:
        px[q] = src_px[q]
    return out.crop(out.getbbox())


def raster(ref, o):
    if isinstance(ref, (list, tuple)):  # 多层叠放，以第一层为画布
        canvas = None
        for x in ref:
            r, dx, dy = x[0], x[1], x[2]
            im = raster(r, {})
            if len(x) > 4:
                im = im.resize((x[3], x[4]), Image.LANCZOS)
            if canvas is None:
                canvas = Image.new('RGBA', im.size)
            canvas.alpha_composite(im, (dx, dy)) if dx + im.width <= canvas.width and dy + im.height <= canvas.height else canvas.paste(im, (dx, dy), im)
        im = canvas
    elif ref.startswith('file:'):
        im = Image.open(ROOT / ref[5:]).convert('RGBA')
    else:
        im = Image.open(src.path_of(ref)).convert('RGBA')
    if 'paper' in o:  # 官方面板里这块是白的，内容另铺羊皮纸；这里直接染上去
        tone, area = o['paper']
        part = im.crop(area)
        im.paste(Image.merge('RGBA', [c.point(lambda v, k=k: round(v * k / 255)) for c, k in zip(part.split(), (*tone, 255))]), area[:2])
    if 'crop' in o:
        x, y, w, h = o['crop']
        im = im.crop((x, y, x + w, y + h))
    if 'piece' in o:
        im = piece(im, o['piece'])
    if o.get('trim'):
        im = im.crop(im.getchannel('A').point(lambda a: 255 if a > 10 else 0).getbbox())
    if 'dense' in o:
        im.putalpha(im.getchannel('A').point(lambda v: min(255, round(v * o['dense']))))
    if 'mul' in o:
        im = Image.merge('RGBA', [c.point(lambda v, k=k: min(255, round(v * k))) for c, k in zip(im.split(), (*o['mul'], 1))])
    if 'ghost' in o:
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px[x, y]
                if a and max(r, g, b) - min(r, g, b) < 34:
                    px[x, y] = (*o['ghost'], min(255, round(a * 1.3)))
    if o.get('flat'):
        px = im.load()
        a, b = im.width * 3 // 10, im.width * 7 // 10
        for y in range(im.height):
            row = [px[x, y] for x in range(a, b)]
            avg = [round(sum(c[k] for c in row) / len(row)) for k in range(4)]
            for x in range(im.width):
                if a <= x < b:
                    px[x, y] = tuple(avg)
                elif px[x, y][3] > 200:
                    px[x, y] = (*avg[:3], px[x, y][3])
    if o.get('crisp'):  # 贴图压缩留下的半透明噪点：放大一倍、边缘重新收紧
        bg = im.filter(ImageFilter.GaussianBlur(2))
        solid = im.getchannel('A').point(lambda v: 255 if v > 200 else 0)
        base = Image.composite(im.convert('RGB'), bg.convert('RGB'), solid)
        for _ in range(3):  # 把边缘颜色往外铺，免得收边时混进黑色
            base = Image.composite(base, base.filter(ImageFilter.MaxFilter(3)), solid)
        size = (im.width * 2, im.height * 2)
        edge = im.getchannel('A').resize(size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.3)).point(lambda v: max(0, min(255, round((v - 128) * 3.2))))
        im = base.resize(size, Image.LANCZOS).convert('RGBA')
        im.putalpha(edge)
    if o.get('flip'):
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if 'rot' in o:
        im = im.rotate(o['rot'], expand=True)
    if 'hue' in o or 'tint' in o:
        deg, sat, val = (list(o.get('hue', (0,))) + [1.0, 1.0])[:3]
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px[x, y]
                if not a:
                    continue
                if 'tint' in o:
                    px[x, y] = (*o['tint'], a)
                    continue
                hh, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
                if s < .06:
                    continue
                r, g, b = colorsys.hsv_to_rgb((hh + deg / 360) % 1, min(1, s * sat), min(1, v * val))
                px[x, y] = (round(r * 255), round(g * 255), round(b * 255), a)
    if 'max' in o and max(im.size) > o['max']:
        k = o['max'] / max(im.size)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    return im


def raster_strip(refs, o):
    ims = [raster(r, o) for r in refs]
    w, h = max(i.width for i in ims), max(i.height for i in ims)
    out = Image.new('RGBA', (w * len(ims), h))
    for n, im in enumerate(ims):
        out.alpha_composite(im, (n * w + (w - im.width) // 2, h - im.height))
    return out, w, h


RASTER_CODE = hashlib.sha1(''.join(inspect.getsource(f) for f in (piece, raster, raster_strip)).encode()).hexdigest()  # 改了加工代码就全部重做


# ---------- 汇总 ----------
def is_raster(ref):
    r = ref[0] if isinstance(ref, (list, tuple)) else ref
    r = r[0] if isinstance(r, tuple) else r
    return r.startswith(('a:', 'i:', 'r:', 'J:', 'file:'))


def spot(x, y, w, h, wide, high):
    """一张 w×h 的背景图放在 wide×high 的框里、左上角在 (x, y)：换算成百分比的位置和大小。"""
    px, py = (50 if abs(d - s) < .5 else round(o / (d - s) * 100, 1) for o, s, d in ((x, w, wide), (y, h, high)))
    return f'{px:g}% {py:g}%/{w / wide * 100:.4g}% {h / high * 100:.4g}%'


def puppet(sect, name, ref, files):
    """手游角色：平常是一张全身图，表情是叠在上面的脸部补丁。--fp 是补丁在全身图里的位置，--fh 是在头像里的位置。"""
    _, art, *felt = ref.split(':')
    info = PUPPETS[art]
    wide, high, head = info['w'], info['h'], PUPPET_HEAD.get(art, info['head'])
    side = head[2] * high
    left, top = head[0] * wide - side / 2, head[1] * high - side / 2
    file = f'{sect}/{name}.webp'
    files[file] = (src.CACHE / 'puppet' / art / f'{felt[0] if felt else "base"}.webp').read_bytes()  # 由 tools/puppets.py 压好
    if felt:
        x, y, w, h = info['moods'][felt[0]]
        decl = [f'--f:url(../assets/{file})', f'--fp:{spot(x, y, w, h, wide, high)}', f'--fh:{spot(x - left, y - top, w, h, side, side)}']
    else:
        decl = [f'--i:url(../assets/{file})', f'--iw:{wide}', f'--ih:{high}', f'--hd:{spot(-left, -top, wide, high, side, side)}', '--u:.5px']
    entry = dict(set=sect, name=name, file=file, w=(w if felt else wide) / 2, h=(h if felt else high) / 2, states=1, source=f'手游安装包 · npc_2d/{art}' + (f' 的{MOODS[felt[0]]}' if felt else ''), how='按骨骼拼合' if not felt else '表情补丁')
    return f'.{PREFIX[sect]}-{name}{{{";".join(decl)}}}', entry


CLIP_TIMES = {}  # 只播一遍的片段有多长，构建时填


def lively(sect, name, o, files):
    """会动的原件转一次要零点几秒，几千个就是几分钟：原件、选项、转换代码都没变的，直接用上次的结果（.cache/kit/live）。"""
    stamp = src.swf_path(o['live'].split(':')[0]).stat().st_mtime_ns
    keep = src.CACHE / 'live' / (hashlib.sha1(repr((sect, name, sorted(o.items(), key=str), stamp, LIVE_CODE)).encode()).hexdigest() + '.json')
    if keep.exists():
        rule, entry, seconds, mine = json.loads(keep.read_text())
    else:
        mine = {}
        rule, entry, seconds = animate(sect, name, o, mine)
        mine = {k: v.decode() for k, v in mine.items()}
        keep.parent.mkdir(parents=True, exist_ok=True)
        keep.write_text(json.dumps([rule, entry, seconds, mine], ensure_ascii=False))
    files.update({k: v.encode() for k, v in mine.items()})
    if seconds and name.startswith('a-'):
        CLIP_TIMES.setdefault(sect, {})[name] = seconds
    return rule, entry


def animate(sect, name, o, files):
    """会动的原件。--i 是静止图，--m 是动图，--mx --my --mw --mh 是动图相对静止图的位置和大小；
    布局只看静止图，动作幅度大的可以画到外面去。--md 是播一遍的秒数，只有不循环的才有。"""
    swf, c, frame = src.reel(o['live'])
    clip, once = swf.clip(c), o.get('once', False)
    span = (frame - 1, frame) if frame else (o['span'][0] - 1, o['span'][1]) if 'span' in o else None
    if span is None and once and 0 in clip.stops and len(clip) > 1:  # 停在空白的第一帧等代码来叫，从第二帧起才是动画
        span = (1, min([f + 1 for f in clip.stops if f], default=len(clip)))
    if span is None and not once and 0 in clip.stops:  # 第一帧停着，叫起来以后在后面一段里转圈
        span = next(((to, f) for f, to in sorted(clip.jumps.items()) if 0 < to < f), None)
    hide = o.get('hide', ())
    run, (mx, my, mw, mh) = swf.movie(c, frames=span, once=once, hide=hide)
    poster = o.get('poster', 0) - 1
    if poster < 0:
        poster = span[0] if span and not frame else 0  # 只取一段时，停着的样子也从那一段开头取
        if name.startswith('e-') and span is None and len(clip) > 3:  # 有的表情从很小弹出来，静止图要用停得最久的那个大小
            size = [max(swf.still(c, f, pad=0)[1][2:]) for f in range(len(clip))]
            rest = Counter(round(v) for v in size).most_common(1)[0][0]
            if size[0] < rest * .8:
                poster = next(f for f, v in enumerate(size) if round(v) == rest)
                print(f'   {sect} {name}：静止图改用第 {poster + 1} 帧')
    single = bool(frame) or len(clip) == 1
    spot = dict(frame=o.get('still', (span[0] if span else 0) + 1) - 1, age=poster) if single else dict(frame=min(poster, len(clip) - 1))
    art, (ix, iy, iw, ih) = swf.still(c, hide=hide, box=(mx, my, mx + mw, my + mh) if o.get('whole') else None, **spot)
    decl = []
    file = f'{sect}/{name}'
    files[file + '.svg'] = art.encode()
    decl += [f'--i:url(../assets/{file}.svg)', f'--iw:{iw:g}', f'--ih:{ih:g}']
    moving, entry_time = '@keyframes' in run, 0
    if moving:
        files[file + '-live.svg'] = run.encode()
        decl += [f'--m:url(../assets/{file}-live.svg)', f'--mw:{mw:g}', f'--mh:{mh:g}']
        decl += [f'--{k}:{v:g}' for k, v in (('mx', round(mx - ix, 1)), ('my', round(my - iy, 1))) if v]
        if once:
            decl.append(f'--md:{swf.seconds(c, span):.3g}')
            entry_time = round(swf.seconds(c, span), 2)
    decl.append('--u:1px')
    alias = o['live'].split(':')[0]
    path = src.swf_path(alias)
    base = src.HERO if alias.startswith('hero') else None
    where = f'勇士 {path.relative_to(base)}' if base else path.name
    entry = dict(set=sect, name=name, file=f'{sect}/{name}.svg', w=round(iw, 1), h=round(ih, 1), states=1, live=moving, source=f'{where} · 动画 {swf.names.get(c) or c or "主时间轴"}' + (f' 第 {frame} 帧' if frame else ''), how='原样')
    return f'.{PREFIX[sect]}-{name}{{{";".join(decl)}}}', entry, entry_time


LIVE_CODE = hashlib.sha1(b''.join(Path(__file__).with_name(f).read_bytes() for f in ('flash.py', 'redraw.py')) + inspect.getsource(animate).encode()).hexdigest()  # 改了转换代码就全部重做


def packed(im, kind, options):
    buf = io.BytesIO()
    im.save(buf, kind.upper(), **options)
    return buf.getvalue()


def pressed(ref, opt, o):
    """位图加工再压缩很慢：同样的原图、同样的做法只做一次，结果存在 .cache/kit/packed。"""
    stamp = [src.path_of(r).stat().st_mtime_ns if not r.startswith('file:') else (ROOT / r[5:]).stat().st_mtime_ns for r in refs_in(ref)]
    # 场景是不透明的大图，贴纸、照片、封面带透明边，都用有损格式；其余保持原样
    kind, save = ('webp', dict(quality=82, method=5)) if o.get('photo') else ('webp', dict(quality=88, method=4)) if o.get('soft') else ('png', dict(optimize=True))
    key = hashlib.sha1(repr((ref, sorted(opt.items(), key=str), o.get('limit'), bool(o.get('frames')), kind, sorted(save.items()), stamp, RASTER_CODE)).encode()).hexdigest()
    keep = src.CACHE / 'packed'
    got = next(keep.glob(f'{key}-*'), None)
    if got:
        w, h = (int(v) for v in got.stem.split('-')[1:])
        return got.read_bytes(), kind, w, h
    if o.get('frames'):
        im, w, h = raster_strip(ref, opt)
    else:
        im = raster(ref, opt)
        if max(im.size) > o.get('limit', 9999):
            im.thumbnail((o['limit'], o['limit']), Image.LANCZOS)
        w, h = im.size
    blob = packed(im.convert('RGB') if o.get('photo') else im, kind, save)
    keep.mkdir(parents=True, exist_ok=True)
    (keep / f'{key}-{w}-{h}.{kind}').write_bytes(blob)
    return blob, kind, w, h


def refs_in(ref):
    if isinstance(ref, (list, tuple)):
        return [r for x in ref for r in refs_in(x[0] if isinstance(x, tuple) else x)]
    return [ref.split(':', 2)[2] if ref.startswith('draw:') else ref[5:] if ref.startswith(('rect:', 'ring:')) else ref]


def how(o, ref):
    """加工方式，给文档站标注。"""
    if isinstance(ref, str) and ref.startswith('key:'):
        return '描摹去噪'
    if isinstance(ref, str) and ref.startswith('wheel:'):
        return '原样'
    if isinstance(ref, str) and ref.startswith('draw:'):
        return '照位图重画成矢量'
    if isinstance(ref, str) and ref.startswith(('rect:', 'ring:')):
        return '转矢量' + ('、换色' if 'hue' in o else '') + ('、压实' if 'solid' in o else '')
    out = []
    if o.get('notext'):
        out.append('去字')
    if any(k in o for k in ('hue', 'paint', 'mul', 'tint', 'swap', 'ghost')):
        out.append('换色')
    if o.get('flip'):
        out.append('镜像')
    if isinstance(ref, (list, tuple)) and not o.get('frames'):
        out.append('拼合')
    if o.get('crisp'):
        out.append('去噪点')
    if o.get('mirror'):
        out.append('补全右半')
    if 'keep' in o or 'drop' in o or 'drop_paths' in o:
        out.append('去图案')
    return '、'.join(out) or '原样'


def expand():
    """把图标、表情、插画并入部件表。"""
    spec = {k: dict(v) for k, v in SPEC.items()}
    for sect, table in FACE.items():
        for names, inset in table.items():
            for name in names.split():
                spec[sect][name]['face'] = inset
    for sect, table in ICONS.items():
        for name, (ref, *_rest) in table.items():
            opt = _rest[-1] if isinstance(_rest[-1], dict) else {}
            spec[sect]['i-' + name] = dict(up=ref, **opt)
    for sect, table in EMOTES.items():
        for name, (ref, _zh) in table.items():
            spec[sect]['e-' + name] = dict(live=ref[5:]) if ref.startswith('live:') else dict(up=ref)
    for sect, table in CLIPS.items():  # 动画片段按整段动画的范围定大小
        for name, (ref, _zh, *opt) in table.items():
            spec[sect]['a-' + name] = dict(live=ref, whole=True, **(opt[0] if opt else {}))
    for name, (no, _zh) in THROWS.items():  # 投掷物：第 1 帧在手里，第 2 帧飞行，第 3 帧砸中
        spec['page']['w-' + name] = dict(live=f'ui:swf{no}:2', still=1)
        spec['page']['a-burst-' + name] = dict(live=f'ui:swf{no}:3', whole=True, once=True, poster=5)
    for sect, table in ILLUS.items():
        for name, (ref, _zh, *opt) in table.items():
            spec[sect]['x-' + name] = dict(up=ref, **(opt[0] if opt else {}))
    for tag, tables, limit in (('t-', STICKERS, 320), ('c-', POSTCARDS, 560), ('b-', COVERS, 520)):  # 大图用有损格式，保留透明边
        for sect, table in tables.items():
            for name, (ref, _zh) in table.items():
                spec[sect][tag + name] = dict(up=ref, soft=True, limit=limit)
    for sect, table in NPCS.items():
        for name, (ref, _zh) in table.items():
            spec[sect][name] = dict(up=ref)
    for sect, parts in spec.items():  # 图形类统一裁掉四周留白，这样同一尺寸看起来一样大
        for name, o in parts.items():
            if 'up' in o and re.match(r'[iexnhtcb]-|medal-|idcard-', name) and 'crop' not in o:
                if isinstance(o['up'], str) and o['up'] in TRIMS:
                    o['crop'] = TRIMS[o['up']][:4]
                    if len(TRIMS[o['up']]) > 4:
                        o['head'] = HEAD.get(name[2:], HEAD.get(name.split('-')[1], TRIMS[o['up']][4:]))
                elif is_raster(o['up']):
                    o['trim'] = True
    for name, o in spec['page'].items():  # 页游表情比平常那张偏多少：原件坐标对得上的照原件，对不上的底边对齐、左右居中
        base = spec['page'].get(name.rsplit('-', 1)[0]) if name.startswith('n-') and name.count('-') > 1 else None
        if base and 'crop' in o and 'crop' in base:
            (x, y, w, h), (x0, y0, w0, h0) = o['crop'], base['crop']
            same = abs(y + h - y0 - h0) < 14 and abs(x + w / 2 - x0 - w0 / 2) < 70
            o['felt'] = (x - x0, y - y0) if same else ((w0 - w) / 2, h0 - h)
    for sect, table in SCENES.items():
        for name, (ref, _zh) in table.items():
            spec[sect]['s-' + name] = dict(up=ref, photo=True)
    return spec


def build():
    spec = expand()
    need = {r for parts in spec.values() for o in parts.values() for k in ('up', 'over', 'down', 'off') if k in o for r in refs_in(o[k])}
    src.fetch_swf([r for r in need if not r.startswith(('a:', 'p:', 'r:', 'B:', 'S:', 'P:', 'J:', 'F:', 'K:', 'file:', 'key:', 'wheel:'))])
    borders = src.fetch_apk([r[2:] for r in [*need, *(i[2] for t in MOBILE_ITEMS.values() for i in t)] if r.startswith('a:')])  # 物品图鉴用的也一并取好
    files, css, manifest, names, errors = {}, {}, [], {}, []
    first = {}  # 内容 -> 第一次写到哪个文件
    for sect, parts in spec.items():
        rules = []
        names[sect] = list(parts)
        for name, o in parts.items():
            try:
                if str(o.get('up', '')).startswith('r:map.'):  # 地图由 tools/live_scenes.py 分层画，样式也在它那边
                    manifest.append(dict(set=sect, name=name, file=f'scenes/{sect}/{name[2:]}-back.webp', w=960, h=560, states=1, source=src.label(o['up']), how='照矢量重画，会动的部分原样保留'))
                    continue
                if 'live' in o:
                    rule, entry = lively(sect, name, o, files)
                    rules.append(rule)
                    manifest.append(entry)
                    continue
                if str(o['up']).startswith('p:'):
                    rule, entry = puppet(sect, name, o['up'], files)
                    rules.append(rule)
                    manifest.append(entry)
                    continue
                vals, base, kind = {}, None, 'svg'
                shared = name  # 同一张画给两位角色用时，文件只存一份
                # 控件底板写进样式表；图标、表情、插画按需加载，不占样式表体积
                inline = ('over' in o and not name.startswith('text-')) or 'slice' in o or str(o['up']).startswith('rect:') or re.match(r'(check|radio|knob|step|arrow|chevron|select-arrow|badge-dot|scroll|rate|heart|search)', name)
                for var, key in STATES:
                    if key not in o:
                        continue
                    ref = o[key]
                    opt = {k: v for k, v in o.items() if k not in ('up', 'over', 'down', 'off')}
                    opt.update(o.get(key + '_', {}))
                    if base and key != 'up' and not is_raster(ref):
                        opt.setdefault('fit', base)
                    fname = f'{sect}/{name}' + ('' if key == 'up' else '-' + key)
                    if is_raster(ref):
                        blob, kind, w, h = pressed(ref, opt, o)
                        files[f'{fname}.{kind}'] = blob
                        vals[var] = f'url(../assets/{fname}.{kind})'
                    else:
                        svg, w, h = strip(ref, opt) if o.get('frames') else vector(ref, opt)
                        svg = twips(svg) if name.startswith('n-') else svg
                        blob = svg.encode()
                        fname = first.setdefault(blob, fname)
                        files[fname + '.svg'] = blob
                        shared = fname if key == 'up' else shared
                        if len(svg) <= INLINE_MAX and inline:
                            t = svg.replace('"', "'").replace('%', '%25').replace('#', '%23').replace('<', '%3C').replace('>', '%3E')
                            vals[var] = f'url("data:image/svg+xml,{t}")'
                        else:
                            vals[var] = f'url(../assets/{fname}.svg)'
                    if key == 'up':
                        base = (w, h)
                w, h = base
                w /= o.get('cells', 1)  # 原件本身就是横排的几格
                cut = o.get('slice')
                if cut is None and o['up'] in (RADIUS if isinstance(o['up'], str) else ()):
                    q = min(math.ceil(RADIUS[o['up']]) + 2, int(min(w, h) - 2) // 2)  # 中间至少留两像素，不然浏览器会把中心块丢掉
                    cut = (0, q, 0, q) if o.get('scale') == 'h' else (q,) * 4
                if cut is None and isinstance(o['up'], str) and o['up'].startswith('a:'):
                    cut = borders.get(o['up'][2:])
                cut = cut or (0, 0, 0, 0)
                cut = (cut,) * 4 if isinstance(cut, (int, float)) else cut
                zoom = 2 if o.get('crisp') else 1
                cut = tuple(v * zoom for v in cut)
                scale = o.get('scale', .5 if str(o['up']).startswith(('rect:', 'ring:')) else 1 if kind == 'svg' else 0.5 / (2 if o.get('crisp') else 1))
                unit = f'calc(var(--h)/{h:g})' if scale == 'h' else f'{scale:g}px'
                decl = [f'--{k}:{v}' for k, v in vals.items()]
                decl += [f'--iw:{w:g}', f'--ih:{h:g}']
                if 'felt' in o:
                    decl += [f'--fx:{o["felt"][0]:.4g}', f'--fy:{o["felt"][1]:.4g}']
                if 'head' in o:  # 头像裁哪一块：背景位置和大小
                    cx, cy, side = o['head'] or (.5, .5, max(w, h) * 1.06 / h)
                    side *= h
                    px, py = (50 if abs(d - side) < .5 else round((c * d - side / 2) / (d - side) * 100, 1) for c, d in ((cx, w), (cy, h)))
                    decl.append(f'--hd:{px:g}% {py:g}%/{w / side * 100:.4g}%')
                if any(cut):
                    decl += [f'--{k}:{v:g}' for k, v in zip('trbl', cut)]
                if 'face' in o:
                    f = tuple(v * zoom for v in o['face'])
                    decl += [f'--f{k}:{v:g}' for k, v in zip('trbl', (f,) * 4 if isinstance(f, (int, float)) else f)]
                    if scale == 'h':
                        unit = f'calc(var(--h)/{h - f[0] - f[2]:g})'
                decl += o.get('more', [])
                if name.startswith('text-'):  # 大木牌、挂牌比普通按钮大多少照原版来，只是压一压，免得一排里差太多
                    decl.append(f'--hz:{min(1.7, max(.84, (h / PLAIN_TEXT[sect]) ** .5)):.3g}')
                decl.append(f'--u:{unit}')
                if o.get('frames') or 'cells' in o:
                    decl.append(f'--n:{o.get("cells") or len(o["up"])}')
                decl += swell(o)
                if 'over' in o:
                    decl.append('--fo:none')  # 有原版悬停图，不再叠亮度滤镜
                if 'off' in o or name == 'btn-off':
                    decl.append('--fx:none')
                rules.append(f'.{PREFIX[sect]}-{name}{{{";".join(decl)}}}')
                srcs = refs_in(o['up'])
                manifest.append(dict(set=sect, name=name, file=f'{shared}.{kind}' if '/' in shared else f'{sect}/{name}.{kind}', w=round(w, 1), h=round(h, 1), states=len(vals),
                                     source='手游安装包 · c_common2/C_Common_btn01_anniu1–5' if srcs[0].startswith('key:') else 'DrawBigWhellNewYearPanel.swf · 转盘' if srcs[0].startswith('wheel:') else src.label(srcs[0]) if not srcs[0].startswith('file:') else '页游 resource/' + srcs[0].split('/resource/')[1] if '/resource/' in srcs[0] else '页游物品图标合集 · ' + srcs[0].rsplit('/', 1)[-1].split('_', 1)[-1][:-4], how=how(o, o['up'])))
            except Exception as e:  # noqa: BLE001 单个部件失败不影响其余
                errors.append(f'{sect}.{name}：{type(e).__name__} {e}')
        for kind in {m[1] for r in rules if '--dh:auto' in r and (m := re.match(r'\.(\S+-)\d\{', r))}:  # 一套数字按最高的那个定倍率
            tall = max(float(re.search(r'--ih:([\d.]+)', r)[1]) for r in rules if re.match(rf'\.{kind}\d\{{', r))
            rules = [r.replace('--dh:auto', f'--dh:{tall:g}') if re.match(rf'\.{kind}\d\{{', r) else r for r in rules]
        css[sect] = f'/* 由 tools/build_kit.py 生成，勿手改 */\n' + '\n'.join(rules) + '\n'
    return files, css, manifest, names, errors


def parts_ts(names):
    """给组件用的清单：每套有哪些部件，以及图标、表情、插画的名字类型。"""
    # 勇士的立绘和地图由 tools/hero_art.py 另外生成，这里并进来
    extra = ROOT / 'src/assets/heroart/parts.json'
    hero = json.loads(extra.read_text()) if extra.exists() else {'parts': [], 'labels': {}}
    names['hero'] = [*names.get('hero', ()), *hero['parts']]
    zh, own = dict(hero['labels']), {}
    for tag, table in (('i-', ICONS), ('e-', EMOTES), ('a-', CLIPS), ('x-', ILLUS), ('s-', SCENES), ('t-', STICKERS), ('c-', POSTCARDS), ('b-', COVERS), ('medal-', MEDALS), ('idcard-', {'page': CARDS_PAGE}), ('banner-', BANNERS), ('photo-', PHOTOS), ('tarot-', {'page': TAROT})):
        for sect, t in table.items():
            for n, v in t.items():
                if zh.setdefault(tag + n, v[1]) != v[1] and sect in names:
                    own.setdefault(sect, {})[tag + n] = v[1]
    zh.update({f'{tag}{n}': v[1] for n, v in THROWS.items() for tag in ('w-', 'a-burst-')})
    zh.update({f'idcard-{c}': z.replace('_', ' ') for _, c, _, _, z in (x.split() for x in IDCARDS.replace('\n', '|').split('|'))})
    titles = {k: {n[2:]: v[1] for n, v in reversed(t.items()) if n.count('-') == 1} for k, t in NPCS.items()}
    titles['hero'] = {k[2:]: v for k, v in hero['labels'].items() if k.startswith('n-')}

    def union(tag):
        seen = dict.fromkeys(n[2:] for v in names.values() for n in v if n.startswith(tag + '-'))
        return ' | '.join(f"'{n}'" for n in seen)
    out = ['// 由 tools/build_kit.py 生成，勿手改。']
    out.append('/** 每套素材里有哪些部件：page 为两版页游共用。 */')
    out.append('export const partSets = {\n' + ''.join(f"  {k}: '{' '.join(v)}',\n" for k, v in names.items()) + '} as const')
    out += [f'export type {t} = {union(g)}' for t, g in (('IconName', 'i'), ('EmoteName', 'e'), ('IllusName', 'x'), ('SceneName', 's'), ('StickerName', 't'), ('PostcardName', 'c'), ('CoverName', 'b'), ('ClipName', 'a'), ('ThrowName', 'w'))]
    out.append('export type Lettering = ' + ' | '.join(f"'{n}'" for n in LETTERS))
    out.append('/** 图字按钮的字样，和这一版没有原件时顶替用的色调。 */')
    out.append('export const letters: Record<Lettering, readonly [text: string, tone: string]> = ' + json.dumps(LETTERS, ensure_ascii=False))
    out.append('export type NameCardTheme = ' + ' | '.join(f"'{x}'" for x in [*CARDS_PAGE, *(x.split()[1] for x in IDCARDS.replace('\n', '|').split('|'))]))
    out.append('export type BannerName = ' + ' | '.join(f"'{n}'" for n in dict.fromkeys(n for t in BANNERS.values() for n in t)))
    out.append('export type PhotoName = ' + ' | '.join(f"'{n}'" for t in PHOTOS.values() for n in t))
    out.append('export type TarotName = ' + ' | '.join(f"'{n}'" for n in TAROT))
    out.append('export type FallKind = ' + ' | '.join(f"'{n}'" for n in dict.fromkeys(n for t in FALLS.values() for n in t)))
    out.append('export type MedalKind = ' + ' | '.join(f"'{n}'" for n in dict.fromkeys(n for t in MEDALS.values() for n in t)))
    times = {k: {n[2:]: t for n, t in v.items()} for k, v in CLIP_TIMES.items()}
    out.append('/** 只播一遍的动画片段各要多少秒；没列出来的一直循环。 */')
    out.append('export const clipTimes: Record<string, Record<string, number>> = ' + json.dumps(times))
    out.append('/** 图字数字有哪些字形：代号 → 名字。 */')
    out.append('export const digitSets = ' + json.dumps(DIGIT_FONTS, ensure_ascii=False) + ' as const')
    out.append('export type DigitFont = ' + ' | '.join(f"'{n}'" for n in dict.fromkeys(n for t in DIGIT_FONTS.values() for n in t)))
    out.append('/** 动画片段的分组：组代号 → 组名、这一组的代号。 */')
    out.append('export const clipSets: Record<string, Record<string, readonly [name: string, clips: string]>> = ' + json.dumps({k: {g: [z, ' '.join(c)] for g, (z, c) in v.items()} for k, v in CLIP_GROUPS.items()}, ensure_ascii=False))
    moods = list(MOODS.items())
    who = dict.fromkeys(re.sub('-(' + '|'.join(m[0] for m in moods) + ')$', '', n[2:]) for t in (*NPCS.values(), {n: 0 for n in names['hero'] if n.startswith('n-')}) for n in t)
    out.append('export type NpcName = ' + ' | '.join(f"'{n}'" for n in who))
    out.append('export type NpcMood = ' + ' | '.join(f"'{m[0]}'" for m in moods))
    out.append('export const moodLabels: Record<NpcMood, string> = { ' + ', '.join(f"{m[0]}: '{m[1]}'" for m in moods) + ' }')
    out.append('export const artLabels: Record<string, string> = ' + json.dumps(zh, ensure_ascii=False))
    out.append('/** 同一个代号在某一版画的是另一样东西时，那一版自己的叫法。 */')
    out.append('export const ownLabels: Partial<Record<keyof typeof partSets, Record<string, string>>> = ' + json.dumps(own, ensure_ascii=False))
    out.append('/** 角色中文名，几个游戏各用各的叫法。 */')
    out.append('export const npcTitles: Record<"page" | "mobile" | "hero", Record<string, string>> = ' + json.dumps(titles, ensure_ascii=False))
    return '\n'.join(out) + '\n'


def tarot_ts():
    """塔罗解读：官方 divine_cards_info.xml，正位逆位各四段。"""
    text = (src.CN / 'xml/divine/divine_cards_info.xml').read_text('utf-8-sig')
    cards = {m['id']: m for m in ({k: re.sub(r'\s+', '', v) for k, v in re.findall(r'(\w+)\s*=\s*"([^"]*)"', c)} for c in re.findall(r'<Card\b([^>]*)>', text))}
    rows = {}
    for code, (ref, zh) in TAROT.items():
        no = int(ref.rsplit('.', 1)[-1])
        rows[code] = [zh, *([cards[str(n)][k] for k in ('career', 'social', 'money', 'health')] for n in (no, no + 1))]
    return ('// 由 tools/build_kit.py 生成，勿手改。每张牌：名字、正位四段、逆位四段（工作学业、人际、金钱、健康），文字取自官方占卜表。\n'
            "import type { TarotName } from './parts'\n"
            'export const tarot: Record<TarotName, readonly [name: string, upright: readonly string[], reversed: readonly string[]]> = ' + json.dumps(rows, ensure_ascii=False, indent=0) + '\n')


def provenance(manifest):
    """素材出处表。"""
    zh = dict(page='两版页游共用', boxy='页游 · 方正版', round='页游 · 圆润版', mobile='手游版', hero='摩尔勇士版')
    out = ['# 素材出处', '', f'共 {len(manifest)} 件，由 `tools/build_kit.py` 生成，勿手改。', '',
           '- 页游素材取自本机的 Flash 存档，手游素材取自本机的安装包；只读提取，原件没有改动。',
           '- 「处理」一栏是加工方式，写着「原样」的没有动过。', '']
    for k, title in zh.items():
        rows = [m for m in manifest if m['set'] == k]
        out += [f'## {title}（{len(rows)}）', '', '| 部件 | 出处 | 处理 |', '|---|---|---|']
        out += [f"| `{m['name']}` | {m['source']} | {m['how']} |" for m in rows] + ['']
    return '\n'.join(out)


def main():
    files, css, manifest, names, errors = build()
    for e in errors:
        print('  失败', e)
    if '--check' in sys.argv:
        bad = [f for f, b in files.items() if not (ASSETS / f).exists() or (ASSETS / f).read_bytes() != b]
        bad += [f'parts.{k}.css' for k, v in css.items() if (STYLES / f'parts.{k}.css').read_text() != v]
        print('产物与清单', '一致' if not bad and not errors else f'不一致：{bad[:8]}')
        sys.exit(1 if bad or errors else 0)
    if errors:
        print(f'{len(errors)} 个部件失败，产物没有改动')
        sys.exit(1)
    for sect in SPEC:  # 只清自己管的四个目录；物品图鉴、生物、音乐、音效各有各的脚本
        for old in (ASSETS / sect).rglob('*'):
            if old.is_file() and old.relative_to(ASSETS).as_posix() not in files:
                old.unlink()
    for f, b in files.items():
        p = ASSETS / f
        if not p.exists() or p.read_bytes() != b:  # 没变的不重写，开着的文档站就不会反复刷新
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(b)
    STYLES.mkdir(parents=True, exist_ok=True)
    for k, v in css.items():
        (STYLES / f'parts.{k}.css').write_text(v)
    (ROOT / 'src' / 'parts.ts').write_text(parts_ts(names))
    (ROOT / 'src' / 'tarot-data.ts').write_text(tarot_ts())
    (ROOT / 'playground' / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=0))
    (ROOT / 'docs' / 'PROVENANCE.md').write_text(provenance(manifest))
    # 已写进样式表的小图不必再随包带一份
    linked = {m for v in css.values() for m in re.findall(r'url\(\.\./assets/([^)]+)\)', v)}
    size = sum(len(b) for f, b in files.items() if f in linked)
    print(f'部件 {len(manifest)}，外链图 {len(linked)} 张 {size // 1024}KB；样式表 ' + '，'.join(f'{k} {len(v) // 1024}KB' for k, v in css.items()))


if __name__ == '__main__':
    main()
