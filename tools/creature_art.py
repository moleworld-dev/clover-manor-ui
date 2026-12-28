"""摩灵、骑宠、天使、驯兽：每只一张透明底大图（最长边 400）。名字、属性、星级、进化取自官方 2016 物品表。
产物：src/assets/creatures/*.webp、src/creatures-data.ts、src/styles/creatures.css。
用法：python3 tools/creature_art.py        需要本机有 Playwright 与 Pillow。
"""
import base64
import gzip
import json
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import item_sheets  # noqa: E402
import kit_sources as src  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SIDE = 400
ADS = {1350112, 1350121, 1350178, 1350169, 1351404, 1643133, 1643134, 1643135, 1643144, 1643145, 1643146, 1643147}  # 带别家商标的广告款和重复的
ONE = item_sheets.DRAW.split('  for (const [n, it] of items.entries()) {')[0].replace('async ([items, cell, cols]) =>', 'async (it) =>').replace(
    "const sheet = new OffscreenCanvas(cell * cols, cell * Math.ceil(items.length / cols)), out = sheet.getContext('2d')\n  out.imageSmoothingQuality = 'high'\n", '') + '''
  let x0, y0, side, xs, ys
  for (const more of [.6, 2, 5]) { // 有的画得比舞台大好几倍：碰到边就把取景框放大再看
    const m = Math.max(it.w, it.h) * more
    x0 = -m, y0 = -m, side = Math.max(it.w, it.h) + 2 * m, xs = new Array(P).fill(0), ys = new Array(P).fill(0)
    eye.clearRect(0, 0, P, P)
    eye.drawImage(await load(wrap(it.body, x0, y0, side, side, P, P)), 0, 0)
    const d = eye.getImageData(0, 0, P, P).data
    for (let y = 0; y < P; y++) for (let x = 0; x < P; x++) if (d[(y * P + x) * 4 + 3] > 20) { xs[x]++; ys[y]++ }
    if (!xs[0] && !ys[0] && !xs[P - 1] && !ys[P - 1]) break
  }
  const a = span(xs), b = span(ys)
  if (!a || !b) return null
  // 先粗看定范围，再放大精确裁一次
  const u = side / P, cut = { x: x0 + (a[0] - 2) * u, y: y0 + (b[0] - 2) * u, w: (a[1] - a[0] + 4) * u, h: (b[1] - b[0] + 4) * u }
  const Q = 600, k0 = Q / Math.max(cut.w, cut.h), fine = new OffscreenCanvas(Math.ceil(cut.w * k0), Math.ceil(cut.h * k0)), f = fine.getContext('2d', { willReadFrequently: true })
  f.drawImage(await load(wrap(it.body, cut.x, cut.y, cut.w, cut.h, fine.width, fine.height)), 0, 0)
  const e = f.getImageData(0, 0, fine.width, fine.height).data
  let l = fine.width, t = fine.height, r = 0, o = 0
  for (let y = 0; y < fine.height; y++) for (let x = 0; x < fine.width; x++) if (e[(y * fine.width + x) * 4 + 3] > 12) { l = Math.min(l, x); r = Math.max(r, x + 1); t = Math.min(t, y); o = Math.max(o, y + 1) }
  const bw = (r - l) / k0, bh = (o - t) / k0, k = it.side / Math.max(bw, bh), W = Math.round(bw * k), H = Math.round(bh * k)
  const page = new OffscreenCanvas(W, H)
  page.getContext('2d').drawImage(await load(wrap(it.body, cut.x + l / k0, cut.y + t / k0, bw, bh, W, H)), 0, 0)
  const blob = await page.convertToBlob({ type: 'image/webp', quality: .84 }), buf = new Uint8Array(await blob.arrayBuffer())
  let s = ''
  for (let i = 0; i < buf.length; i += 32768) s += String.fromCharCode(...buf.subarray(i, i + 32768))
  return [btoa(s), W, H]
}'''


def draw(jobs):
    from playwright.sync_api import sync_playwright

    out = {}
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page()
        for key, no, where in jobs:
            got = pg.evaluate(ONE, {**item_sheets.art((no, '', where)), 'side': SIDE})
            if got:
                (ROOT / 'src/assets/creatures' / f'{key}.webp').write_bytes(base64.b64decode(got[0]))
                out[key] = got[1:]
        b.close()
    print(json.dumps(out))


