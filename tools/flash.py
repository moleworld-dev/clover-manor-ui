"""把 Flash 动画原样转成会动的矢量：形状转成路径，时间轴转成逐帧跳变的 CSS 关键帧。

只读 SWF，不依赖 FFDec。帧率、每帧的位置和显隐都照原件，画面放多大都清楚。

  swf = Swf(路径)
  swf.names            {元件号: 链接名}
  swf.sprites          {元件号: Clip}；swf.root 是主时间轴
  svg, box = swf.movie(元件号或 None, 帧范围=None, once=False)   会动的
  svg, box = swf.still(元件号或 None, 第几帧)                    定住的一帧
  box 是 (左, 上, 宽, 高)，以元件的注册点为原点；同一角色的几个动作靠它对齐。
"""
import base64
import io
import lzma
import math
import re
import struct
import zlib
from pathlib import Path

from PIL import Image

IDENT = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
PLAIN = (1.0, 1.0, 1.0, 1.0, 0, 0, 0, 0)  # 颜色变换：四个倍率、四个加数


def mul(m, n):
    """先做 n 再做 m。"""
    a, b, c, d, e, f = m
    g, h, i, j, k, l = n
    return (a * g + c * h, b * g + d * h, a * i + c * j, b * i + d * j, a * k + c * l + e, b * k + d * l + f)


def corners(box, m):
    x0, y0, x1, y1 = box
    a, b, c, d, e, f = m
    xs = [a * x + c * y + e for x in (x0, x1) for y in (y0, y1)]
    ys = [b * x + d * y + f for x in (x0, x1) for y in (y0, y1)]
    return min(xs), min(ys), max(xs), max(ys)


def union(p, q):
    if not p or not q:
        return p or q
    return min(p[0], q[0]), min(p[1], q[1]), max(p[2], q[2]), max(p[3], q[3])


def meet(p, q):
    """两个范围的交集。"""
    if not p or not q:
        return None
    x0, y0, x1, y1 = max(p[0], q[0]), max(p[1], q[1]), min(p[2], q[2]), min(p[3], q[3])
    return (x0, y0, x1, y1) if x1 > x0 and y1 > y0 else None


def hexed(c):
    return f'#{c[0]:02x}{c[1]:02x}{c[2]:02x}'


def reach(f):
    """一个滤镜会把画面往外撑多少像素：盒式模糊做 n 遍，每遍往外走半个盒子。"""
    if f[0] == 'matrix':
        return 0
    if f[0] == 'blur':
        return max(f[1], f[2]) * max(1, f[3]) / 2
    bx, by, n = (f[2], f[3], f[-1] & 31) if f[0] in ('glow', 'shadow', 'ramp', 'rampbevel') else (f[3], f[4], f[-1] & 15)
    return max(bx, by) * max(1, n) / 2 + (f[-3] if f[0] != 'glow' else 0)


def spill(fx):
    """一串滤镜一共往外撑多少像素。"""
    return sum(reach(f) for f in fx)


def whole(boxes):
    out = None
    for b in boxes:
        out = union(out, b)
    return out


def num(v, n=2):
    s = f'{v:.{n}f}'
    if '.' in s:
        s = s.rstrip('0').rstrip('.')
    s = '0' if s in ('-0', '') else s
    return s.replace('0.', '.', 1) if s.startswith(('0.', '-0.')) else s


# ---------- 位流 ----------
class Bits:
    __slots__ = ('d', 'p')

    def __init__(self, d, i=0):
        self.d, self.p = d, i * 8

    def ub(self, n):
        if not n:
            return 0
        a, e = self.p >> 3, self.p + n
        b = (e + 7) >> 3
        self.p = e
        return (int.from_bytes(self.d[a:b], 'big') >> (b * 8 - e)) & ((1 << n) - 1)

    def sb(self, n):
        v = self.ub(n)
        return v - (1 << n) if n and v >> (n - 1) else v

    def byte(self):
        self.p = (self.p + 7) & ~7
        return self.p >> 3

    def seek(self, i):
        self.p = i * 8

    def u8(self):
        i = self.byte()
        self.p += 8
        return self.d[i]

    def u16(self):
        i = self.byte()
        self.p += 16
        return self.d[i] | self.d[i + 1] << 8

    def u32(self):
        return self.u16() | self.u16() << 16

    def s16(self):
        v = self.u16()
        return v - 65536 if v > 32767 else v

    def rect(self):
        self.byte()
        n = self.ub(5)
        x0, x1, y0, y1 = (self.sb(n) for _ in range(4))
        self.byte()
        return x0, y0, x1, y1

    def matrix(self):
        self.byte()
        sx = sy = 1.0
        r0 = r1 = 0.0
        if self.ub(1):
            n = self.ub(5)
            sx, sy = self.sb(n) / 65536, self.sb(n) / 65536
        if self.ub(1):
            n = self.ub(5)
            r0, r1 = self.sb(n) / 65536, self.sb(n) / 65536
        n = self.ub(5)
        tx, ty = self.sb(n), self.sb(n)
        self.byte()
        return sx, r0, r1, sy, tx, ty  # 平移量是二十分之一像素

    def cxform(self, alpha):
        self.byte()
        add, mult = self.ub(1), self.ub(1)
        n = self.ub(4)
        k = 4 if alpha else 3
        m = [self.sb(n) / 256 for _ in range(k)] if mult else [1.0] * k
        a = [self.sb(n) for _ in range(k)] if add else [0] * k
        self.byte()
        if k == 3:
            m.append(1.0)
            a.append(0)
        return (*m, *a)

    def rgb(self, alpha):
        r, g, b = self.u8(), self.u8(), self.u8()
        return r, g, b, (self.u8() if alpha else 255)

    def text(self):
        i = self.byte()
        e = self.d.index(b'\0', i)
        self.p = (e + 1) * 8
        return self.d[i:e].decode('utf8', 'replace')


# ---------- 形状 ----------
class Fill:
    """一种填充：solid 纯色，linear / radial 渐变，bitmap 贴图。"""
    __slots__ = ('kind', 'color', 'm', 'stops', 'focal', 'spread', 'bits', 'tile')

    def __init__(self, kind, **k):
        self.kind = kind
        for n in self.__slots__[1:]:
            setattr(self, n, k.get(n))

    def opaque(self):
        """整块都不透明。贴图不好说，当作透明。"""
        return self.kind != 'bitmap' and all(c[3] == 255 for c in ([self.color] if self.kind == 'solid' else [c for _, c in self.stops]))


def read_fill(b, v, morph=False):
    t = b.u8()
    a = v >= 3
    if morph:
        if t == 0:
            return Fill('solid', color=b.rgb(True)), Fill('solid', color=b.rgb(True))
        if t in (0x10, 0x12, 0x13):
            m, n = b.matrix(), b.matrix()
            head = b.u8()
            s, e = [], []
            for _ in range(head & 15):
                r = b.u8()
                s.append((r, b.rgb(True)))
                r = b.u8()
                e.append((r, b.rgb(True)))
            if t == 0x13:
                b.s16(), b.s16()
            kind = 'linear' if t == 0x10 else 'radial'
            return Fill(kind, m=m, stops=s, spread=head >> 6), Fill(kind, m=n, stops=e, spread=head >> 6)
        i = b.u16()
        return Fill('bitmap', bits=i, m=b.matrix(), tile=t in (0x40, 0x42)), Fill('bitmap', bits=i, m=b.matrix(), tile=t in (0x40, 0x42))
    if t == 0:
        return Fill('solid', color=b.rgb(a))
    if t in (0x10, 0x12, 0x13):
        m = b.matrix()
        head = b.u8()
        stops = [(b.u8(), b.rgb(a)) for _ in range(head & 15)]
        focal = b.s16() / 256 if t == 0x13 else 0
        return Fill('linear' if t == 0x10 else 'radial', m=m, stops=stops, focal=focal, spread=head >> 6)
    if t in (0x40, 0x41, 0x42, 0x43):
        return Fill('bitmap', bits=b.u16(), m=b.matrix(), tile=t in (0x40, 0x42))
    raise ValueError(f'没见过的填充 {t:#x}')


class Line:
    __slots__ = ('width', 'color', 'cap', 'join', 'miter', 'fill', 'rigid')

    def __init__(self, width, color, cap=0, join=0, miter=3, fill=None, rigid=False):
        self.width, self.color, self.cap, self.join, self.miter, self.fill, self.rigid = width, color, cap, join, miter, fill, rigid


def many(b, v=3):
    n = b.u8()
    return b.u16() if n == 255 and v >= 2 else n


def read_lines(b, v):
    out = []
    for _ in range(many(b, v)):
        w = b.u16()
        if v < 4:
            out.append(Line(w, b.rgb(v >= 3)))
            continue
        cap, join, has = b.ub(2), b.ub(2), b.ub(1)
        rigid = b.ub(1) | b.ub(1)
        b.ub(1), b.ub(5), b.ub(1), b.ub(2)
        miter = b.u16() / 256 if join == 2 else 3
        fill = read_fill(b, 4) if has else None
        out.append(Line(w, None if has else b.rgb(True), cap, join, miter, fill, bool(rigid)))
    return out


def read_edges(b, v, fills, lines, plain=False):
    """返回一组组 (填充表, 线型表, 边)；边是 (填充0, 填充1, 线型, 起点, 控制点或 None, 终点)。"""
    nf, nl = b.ub(4), b.ub(4)
    layers, edges = [], []
    x = y = f0 = f1 = ln = 0
    while True:
        if b.ub(1):
            if b.ub(1):
                n = b.ub(4) + 2
                if b.ub(1):
                    dx, dy = b.sb(n), b.sb(n)
                elif b.ub(1):
                    dx, dy = 0, b.sb(n)
                else:
                    dx, dy = b.sb(n), 0
                edges.append((f0, f1, ln, (x, y), None, (x + dx, y + dy)))
                x, y = x + dx, y + dy
            else:
                n = b.ub(4) + 2
                cx, cy = x + b.sb(n), y + b.sb(n)
                nx, ny = cx + b.sb(n), cy + b.sb(n)
                edges.append((f0, f1, ln, (x, y), (cx, cy), (nx, ny)))
                x, y = nx, ny
            continue
        new, sl, s1, s0, mv = b.ub(1), b.ub(1), b.ub(1), b.ub(1), b.ub(1)
        if not (new or sl or s1 or s0 or mv):
            break
        if mv:
            n = b.ub(5)
            x, y = b.sb(n), b.sb(n)
            if plain:
                edges.append(None)
        if s0:
            f0 = b.ub(nf)
        if s1:
            f1 = b.ub(nf)
        if sl:
            ln = b.ub(nl)
        if new:
            layers.append((fills, lines, edges))
            b.byte()
            fills = [read_fill(b, v) for _ in range(many(b, v))]
            lines = read_lines(b, v)
            nf, nl = b.ub(4), b.ub(4)
            edges = []
    layers.append((fills, lines, edges))
    b.byte()
    return layers


