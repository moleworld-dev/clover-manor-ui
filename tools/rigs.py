"""手游角色的骨骼动画：把安装包里的零件、骨骼、动作曲线原样导出来，由 src/rig.ts 在浏览器里实时拼。

每位一份 json（骨架、网格、每个动作的曲线）和一张贴图。动作曲线是原件的三次函数分段，没有重新采样。
画框和 tools/puppets.py 出的静止图一致，所以动起来时人不会跳。
产物：src/assets/rigs/<立绘名>.{json.gz,webp}、src/styles/rigs.css

用法：python3 tools/rigs.py            全部重做
      python3 tools/rigs.py --more     只补还没做的
      python3 tools/rigs.py puti rk    只做这几位
需要 Pillow、UnityPy、numpy。
"""
import gzip
import json
import re
import struct
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import puppets as pp  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'src/assets/rigs'
SHARP = 1.35  # 贴图留到静止图（长边 520）的多少倍清楚
CH = {1: (0, 3), 4: (3, 3), 3: (6, 3)}  # 位置、欧拉角、缩放 → 九个通道里的哪三个


def curves(clip):
    """{(路径哈希, 类型, 属性, 第几个分量): [(起始时刻, a, b, c, d)]}，值 = ((a·x+b)·x+c)·x+d，x 从起始时刻量起。"""
    data, bind = clip.m_MuscleClip.m_Clip.data, clip.m_ClipBindingConstant
    segs, p = defaultdict(list), 0
    raw = struct.pack(f'<{len(data.m_StreamedClip.data)}I', *data.m_StreamedClip.data)
    while p + 8 <= len(raw):
        at, n = struct.unpack('<fI', raw[p:p + 8])
        p += 8
        for _ in range(n):
            i, a, b, c, d = struct.unpack('<iffff', raw[p:p + 20])
            p += 20
            if abs(at) > 1e6:  # 开头和结尾各有一个无穷远的占位
                a, b, c, at0 = 0, 0, 0, 0
                if at > 0:
                    continue
            else:
                at0 = at
            if segs[i] and segs[i][-1][0] == at0:
                segs[i].pop()
            segs[i].append((at0, a, b, c, d))
    base, dense = data.m_StreamedClip.curveCount, data.m_DenseClip
    if dense.m_CurveCount and dense.m_FrameCount:
        for i in range(dense.m_CurveCount):
            v = [dense.m_SampleArray[f * dense.m_CurveCount + i] for f in range(dense.m_FrameCount)]
            segs[base + i] = [(dense.m_BeginTime + f / dense.m_SampleRate, 0, 0, (v[min(f + 1, len(v) - 1)] - x) * dense.m_SampleRate, x) for f, x in enumerate(v)]
    base += dense.m_CurveCount
    for i, v in enumerate(data.m_ConstantClip.data if getattr(data, 'm_ConstantClip', None) else ()):
        segs[base + i] = [(0, 0, 0, 0, v)]
    out, i = {}, 0
    for g in bind.genericBindings:
        width = {1: 3, 2: 4, 3: 3, 4: 3}.get(g.attribute, 1) if g.typeID == 4 else 1
        for j in range(width):
            if segs.get(i + j):
                out[g.path, g.typeID, g.attribute, j] = segs[i + j]
        i += width
    return out


def act_name(key):
    """动作名里的情绪和「说话」→ 代号：idle、talk、happy、angry、angry-talk……认不出的不收。"""
    n = key.lower()
    talk = n.endswith('_talk') or n == 'talk'
    stem = re.sub(r'_0?\d$', '', re.sub(r'_?(idle|talk)$', '', n))
    if not stem:
        return 'talk' if talk else 'idle'
    mood = next((m for w, m in pp.FEEL if w == stem), None)
    return mood and (f'{mood}-talk' if talk else mood)


def actions(p):
    """{动作代号: [(动画根, 片段)]}：身体和表情两层同名的配成一对；缺一层的用待机补上。"""
    layers = [(r, {}) for r in p.body + p.face]
    for r, table in layers:
        for c in sorted(p.nodes[r]['clips'], key=lambda c: len(c.m_Name)):
            name = act_name(p._key(c)[1])
            if name:
                table.setdefault(name, c)
        idle = p.idle(r)
        if idle is not None:
            table['idle'] = idle
    names = dict.fromkeys(n for _, t in layers for n in t)
    return {n: [(r, t.get(n) or t.get('idle')) for r, t in layers if t.get(n) or t.get('idle')] for n in names if any('idle' in t for _, t in layers) or n in names}


def num(v, n=4):
    s = f'{v:.{n}g}'
    f = float(s)
    return int(f) if f == int(f) and abs(f) < 1e9 else f


