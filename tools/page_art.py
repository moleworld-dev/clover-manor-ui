"""把页游里的大画面转成图片：明信片、书封、塔罗牌（地图归 live_scenes.py）。引用写法 r:目录.文件名，结果放在 .cache/kit/page/。
新增这几类素材后先跑它：python3 tools/page_art.py    需要本机有 Playwright 与 Pillow。
"""
import io
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import kit_sources as src  # noqa: E402

LONG = dict(postcard=560, besmearBook=520, divine=606)  # 成品长边；都照矢量重画，不是把小图放大


def draw(refs):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page()
        for r in refs:
            alias = r[2:]
            svg, w, h = src.clean_svg(src.path_of(f'f:{alias}:1').read_text())
            svg = re.sub(r'<use\b[^>]*xlink:href="#button\d+"[^>]*/>', '', svg)  # 关闭、翻页按钮不要
            z = 2 if alias.startswith(('besmearBook', 'divine')) else LONG[alias.split('.')[0]] / max(w, h)
            z = min(z, 4)  # 舞台特别小的别放大过头
            pg.set_viewport_size(dict(width=round(w * z), height=round(h * z)))
            svg = re.sub(r'<svg([^>]*?) width="[^"]*" height="[^"]*"', rf'<svg\1 width="{w * z}" height="{h * z}"' + ('' if 'viewBox' in svg[:400] else f' viewBox="0 0 {w} {h}"'), svg, count=1)
            pg.set_content(f'<style>body{{margin:0;background:transparent}}svg{{display:block}}</style>{svg}')
            im = Image.open(io.BytesIO(pg.screenshot(omit_background=True))).convert('RGBA')
            box = im.getchannel('A').point(lambda a: 255 if a > 12 else 0).getbbox()
            im = im.crop(box) if box else im
            im.thumbnail((LONG[alias.split('.')[0]],) * 2, Image.LANCZOS)
            im.save(src.path_of(r))
        b.close()


if __name__ == '__main__':
    if '--part' in sys.argv:
        draw(json.load(sys.stdin))
        sys.exit()
    from kit_spec import COVERS, POSTCARDS, TAROT

    todo = [v[0] for t in (POSTCARDS['page'], COVERS['page'], TAROT) for v in t.values() if v[0].startswith('r:') and not src.path_of(v[0]).exists()]
    (src.CACHE / 'page').mkdir(parents=True, exist_ok=True)
    src.export_frames([r[2:] for r in todo])
    run = [subprocess.Popen([sys.executable, __file__, '--part'], stdin=subprocess.PIPE, text=True) for _ in range(min(4, len(todo)))]
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda a: a[1].communicate(json.dumps(todo[a[0]::len(run)])), enumerate(run)))
    print(f'新出 {len(todo)} 张', [r for r in todo if not src.path_of(r).exists()][:9])
