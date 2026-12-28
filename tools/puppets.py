"""手游角色立绘：安装包里存的是拆开的零件、骨骼和动作，这里照原样拼回全身。

每位产出一张全身（待机第一帧）和若干张表情补丁。补丁只含和全身图不同的像素，叠在上面就是那个表情，
所以切换表情时只多取几千字节。结果放在 .cache/kit/puppet/<立绘名>/，删掉后重跑会重建。

用法：python3 tools/puppets.py            拼还没拼过的
      python3 tools/puppets.py puti rk   只拼这几位（会覆盖）
需要 Pillow、UnityPy、numpy。
"""
import json
import lzma
import math
import re
import struct
import sys
import zipfile
import zlib
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from kit_sources import APK, CACHE  # noqa: E402

OUT = CACHE / 'puppet'
RAW = CACHE / 'apk-raw'
SIZE = 520  # 成品长边
# 动作名里的情绪 → 表情代号；排在前面的优先
FEEL = (('kaixin', 'happy'), ('daxiao', 'laugh'), ('jidong', 'excited'), ('nanguo', 'sad'), ('shengqi', 'angry'), ('xionghen', 'furious'), ('yansu', 'serious'),
        ('yihuo', 'ask'), ('yiwen', 'ask'), ('jingxia', 'wow'), ('jingya', 'wow'), ('zhengjing', 'wow'), ('haixiu', 'shy'), ('deyi', 'proud'), ('xieedeyi', 'proud'), ('fankun', 'sleepy'),
        ('xinxu', 'guilty'), ('qidao', 'pray'), ('xiexiao', 'evil'), ('xiee', 'evil'), ('teshu', 'alt'))
WORDS = {'idle', 'talk', *(w for w, _ in FEEL)}
_zip = None


# ---------- 资源包 ----------
def _entries():
    global _zip
    if _zip is None:
        z = zipfile.ZipFile(APK)
        _zip = z, {i.filename.split('/')[-1]: i for i in z.infolist()}
    return _zip


def bundle(name):
    """取出一个资源包（剥掉淘米加的 16 字节前缀），返回缓存路径。"""
    p = RAW / name
    if not p.exists():
        z, names = _entries()
        blob = z.read(names[name])
        RAW.mkdir(parents=True, exist_ok=True)
        p.write_bytes(blob[blob.find(b'UnityFS'):])
    return str(p)