def pack(images):
    """几张小图拼成一张：按高排成一行行。返回 (大图, [左上角])。"""
    order = sorted(range(len(images)), key=lambda i: -images[i].height)
    wide = max(max(im.width for im in images) + 2, int(sum((im.width + 2) * (im.height + 2) for im in images) ** .5 * 1.08))
    at, x, y, row = [None] * len(images), 0, 0, 0
    for i in order:
        im = images[i]
        if x + im.width + 2 > wide:
            x, y, row = 0, y + row, 0
        at[i] = (x + 1, y + 1)
        x, row = x + im.width + 2, max(row, im.height + 2)
    sheet = Image.new('RGBA', (wide, y + row), (0, 0, 0, 0))
    for im, (x, y) in zip(images, at):
        sheet.paste(im, (x, y))
    return sheet, at


def build(prefab):
    p = pp.Puppet(prefab)
    acts = actions(p)
    if 'idle' not in acts:
        return prefab, None
    still = [(r, c, 0.0) for r, c in acts['idle']]
    base = p.layers(still)
    if p.face and all(q[7] for q in base):
        return prefab, None
    # 画框和静止图同一套算法：先按顶点定比例，再按实际笔画收紧
    pts = np.concatenate([q[1][np.unique(q[3])] for q in base])
    k = pp.SIZE / max(np.ptp(pts, axis=0))
    pad = 1.5 / k
    box = [pts[:, 0].min() - pad, pts[:, 1].min() - pad, pts[:, 0].max() + pad, pts[:, 1].max() + pad]
    solid = np.nonzero(p.draw(base, box, k)[..., 3] > .03)
    left, top = box[0] + solid[1].min() / k, box[3] - solid[0].min() / k
    size = int(solid[1].max() + 1 - solid[1].min()), int(solid[0].max() + 1 - solid[0].min())

    ids = {t: i for i, t in enumerate(p.nodes)}
    used, by_path = set(), {}
    for t, n in p.nodes.items():
        for r, path in n['rigs']:
            by_path[r, pp._crc(path)] = t
    # 曲线
    table, lengths = {}, {}
    for name, plays in acts.items():
        rows = defaultdict(list)
        for r, clip in plays:
            for (path, kind, attr, j), segs in curves(clip).items():
                t = by_path.get((r, path))
                if t is None:
                    continue
                if kind == 4 and attr in CH:
                    ch = CH[attr][0] + j
                elif kind == 1 and attr == pp.ACTIVE:
                    ch = 9
                elif kind == 212 and p.nodes[t]['rend'] is None or attr == 0:  # 三位的根节点挂着一条空壳换图曲线
                    continue
                else:
                    raise ValueError(f'{prefab} 有没处理的曲线 {kind} {attr}')
                rows[t, ch] = segs
        length = max(c.m_MuscleClip.m_StopTime - c.m_MuscleClip.m_StartTime for _, c in plays)
        lengths[name] = max(length, .05)
        table[name] = rows
    # 哪些节点画东西
    draw, images = [], []
    world = {}

    def place(t):  # 静止姿势，不管显隐
        if t is None:
            return np.eye(4)
        if t not in world:
            n = p.nodes[t]
            world[t] = place(n['parent']) @ pp._matrix(n['pos'], n['rot'], n['scale'])
        return world[t]
    ever = {t for rows in table.values() for (t, ch), segs in rows.items() if ch == 9 and any(s[4] > .5 for s in segs)}

    def alive(t):
        """这个节点有没有可能露面：自己和上级要么本来开着，要么某个动作会打开。"""
        while t is not None:
            if not p.nodes[t]['active'] and t not in ever:
                return False
            t = p.nodes[t]['parent']
        return True
    for t, n in p.nodes.items():
        r = n['rend']
        if r is None or not r.m_Enabled or not alive(t) or r.m_Color.a < .02 or not r.m_Sprite.m_PathID:
            continue
        sp = r.m_Sprite.read()
        m = place(t)
        key = getattr(r, 'm_SortingLayer', 0), r.m_SortingOrder, -m[2, 3], n['order']
        tone = [r.m_Color.r, r.m_Color.g, r.m_Color.b, r.m_Color.a]
        if n['skin'] is not None and sp.m_Bones:
            v, uv, faces, weight, index, bind, tex, bones = p._mesh(n)
            on = np.unique(faces)
            u0, v0 = np.floor(uv[on].min(0)).astype(int) - 1
            u1, v1 = np.ceil(uv[on].max(0)).astype(int) + 1
            u0, v0, u1, v1 = max(u0, 0), max(v0, 0), min(u1, tex.width), min(v1, tex.height)
            a, b = faces[:, 0], faces[:, 1]
            pull = np.array([place(q) @ bind[i] for i, q in enumerate(bones)])
            xy = np.einsum('vk,vkij,vj->vi', weight, pull[index], np.c_[v, np.ones(len(v))])[:, :2]
            f = np.linalg.norm(xy[a] - xy[b], axis=1).sum() * k * SHARP / max(np.linalg.norm(uv[a] - uv[b], axis=1).sum(), 1e-6)
            im = tex.crop((int(u0), int(v0), int(u1), int(v1)))
            draw.append((key, 'mesh', t, tone, (v[:, :2], uv - [u0, v0], faces, weight, index, bind, bones, on, bool(np.abs(v[:, 2]).max() > 1e-4)), len(images)))
        else:
            tex, rect, piv, off = p._sprite(sp), sp.m_Rect, sp.m_Pivot, sp.m_RD.textureRectOffset
            trimmed = abs(tex.width - rect.width) > 1 or abs(tex.height - rect.height) > 1
            x0, y0 = (off.x, off.y) if trimmed else (0, 0)
            w, h = (tex.width, tex.height) if trimmed else (rect.width, rect.height)
            quad = np.array([[x0, y0], [x0 + w, y0 + h]], float) - [piv.x * rect.width, piv.y * rect.height]
            quad = quad * [-1 if r.m_FlipX else 1, -1 if r.m_FlipY else 1] / sp.m_PixelsToUnits
            scale = max(np.linalg.norm(m[:2, 0]), np.linalg.norm(m[:2, 1]))
            f = abs(quad[1, 0] - quad[0, 0]) * scale * k * SHARP / tex.width
            im = tex
            draw.append((key, 'sprite', t, tone, quad, len(images)))
        images.append((im, min(1, f)))
        for q in ([t] if draw[-1][1] == 'sprite' else [t, *draw[-1][4][6]]):
            while q is not None and q not in used:
                used.add(q)
                q = p.nodes[q]['parent']
    draw.sort(key=lambda q: q[0])
    small = [im if f > .97 else im.convert('RGBa').resize((max(1, round(im.width * f)), max(1, round(im.height * f))), Image.LANCZOS).convert('RGBA') for im, f in images]
    sheet, at = pack(small)
    # 只留画面用得上的骨头，按上级在前的顺序重新编号
    keep = [t for t in p.nodes if t in used]
    ids = {t: i for i, t in enumerate(keep)}
    nodes = []
    for t in keep:
        n = p.nodes[t]
        x, y, z, w = n['rot']
        assert abs(x) < 1e-3 and abs(y) < 1e-3, f'{prefab} 静止姿势有倾斜'
        nodes.append([ids.get(n['parent'], -1), *(num(v, 6) for v in n['pos']), 0, 0, num(float(np.degrees(2 * np.arctan2(z, w))), 6), *(num(v, 6) for v in n['scale']), int(n['active'])])
    parts = []
    for _, kind, t, tone, body, pic in draw:
        (sx, sy), im, big = at[pic], small[pic], images[pic][0]
        fx, fy = im.width / big.width, im.height / big.height
        head = dict(n=ids[t], **({'c': [num(v, 3) for v in tone]} if any(abs(v - 1) > .004 for v in tone) else {}))
        if kind == 'sprite':
            (x0, y0), (x1, y1) = body
            parts.append(dict(head, q=[num(v, 6) for v in (x0, y0, x1, y1)], u=[sx, sy, sx + im.width, sy + im.height]))
            continue
        v, uv, faces, weight, index, bind, bones, on, deep = body
        assert not deep, f'{prefab} 网格不是平的'
        new = {int(o): i for i, o in enumerate(on)}
        bone_ids = sorted({int(b) for o in on for b, w in zip(index[o], weight[o]) if w > .004})
        slot = {b: i for i, b in enumerate(bone_ids)}
        rows = []
        for o in on:  # 每个顶点：根数, 骨头, 权重, …
            pairs = [(slot[int(b)], float(w)) for b, w in zip(index[o], weight[o]) if w > .004]
            total = sum(w for _, w in pairs) or 1
            rows += [len(pairs), *(q for b, w in pairs for q in (b, num(w / total, 3)))]
        parts.append(dict(head, v=[num(q, 5) for q in v[on].ravel()], t=[round(float(q), 1) for q in (uv[on] * [fx, fy] + [sx, sy]).ravel()], f=[new[int(q)] for q in faces.ravel()],
                          w=rows, b=[[ids[bones[b]], *(num(q, 6) for q in bind[b][:3, :].ravel())] for b in bone_ids]))
    # 动作：值一直不变又等于静止姿势的不写
    rest = {ids[t]: [*nodes[ids[t]][1:10], nodes[ids[t]][10]] for t in keep}
    out = {}
    for name, rows in table.items():
        chans = []
        for (t, ch), segs in rows.items():
            if t not in ids:
                continue
            i = ids[t]
            flat = [s for s in segs if s[0] <= lengths[name] + 1e-3]
            still_ = all(abs(s[1]) + abs(s[2]) + abs(s[3]) < 1e-6 for s in flat)
            if ch == 9:
                flat = [(s[0], 0, 0, 0, int(s[4] > .5)) for s in flat]
                flat = [s for n, s in enumerate(flat) if n == 0 or s[4] != flat[n - 1][4]]
                if len(flat) == 1 and flat[0][4] == rest[i][9]:
                    continue
                chans.append([i, ch, *(q for s in flat for q in (num(s[0], 4), s[4]))])
                continue
            if still_ and len({round(s[4], 5) for s in flat}) == 1:
                if abs(flat[0][4] - rest[i][ch]) < 1e-4:
                    continue
                chans.append([i, ch, num(flat[0][4], 6)])
                continue
            chans.append([i, ch, *(q for s in flat for q in (num(s[0], 5), num(s[1]), num(s[2]), num(s[3], 5), num(s[4], 6)))])
        out[name] = dict(t=num(lengths[name], 4), c=chans)
    # 每个动作画面会伸到哪：取样量一遍（静止图画框为原点，像素）
    reach = [0.0, 0.0, float(size[0]), float(size[1])]
    order_ok = True
    want = [q[3] for q in sorted(((*q[0][:3], ids[q[2]]) for q in draw))]
    for name, plays in acts.items():
        for f in range(7):
            rows = p.layers([(r, c, lengths[name] * f / 7) for r, c in plays])
            for q in rows:
                xy = q[1][np.unique(q[3])]
                reach = [min(reach[0], (xy[:, 0].min() - left) * k), min(reach[1], (top - xy[:, 1].max()) * k), max(reach[2], (xy[:, 0].max() - left) * k), max(reach[3], (top - xy[:, 1].min()) * k)]
            seq = [q[0][3] for q in rows]
            rank = {p.nodes[t]['order']: i for i, t in enumerate(q[2] for q in draw)}
            pos = [rank[s] for s in seq if s in rank]
            order_ok &= pos == sorted(pos)
    cap = .8 * max(size)
    reach = [max(reach[0], -cap), max(reach[1], -cap), min(reach[2], size[0] + cap), min(reach[3], size[1] + cap)]
    OUT.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT / f'{prefab}.webp', 'WEBP', quality=88, method=6)
    body = dict(size=size, k=num(k, 7), at=[num(left, 7), num(top, 7)], box=[round(v - 2) if i < 2 else round(v + 2) for i, v in enumerate(reach)], tex=sheet.size, nodes=nodes, parts=parts, acts=out)
    (OUT / f'{prefab}.json.gz').write_bytes(gzip.compress(json.dumps(body, separators=(',', ':')).encode(), 9, mtime=0))
    return prefab, dict(acts=list(out), nodes=len(nodes), json=(OUT / f'{prefab}.json.gz').stat().st_size, tex=(OUT / f'{prefab}.webp').stat().st_size, order=order_ok, sheet=sheet.size)