def chain(segs):
    """把零散的边首尾相接，尽量连成闭合的圈。"""
    start = {}
    for i, s in enumerate(segs):
        start.setdefault(s[0], []).append(i)
    used = [False] * len(segs)
    out = []
    for i, s in enumerate(segs):
        if used[i]:
            continue
        used[i] = True
        path = [s]
        end = s[2]
        while end != s[0]:
            nxt = next((j for j in start.get(end, ()) if not used[j]), None)
            if nxt is None:
                break
            used[nxt] = True
            path.append(segs[nxt])
            end = segs[nxt][2]
        out.append(path)
    return out


def path_d(loops, close):
    """整数坐标的相对路径：单精度里是精确的，相邻两块的边才会严丝合缝。"""
    out, px, py = [], 0, 0

    def put(c, *v):
        s = c
        for q in v:
            s += str(q) if q < 0 or s[-1].isalpha() else f' {q}'
        out.append(s)
    for loop in loops:
        (sx, sy) = loop[0][0]
        put('m', sx - px, sy - py)
        px, py = sx, sy
        for a, c, z in loop:
            if c is None:
                dx, dy = z[0] - px, z[1] - py
                if dx and dy:
                    put('l', dx, dy)
                elif dx:
                    put('h', dx)
                elif dy:
                    put('v', dy)
            else:
                put('q', c[0] - px, c[1] - py, z[0] - px, z[1] - py)
            px, py = z
        if close and (px, py) == (sx, sy):
            out.append('z')
    return ''.join(out)


CAPS = {0: 'round', 1: 'butt', 2: 'square'}
RIM = 12  # 垫边多宽（二十分之一像素）
JOINS = {0: 'round', 1: 'bevel', 2: 'miter'}


class Shape:
    """一个形状；坐标单位是二十分之一像素。"""

    def __init__(self, bounds, layers):
        self.bounds, self.layers = bounds, layers

    def parts(self):
        """[(路径, 填充 或 None, 线型 或 None, 垫边)]，按绘制顺序。
        垫边是这块颜色和后画的颜色共用的边：浏览器逐块做抗锯齿，两块之间会透出一丝底色，先沿公共边垫一条自己的颜色就没有缝了。"""
        if hasattr(self, '_parts'):
            return self._parts
        out = []
        for fills, lines, edges in self.layers:
            area, pen, rim = {}, {}, {}
            solid = [f.opaque() for f in fills]
            cover = [w.width >= 16 and not w.fill and w.color[3] == 255 for w in lines]
            for f0, f1, ln, a, c, z in edges:
                if a == z and c is None:
                    continue
                if f0 != f1:
                    if f1:
                        area.setdefault(f1, []).append((a, c, z))
                    if f0:
                        area.setdefault(f0, []).append((z, c, a))
                    if f0 and f1 and max(f0, f1) <= len(fills) and solid[f0 - 1] and solid[f1 - 1] and not (ln and cover[ln - 1]):
                        rim.setdefault(min(f0, f1), []).append((a, c, z))
                if ln:
                    pen.setdefault(ln, []).append((a, c, z))
            for k in sorted(area):
                if k <= len(fills):
                    out.append((path_d(chain(area[k]), True), fills[k - 1], None, path_d(chain(rim[k]), False) if k in rim else ''))
            for k in sorted(pen):
                if k <= len(lines):
                    out.append((path_d(chain(pen[k]), True), None, lines[k - 1], ''))
        self._parts = out
        return out

    def box(self):
        """画面范围（像素），算上线宽。"""
        x0, y0, x1, y1 = self.bounds
        return x0 / 20, y0 / 20, x1 / 20, y1 / 20


def lerp(a, b, t):
    return a + (b - a) * t


class Morph:
    """补间形状：按比例在首尾两个轮廓之间取。"""

    def __init__(self, a, b, fills, lines, ea, eb):
        self.a, self.b, self.fills, self.lines, self.ea, self.eb = a, b, fills, lines, ea, eb
        self.cache = {}

    def at(self, ratio):
        if ratio in self.cache:
            return self.cache[ratio]
        t = ratio / 65535

        def pt(p, q):
            return round(lerp(p[0], q[0], t)), round(lerp(p[1], q[1], t))

        def color(p, q):
            return tuple(round(lerp(x, y, t)) for x, y in zip(p, q))
        fills = []
        for p, q in self.fills:
            if p.kind == 'solid':
                fills.append(Fill('solid', color=color(p.color, q.color)))
            elif p.kind == 'bitmap':
                fills.append(Fill('bitmap', bits=p.bits, tile=p.tile, m=tuple(lerp(x, y, t) for x, y in zip(p.m, q.m))))
            else:
                fills.append(Fill(p.kind, m=tuple(lerp(x, y, t) for x, y in zip(p.m, q.m)), focal=0, spread=p.spread,
                                  stops=[(round(lerp(r, s, t)), color(c, d)) for (r, c), (s, d) in zip(p.stops, q.stops)]))
        lines = [Line(round(lerp(p.width, q.width, t)), color(p.color, q.color), p.cap, p.join, p.miter) for p, q in self.lines]
        edges = []
        ea, eb = [e for e in self.ea if e], [e for e in self.eb if e]
        for e, g in zip(ea, eb):
            f0, f1, ln, a, c, z = e
            _, _, _, a2, c2, z2 = g
            if c or c2:
                c = c or ((a[0] + z[0]) / 2, (a[1] + z[1]) / 2)
                c2 = c2 or ((a2[0] + z2[0]) / 2, (a2[1] + z2[1]) / 2)
                edges.append((f0, f1, ln, pt(a, a2), pt(c, c2), pt(z, z2)))
            else:
                edges.append((f0, f1, ln, pt(a, a2), None, pt(z, z2)))
        s = Shape(tuple(lerp(x, y, t) for x, y in zip(self.a, self.b)), [(fills, lines, edges)])
        self.cache[ratio] = s
        return s


# ---------- 时间轴 ----------
class Put:
    """某一帧某一层上放着什么。"""
    __slots__ = ('inst', 'char', 'm', 'cx', 'ratio', 'clip', 'filters', 'blend', 'name', 'hidden')

    def __init__(self, inst, char):
        self.inst, self.char, self.m, self.cx, self.ratio, self.clip, self.filters, self.blend, self.name, self.hidden = inst, char, IDENT, PLAIN, 0, 0, (), 0, '', False

    def copy(self):
        p = Put(self.inst, self.char)
        for k in self.__slots__:
            setattr(p, k, getattr(self, k))
        return p


class Clip:
    """影片剪辑：frames[帧][层] = Put。"""

    def __init__(self):
        self.frames, self.labels, self.stops, self.jumps = [], {}, set(), {}

    def __len__(self):
        return len(self.frames)

    def span(self, label):
        """某个标签覆盖的帧范围 (起, 止)，止不含。"""
        a = self.labels[label]
        b = min([f for f in self.labels.values() if f > a], default=len(self.frames))
        return a, b


FILTER_SKIP = {3: 27, 4: None, 5: None, 7: None}


def read_filters(b):
    out = []
    for _ in range(b.u8()):
        t = b.u8()
        if t == 0:  # 投影
            c = b.rgb(True)
            bx, by, ang, dist, st = b.u32() / 65536, b.u32() / 65536, b.u32() / 65536, b.u32() / 65536, b.u16() / 256
            fl = b.u8()
            out.append(('shadow', c, bx, by, ang, dist, st, fl))
        elif t == 1:
            bx, by = b.u32() / 65536, b.u32() / 65536
            out.append(('blur', bx, by, b.u8() >> 3))
        elif t == 2:
            c = b.rgb(True)
            bx, by, st = b.u32() / 65536, b.u32() / 65536, b.u16() / 256
            fl = b.u8()
            out.append(('glow', c, bx, by, st, fl))
        elif t == 3:  # 斜角：亮边和暗边
            lit, dark = b.rgb(True), b.rgb(True)
            bx, by, ang, dist, st = b.u32() / 65536, b.u32() / 65536, b.u32() / 65536, b.u32() / 65536, b.u16() / 256
            out.append(('bevel', lit, dark, bx, by, ang, dist, st, b.u8()))
        elif t in (4, 7):  # 渐变发光、渐变斜角
            n = b.u8()
            colors = [b.rgb(True) for _ in range(n)]
            stops = [b.u8() for _ in range(n)]
            bx, by, ang, dist, st = b.u32() / 65536, b.u32() / 65536, b.u32() / 65536, b.u32() / 65536, b.u16() / 256
            out.append(('ramp' if t == 4 else 'rampbevel', tuple(zip(stops, colors)), bx, by, ang, dist, st, b.u8()))
        elif t == 5:
            mx, my = b.u8(), b.u8()
            b.seek(b.byte() + 8 + 4 * mx * my + 5)
        elif t == 6:
            i = b.byte()
            out.append(('matrix', struct.unpack_from('<20f', b.d, i)))
            b.seek(i + 80)
        else:
            break
    return tuple(out)


