"""量每张图形的真实边界，写进 tools/trims.json；构建时据此裁掉四周留白。
只有新增或更换图标、表情、插画、角色后才需要重跑：python3 tools/measure_trims.py
角色还会多量一个头像框：横向中心、纵向中心、边长，前者按宽、后两者按高的比例。
需要本机有 Playwright、Pillow 与 numpy。
"""
import io
import json
import math
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).parent))
import kit_sources as src  # noqa: E402

OUT = Path(__file__).parent / 'trims.json'
M = 260  # 四周多看一圈：有些角色画到了舞台外面


def main_block(mask):
    """舞台上偶尔有散落的笔画：按空白把画面切开，只取最大的那块。"""
    box = mask.getbbox()
    if not box:
        return None
    cols = list(mask.crop(box).resize((box[2] - box[0], 1), Image.BOX).tobytes())
    runs, start, gap = [], 0, 0
    for i, v in enumerate(cols + [0] * 40):
        gap = 0 if v else gap + 1
        if gap == 40:
            runs.append((start, i - 39))
        if gap >= 40:
            start = i + 1
    a, b = max(runs, key=lambda q: sum(cols[q[0]:q[1]]))
    part = mask.crop((box[0] + a, box[1], box[0] + b, box[3])).getbbox()
    return box[0] + a + part[0], box[1] + part[1], box[0] + a + part[2], box[1] + part[3]


def blobs(m):
    """上下左右相连的算一块，逐块返回面积和外框。"""
    high, wide = m.shape
    todo = m.copy()
    for y, x in zip(*np.nonzero(m)):
        if not todo[y, x]:
            continue
        todo[y, x], stack, n, x0, y0, x1, y1 = False, [(y, x)], 0, x, y, x, y
        while stack:
            a, b = stack.pop()
            n, x0, y0, x1, y1 = n + 1, min(x0, b), min(y0, a), max(x1, b), max(y1, a)
            for c, d in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                if 0 <= c < high and 0 <= d < wide and todo[c, d]:
                    todo[c, d] = False
                    stack.append((c, d))
        yield n, x0, y0, x1 + 1, y1 + 1


def head(im):
    """头像框。摩尔都有个带高光的圆红鼻子，以它为中心取五倍宽；找不到鼻子的，矮胖的取全身，高挑的取上半身。"""
    im = im.copy()
    im.thumbnail((300, 300), Image.LANCZOS)
    w, h = im.size
    a = np.asarray(im).astype(int)
    r, gb = a[..., 0], np.maximum(a[..., 1], a[..., 2] - 12)
    best = (0,)
    for n, x0, y0, x1, y1 in blobs((a[..., 3] > 200) & (r > 150) & (gb < 66) & (r - gb > 100)):
        bw, bh = x1 - x0, y1 - y0
        if n < 30 or not .62 < bw / bh < 1.75 or n / (bw * bh) < .58 or bw > w * .5 or (y0 + y1) / 2 > h * .78:
            continue
        box = a[y0:y1, x0:x1]
        shine = min(.12, ((box[..., :3].min(-1) > 190) & (box[..., 3] > 200)).mean()) / .12
        score = n * (1 + 4 * shine) * (1.25 - (y0 + y1) / 2 / h) * (1 - abs(math.log(bw / bh)) * .8)
        best = max(best, (score, (x0 + x1) / 2, (y0 + y1) / 2, max(bw, bh)))
    if best[0]:
        _, x, y, d = best
        s = min(max(d * 5, min(w, h * .8) * .55), max(w, h) * 1.04)
        x, y = x - s / 2, max(y - s * .6, -s * .03)
        x = (w - s) / 2 if w < s else min(max(x, -s * .03), w - s * .97)
    else:
        s = max(w, h) * 1.05 if w / h > .78 else min(max(w * .95, h * .5), h * .62)
        x, y = (w - s) / 2, (h - s) / 2 if w / h > .78 else -s * .03
    return [round((x + s / 2) / w, 3), round((y + s / 2) / h, 3), round(s / h, 3)]


def measure(refs):
    src.fetch_swf(refs)
    out = {}
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page()
        for r in refs:
            p = src.path_of(r)
            if not p or p.suffix != '.svg':
                continue
            svg, w, h = src.clean_svg(p.read_text())
            z = min(3, 1500 / max(w, h)) if max(w, h) < 800 else 1.2
            m = M if max(w, h) >= 300 or '.' in r else 12  # 资源目录里的小图标，内容常画到舞台外面
            z = min(z, 2) if '.' in r else z
            body = re.sub(r'<svg[^>]*>', f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{(w + 2 * m) * z}" height="{(h + 2 * m) * z}" viewBox="{-m} {-m} {w + 2 * m} {h + 2 * m}">', svg, count=1)
            pg.set_viewport_size(dict(width=int((w + 2 * m) * z) + 1, height=int((h + 2 * m) * z) + 1))
            pg.set_content(f'<style>body{{margin:0;background:transparent}}svg{{display:block}}</style>{body}')
            im = Image.open(io.BytesIO(pg.screenshot(omit_background=True))).convert('RGBA')
            mask = im.getchannel('A').point(lambda a: 255 if a > 8 else 0)
            box = main_block(mask) if r.startswith('f:') else mask.getbbox()
            if box:
                x0, y0, x1, y1 = box
                out[r] = [round(x0 / z - m, 1), round(y0 / z - m, 1), round((x1 - x0) / z, 1), round((y1 - y0) / z, 1)] + (head(im.crop(box)) if r.startswith('f:npc_') else [])
        b.close()
    return out


if __name__ == '__main__':
    if '--part' in sys.argv:  # 子进程：量标准输入给的那些，结果打到标准输出
        print(json.dumps(measure(json.load(sys.stdin))))
        sys.exit()
    from kit_spec import CARDS_PAGE, EMOTES, ICONS, ILLUS, MEDALS, NPCS, STICKERS

    old = json.loads(OUT.read_text()) if OUT.exists() else {}
    refs = [v[0] for t in (ICONS, EMOTES, ILLUS, NPCS, STICKERS, MEDALS, {'page': CARDS_PAGE}) for tab in t.values() for v in tab.values() if isinstance(v[0], str) and not v[0].startswith(('a:', 'i:', 'p:', 'file:'))]
    todo = [r for r in dict.fromkeys(refs) if r not in old or '--all' in sys.argv]
    src.fetch_swf(todo)
    run = [subprocess.Popen([sys.executable, __file__, '--part'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) for _ in range(min(4, len(todo)))]
    with ThreadPoolExecutor(4) as pool:  # 四个浏览器分头量
        for part in pool.map(lambda a: json.loads(a[1].communicate(json.dumps(todo[a[0]::len(run)]))[0]), enumerate(run)):
            old.update(part)
    OUT.write_text(json.dumps(dict(sorted(old.items())), indent=0) + '\n')
    print(f'新量 {len(todo)} 张，共 {len(old)} 张')