def _inner_names(b):
    """只读包头，列出包里文件的内部名（CAB-…）。"""
    import lz4.block

    start = b.find(b'UnityFS')
    p = start + 8
    version = struct.unpack('>I', b[p:p + 4])[0]
    p = b.index(b'\0', b.index(b'\0', p + 4) + 1) + 1
    _, packed, size, flags = struct.unpack('>QIII', b[p:p + 20])
    p += 20
    if version >= 7:
        p = start + (p - start + 15) // 16 * 16
    d = b[-packed:] if flags & 0x80 else b[p:p + packed]
    if flags & 0x3f in (2, 3):
        d = lz4.block.decompress(d, uncompressed_size=size)
    elif flags & 0x3f == 1:
        lc = d[0]
        d = lzma.LZMADecompressor(lzma.FORMAT_RAW, filters=[{'id': lzma.FILTER_LZMA1, 'dict_size': struct.unpack('<I', d[1:5])[0], 'lc': lc % 9, 'lp': lc // 9 % 5, 'pb': lc // 45}]).decompress(d[5:], size)
    q = 20 + struct.unpack('>I', d[16:20])[0] * 10
    count, q, out = struct.unpack('>I', d[q:q + 4])[0], q + 4, []
    for _ in range(count):
        e = d.index(b'\0', q + 20)
        out.append(d[q + 20:e].decode())
        q = e + 1
    return out


def cab_index():
    p = CACHE / 'cab.json'
    if not p.exists():
        z, names = _entries()
        out = {}
        for n, i in names.items():
            if n.endswith('.ab') and re.search(r'\$2d\$|npc_2d|\$common|\$animation\$', n):
                with z.open(i) as f:
                    head = f.read(1 << 16)
                try:
                    inner = _inner_names(head)
                except Exception:
                    inner = _inner_names(z.read(i))
                out.update({c.split('/')[-1].lower(): n for c in inner})
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(out))
    return json.loads(p.read_text())


# ---------- 动画 ----------
def _crc(s):
    return zlib.crc32(s.encode()) if s else 0


ACTIVE, SPRITE, SHOWN = _crc('m_IsActive'), _crc('m_Sprite'), _crc('m_Enabled')
TINT = {_crc('m_Color.' + c): i for i, c in enumerate('rgba')}


def sample(clip, t):
    """动画在某一刻的取值：{路径哈希: [(类型, 属性, 值)]}。"""
    data, bind = clip.m_MuscleClip.m_Clip.data, clip.m_ClipBindingConstant
    vals, keys, p = {}, {}, 0
    raw = struct.pack(f'<{len(data.m_StreamedClip.data)}I', *data.m_StreamedClip.data)
    while p + 8 <= len(raw):
        at, n = struct.unpack('<fI', raw[p:p + 8])
        p += 8
        if at > t + 1e-5 and keys:
            break
        for _ in range(n):
            i, *poly = struct.unpack('<iffff', raw[p:p + 20])
            p += 20
            keys[i] = (at, *poly)
    for i, (at, a, b, c, d) in keys.items():
        x = t - at if abs(at) < 1e6 else 0
        vals[i] = ((a * x + b) * x + c) * x + d
    base, dense = data.m_StreamedClip.curveCount, data.m_DenseClip
    if dense.m_CurveCount and dense.m_FrameCount:
        x = min(max((t - dense.m_BeginTime) * dense.m_SampleRate, 0), dense.m_FrameCount - 1)
        lo = int(x)
        hi = min(lo + 1, dense.m_FrameCount - 1)
        for i in range(dense.m_CurveCount):
            a, b = dense.m_SampleArray[lo * dense.m_CurveCount + i], dense.m_SampleArray[hi * dense.m_CurveCount + i]
            vals[base + i] = a + (b - a) * (x - lo)
    base += dense.m_CurveCount
    for i, v in enumerate(data.m_ConstantClip.data if getattr(data, 'm_ConstantClip', None) else ()):
        vals[base + i] = v
    out, i = defaultdict(list), 0
    for g in bind.genericBindings:
        width = {1: 3, 2: 4, 3: 3, 4: 3}.get(g.attribute, 1) if g.typeID == 4 else 1
        v = [vals.get(i + j, 0.0) for j in range(width)]
        i += width
        if g.isPPtrCurve:
            v = bind.pptrCurveMapping[int(v[0])] if int(v[0]) < len(bind.pptrCurveMapping) else None
        out[g.path].append((g.typeID, g.attribute, v))
    return out


def _matrix(pos, rot, scale):
    x, y, z, w = rot
    m = np.eye(4)
    m[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                          [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(scale)
    m[:3, 3] = pos
    return m


def _euler(deg):
    (cx, sx), (cy, sy), (cz, sz) = ((math.cos(math.radians(v) / 2), math.sin(math.radians(v) / 2)) for v in deg)
    return [sx * cy * cz + cx * sy * sz, cx * sy * cz - sx * cy * sz, cx * cy * sz - sx * sy * cz, cx * cy * cz + sx * sy * sz]


# ---------- 画三角形 ----------
def _paint(dst, xy, uv, faces, tex):
    high, wide = dst.shape[:2]
    th, tw = tex.shape[:2]
    for ia, ib, ic in faces:
        a, b, c = xy[ia], xy[ib], xy[ic]
        area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        x0, x1 = max(0, math.floor(min(a[0], b[0], c[0]) - .5)), min(wide, math.ceil(max(a[0], b[0], c[0]) + .5))
        y0, y1 = max(0, math.floor(min(a[1], b[1], c[1]) - .5)), min(high, math.ceil(max(a[1], b[1], c[1]) + .5))
        if abs(area) < 1e-6 or x1 <= x0 or y1 <= y0:
            continue
        x, y = np.arange(x0, x1) + .5, (np.arange(y0, y1) + .5)[:, None]
        q = ((x - a[0]) * (c[1] - a[1]) - (y - a[1]) * (c[0] - a[0])) / area
        r = ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / area
        p = 1 - q - r
        on = (p >= -1e-9) & (q >= -1e-9) & (r >= -1e-9)
        if not on.any():
            continue
        u, v = ((p * uv[ia, k] + q * uv[ib, k] + r * uv[ic, k])[on] - .5 for k in (0, 1))
        ui, vi = np.floor(u).astype(int), np.floor(v).astype(int)
        fu, fv = (u - ui)[:, None], (v - vi)[:, None]
        u0, u1, v0, v1 = ui.clip(0, tw - 1), (ui + 1).clip(0, tw - 1), vi.clip(0, th - 1), (vi + 1).clip(0, th - 1)
        s = (tex[v0, u0] * (1 - fu) + tex[v0, u1] * fu) * (1 - fv) + (tex[v1, u0] * (1 - fu) + tex[v1, u1] * fu) * fv
        part = dst[y0:y1, x0:x1]
        part[on] = part[on] * (1 - s[:, 3:4]) + s


class Puppet:
    def __init__(self, prefab):
        import UnityPy
        from UnityPy.helpers.MeshHelper import MeshHandler

        self.mesh_handler, cab = MeshHandler, cab_index()
        top = bundle(f'assets$res$prefabs$mole$npc_2d${prefab}$prefab.ab')
        first = UnityPy.load(top)

        def needs(env):
            for f in env.files.values():
                for inner in getattr(f, 'files', {}).values():
                    for e in getattr(inner, 'externals', None) or []:
                        m = re.search(r'CAB-[0-9a-f]+', e.path, re.I)
                        if m:
                            yield m[0].lower()
        files, seen, todo = [top], set(), list(needs(first))
        for depth in range(3):
            more = []
            for c in todo:
                if c not in seen and c in cab:
                    files.append(bundle(cab[c]))
                    more += needs(UnityPy.load(files[-1])) if depth < 2 else []
                seen.add(c)
            todo = more
        self.env = UnityPy.load(*files)
        own = {n.lower() for n in next(iter(first.files.values())).files}
        objs = {o.path_id: o for o in self.env.objects if o.assets_file.name.lower() in own}
        self.nodes, self.cache = {}, {}

        def walk(tid, parent, rigs):
            t = objs[tid].read()
            g, q = t.m_GameObject.read(), t.m_LocalRotation
            n = dict(name=g.m_Name, active=bool(g.m_IsActive), parent=parent, order=len(self.nodes), rend=None, skin=None, clips=None,
                     pos=[t.m_LocalPosition.x, t.m_LocalPosition.y, t.m_LocalPosition.z], rot=[q.x, q.y, q.z, q.w], scale=[t.m_LocalScale.x, t.m_LocalScale.y, t.m_LocalScale.z])
            rigs = [(r, f'{path}/{g.m_Name}' if path else g.m_Name) for r, path in rigs]
            for c in g.m_Component:
                o = objs.get((c.component if hasattr(c, 'component') else c[1]).path_id)
                kind = o.type.name if o else ''
                if kind == 'SpriteRenderer':
                    n['rend'] = o.read()
                elif kind == 'MonoBehaviour':
                    n['skin'] = o
                elif kind == 'Animator':
                    rigs.append((tid, ''))
                    try:
                        n['clips'] = [q.read() for q in o.read().m_Controller.read().m_AnimationClips if q.m_PathID]
                    except Exception:
                        n['clips'] = []
            n['rigs'] = rigs
            self.nodes[tid] = n
            for child in t.m_Children:
                walk(child.path_id, tid, rigs)
        for o in objs.values():
            if o.type.name in ('Transform', 'RectTransform') and not o.read().m_Father:
                walk(o.path_id, None, [])
                break
        self.face = [k for k, n in self.nodes.items() if n['clips'] is not None and n['name'].lower() == 'exp']
        self.body = [k for k, n in self.nodes.items() if n['clips'] is not None and k not in self.face]

    # 动作
    @staticmethod
    def _key(clip):
        """动作名去掉角色名、颜色名和表情层标记，从第一个认识的词开始；返回 (情绪, 情绪加 idle/talk)。只有角色名的就是待机。"""
        words = clip.m_Name.lower().split('_')
        at = next((i for i, w in enumerate(words) if w in WORDS), None)
        n = '_'.join(words[at:]) if at is not None else '' if len(words) == 1 else words[-1]
        return re.sub(r'_(idle|talk)$', '', re.sub(r'_0?\d$', '', n)), n

    def idle(self, rig):
        clips = self.nodes[rig]['clips']
        plain = [c for c in clips if self._key(c)[0] in ('idle', '') or self._key(c)[1] in ('idle', 'idle_01')]
        return min(plain, key=lambda c: len(c.m_Name)) if plain else None

    def moods(self):
        """这位有哪些表情：{代号: 表情层动作}。"""
        out = {}
        for rig in self.face:
            clips = sorted(self.nodes[rig]['clips'], key=lambda c: ('talk' in c.m_Name.lower(), len(c.m_Name)))
            for word, mood in FEEL:
                hit = next((c for c in clips if self._key(c)[0] == word), None)
                if hit is not None:
                    out.setdefault(mood, (rig, hit))
        return out

    # 画面
    def _sprite(self, sp):
        k = sp.object_reader.assets_file.name, sp.object_reader.path_id
        if k not in self.cache:
            self.cache[k] = sp.image.convert('RGBA')
        return self.cache[k]

    def _mesh(self, node):
        """带骨骼的身体：顶点、贴图坐标、三角形、骨骼权重、绑定矩阵、贴图、骨骼节点。"""
        sp = node['rend'].m_Sprite.read()
        k = 'mesh', sp.object_reader.path_id
        if k not in self.cache:
            rd = sp.m_RD
            h = self.mesh_handler(rd, sp.object_reader.version)
            h.process()
            n = rd.m_VertexData.m_VertexCount
            v, uv = np.array(h.m_Vertices, float).reshape(n, -1)[:, :3], np.array(h.m_UV0, float).reshape(n, -1)[:, :2]
            tex, to = rd.texture.read().image.convert('RGBA'), rd.uvTransform
            if abs(uv).max() < 1e-6:  # 贴图坐标没存，按精灵的换算式算
                uv = np.c_[(v[:, 0] * to.x + to.y) / tex.width, (v[:, 1] * to.z + to.w) / tex.height]
            ib = np.frombuffer(bytes(rd.m_IndexBuffer), '<u2')
            faces = np.concatenate([ib[m.firstByte // 2:m.firstByte // 2 + m.indexCount] for m in rd.m_SubMeshes]).reshape(-1, 3)
            bind = np.array([[[getattr(b, f'e{i}{j}') for j in range(4)] for i in range(4)] for b in rd.m_Bindpose], float)
            raw, i = node['skin'].get_raw_data(), 28
            i += 4 + (struct.unpack('<i', raw[i:i + 4])[0] + 3) // 4 * 4 + 12
            count, i = struct.unpack('<i', raw[i:i + 4])[0], i + 4
            bones = [struct.unpack('<iq', raw[i + 12 * j:i + 12 * j + 12])[1] for j in range(count)]
            self.cache[k] = (v, uv * [tex.width, -tex.height] + [0, tex.height], faces, np.array(h.m_BoneWeights, float).reshape(n, 4), np.array(h.m_BoneIndices, int).reshape(n, 4), bind, tex, bones)
        return self.cache[k]

    def layers(self, plays):
        """套上若干动作后，从下到上每一层的顶点、贴图和颜色。plays = [(动画根, 动作, 时刻)]。"""
        nodes = {k: dict(n) for k, n in self.nodes.items()}
        for rig, clip, t in plays:
            now = sample(clip, t)
            for n in nodes.values():
                for r, path in n['rigs']:
                    for kind, attr, v in now.get(_crc(path), ()) if r == rig else ():
                        if kind == 4:
                            n[{1: 'pos', 2: 'rot', 3: 'scale', 4: 'rot'}[attr]] = _euler(v) if attr == 4 else v
                        elif kind == 1 and attr == ACTIVE:
                            n['active'] = v[0] > .5
                        elif kind == 212 and attr == SPRITE and v is not None:
                            n['sprite'] = v
                        elif kind == 212 and attr == SHOWN:
                            n['shown'] = v[0] > .5
                        elif kind == 212 and attr in TINT:
                            n['tint'] = {**n.get('tint', {}), TINT[attr]: v[0]}
        world = {}

        def place(k):
            if k is None:
                return np.eye(4), True
            if k not in world:
                m, on = place(nodes[k]['parent'])
                world[k] = m @ _matrix(nodes[k]['pos'], nodes[k]['rot'], nodes[k]['scale']), on and nodes[k]['active']
            return world[k]
        out = []
        for k, n in nodes.items():
            (m, on), r = place(k), n['rend']
            if r is None or not on or not n.get('shown', bool(r.m_Enabled)):
                continue
            c = [r.m_Color.r, r.m_Color.g, r.m_Color.b, r.m_Color.a]
            for i, v in n.get('tint', {}).items():
                c[i] = v
            ptr = n.get('sprite') or r.m_Sprite
            if c[3] < .02 or not ptr.m_PathID:
                continue
            sp = ptr.read()
            if n['skin'] is not None and sp.m_Bones:
                v, uv, faces, weight, index, bind, tex, bones = self._mesh(n)
                pull = np.array([place(b)[0] @ bind[i] for i, b in enumerate(bones)])
                xy = np.einsum('vk,vkij,vj->vi', weight, pull[index], np.c_[v, np.ones(len(v))])[:, :2]
            else:
                tex, rect, piv, off = self._sprite(sp), sp.m_Rect, sp.m_Pivot, sp.m_RD.textureRectOffset
                trimmed = abs(tex.width - rect.width) > 1 or abs(tex.height - rect.height) > 1
                x0, y0 = (off.x, off.y) if trimmed else (0, 0)
                w, h = (tex.width, tex.height) if trimmed else (rect.width, rect.height)
                uv = np.array([[0, 0], [tex.width, 0], [tex.width, tex.height], [0, tex.height]], float)
                px = np.array([[x0, y0 + h], [x0 + w, y0 + h], [x0 + w, y0], [x0, y0]], float) - [piv.x * rect.width, piv.y * rect.height]
                px *= [-1 if r.m_FlipX else 1, -1 if r.m_FlipY else 1]
                xy, faces = (np.c_[px / sp.m_PixelsToUnits, np.zeros(4), np.ones(4)] @ m.T)[:, :2], np.array([[0, 1, 2], [0, 2, 3]])
            key = getattr(r, 'm_SortingLayer', 0), r.m_SortingOrder, -m[2, 3], n['order']
            out.append((key, xy, uv, faces, tex, c, n['name'], any(q in self.face for q, _ in n['rigs'])))
        return sorted(out, key=lambda q: q[0])

    @staticmethod
    def draw(layers, box, k, ss=2):
        """把各层画进 box（世界坐标：左、下、右、上），k 是每单位多少像素。返回预乘透明度的数组。"""
        w, h = round((box[2] - box[0]) * k), round((box[3] - box[1]) * k)
        dst = np.zeros((h * ss, w * ss, 4), np.float32)
        for _, xy, uv, faces, tex, c, *_ in layers:
            at = np.c_[(xy[:, 0] - box[0]) * k * ss, (box[3] - xy[:, 1]) * k * ss]
            a, b = faces[:, 0], faces[:, 1]
            f = np.linalg.norm(at[a] - at[b], axis=1).sum() / max(np.linalg.norm(uv[a] - uv[b], axis=1).sum(), 1e-6) * 1.05
            if f < .93:  # 贴图先缩到接近一比一再取样，边缘才干净
                small = tex.convert('RGBa').resize((max(1, round(tex.width * f)), max(1, round(tex.height * f))), Image.LANCZOS)
                uv, t = uv * [small.width / tex.width, small.height / tex.height], np.asarray(small).astype(np.float32) / 255
            else:
                t = np.asarray(tex.convert('RGBa')).astype(np.float32) / 255
            _paint(dst, at, uv, faces, t * np.array([c[0] * c[3], c[1] * c[3], c[2] * c[3], c[3]], np.float32))
        return dst.clip(0, 1).reshape(h, ss, w, ss, 4).mean((1, 3))


def _picture(a):
    alpha = a[..., 3:4]
    rgb = np.where(alpha > 0, a[..., :3] / np.maximum(alpha, 1e-6), 0)
    return Image.fromarray((np.concatenate([rgb, alpha], -1).clip(0, 1) * 255 + .5).astype('uint8'), 'RGBA')


def save(im, to):
    im.save(to, 'WEBP', quality=88, method=6)


def build(prefab):
    """拼一位，返回说明；没有身体的返回空。"""
    p = Puppet(prefab)
    still = [(r, c, 0.0) for r in p.body + p.face for c in [p.idle(r)] if c is not None]
    base = p.layers(still)
    if p.face and all(q[7] for q in base):  # 只有脸，身体不在包里
        return None
    pts = np.concatenate([q[1][np.unique(q[3])] for q in base])
    k = SIZE / max(np.ptp(pts, axis=0))
    pad = 1.5 / k
    box = [pts[:, 0].min() - pad, pts[:, 1].min() - pad, pts[:, 0].max() + pad, pts[:, 1].max() + pad]
    plain = p.draw(base, box, k)
    solid = np.nonzero(plain[..., 3] > .03)
    y0, y1, x0, x1 = solid[0].min(), solid[0].max() + 1, solid[1].min(), solid[1].max() + 1  # 贴图四周常有透明边，按实际笔画收紧
    box = [box[0] + x0 / k, box[3] - y1 / k, box[0] + x1 / k, box[3] - y0 / k]
    plain = plain[y0:y1, x0:x1]
    high, wide = plain.shape[:2]
    out = OUT / prefab
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob('*'):
        old.unlink()
    save(_picture(plain), out / 'base.webp')
    info = dict(w=wide, h=high, moods={})
    # 头像裁哪一块：有鼻子的以鼻子为准，没有的看眼睛和嘴；都没有就按身材
    def span(part):
        q = np.concatenate([q[1] for q in part])
        return (q[:, 0].min() - box[0]) * k, (box[3] - q[:, 1].max()) * k, (q[:, 0].max() - box[0]) * k, (box[3] - q[:, 1].min()) * k
    nose, face = [q for q in base if q[6].lower() == 'nose'], [q for q in base if q[7]]
    tall = max(wide, high) * 1.04
    if nose:
        x0, y0, x1, y1 = span(nose)
        side = min(max((y1 - y0) * 4.2, high * .42), tall)
        at = (x0 + x1) / 2, (y0 + y1) / 2 - side * .13
    elif face and wide < high * .85:
        x0, y0, x1, y1 = span(face)
        side = min(max(max(x1 - x0, y1 - y0) * 2.3, high * .5), tall)
        at = (x0 + x1) / 2, (y0 + y1) / 2 - side * .08
    else:
        side = tall if wide > high * .72 else high * .62
        at = wide / 2, high / 2 if wide > high * .72 else side / 2
    x = wide / 2 if wide < side else min(max(at[0], side * .47), wide - side * .47)  # 别裁出太多空白
    info['head'] = [round(float(x) / wide, 3), round(float(max(at[1], side * .47)) / high, 3), round(float(side) / high, 3)]
    for mood, (rig, clip) in p.moods().items():
        length = clip.m_MuscleClip.m_StopTime - clip.m_MuscleClip.m_StartTime
        now = []
        for q in p.layers(still + [(rig, clip, length * .5)]):
            if q[7]:  # 问号、感叹号这些标记可能冒出画面，挪回来
                lo, hi = q[1].min(0), q[1].max(0)
                move = [max(0, box[i] - lo[i]) - max(0, hi[i] - box[i + 2]) for i in (0, 1)]
                q = (q[0], q[1] + move, *q[2:])
            now.append(q)
        a = p.draw(now, box, k)[:high, :wide]
        a = np.pad(a, ((0, high - a.shape[0]), (0, wide - a.shape[1]), (0, 0)))
        diff = np.abs(a - plain).max(-1) > .012
        if diff.sum() < 60:
            continue
        wide_mask = np.pad(diff, 1)  # 往外多带一圈，免得接缝露底
        near = np.any([wide_mask[1 + dy:high + 1 + dy, 1 + dx:wide + 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)], axis=0)
        ys, xs = np.nonzero(near)
        y0, y1, x0, x1 = int(ys.min()), int(ys.max()) + 1, int(xs.min()), int(xs.max()) + 1
        save(_picture((a * near[..., None])[y0:y1, x0:x1]), out / f'{mood}.webp')
        info['moods'][mood] = [x0, y0, x1 - x0, y1 - y0]
    (out / 'info.json').write_text(json.dumps(info))
    return info


def ensure(prefabs, force=False):
    todo = [p for p in dict.fromkeys(prefabs) if force or not (OUT / p / 'info.json').exists()]
    if todo:
        cab_index()
        with ProcessPoolExecutor(5) as pool:
            bad = [p for p, r in zip(todo, pool.map(build, todo)) if r is None]
        if bad:
            print('   拼不出身体', bad)
    return todo


if __name__ == '__main__':
    names = sys.argv[1:] or sorted(re.sub(r'.*npc_2d\$|\$prefab\.ab', '', n) for n in _entries()[1] if '$npc_2d$' in n and n.endswith('prefab.ab'))
    print('拼好', len(ensure(names, bool(sys.argv[1:]))), '位')
    table = {p.parent.name: json.loads(p.read_text()) for p in sorted(OUT.glob('*/info.json'))}
    Path(__file__).with_name('puppets.json').write_text('{\n' + ',\n'.join(f'{json.dumps(n)}: {json.dumps(v)}' for n, v in table.items()) + '\n}\n')