class Swf:
    def __init__(self, path):
        raw = Path(path).read_bytes()
        if raw[:3] == b'CWS':
            d = zlib.decompressobj().decompress(raw[8:])
        elif raw[:3] == b'FWS':
            d = raw[8:]
        elif raw[:3] == b'ZWS':
            d = lzma.decompress(b'\x5d' + raw[13:17] + b'\xff' * 8 + raw[17:], format=lzma.FORMAT_ALONE)
        else:
            raise ValueError(f'不是 SWF：{path}')
        self.d = d
        b = Bits(d)
        x0, y0, x1, y1 = b.rect()
        self.stage = (x1 - x0) / 20, (y1 - y0) / 20
        i = b.byte()
        self.fps = d[i + 1] + d[i] / 256 or 24
        self.shapes, self.sprites, self.bits, self.names, self.grids, self.buttons, self.abc = {}, {}, {}, {}, {}, {}, []
        self.redrawn = {}  # 位图号 → 重画好的矢量内容，画到这张位图时用它代替
        self.fonts, self.texts = {}, {}
        self._tables = b''
        self._raw = {}  # 形状先记位置，用到才解
        self.root = self._clip(i + 4, len(d), True)
        for data in self.abc:
            try:
                read_abc(data, self)
            except Exception:  # noqa: BLE001 混淆过的代码读不懂就算了，只影响停帧
                pass

    # ----- 标签 -----
    def _tags(self, i, end):
        d = self.d
        while i + 2 <= end:
            h = d[i] | d[i + 1] << 8
            i += 2
            t, n = h >> 6, h & 63
            if n == 63:
                n = struct.unpack_from('<I', d, i)[0]
                i += 4
            yield t, i, n
            if t == 0:
                return
            i += n

    def _clip(self, i, end, top=False):
        d, clip, cur, serial = self.d, Clip(), {}, 0
        for t, j, n in self._tags(i, end):
            if t == 1:
                clip.frames.append(dict(cur))
            elif t in (4, 26, 70):
                b = Bits(d, j)
                clip_n = serial
                if t == 4:
                    c, depth = b.u16(), b.u16()
                    p = Put(clip_n, c)
                    p.m = b.matrix()
                    if b.byte() < j + n:
                        p.cx = b.cxform(False)
                    serial += 1
                    cur[depth] = p
                    continue
                fl = b.u8()
                fl2 = b.u8() if t == 70 else 0
                depth = b.u16()
                if fl2 & 8 or (fl2 & 16 and fl & 2):
                    b.text()
                char = b.u16() if fl & 2 else None
                old = cur.get(depth)
                if fl & 1 and old and char is None:
                    p = old.copy()
                elif fl & 1 and old:
                    p = old.copy()
                    p.inst, p.char = clip_n, char
                    serial += 1
                elif char is not None:
                    p = Put(clip_n, char)
                    serial += 1
                else:
                    continue
                if fl & 4:
                    p.m = b.matrix()
                if fl & 8:
                    p.cx = b.cxform(True)
                if fl & 16:
                    p.ratio = b.u16()
                if fl & 32:
                    p.name = b.text()
                if fl & 64:
                    p.clip = b.u16()
                if fl2 & 1:
                    p.filters = read_filters(b)
                if fl2 & 2:
                    p.blend = b.u8()
                if fl2 & 4:
                    b.u8()
                if fl2 & 32:
                    p.hidden = not b.u8()
                cur[depth] = p
            elif t == 5:
                cur.pop(d[j + 2] | d[j + 3] << 8, None)
            elif t == 28:
                cur.pop(d[j] | d[j + 1] << 8, None)
            elif t == 43:
                clip.labels[d[j:d.index(b'\0', j)].decode('utf8', 'replace')] = len(clip.frames)
            elif t == 12:  # 旧版脚本
                self._avm1(clip, j, j + n)
            elif t == 39:
                c = d[j] | d[j + 1] << 8
                self.sprites[c] = self._clip(j + 4, j + n)
            elif not top:
                continue
            elif t in (2, 22, 32, 83, 46, 84):
                self._raw[d[j] | d[j + 1] << 8] = (t, j + 2, n - 2)
            elif t in (6, 21, 35, 90, 20, 36):
                self.bits[d[j] | d[j + 1] << 8] = (t, j + 2, n - 2)
            elif t == 8:
                self._tables = d[j:j + n]
            elif t in (76, 56):
                q = j + 2
                for _ in range(d[j] | d[j + 1] << 8):
                    e = d.index(b'\0', q + 2)
                    self.names[d[q] | d[q + 1] << 8] = d[q + 2:e].decode('utf8', 'replace')
                    q = e + 1
            elif t == 78:
                self.grids[d[j] | d[j + 1] << 8] = Bits(d, j + 2).rect()
            elif t == 82:
                self.abc.append(d[d.index(b'\0', j + 4) + 1:j + n])
            elif t == 72:
                self.abc.append(d[j:j + n])
            elif t == 34:
                self.buttons[d[j] | d[j + 1] << 8] = self._button(j + 2, n - 2)
            elif t in (48, 75):
                self.fonts[d[j] | d[j + 1] << 8] = (t, j + 2, n - 2)
            elif t in (11, 33):
                self.texts[d[j] | d[j + 1] << 8] = (t, j + 2, n - 2)
        if not clip.frames:
            clip.frames.append(dict(cur))
        return clip

    def _button(self, j, n):
        """按钮：每种状态各是一张单帧剪辑。"""
        d, b = self.d, Bits(self.d, j)
        b.u8()
        b.u16()
        out = {'up': {}, 'over': {}, 'down': {}}
        serial = 0
        while True:
            fl = b.u8()
            if not fl:
                break
            p = Put(serial, b.u16())
            serial += 1
            depth = b.u16()
            p.m = b.matrix()
            p.cx = b.cxform(True)
            if fl & 16:
                p.filters = read_filters(b)
            if fl & 32:
                p.blend = b.u8()
            for bit, k in ((1, 'up'), (2, 'over'), (4, 'down')):
                if fl & bit:
                    out[k][depth] = p
        clips = {}
        for k, v in out.items():
            c = Clip()
            c.frames.append(v)
            clips[k] = c
        return clips

    def _avm1(self, clip, i, end):
        d, f = self.d, len(clip.frames)
        while i < end:
            op = d[i]
            i += 1
            if op == 0:
                break
            n = 0
            if op >= 128:
                n = d[i] | d[i + 1] << 8
                i += 2
            if op == 7:
                clip.stops.add(f)
            elif op == 0x81:
                clip.jumps[f] = d[i] | d[i + 1] << 8
            i += n

    # ----- 取图 -----
    def shape(self, c, ratio=0):
        s = self.shapes.get(c)
        if s is None:
            raw = self._raw.get(c)
            if raw is None:
                if c in self.texts:
                    s = self._text(c)
                self.shapes[c] = s or False
                return s
            t, i, _n = raw
            b = Bits(self.d, i)
            if t in (46, 84):
                s = self._morph(b, t)
            else:
                v = {2: 1, 22: 2, 32: 3, 83: 4}[t]
                bounds = b.rect()
                if v == 4:
                    b.rect()
                    b.u8()
                fills = [read_fill(b, v) for _ in range(many(b, v))]
                lines = read_lines(b, v)
                b.byte()
                s = Shape(bounds, read_edges(b, v, fills, lines))
            self.shapes[c] = s
        return s.at(ratio) if isinstance(s, Morph) else s

    def _morph(self, b, t):
        a, z = b.rect(), b.rect()
        if t == 84:
            b.rect(), b.rect()
            b.u8()
        off = b.u32()
        base = b.byte()
        fills = [read_fill(b, 3, True) for _ in range(many(b))]
        lines = []
        for _ in range(many(b)):
            w0, w1 = b.u16(), b.u16()
            cap = join = 0
            has = 0
            if t == 84:
                cap, join, has = b.ub(2), b.ub(2), b.ub(1)
                b.ub(3), b.ub(5), b.ub(1), b.ub(2)
                if join == 2:
                    b.u16()
            if has:
                p, q = read_fill(b, 3, True)
                c0, c1 = (0, 0, 0, 255), (0, 0, 0, 255)
            else:
                c0, c1 = b.rgb(True), b.rgb(True)
            lines.append((Line(w0, c0, cap, join), Line(w1, c1, cap, join)))
        b.byte()
        ea = read_edges(b, 3, [], [], True)[0][2]
        b.seek(base + off)
        eb = read_edges(b, 3, [], [], True)[0][2]
        return Morph(a, z, fills, lines, ea, eb)

    def _font(self, c):
        """字形轮廓。"""
        if c not in self.fonts:
            return None
        got = self.fonts[c]
        if isinstance(got, list):
            return got
        t, i, _n = got
        b = Bits(self.d, i)
        fl = b.u8()
        b.u8()
        b.seek(b.byte() + 1 + self.d[b.byte()])
        n = b.u16()
        base = b.byte()
        wide = fl & 8
        off = [struct.unpack_from('<I' if wide else '<H', self.d, base + k * (4 if wide else 2))[0] for k in range(n)]
        out = []
        for o in off:
            q = Bits(self.d, base + o)
            try:
                out.append(read_edges(q, 1, [Fill('solid', color=(0, 0, 0, 255))], [])[0][2])
            except Exception:  # noqa: BLE001 空字形
                out.append([])
        self.fonts[c] = [20 if t == 75 else 1, out]
        return self.fonts[c]

    def _text(self, c):
        """静态文字：把用到的字形摆好，当成一个形状。"""
        t, i, _n = self.texts[c]
        b = Bits(self.d, i)
        bounds = b.rect()
        m = b.matrix()
        gb, ab = b.u8(), b.u8()
        font = None
        color = (0, 0, 0, 255)
        x = y = size = 0
        layers = {}
        while True:
            fl = b.u8()
            if not fl:
                break
            if fl & 8:
                font = self._font(b.u16())
            if fl & 4:
                color = b.rgb(t == 33)
            if fl & 1:
                x = b.s16()
            if fl & 2:
                y = b.s16()
            if fl & 8:
                size = b.u16()
            for _ in range(b.u8()):
                g, adv = b.ub(gb), b.sb(ab)
                if font and g < len(font[1]):
                    k = size / 1024 / font[0]

                    def at(p):
                        px, py = p[0] * k + x, p[1] * k + y
                        return round(m[0] * px + m[2] * py + m[4]), round(m[1] * px + m[3] * py + m[5])
                    for f0, f1, _l, a, q, z in font[1][g]:
                        layers.setdefault(color, []).append((1 if f0 else 0, 1 if f1 else 0, 0, at(a), at(q) if q else None, at(z)))
                x += adv
        if not layers:
            return None
        return Shape(corners(bounds, m), [([Fill('solid', color=k)], [], v) for k, v in layers.items()])

    def image(self, c):
        """贴图，返回 (宽, 高, data 地址)。"""
        got = self.bits.get(c)
        if got is None or isinstance(got[2], str):
            return got
        t, i, n = got
        d = self.d
        if t in (20, 36):
            fmt, w, h = d[i], d[i + 1] | d[i + 2] << 8, d[i + 3] | d[i + 4] << 8
            i += 5
            n -= 5
            if fmt == 3:
                k = d[i] + 1
                px = zlib.decompress(d[i + 1:i + n])
                s = 4 if t == 36 else 3
                pal = [px[q * s:q * s + s] for q in range(k)]
                row = (w + 3) & ~3
                body = px[k * s:]
                if t == 36:
                    data = b''.join(b''.join(unpre(*pal[v]) if v < k else b'\0\0\0\0' for v in body[r * row:r * row + w]) for r in range(h))
                    im = Image.frombytes('RGBA', (w, h), data)
                else:
                    im = Image.frombytes('RGB', (w, h), b''.join(b''.join(pal[v] if v < k else b'\0\0\0' for v in body[r * row:r * row + w]) for r in range(h)))
            else:
                px = zlib.decompress(d[i:i + n])
                if t == 36:
                    a, r, g, bl = (Image.frombytes('L', (w, h), px[q::4]) for q in range(4))
                    im = unmultiply(Image.merge('RGBA', (r, g, bl, a)))
                elif fmt == 5:
                    im = Image.merge('RGB', [Image.frombytes('L', (w, h), px[q::4]) for q in (1, 2, 3)])
                else:
                    row = (w * 2 + 3) & ~3
                    data = bytearray()
                    for r in range(h):
                        for q in range(w):
                            v = px[r * row + q * 2] << 8 | px[r * row + q * 2 + 1]
                            data += bytes(((v >> 10 & 31) * 255 // 31, (v >> 5 & 31) * 255 // 31, (v & 31) * 255 // 31))
                    im = Image.frombytes('RGB', (w, h), bytes(data))
        else:
            alpha = None
            if t in (35, 90):
                off = struct.unpack_from('<I', d, i)[0]
                i += 6 if t == 90 else 4
                n -= 6 if t == 90 else 4
                alpha = d[i + off:i + n]
                n = off
            data = d[i:i + n]
            if t == 6 and self._tables:
                data = self._tables[:-2] + data[2:]
            data = data.replace(b'\xff\xd9\xff\xd8', b'')  # 老文件中间多一对头尾
            im = Image.open(io.BytesIO(data))
            im.load()
            if alpha:
                a = Image.frombytes('L', im.size, zlib.decompress(alpha))
                im = unmultiply(Image.merge('RGBA', (*im.convert('RGB').split(), a)))
        buf = io.BytesIO()
        w, h = im.size
        flat = im.mode == 'RGB'
        im.save(buf, 'WEBP', quality=88 if flat else 90, method=6, **({} if w * h > 4096 else {'lossless': True}))
        got = (w, h, 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode())
        self.bits[c] = got
        return got

    def clip(self, c=None):
        """元件号对应的剪辑；按钮取常态，要别的状态写成 (元件号, 'over')。"""
        if c is None:
            return self.root
        c, state = c if isinstance(c, tuple) else (c, 'up')
        return self.sprites[c] if c in self.sprites else self.buttons[c][state]

    def find(self, name):
        """按链接名找元件号。"""
        return next((k for k, v in self.names.items() if v == name), None)

    # ----- 出图 -----
    def movie(self, c=None, frames=None, once=False, pad=.5, box=None, hide=(), fps=None):
        """会动的矢量。frames=(起, 止) 只要这一段；once 播一遍停在最后一帧；hide 去掉哪些元件号。"""
        return Painter(self, hide, fps or self.fps).movie(c, frames, once, pad, box)

    def still(self, c=None, frame=0, pad=.5, box=None, hide=(), age=0):
        """定住的一帧。里层剪辑走到当时该在的位置；age 表示停在这一帧又过了多少帧。"""
        return Painter(self, hide, self.fps).still(c, frame, pad, box, age)

    def seconds(self, c=None, frames=None):
        """播一遍要多久。"""
        p = Painter(self, (), self.fps)
        clip = self.clip(c)
        n, _, back = p.limit(clip)
        a, b = frames or (back, n)
        return (b - a if b - a > 1 else p.length(clip, a)) / self.fps


class Layer:
    """角色的一层：从哪个文件的哪个元件取，每个动作对应哪几帧。

    acts = {动作名: ((起, 止), 'loop' | 'once' | 'still')}；hide 不要的元件；sync 和外层同帧的里层名字；dye 能染色的里层名字，写 True 表示整层。
    """

    def __init__(self, swf, clip, acts, hide=(), sync=(), dye=()):
        self.swf, self.clip, self.acts, self.hide, self.sync, self.dye = swf, clip, acts, hide, sync, dye


DYE = '<filter id="{0}dye" color-interpolation-filters="sRGB" x="-10%" y="-10%" width="120%" height="120%"><feColorMatrix class="dye" values="1 0 0 0 0 0 1 0 0 0 0 0 1 0 0 0 0 0 1 0"/></filter>'


def bind(layers, base=(), tag='', pad=.5, axis=None):
    """一个角色的几个动作装进一张图：形状共用一份，靠根元素的 data-a 决定露出哪一个。

    各层从下往上叠，同名动作叠在一起。每个动作的画面范围和秒数记在 data-动作名 里：「左 上 宽 高 秒数」，
    不循环的才有秒数；运行时照它改 viewBox，不用另外带数据表。data-base 是排版用的范围：base 里那几个动作合起来占多大
    （不给就取第一个动作，也可以直接给左、上、右、下），给了 axis 就以这条竖线为中心左右对称，界面翻转也绕着它。class="dye" 的滤镜由运行时填颜色。返回 (svg, {动作名: (左, 上, 宽, 高)})，base 也在里面。
    """
    tags = [tag] if len(layers) == 1 else [tag + chr(97 + i) for i in range(len(layers))]
    pens, books = [], []
    for q, t in zip(layers, tags):
        p = Painter(q.swf, q.hide, q.swf.fps, t)
        p.sync, p.dye = q.sync, () if q.dye is True else q.dye
        pens.append(p)
        books.append(p.pages(q.swf.clip(q.clip), q.acts))
    head, body, boxes = [], [], {}
    for name in dict.fromkeys(n for b in books for n in b):
        box, n, once = None, 1, False
        for b in books:
            if name in b:
                box, n, once = union(box, b[name][1]), max(n, b[name][2]), once or b[name][3]
        box = (box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad)
        boxes[name] = tuple(round(v, 1) for v in (box[0], box[1], box[2] - box[0], box[3] - box[1]))
        head.append(f' data-{name}="' + ' '.join(num(v, 1) for v in boxes[name]) + (f' {num(n / pens[0].fps)}' if once else '') + '"')
        body.append(f'<g id="{name}">' + ''.join((f'<g filter="url(#{tags[i]}dye)">' if layers[i].dye is True else '') + f'\1{i}\1{b[name][0]}\2' + ('</g>' if layers[i].dye is True else '')
                                                 for i, b in enumerate(books) if name in b) + '</g>')
    if not body:
        return None, {}
    names, text, defs = list(boxes), ''.join(body), []
    for i, (p, q) in enumerate(zip(pens, layers)):  # 各层的占位各自换回去
        parts = re.split(f'\1{i}\1([^\2]*)\2', text)
        got, d = p.settle('\3'.join(parts[1::2]))
        done = got.split('\3')
        text = ''.join(x if k % 2 == 0 else done[k // 2] for k, x in enumerate(parts))
        defs.append(d + (DYE.format(tags[i]) if q.dye else ''))
    core = tuple(base) if base and not isinstance(base[0], str) else None  # 也可以直接给范围
    for n in () if core else base or names[:1]:
        if n in boxes:
            x, y, w, h = boxes[n]
            core = union(core, (x, y, x + w, y + h))
    core = core or (0, 0, 1, 1)
    if axis is not None:
        side = max(axis - core[0], core[2] - axis)
        core = (axis - side, core[1], axis + side, core[3])
    boxes['base'] = tuple(round(v, 1) for v in (core[0], core[1], core[2] - core[0], core[3] - core[1]))
    css = 'svg>g{display:none}' + ','.join(f'svg[data-a={n}]>#{n}' for n in names) + '{display:inline}' + ''.join(r for p in pens for r in p.rules)
    x, y, w, h = boxes[names[0]]
    defs = ''.join(defs)
    svg = (f'<svg data-a="{names[0]}" data-base="{" ".join(num(v, 1) for v in boxes["base"])}"{"".join(head)} xmlns="http://www.w3.org/2000/svg" width="{num(w, 1)}" height="{num(h, 1)}" viewBox="{num(x, 1)} {num(y, 1)} {num(w, 1)} {num(h, 1)}">'
           f'<style>{css}</style>{f"<defs>{defs}</defs>" if defs else ""}{text}</svg>')
    return svg, boxes


def unpre(r, g, b, a):
    if not a:
        return b'\0\0\0\0'
    return bytes((min(255, r * 255 // a), min(255, g * 255 // a), min(255, b * 255 // a), a))


def unmultiply(im):
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a and a < 255:
                px[x, y] = (min(255, r * 255 // a), min(255, g * 255 // a), min(255, b * 255 // a), a)
    return im


# ---------- 停帧脚本 ----------
def read_abc(d, swf):
    """从字节码里找 addFrameScript 挂的函数，看哪些帧会 stop() 或跳转。"""
    i = 4

    def u30():
        nonlocal i
        v = s = 0
        while True:
            q = d[i]
            i += 1
            v |= (q & 127) << s
            s += 7
            if q < 128 or s > 28:
                return v
    ints = [0] + [u30() for _ in range(max(u30() - 1, 0))]
    for _ in range(max(u30() - 1, 0)):
        u30()
    n = u30()
    i += max(n - 1, 0) * 8
    strings = ['']
    for _ in range(max(u30() - 1, 0)):
        k = u30()
        strings.append(d[i:i + k].decode('utf8', 'replace'))
        i += k
    ns = ['']
    for _ in range(max(u30() - 1, 0)):
        i += 1
        ns.append(strings[u30()])
    for _ in range(max(u30() - 1, 0)):
        for _ in range(u30()):
            u30()
    names = [('', '')]
    for _ in range(max(u30() - 1, 0)):
        k = d[i]
        i += 1
        if k in (7, 13):
            a, b = u30(), u30()
            names.append((ns[a], strings[b]))
        elif k in (15, 16):
            names.append(('', strings[u30()]))
        elif k in (17, 18):
            names.append(('', ''))
        elif k in (9, 14):
            b = u30()
            u30()
            names.append(('', strings[b]))
        elif k in (27, 28):
            u30()
            names.append(('', ''))
        elif k == 29:
            u30()
            for _ in range(u30()):
                u30()
            names.append(('', ''))
        else:
            raise ValueError('名字表')
    for _ in range(u30()):  # 方法签名
        n = u30()
        u30()
        for _ in range(n):
            u30()
        u30()
        fl = d[i]
        i += 1
        if fl & 8:
            for _ in range(u30()):
                u30()
                i += 1
        if fl & 128:
            for _ in range(n):
                u30()
    for _ in range(u30()):
        u30()
        for _ in range(u30()):
            u30(), u30()

    def traits():
        nonlocal i
        out = {}
        for _ in range(u30()):
            name = names[u30()][1]
            k = d[i]
            i += 1
            if k & 15 in (0, 6):
                u30(), u30()
                if u30():
                    i += 1
            elif k & 15 in (4, 5):
                u30(), u30()
            else:
                u30()
                out[name] = u30()
            if k & 64:
                for _ in range(u30()):
                    u30()
        return out
    klass = []
    count = u30()
    for _ in range(count):
        name = names[u30()]
        u30()
        fl = d[i]
        i += 1
        if fl & 8:
            u30()
        for _ in range(u30()):
            u30()
        init = u30()
        klass.append((name, init, traits()))
    for _ in range(count):
        u30()
        traits()
    for _ in range(u30()):
        u30()
        traits()
    code = {}
    for _ in range(u30()):
        m = u30()
        u30(), u30(), u30(), u30()
        n = u30()
        code[m] = (i, i + n)
        i += n
        for _ in range(u30()):
            u30(), u30(), u30(), u30(), u30()
        traits()

    two = {0x43, 0x44, 0x45, 0x46, 0x4a, 0x4c, 0x4e, 0x4f, 0x41 + 0x100, 0x32}
    one = {0x04, 0x05, 0x06, 0x08, 0x2c, 0x2d, 0x2e, 0x2f, 0x31, 0x40, 0x41, 0x42, 0x49, 0x53, 0x55, 0x56, 0x58, 0x59, 0x5a, 0x5d, 0x5e, 0x5f, 0x60, 0x61, 0x62, 0x63, 0x66, 0x68,
           0x6a, 0x6c, 0x6d, 0x6e, 0x6f, 0x80, 0x86, 0x92, 0x94, 0xb2, 0xc2, 0xc3, 0xf0, 0xf1, 0xf2, 0x25}

    def ops(m):
        nonlocal i
        i, end = code[m]
        while i < end:
            op = d[i]
            i += 1
            if op == 0x24:
                v = d[i]
                i += 1
                yield op, v
            elif op == 0x1b:
                i += 3
                n = u30()
                i += 3 * (n + 1)
                yield op, None
            elif 0x0c <= op <= 0x1a:
                i += 3
                yield op, None
            elif op == 0xef:
                i += 1
                u30()
                i += 1
                u30()
                yield op, None
            elif op == 0x65:
                i += 1
                yield op, None
            elif op in two:
                a = u30()
                yield op, (a, u30())
            elif op in one:
                yield op, u30()
            else:
                yield op, None
    by_name = {}
    for c, name in swf.names.items():
        by_name.setdefault(name, []).append(c)
    for (space, name), init, methods in klass:
        full = f'{space}.{name}' if space else name
        ids = by_name.get(full, [])
        if not ids or init not in code:
            continue
        pend, table = [], {}
        for op, v in ops(init):
            if op == 0x24:
                pend.append(v)
            elif op == 0x25:
                pend.append(v)
            elif op == 0x2d:
                pend.append(ints[v])
            elif op in (0x60, 0x66) and pend and names[v][1] in methods:
                table[pend.pop()] = names[v][1]
            elif op in (0x46, 0x4f) and names[v[0]][1] == 'addFrameScript':
                break
        for f, who in table.items():
            m = methods[who]
            if m not in code:
                continue
            push = None
            for op, v in ops(m):
                if op in (0x24, 0x25):
                    push = v
                elif op == 0x2d:
                    push = ints[v]
                elif op == 0x2c:
                    push = strings[v]
                elif op in (0x46, 0x4f):
                    call = names[v[0]][1]
                    for c in ids:
                        clip = swf.root if c == 0 else swf.sprites.get(c)
                        if clip is None:
                            continue
                        if call == 'stop' and v[1] == 0:
                            clip.stops.add(f)
                        elif call in ('gotoAndPlay', 'gotoAndStop') and push is not None:
                            to = clip.labels.get(push) if isinstance(push, str) else push - 1
                            if to is not None:
                                clip.jumps[f] = to
                                if call == 'gotoAndStop':
                                    clip.stops.add(to)


# ---------- 出图 ----------
BLEND = {3: 'multiply', 4: 'screen', 5: 'lighten', 6: 'darken', 7: 'difference', 8: 'plus-lighter', 13: 'overlay', 14: 'hard-light'}
CUT = (11, 12)  # 透明度、擦除：不是叠颜色，是拿去抠底下的图


class State:
    """某一刻一个元素的样子；相等就不用写关键帧。"""
    __slots__ = ('m', 'cx', 'fx', 'blend')

    def __init__(self, p):
        self.m, self.cx, self.fx, self.blend = p.m, p.cx, p.filters, BLEND.get(p.blend, '')

    def key(self):
        return self.m, self.cx, self.fx, self.blend


class Clock:
    """时间轴：frame[t] 是剪辑走到第几帧（None 表示还没出现），gen[t] 换了就说明重新出现过一次。"""
    __slots__ = ('n', 'frame', 'gen', 'free', 'once')

    def __init__(self, n, frame, gen=None, free=True, once=False):
        self.n, self.frame, self.gen, self.free, self.once = n, frame, gen or [0] * n, free, once


class Painter:
    def __init__(self, swf, hide, fps, tag=''):
        self.swf, self.hide, self.fps, self.tag = swf, set(hide), fps, tag  # tag：几张图拼在一起时，编号前面加个字母错开
        self.defs, self.ids, self.css, self.grads, self.rules, self.filters = [], {}, {}, {}, [], {}
        self.masks = 0
        self.awake = False  # 画的是引擎叫起来的动作
        self.uses = {}
        self.stills = {}  # 整个不动的小剪辑，多处出现时共用一份
        self.looks_of = {}
        self.motion = {}
        self.freeze = False  # 只画最后一刻，不写动画
        self.sync = ()  # 这些名字的里层剪辑由代码指定帧，和外层走到同一帧
        self.dye = ()  # 这些名字的里层剪辑可以染色

    # ----- 基本图形 -----
    def paint(self, f):
        if f.kind == 'solid':
            r, g, b, a = f.color
            return f'#{r:02x}{g:02x}{b:02x}', a / 255
        if f.kind == 'bitmap':
            got = self.swf.image(f.bits)
            if not got:
                return 'none', 1
            key = ('b', f.bits, f.m)
            if key not in self.grads:
                w, h, data = got
                img = f'{self.tag}i{f.bits}'
                if img not in self.ids:
                    self.ids[img] = True
                    self.defs.append(f'<image id="{img}" width="{w}" height="{h}" href="{data}"/>')
                self.grads[key] = f'{self.tag}p{len(self.grads)}'
                self.defs.append(f'<pattern id="{self.grads[key]}" patternUnits="userSpaceOnUse" width="{w}" height="{h}" patternTransform="matrix({" ".join(num(v, 4) for v in f.m)})"><use href="#{img}"/></pattern>')
            return f'url(#{self.grads[key]})', 1
        key = (f.kind, f.m, tuple(f.stops), f.focal, f.spread)
        if key not in self.grads:
            gid = self.grads[key] = f'{self.tag}g{len(self.grads)}'
            stops = ''.join(f'<stop offset="{num(r / 255, 3)}" stop-color="#{c[0]:02x}{c[1]:02x}{c[2]:02x}"' + (f' stop-opacity="{num(c[3] / 255, 3)}"' if c[3] < 255 else '') + '/>' for r, c in f.stops)
            mat = ' '.join(num(v, 5 if k < 4 else 1) for k, v in enumerate(f.m))
            wrap = {1: ' spreadMethod="reflect"', 2: ' spreadMethod="repeat"'}.get(f.spread, '')
            if f.kind == 'linear':
                self.defs.append(f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="-16384" x2="16384" y1="0" y2="0" gradientTransform="matrix({mat})"{wrap}>{stops}</linearGradient>')
            else:
                fx = f' fx="{num(f.focal * 16384, 0)}"' if f.focal else ''
                self.defs.append(f'<radialGradient id="{gid}" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="16384"{fx} gradientTransform="matrix({mat})"{wrap}>{stops}</radialGradient>')
        return f'url(#{self.grads[key]})', 1

    def art(self, c, ratio=0, mask=False):
        """形状的内容（坐标单位二十分之一像素）。"""
        s = self.swf.shape(c, ratio)
        if not s:
            return ''
        out = []
        for d, fill, line, rim in s.parts():
            if mask:
                if fill:
                    out.append((f'<path fill="none" stroke="#fff" stroke-width="{RIM}" d="{rim}"/>' if rim else '') + f'<path fill="#fff" fill-rule="evenodd" d="{d}"/>')
                continue
            if fill and fill.kind == 'bitmap' and fill.bits in self.swf.redrawn:
                img = f'{self.tag}v{fill.bits}'
                if img not in self.ids:
                    self.ids[img] = True
                    self.defs.append(f'<g id="{img}">{self.swf.redrawn[fill.bits]().replace("@", img)}</g>')
                out.append(f'<use href="#{img}" transform="matrix({" ".join(num(v, 4) for v in fill.m)})"/>')
                continue
            if fill:
                color, alpha = self.paint(fill)
                if fill.kind == 'solid' and alpha == 0:
                    continue
                if rim:
                    out.append(f'<path fill="none" stroke="{color}" stroke-width="{RIM}" d="{rim}"/>')
                more = f' fill-opacity="{num(alpha, 3)}"' if alpha < 1 else ''
                out.append(f'<path fill="{color}"{more} fill-rule="evenodd" d="{d}"/>')
            else:
                color, alpha = self.paint(line.fill) if line.fill else self.paint(Fill('solid', color=line.color))
                if alpha == 0:
                    continue
                more = f' stroke-opacity="{num(alpha, 3)}"' if alpha < 1 else ''
                w = line.width
                thin = w <= 20 and not line.fill and w < 4
                more += f' stroke-width="{max(w, 1)}"' if not thin else ' stroke-width="1" vector-effect="non-scaling-stroke"'
                if line.cap != 1:
                    more += f' stroke-linecap="{CAPS[line.cap]}"'
                more += f' stroke-linejoin="{JOINS[line.join]}"' if line.join != 2 else f' stroke-miterlimit="{num(line.miter)}"' if line.miter != 4 else ''
                out.append(f'<path fill="none" stroke="{color}"{more} d="{d}"/>')
        return ''.join(out)

    def tint(self, cx, room=None):
        """颜色变换做成滤镜；room 是它起作用的范围，前面还有发光之类的滤镜时要放宽，不然会把光晕切成方块。"""
        key = ('cx', cx, room)
        if key not in self.filters:
            fid = self.filters[key] = f'{self.tag}f{len(self.filters)}'
            r, g, b, a, ra, ga, ba, aa = cx
            v = f'{num(r, 3)} 0 0 0 {num(ra / 255, 3)} 0 {num(g, 3)} 0 0 {num(ga / 255, 3)} 0 0 {num(b, 3)} 0 {num(ba / 255, 3)} 0 0 0 {num(max(0, a + aa / 255), 3)} 0'
            at = f'filterUnits="userSpaceOnUse" x="{room[0]}" y="{room[1]}" width="{room[2] - room[0]}" height="{room[3] - room[1]}"' if room else 'x="-20%" y="-20%" width="140%" height="140%"'
            self.defs.append(f'<filter id="{fid}" color-interpolation-filters="sRGB" {at}><feColorMatrix values="{v}"/></filter>')
        return f'url(#{self.filters[key]})'

    @staticmethod
    def room(fx, lin, area):
        """一串滤镜画得到的范围，按元件自己的坐标。"""
        if not area:
            return None
        gx, gy = (spill(fx) / max(math.hypot(*v), .02) + 1 for v in (lin[:2], lin[2:4]))
        return tuple(round(v) for v in (area[0] - gx, area[1] - gy, area[2] + gx, area[3] + gy))

    def effect(self, fx, lin=IDENT, area=None):
        """滤镜链。Flash 的滤镜按屏幕像素算，不跟着元件缩放和旋转；浏览器的在元件自己的坐标里算，所以先换算过去。
        lin 是从屏幕到这个元件的累计变换，area 是元件自己坐标里的画面范围。"""
        a, b, c, d = lin[:4]
        det = a * d - b * c
        kx, ky = (float(f'{max(math.hypot(*v), .02):.2g}') for v in ((a, b), (c, d)))
        gone, out = 0, []

        def soft(bx, by, n):  # 盒式模糊做 n 遍，换成标准差相同的高斯
            k = math.sqrt(max(1, n) / 12)
            return num(bx * k / kx, 2), num(by * k / ky, 2)

        def tail(n):  # 高斯的尾巴比盒式长，减掉盒子以外的那点
            return .5 * math.erfc(math.sqrt(3 * max(1, n) / 2))

        def shift(x, y):
            if abs(det) > 1e-6:
                x, y = (d * x - c * y) / det, (a * y - b * x) / det
            return num(x, 1), num(y, 1)

        for f in fx:
            gone += reach(f)
            if f[0] == 'matrix':
                v = ' '.join(num(x / 255 if k % 5 == 4 else x, 3) for k, x in enumerate(f[1]))
                out.append(self.filter(f'<feColorMatrix values="{v}"/>', None))
                continue
            room = None  # 滤镜只在这一块里算
            if area:
                gx, gy = gone / kx + 1, gone / ky + 1
                room = tuple(round(v) for v in (area[0] - gx, area[1] - gy, area[2] + gx, area[3] + gy))
            if f[0] == 'blur':
                sx, sy = soft(f[1], f[2], f[3])
                if max(f[1], f[2]) <= .5:
                    continue
                out.append(f'blur({sx}px)' if sx == sy else self.filter(f'<feGaussianBlur stdDeviation="{sx} {sy}"/>', room))
                continue
            if f[0] == 'bevel':
                _, lit, dark, bx, by, ang, dist, st, fl = f
                dx, dy = shift(math.cos(ang) * dist, math.sin(ang) * dist)
                sx, sy = soft(bx, by, fl & 15)
                body = (f'<feOffset in="SourceAlpha" dx="{dx}" dy="{dy}"/><feGaussianBlur stdDeviation="{sx} {sy}" result="p"/>'
                        f'<feOffset in="SourceAlpha" dx="{num(-float(dx), 1)}" dy="{num(-float(dy), 1)}"/><feGaussianBlur stdDeviation="{sx} {sy}" result="q"/>')
                for name, one, two, color in (('h', 'q', 'p', lit), ('s', 'p', 'q', dark)):  # 两边错开相减：迎光的一侧亮，背光的一侧暗
                    body += (f'<feComposite in="{one}" in2="{two}" operator="arithmetic" k2="{num(st, 2)}" k3="{num(-st, 2)}" result="{name}a"/>'
                             f'<feFlood flood-color="{hexed(color)}" flood-opacity="{num(color[3] / 255, 3)}"/><feComposite in2="{name}a" operator="in" result="{name}"/>')
                body += '<feMerge result="e"><feMergeNode in="h"/><feMergeNode in="s"/></feMerge>'
                if not fl & 16:  # 没写在上面的就只留里面
                    body += f'<feComposite in="e" in2="SourceAlpha" operator="{"in" if fl & 128 else "out"}" result="e"/>'
                out.append(self.filter(body + ('' if fl & 64 else self.stack('SourceGraphic', 'e') if fl & 144 else self.stack('e', 'SourceGraphic')), room))
                continue
            if f[0] == 'rampbevel':
                continue
            if f[0] == 'ramp':  # 渐变发光：模糊后的浓淡去渐变里查颜色
                _, stops, bx, by, ang, dist, st, fl = f
                sx, sy = soft(bx, by, fl & 15)
                dx, dy = shift(math.cos(ang) * dist, math.sin(ang) * dist)

                def pick(x):
                    lo = max((q for q in stops if q[0] <= x), default=stops[0], key=lambda q: q[0])
                    hi = min((q for q in stops if q[0] > x), default=lo, key=lambda q: q[0])
                    k = (x - lo[0]) / (hi[0] - lo[0]) if hi[0] > lo[0] else 0
                    return [(u + (v - u) * min(1, max(0, k))) / 255 for u, v in zip(lo[1], hi[1])]
                table = [pick(255 * min(1, i / 16)) for i in range(17)]
                look = ''.join(f'<feFunc{ch} type="table" tableValues="{" ".join(num(row[i], 2) for row in table)}"/>' for i, ch in enumerate('RGBA'))
                body = (f'<feOffset in="SourceAlpha" dx="{dx}" dy="{dy}"/><feGaussianBlur stdDeviation="{sx} {sy}"/>'
                        f'<feColorMatrix values="{" ".join([f"0 0 0 {num(st, 2)} {num(-st * tail(fl & 15), 3)}"] * 4)}"/><feComponentTransfer result="g">{look}</feComponentTransfer>')
                if fl & 128:
                    body += '<feComposite in="g" in2="SourceAlpha" operator="in" result="g"/>' + ('' if fl & 64 else self.stack('SourceGraphic', 'g'))
                else:
                    body += '<feComposite in="g" in2="SourceAlpha" operator="out"/>' if fl & 64 else self.stack('g', 'SourceGraphic')
                out.append(self.filter(body, room))
                continue
            if f[0] == 'glow':
                (_, color, bx, by, st, fl), ang, dist = f, 0, 0
            else:
                _, color, bx, by, ang, dist, st, fl = f
            n, inner, hollow, bare = fl & 31, fl & 128, fl & 64, f[0] == 'shadow' and not fl & 32
            sx, sy = soft(bx, by, n)
            dx, dy = shift(math.cos(ang) * dist, math.sin(ang) * dist)
            if st <= 1 and sx == sy and not (inner or hollow or bare):
                out.append(f'drop-shadow({dx}px {dy}px {sx}px rgb({color[0]} {color[1]} {color[2]}/{num(color[3] / 255 * st, 2)}))' if color[3] * st > 1 else '')
                continue
            body = '<feComponentTransfer in="SourceAlpha"><feFuncA type="linear" slope="-1" intercept="1"/></feComponentTransfer>' if inner else ''
            first = '' if inner else ' in="SourceAlpha"'
            if dx != '0' or dy != '0':
                body += f'<feOffset{first} dx="{dx}" dy="{dy}"/>'
                first = ''
            body += (f'<feGaussianBlur{first} stdDeviation="{sx} {sy}"/><feComponentTransfer result="a"><feFuncA type="linear" slope="{num(st, 2)}" intercept="{num(-st * tail(n), 3)}"/></feComponentTransfer>'
                     f'<feFlood flood-color="{hexed(color)}" flood-opacity="{num(color[3] / 255, 3)}"/><feComposite in2="a" operator="in" result="g"/>')
            if inner:
                body += '<feComposite in="g" in2="SourceAlpha" operator="in" result="g"/>' + ('' if hollow or bare else self.stack('SourceGraphic', 'g'))
            elif hollow:
                body += '<feComposite in="g" in2="SourceAlpha" operator="out"/>'
            elif not bare:
                body += self.stack('g', 'SourceGraphic')
            out.append(self.filter(body, room))
        return ' '.join(x for x in out if x)

    @staticmethod
    def stack(*names):
        return '<feMerge>' + ''.join(f'<feMergeNode in="{n}"/>' for n in names) + '</feMerge>'

    def filter(self, body, room):
        """登记一个滤镜，一样的共用；room 是它起作用的范围。"""
        key = (body, room)
        if key not in self.filters:
            fid = self.filters[key] = f'{self.tag}f{len(self.filters)}'
            at = f' filterUnits="userSpaceOnUse" x="{room[0]}" y="{room[1]}" width="{room[2] - room[0]}" height="{room[3] - room[1]}"' if room else ''
            self.defs.append(f'<filter id="{fid}" color-interpolation-filters="sRGB"{at}>{body}</filter>')
        return f'url(#{self.filters[key]})'

    def filtered(self, c):
        """这个元件里面有没有带滤镜的东西。"""
        memo = self.swf.__dict__.setdefault('_filtered', {})
        if c not in memo:
            memo[c] = False
            clip = self.swf.sprites.get(c) or (self.swf.buttons[c]['up'] if c in self.swf.buttons else None)
            memo[c] = clip is not None and any(p.filters or self.filtered(p.char) for f in clip.frames for p in f.values())
        return memo[c]

    # ----- 样式 -----
    def looks(self, s, lin=IDENT, area=None):
        """一个状态拆成几条属性。"""
        a, b, c, d, e, f = s.m
        out = {'transform': None if s.m == IDENT else f'matrix({num(a, 4)},{num(b, 4)},{num(c, 4)},{num(d, 4)},{num(e / 20)},{num(f / 20)})'}
        cx = s.cx
        plain = cx[:3] == (1.0, 1.0, 1.0) and not any(cx[4:])
        out['opacity'] = num(max(0, min(1, cx[3])), 3) if plain and cx[3] != 1 else None
        fx = ([self.effect(s.fx, lin, area)] if s.fx else []) + ([] if plain else [self.tint(cx, self.room(s.fx, lin, area) if s.fx else None)])  # 颜色变换连滤镜的结果一起染
        out['filter'] = ' '.join(x for x in fx if x) or None
        out['mix-blend-mode'] = s.blend or None
        return out

    REST = {'transform': 'none', 'opacity': '1', 'filter': 'none', 'mix-blend-mode': 'normal', 'visibility': 'visible'}

    def animate(self, rows, clock):
        """rows[t] 是每一刻的属性表或 None（不在场）。返回写在元素上的属性文字。"""
        n = clock.n
        shown = [r for r in rows if r is not None]
        if not shown or (self.freeze and rows[-1] is None):
            return None
        if self.freeze:
            rows, n = rows[-1:], 1
        fixed, moving = {}, {}
        for k in ('transform', 'opacity', 'filter', 'mix-blend-mode'):
            vals = [r[k] if r is not None else ... for r in rows]
            last = next(v for v in vals if v is not ...)
            for t in range(n):  # 不在场时沿用上一个值，少写关键帧
                if vals[t] is ...:
                    vals[t] = last
                last = vals[t]
            if all(v == vals[0] for v in vals):
                if vals[0] is not None:
                    fixed[k] = vals[0]
            else:
                moving[k] = [v or self.REST[k] for v in vals]
        if not self.freeze and any(r is None and clock.frame[t] is not None for t, r in enumerate(rows)):  # 外层不在场时跟着外层一起藏，不用再写
            moving['visibility'] = ['hidden' if r is None else 'visible' for r in rows]
        attrs, style, names = '', [], []
        if 'transform' in fixed:
            attrs += f' transform="{fixed["transform"]}"'
        if 'opacity' in fixed:
            attrs += f' opacity="{fixed["opacity"]}"'
        if 'filter' in fixed:
            style.append(f'filter:{fixed["filter"]}')
        if 'mix-blend-mode' in fixed:
            style.append(f'mix-blend-mode:{fixed["mix-blend-mode"]}')
        if moving:
            keys = {}
            for k, vals in moving.items():
                for t in range(n):
                    if t == 0 or vals[t] != vals[t - 1]:
                        keys.setdefault(t, []).append(f'{k}:{vals[t]}')
                if clock.once:
                    keys.setdefault(n, []).append(f'{k}:{vals[-1]}')
            body = ''.join(f'{num(t / n * 100, 3)}%{{{";".join(v)}}}' for t, v in sorted(keys.items()))
            sig = (body, n, clock.once)
            if sig not in self.motion:
                self.motion[sig] = f'{self.tag}k{len(self.motion)}'
                self.rules.append(f'@keyframes {self.motion[sig]}{{{body}}}')
                self.rules.append(f'.{self.motion[sig]}{{animation:{self.motion[sig]} {num(n / self.fps, 3)}s step-end {"1 both" if clock.once else "infinite"}}}')
            names.append(self.motion[sig])
        if style:  # 滤镜这类长样式收成类，几千个粒子就不用各写一遍
            look = ';'.join(style)
            if look not in self.looks_of:
                self.looks_of[look] = f'{self.tag}x{len(self.looks_of)}'
                self.rules.append(f'.{self.looks_of[look]}{{{look}}}')
            names.append(self.looks_of[look])
        return (f' class="{" ".join(names)}"' if names else '') + attrs

    # ----- 剪辑 -----
    def limit(self, clip):
        """剪辑实际显示到第几帧（不含）、走到头是停住还是循环、循环回到哪一帧。跳转那一帧不会显示：引擎先跳走再画。"""
        n = len(clip)
        for f in range(n):
            if f in clip.stops:
                return f + 1, True, 0
            to = clip.jumps.get(f)
            if to is not None and to <= f:
                return (f + 1, True, 0) if to == f else (f, False, to)
        return n, False, 0

    def woken(self, clip):
        """停在开头、等引擎叫起来的循环（走路、跑步）：叫起来以后在后面哪一段里转圈。"""
        if not self.awake or not clip.stops & {0, 1}:
            return None
        return next(((to, f) for f, to in sorted(clip.jumps.items()) if 0 < to < f), None)

    def tracks(self, clip, clock):
        """把同一层上同一个元件的多次出现合成一条轨道。"""
        seen = {}
        for t in range(clock.n):
            f = clock.frame[t]
            if f is None:
                continue
            for depth, p in clip.frames[f].items():
                if p.char in self.hide or p.hidden:
                    continue
                k = (depth, p.char, p.clip, p.ratio if isinstance(self.swf.shapes.get(p.char), Morph) or self._is_morph(p.char) else 0)
                seen.setdefault(k, [None] * clock.n)[t] = p
        return sorted(seen.items(), key=lambda q: (q[0][0], next(t for t, p in enumerate(q[1]) if p)))

    def _is_morph(self, c):
        r = self.swf._raw.get(c)
        return bool(r) and r[0] in (46, 84)

    def child_clock(self, clip, puts, clock):
        """里层剪辑的时间轴。一直在场的自己循环；中途出现的跟着外层走，每次出现都从头播。"""
        n, stay, back = self.limit(clip)
        up = self.woken(clip)
        if up:
            (back, n), stay = up, False
        name = next((p.name for p in puts if p), '')
        if name and name in self.sync:
            f = [None if p is None else min(clock.frame[t], len(clip) - 1) for t, p in enumerate(puts)]
            return Clock(clock.n, f, clock.gen, clock.free, clock.once)
        steady = all(puts) and len({p.inst for p in puts}) == 1
        if steady and clock.free and not clock.once:
            return Clock(n, list(range(n)), once=n > 1) if stay else Clock(n - back, list(range(back, n)))  # 一直在场的早就转进循环那一段了，开场不再重来
        frame, gen, age, g, last = [None] * clock.n, [0] * clock.n, 0, 0, None
        for t, p in enumerate(puts):
            who = (clock.gen[t], p.inst) if p else None
            if who is None:
                last = None
                continue
            if who == last:
                age += 1
            else:
                age, g = 0, g + 1
            last = who
            frame[t] = min(age, n - 1) if stay else back + age % (n - back) if up else age if age < n else back + (age - n) % (n - back)
            gen[t] = g
        return Clock(clock.n, frame, gen, free=False, once=clock.once)

    def is_still(self, c):
        """这个剪辑连同里面的全都只有一帧。"""
        memo = self.swf.__dict__.setdefault('_still', {})
        if c not in memo:
            memo[c] = True
            clip = self.swf.sprites.get(c)
            memo[c] = clip is None or (len(clip) == 1 and all(self.is_still(p.char) and not (self.dye and p.name in self.dye) and p.name not in self.sync for p in clip.frames[0].values()))
        return memo[c]

    def leaf(self, c, ratio, mask):
        """形状元素：用一次就直接写出来，用多次放进公用定义。"""
        key = (c, ratio, mask)
        if key not in self.uses:
            self.uses[key] = [0, self.art(c, ratio, mask)]
        self.uses[key][0] += 1
        return f'\0{c}.{ratio}.{int(mask)}\0' if self.uses[key][1] else ''

    def group(self, clip, clock, mask=False, lin=IDENT, layered=False):
        """画出剪辑的全部内容，返回 (内容, 每一刻的画面范围)。layered：这个剪辑自己的混合模式是图层。"""
        out, boxes = [], [None] * clock.n
        masks = []  # 还在生效的遮罩：(管到第几层, 每一刻遮罩的范围)
        tracks = self.tracks(clip, clock)
        i = 0
        while i < len(tracks):
            (depth, c, clipto, ratio), puts = tracks[i]
            i += 1
            while masks and depth > masks[-1][0]:
                out.append('</g>')
                masks.pop()
            cut = next((p.blend for p in puts if p), 0)
            if cut in CUT and (not layered or masks):  # 上一层不是图层时这两种混合不起作用，东西也不显示；作者常拿它藏触发区
                continue
            body, own = self.track(c, ratio, puts, clock, mask or bool(clipto), lin)
            if cut in CUT:  # 用它的不透明度去抠同一图层里先画的东西
                if body and out:
                    if cut == 11:
                        boxes = [meet(a, b) if p else a for a, b, p in zip(boxes, own, puts)]
                        gone = [None if p or clock.frame[t] is None else {k: None for k in self.REST} for t, p in enumerate(puts)]
                        rest = f'<rect{self.animate(gone, clock)} x="-4000" y="-4000" width="8000" height="8000" fill="#fff"/>' if any(gone) else ''
                    else:
                        rest = '<rect x="-4000" y="-4000" width="8000" height="8000" fill="#fff"/>'
                    ink = f'{self.tag}k{cut}'
                    if ink not in self.ids:
                        self.ids[ink] = True
                        v = '0 0 0 0 1 ' if cut == 11 else '0 0 0 0 0 '
                        self.defs.append(f'<filter id="{ink}"><feColorMatrix values="{v * 3}0 0 0 1 0"/></filter>')
                    mid = f'{self.tag}m{self.masks}'
                    self.masks += 1
                    self.defs.append(f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="-4000" y="-4000" width="8000" height="8000">{rest}<g filter="url(#{ink})">{body}</g></mask>')
                    out = [f'<g mask="url(#{mid})">{"".join(out)}</g>']
                continue
            if clipto:  # 同一层先后换过几个遮罩的，并成一个
                on = [p is not None for p in puts]
                while i < len(tracks) and tracks[i][0][0] == depth and tracks[i][0][2]:
                    (_, c2, to2, r2), puts2 = tracks[i]
                    i += 1
                    clipto = max(clipto, to2)
                    more, own2 = self.track(c2, r2, puts2, clock, True, lin)
                    body += more
                    own = [union(a, b) for a, b in zip(own, own2)]
                    on = [a or b is not None for a, b in zip(on, puts2)]
                if not all(v or clock.frame[t] is None for t, v in enumerate(on)):  # 遮罩撤走以后，里面的东西就全露出来
                    attrs = self.animate([None if v or clock.frame[t] is None else {k: None for k in self.REST} for t, v in enumerate(on)], clock)
                    body += f'<rect{attrs} x="-4000" y="-4000" width="8000" height="8000" fill="#fff"/>'
                    own = [b if v else (-4000, -4000, 4000, 4000) for b, v in zip(own, on)]
                mid = f'{self.tag}m{self.masks}'
                self.masks += 1
                self.defs.append(f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="-4000" y="-4000" width="8000" height="8000">{body}</mask>')
                out.append(f'<g mask="url(#{mid})">')
                masks.append((clipto, own))
                continue
            if not body:
                continue
            for _, lid in masks:
                own = [meet(a, b) for a, b in zip(own, lid)]
            boxes = [union(a, b) for a, b in zip(boxes, own)]
            out.append(body)
        out += ['</g>'] * len(masks)
        return ''.join(out), boxes

    def track(self, c, ratio, puts, clock, mask, lin=IDENT):
        """一条轨道：里层内容加上逐帧的位置、透明度和显隐。lin 是外面几层的累计缩放旋转。"""
        inside = IDENT
        if any(p and p.filters for p in puts) or self.filtered(c):  # 滤镜按最大那一刻的大小换算，一条轨道只用一套
            big = max((p.m for p in puts if p), key=lambda m: abs(m[0] * m[3] - m[1] * m[2]))
            inside = mul((*lin[:4], 0, 0), (*big[:4], 0, 0))
        inner, ib = self.body(c, ratio, puts, clock, mask, inside)
        none = [None] * clock.n
        if not inner:
            return '', none
        rows, boxes, last = [], [], None
        area = whole(ib) if isinstance(ib, list) else ib
        outer = max(math.hypot(*lin[:2]), .02), max(math.hypot(*lin[2:4]), .02)
        for t, p in enumerate(puts):
            if p is None:
                rows.append(None)
                boxes.append(None)
                continue
            k = (p.m, p.cx, p.filters, p.blend)
            if last is None or last[0] != k:
                last = (k, self.looks(State(p), inside, area), (*p.m[:4], p.m[4] / 20, p.m[5] / 20), p.cx[3] > 0 or p.cx[7] > 0)
            rows.append(last[1])
            b = ib[t] if isinstance(ib, list) else ib
            b = corners(b, last[2]) if b and last[3] else None
            if b and p.filters:
                g = spill(p.filters)
                b = (b[0] - g / outer[0], b[1] - g / outer[1], b[2] + g / outer[0], b[3] + g / outer[1])
            boxes.append(b)
        if self.dye and next((p.name for p in puts if p), '') in self.dye:
            inner = f'<g filter="url(#{self.tag}dye)">{inner}</g>'
        attrs = self.animate(rows, clock)
        if attrs is None:
            return '', none
        return (f'<g{attrs}>{inner}</g>' if attrs else inner), boxes

    def body(self, c, ratio, puts, clock, mask, lin=IDENT):
        s = self.swf
        clip = s.sprites.get(c) or (s.buttons[c]['up'] if c in s.buttons else None)
        if clip is not None:
            layered = any(p and p.blend == 2 for p in puts)
            own = self.child_clock(clip, puts, clock)
            if len(clip) == 1 and self.is_still(c) and not self.freeze:
                key = (c, mask, tuple(float(f'{v:.2g}') for v in lin[:4]) if self.filtered(c) else None, layered)
                if key not in self.stills:
                    inner, boxes = self.group(clip, Clock(1, [0]), mask, lin, layered)
                    self.stills[key] = [0, inner, whole(boxes)]
                got = self.stills[key]
                got[0] += 1
                return (f'\4{list(self.stills).index(key)}\4' if got[1] else ''), got[2]
            inner, boxes = self.group(clip, own, mask, lin, layered)
            if own.free or own.n != clock.n:
                return inner, whole(boxes)
            return inner, boxes
        got = self.leaf(c, ratio, mask)
        if not got:
            return '', None
        return got, s.shape(c, ratio).box()

    def finish(self, body, box, pad, fixed):
        """拼成完整的 SVG。"""
        box = fixed or box or (0, 0, 1, 1)
        if not fixed:
            box = (box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad)
            box = tuple(round(v, 1) for v in box)
        body, defs = self.settle(body)
        w, h = box[2] - box[0], box[3] - box[1]
        css = f'<style>{"".join(self.rules)}</style>' if self.rules else ''
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{num(w, 1)}" height="{num(h, 1)}" viewBox="{num(box[0], 1)} {num(box[1], 1)} {num(w, 1)} {num(h, 1)}">'
               f'{css}{f"<defs>{defs}</defs>" if defs else ""}{body}</svg>')
        return svg, (box[0], box[1], w, h)

    def settle(self, body):
        """把占位换成真正的形状：只用一次的直接写在原处，用多次的放进公用定义。返回 (内容, 定义)。"""
        shared, stills = [], list(self.stills.values())
        ring = re.compile('\4(\\d+)\4')
        rich = [n > 1 for n, _art, _ in stills]
        seen = set()

        def link(m):
            k = int(m[1])
            if not rich[k]:
                return ring.sub(link, stills[k][1])
            if k not in seen:
                seen.add(k)
                shared.append(f'<g id="{self.tag}c{k}">{ring.sub(link, stills[k][1])}</g>')
            return f'<use href="#{self.tag}c{k}"/>'
        body = ring.sub(link, body)
        self.defs = [ring.sub(link, x) for x in self.defs] + shared
        shared = []

        def fill(m):
            c, ratio, mask = m[1].split('.')
            key = (int(c), int(ratio), mask == '1')
            count, art = self.uses[key]
            name = f'{self.tag}s{c}' + (f'r{ratio}' if ratio != '0' else '') + ('m' if mask == '1' else '')
            if count == 1:
                return f'<g transform="scale(.05)">{art}</g>'
            if name not in self.ids:
                self.ids[name] = True
                shared.append(f'<g id="{name}" transform="scale(.05)">{art}</g>')
            return f'<use href="#{name}"/>'
        rx = re.compile('\0([^\0]*)\0')
        body = rx.sub(fill, body)
        defs = ''.join([rx.sub(fill, x) for x in self.defs] + shared)
        # 只裹着一个形状的组并成一层
        return re.sub(r'<g transform="matrix\(([^)]*)\)"><g transform="scale\(\.05\)">((?:<path [^>]*/>)*)</g></g>', self._fold, body), defs

    @staticmethod
    def _fold(m):
        v = [float(x) for x in re.split('[ ,]+', m[1])]
        return f'<g transform="matrix({" ".join(num(x * .05, 6) for x in v[:4])} {num(v[4])} {num(v[5])})">{m[2]}</g>'

    def movie(self, c, frames, once, pad, box):
        clip = self.swf.clip(c)
        n, stay, back = self.limit(clip)
        a, b = frames or (back, n)
        once = once or (stay and not frames and n > 1)
        seq = list(range(a, b))
        if once and len(seq) == 1:  # 外层只有一帧，等里层播完
            seq *= self.length(clip, a)
        clock = Clock(len(seq), seq, once=once)
        self.seconds = len(seq) / self.fps
        body, got = self.group(clip, clock)
        return self.finish(body, whole(got), pad, box)

    def pages(self, clip, acts):
        """逐个动作画出来：{动作名: (内容, 画面范围, 帧数, 只播一遍吗)}。"""
        out = {}
        for name, (span, mode) in acts.items():
            seq = list(range(*span))
            self.freeze = mode == 'still'
            self.awake = mode == 'loop'
            if mode == 'once' and len(seq) == 1:
                seq *= self.length(clip, span[0])
            art, got = self.group(clip, Clock(len(seq), seq, once=mode == 'once', free=not self.freeze))
            self.freeze = False
            if art and whole(got):
                out[name] = (art, whole(got), len(seq), mode == 'once')
        return out

    def length(self, clip, frame):
        """停在这一帧时，里面最长的一段要播多少帧。"""
        out = 1
        for p in clip.frames[frame].values():
            q = self.swf.sprites.get(p.char)
            if q:
                n, _, back = self.limit(q)
                back, n = self.woken(q) or (back, n)
                out = max(out, n - back if n - back > 1 else self.length(q, 0))
        return out

    def still(self, c, frame, pad, box, age):
        clip = self.swf.clip(c)
        # 从头走到这一刻，里层的剪辑才会停在该停的位置
        seq = [frame] * (age + 1) if age else list(range(frame + 1))
        self.freeze = True
        body, got = self.group(clip, Clock(len(seq), seq, free=False))
        return self.finish(body, got[-1], pad, box)