def roster():
    """[(键, 文件编号, 目录, 编号, 名字, 种类, 属性, 星级, 阶段, 下一阶)]"""
    raw = json.load(gzip.open(src.REPO / 'MoleRosetta/docs/data/client2016/items2016.json.gz', 'rt', encoding='utf-8'))
    book = {int(v['id']): v for v in raw.values() if isinstance(v, dict) and str(v.get('id', '')).isdigit()}

    def has(where, no):
        return (item_sheets.CACHE / where / f'{no}.swf' / '1.svg').exists()
    rows = []
    for no in range(1720001, 1720200):
        if no in book and has('magicSpirit.show', no):
            v = book[no]
            rows.append((str(no), no, 'magicSpirit.show', no, v['name'].strip(), '摩灵', int(v.get('attribute') or 0), int(v.get('star') or 0), '', int(v.get('advance_id') or 0)))
    for no in range(1350001, 1350400):
        if no in ADS or no not in book:
            continue
        name = book[no]['name'].strip()
        young, grown = has('dragon.show', f'{no}_1'), has('dragon.show', f'{no}_2')
        if young:
            rows.append((f'{no}y', f'{no}_1', 'dragon.show', no, name, '骑宠', 0, 0, '幼年', 0))
        if grown:
            rows.append((str(no), f'{no}_2', 'dragon.show', no, name, '骑宠', 0, 0, '成年' if young else '', 0))
    for no in range(1643001, 1643200):
        if no in book and no not in ADS and has('newAngel.icon', no) and has('newAngel.show', no):
            step = 1 + (no - 1643001) % 4
            rows.append((str(no), no, 'newAngel.icon', no, book[no]['name'].strip(), '天使', 0, 0, ('', '一阶', '二阶', '三阶', '')[step], no + 1 if step < 3 and has('newAngel.show', no + 1) and no + 1 in book else 0))
    known = {r[4] for r in rows}  # 驯兽里有一多半就是摩灵，不重复收
    for no in range(1740001, 1740200):
        if no in book and no not in ADS and has('acclimationSMC.icon', no) and book[no]['name'].strip() not in known:
            rows.append((str(no), no, 'acclimationSMC.icon', no, book[no]['name'].strip(), '驯兽', 0, 0, '', 0))
    return rows


def main():
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(item_sheets.export, ('magicSpirit.show', 'dragon.show', 'newAngel.show', 'newAngel.icon', 'acclimationSMC.icon')))
    rows = roster()
    shutil.rmtree(ROOT / 'src/assets/creatures', ignore_errors=True)
    (ROOT / 'src/assets/creatures').mkdir(parents=True)
    jobs = [r[:3] for r in rows]
    run = [subprocess.Popen([sys.executable, __file__, '--part'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) for _ in range(4)]
    size = {}
    with ThreadPoolExecutor(4) as pool:
        for r in pool.map(lambda a: a[1].communicate(json.dumps(jobs[a[0]::4]))[0], enumerate(run)):
            size.update(json.loads(r or '{}'))
    lost = [r[0] for r in rows if r[0] not in size]
    rows = [r for r in rows if r[0] in size]
    (ROOT / 'src/creatures-data.ts').write_text('// 由 tools/creature_art.py 生成，勿手改。每行：键、编号、名字、种类、属性（1–5 水火木光暗）、星级、阶段、进化成谁。\n'
                                                "export const rows: readonly (readonly [key: string, id: number, name: string, kind: '摩灵' | '骑宠' | '天使' | '驯兽', element: number, star: number, stage: string, next: number])[] = [\n"
                                                + ',\n'.join(json.dumps([r[0], *r[3:]], ensure_ascii=False) for r in rows) + '\n]\n')
    (ROOT / 'src/styles/creatures.css').write_text('/* 由 tools/creature_art.py 生成，勿手改 */\n@import \'./actors.creature.css\';\n@import \'./angels.css\';\n.mk-creature { --k: calc(var(--s) / max(var(--iw), var(--ih))); display: inline-block; flex: none; vertical-align: middle; width: calc(var(--iw) * var(--k)); height: calc(var(--ih) * var(--k)); background: var(--i) 0 0 / 100% 100% no-repeat; }\n' + ''.join(f'.mk-cr-{r[0]}{{--i:url(../assets/creatures/{r[0]}.webp);--iw:{size[r[0]][0]};--ih:{size[r[0]][1]}}}\n' for r in rows))
    mb = sum(p.stat().st_size for p in (ROOT / 'src/assets/creatures').iterdir()) / 1048576
    print(f'{len(rows)} 只 {mb:.1f}MB，画不出来的 {lost}')


if __name__ == '__main__':
    draw(json.load(sys.stdin)) if '--part' in sys.argv else main()
