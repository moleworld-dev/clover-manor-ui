"""手游标准键的描摹：安装包里的贴图带压缩噪点，放到高清屏会出现锯齿块。
这一族键形状完全相同，只有颜色不同，所以把五张贴图平均掉噪点，量出三叶草暗纹的轮廓，写成矢量模板。
输出 tools/mobile_key.json，由 build_kit.py 套颜色使用。用法：python3 tools/trace_mobile_key.py
"""
import json
import math
from pathlib import Path

from PIL import Image

import kit_sources as src

FACE = (7, 6, 106, 55, 18)      # 可见面：左、上、宽、高、圆角
EDGE = (3, 2, 114, 63, 22)      # 外圈半透明白边
KEYS = {'primary': 1, 'danger': 2, 'secondary': 3, 'success': 4, 'off': 5}


def main():
    refs = [f'c_common2/C_Common_btn01_anniu{n}' for n in range(1, 6)]
    src.fetch_apk(refs)
    ims = [Image.open(src.path_of('a:' + r)).convert('RGB') for r in refs]
    face = [im.getpixel((90, 34)) for im in ims]
    mark = [im.getpixel((28, 40)) for im in ims]

    def field(x, y):
        """暗纹浓度：1 是暗纹，0 是底色；五张图三个通道取平均。"""
        v, n = 0, 0
        for im, f, m in zip(ims, face, mark):
            x0, y0 = int(math.floor(x)), int(math.floor(y))
            for c in range(3):
                if abs(f[c] - m[c]) < 4:
                    continue
                s = 0
                for i, j, w in ((0, 0, (1 - x + x0) * (1 - y + y0)), (1, 0, (x - x0) * (1 - y + y0)), (0, 1, (1 - x + x0) * (y - y0)), (1, 1, (x - x0) * (y - y0))):
                    s += w * im.getpixel((min(max(x0 + i, 8), 111), min(max(y0 + j, 7), 60)))[c]
                v += (f[c] - s) / (f[c] - m[c])
                n += 1
        return v / n

    def blob(cx, cy, n=40, far=30):
        pts = []
        for k in range(n):
            a = 2 * math.pi * k / n
            r = 1.0
            while r < far and field(cx + r * math.cos(a), cy + r * math.sin(a)) > .5:
                r += .25
            pts.append(r)
        smooth = [(pts[i - 2] + 2 * pts[i - 1] + 3 * pts[i] + 2 * pts[(i + 1) % n] + pts[(i + 2) % n]) / 9 for i in range(n)]
        q = [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k, r in enumerate(smooth)]
        d = f'M{q[0][0]:.1f} {q[0][1]:.1f}'
        for i in range(n):  # 卡特穆尔样条转贝塞尔
            p0, p1, p2, p3 = q[i - 1], q[i], q[(i + 1) % n], q[(i + 2) % n]
            c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
            c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
            d += f'C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}'
        return d + 'Z'

    out = dict(face=FACE, edge=EDGE, mark=' '.join(blob(*c) for c in ((17, 28), (47, 41), (24, 54))),
               colors={k: ['#%02x%02x%02x' % face[n - 1], '#%02x%02x%02x' % mark[n - 1]] for k, n in KEYS.items()})
    (Path(__file__).parent / 'mobile_key.json').write_text(json.dumps(out, indent=1) + '\n')
    print(out['colors'])


if __name__ == '__main__':
    main()