def table():
    """{立绘名: 代号}"""
    from kit_spec import _PUPPETS
    return {a: c for a, c, _ in (r.split(' ', 2) for r in _PUPPETS.strip().replace('\n', '|').split('|'))}


def main():
    codes = table()
    want = [a for a in sys.argv[1:] if not a.startswith('-')] or [a for a in codes if '--more' not in sys.argv or not (OUT / f'{a}.json.gz').exists()]
    if not sys.argv[1:]:
        import shutil
        shutil.rmtree(OUT, ignore_errors=True)
    pp.cab_index()
    with ProcessPoolExecutor(3) as pool:
        done = dict(pool.map(build, want, chunksize=2))
    names = [a for a in codes if (OUT / f'{a}.json.gz').exists()]
    (ROOT / 'src/styles/rigs.css').write_text('/* 由 tools/rigs.py 生成，勿手改。--rig 骨架和动作，--rigt 贴图 */\n' + ''.join(f'.mkm-n-{codes[a]}{{--rig:url(../assets/rigs/{a}.json.gz);--rigt:url(../assets/rigs/{a}.webp)}}\n' for a in names))
    ok = {k: v for k, v in done.items() if v}
    print(f'骨骼动画 {len(names)} 位；这次 {len(ok)} 位，动作 {sum(len(v["acts"]) for v in ok.values())} 段，json {sum(v["json"] for v in ok.values()) / 1048576:.1f}MB，贴图 {sum(v["tex"] for v in ok.values()) / 1048576:.1f}MB')
    if len(ok) < 12:
        for k, v in ok.items():
            print(' ', k, v)
    print('没做', [k for k, v in done.items() if not v], '叠放顺序会变的', [k for k, v in ok.items() if not v['order']])


if __name__ == '__main__':
    main()
