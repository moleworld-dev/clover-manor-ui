"""物品图鉴：把页游和勇士全部有图有名的物品拼成雪碧图，每张 8×8 格。名字和分类取自官方物品表（页游是服务端一份、2016 年客户端一份）。
产物：src/assets/items/{p,h}*.webp，并更新 src/items-data.ts、src/styles/items.css 里对应那部分。手游的归 tools/mobile_items.py。
用法：python3 tools/item_sheets.py          页游和勇士都重画，需要本机有 Playwright
      python3 tools/item_sheets.py hero     只重画一个版本
"""
import base64
import gzip
import json
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import flash  # noqa: E402
import kit_sources as src  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CACHE = src.CACHE / 'items'
CELL, COLS = 96, 8
OUT, DATA = ROOT / 'src/assets/items', ROOT / 'src/items-data.ts'
ORDER = ('page', 'mobile', 'hero')
BLANK = {1270057}  # 官方文件本身是空的
# 同一件物品在几个目录里都有图时，用排在前面的
DIRS = ('farm.icon', 'restaurant.meunicon', 'allJob.foodicon', 'siren.icon', 'goods.icon', 'cloth.icon', 'allJob.icon', 'digTreasure.icon', 'effect.icon', 'pet.icon', 'petcloth.icon', 'pethonor.icon', 'newAngel.icon', 'angelFight.icon',
        'pig.icon', 'dragon.icon', 'car.icon', 'classroom.icon', 'allJob.collect', 'JJLcard.prevIcon', 'oneBigStree.icon', 'restaurant.honor',
        'elementCard.icon', 'home.item.icon', 'home.seed.icon', 'angelPark.items.icon', 'angelPark.angelParkMenu.seedTree', 'acclimationSMC.icon', 'magicSpirit.icon', 'magicSpirit.shop', 'angelsAndDemons.td.items.icon', 'angelFight.skillIcon', 'restaurant.changeHouseIcon', 'JJLcard.icon')
GROUPS = {'服饰': '服饰 服饰2', '家具': '小屋道具', '收集品': '收集品', '动物': '牧场动物 牧场装扮', '菜品': '餐厅', '海洋': '海洋道具 海洋生物', '拉姆': '拉姆装扮 喂养道具 拉姆荣誉标志 拉姆证书', '变身投掷': '变身道具 变色道具 投掷道具', '地下城': '地下城',
          '猪仔': '猪仔道具 猪种 猪仔装扮', '天使': '新天使 新天使道具', '天使战斗': '天使战斗收集品 天使战斗卡牌 天使战斗道具 天使战斗天使 天使战斗装扮', '龙与坐骑': '龙坐骑 交通工具', '班级': '班级物品', '卡牌': '吉吉乐卡牌',
          '元素卡牌': '卡牌 卡牌道具', '家园': '家园装扮 家园种子 宠物种子', '天使园': '天使', '驯兽': '驯化兽 驯兽师道具', '摩灵': '战斗摩灵 摩灵商店道具', '临时物品': '临时物品'}

HERO_GROUPS = {'基本道具': '货币与经验', '采集技能产物': '采集', '怪物掉落物品': '素材', '兑换首饰': '首饰', '古老下水道解锁匙': '钥匙', '米币道具': '珍稀道具', '兑换类物品': '兑换', '装备合成图纸': '图纸', '药剂料理配方': '配方'}

DRAW = '''async ([items, cell, cols]) => {
  const load = (text) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error('画不出来')); i.src = URL.createObjectURL(new Blob([text], { type: 'image/svg+xml' })) })
  const wrap = (body, x, y, w, h, pw, ph) => `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" xmlns:ffdec="ffdec" width="${pw}" height="${ph}" viewBox="${x} ${y} ${w} ${h}">${body}</svg>`
  const sheet = new OffscreenCanvas(cell * cols, cell * Math.ceil(items.length / cols)), out = sheet.getContext('2d')
  out.imageSmoothingQuality = 'high'
  const P = 240, probe = new OffscreenCanvas(P, P), eye = probe.getContext('2d', { willReadFrequently: true })
  const bad = []
  // 有墨的区间；中间空开一截的只取墨最多的那段，舞台外的散笔就排除了
  const span = (sums) => {
    let best = null, from = -1, gap = 0, ink = 0
    for (let i = 0; i <= sums.length; i++) {
      if (i < sums.length && sums[i]) { if (from < 0) { from = i; ink = 0 } ink += sums[i]; gap = 0; continue }
      if (from >= 0 && (++gap > 22 || i === sums.length)) { const to = i - gap + 1; if (!best || ink > best[2]) best = [from, to, ink]; from = -1; gap = 0 }
    }
    return best
  }
  for (const [n, it] of items.entries()) {
    try {
      const cx = (n % cols) * cell, cy = Math.floor(n / cols) * cell, room = cell - 4
      const m = Math.max(it.w, it.h) * .6, x0 = -m, y0 = -m, side = Math.max(it.w, it.h) + 2 * m
      eye.clearRect(0, 0, P, P)
      eye.drawImage(await load(wrap(it.body, x0, y0, side, side, P, P)), 0, 0)
      const d = eye.getImageData(0, 0, P, P).data, xs = new Array(P).fill(0), ys = new Array(P).fill(0)
      for (let y = 0; y < P; y++) for (let x = 0; x < P; x++) if (d[(y * P + x) * 4 + 3] > 20) { xs[x]++; ys[y]++ }
      const a = span(xs), b = span(ys)
      if (!a || !b) { bad.push(it.id); continue }
      const u = side / P, bx = x0 + (a[0] - 1) * u, by = y0 + (b[0] - 1) * u, bw = (a[1] - a[0] + 2) * u, bh = (b[1] - b[0] + 2) * u, k = room / Math.max(bw, bh)
      out.drawImage(await load(wrap(it.body, bx, by, bw, bh, bw * k, bh * k)), cx + (cell - bw * k) / 2, cy + (cell - bh * k) / 2)
    } catch (e) { bad.push(it.id) }
  }
  const blob = await sheet.convertToBlob({ type: 'image/webp', quality: .8 }), buf = new Uint8Array(await blob.arrayBuffer())
  let s = ''
  for (let i = 0; i < buf.length; i += 32768) s += String.fromCharCode(...buf.subarray(i, i + 32768))
  return [btoa(s), bad]
}'''


def hero_items():
    """摩尔勇士的物品：图标在 res/items，名字和分类在三份配置表里。编号加 7000000，免得和页游撞。"""
    res, names = src.HERO / 'res', {}
    for f in ('itemInfo.xml', 'equips.xml', 'cloth.xml'):
        text = re.sub(r'<!--.*?-->', '', (res / 'config_embed' / f).read_text('utf8', errors='ignore'), flags=re.S)
        for k in re.finditer(r'<Kind\b([^>]*)>(.*?)</Kind>', text, re.S):
            g = re.search(r'Name="([^"]*)"', k[1])[1]
            for i, n in re.findall(r'<Item\b[^>]*?\bID="(\d+)"[^>]*?\bName="([^"]*)"', k[2]):
                names.setdefault(int(i), (n.strip(), g))
    groups = {}
    for i, (n, g) in sorted(names.items()):
        at = next((d for d in ('collection/icon', 'cloth/icon', 'commodity') if (res / 'items' / d / f'{i}.swf').exists()), None)
        if at and n:
            groups.setdefault(HERO_GROUPS.get(g, g), []).append((7000000 + i, n, f'hero:{at}/{i}'))
    return groups


def art(item):
    """一件物品的画面：矢量去掉舞台底色，位图直接转成内嵌地址。"""
    no, _name, where = item
    if where.startswith('hero:'):
        svg, (x, y, w, h) = flash.Swf(src.HERO / 'res/items' / f'{where[5:]}.swf').still(None, 0, pad=0)
        return dict(id=no, body=f'<g transform="translate({-x:g} {-y:g})">{svg[svg.index(">") + 1:svg.rindex("</svg>")]}</g>', w=w, h=h)
    t = (CACHE / where / f'{no}.swf' / '1.svg').read_text()
    head = re.search(r'<svg[^>]*>', t)
    w, h = (float(re.search(rf'\b{k}="([\d.]+)', head[0])[1]) for k in ('width', 'height'))
    body = t[head.end():t.rindex('</svg>')]
    body = re.sub(r'<rect (?=[^>]*\bwidth="(?:%s(?:px)?|100%%)")(?=[^>]*\bheight="(?:%s(?:px)?|100%%)")[^>]*/>' % tuple(re.escape(re.search(rf'\b{k}="([\d.]+)', head[0])[1]) for k in ('width', 'height')), '', body)
    return dict(id=no, body=body, w=w, h=h)


def draw(jobs):
    from playwright.sync_api import sync_playwright

    bad = []
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page()
        for file, items in jobs:
            data, lost = pg.evaluate(DRAW, [[art(i) for i in items], CELL, COLS])
            (ROOT / 'src/assets/items' / file).write_bytes(base64.b64decode(data))
            bad += lost
        b.close()
    print(json.dumps(bad))


def export(folder):
    if not (CACHE / folder).exists():
        (CACHE / folder).mkdir(parents=True)
        subprocess.run([src.JAVA, '-Xmx3g', '-jar', str(src.FFDEC), '-onerror', 'ignore', '-select', '1', '-format', 'frame:svg', '-export', 'frame', str(CACHE / folder), str(src.CN / folder.replace('.', '/'))],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)


def save(edition, table):
    """换掉这个版本的名单，别的版本原样留着；样式跟着重写。table：每张雪碧图一行 (分类, [(编号, 名字)])。"""
    old = DATA.read_text() if DATA.exists() else '= []'
    rows = [r for r in json.loads(old[old.index('= [') + 2:]) if r[0] != edition]
    rows += [[edition, g, '|'.join(f'{no}:{name.replace("|", "")}' for no, name in part)] for g, part in table]
    rows.sort(key=lambda r: ORDER.index(r[0]))  # 稳定排序，同一版本里的先后不变
    DATA.write_text('// 由 tools/item_sheets.py 与 tools/mobile_items.py 生成，勿手改。每行是一张雪碧图：版本、分类、「编号:名字」用竖线隔开。\nexport const sheets: readonly (readonly [edition: \'page\' | \'mobile\' | \'hero\', group: string, items: string])[] = '
                    + json.dumps(rows, ensure_ascii=False, indent=0) + '\n')
    css, n = [], {}
    for e, _, text in rows:
        k = n[e] = n.get(e, -1) + 1
        css.append(f'.mk-thing-{e[0]}{k}{{background-image:url(../assets/items/{e[0]}{k:03d}.webp);background-size:{COLS}00% {-(-(text.count("|") + 1) // COLS)}00%}}\n')
    (ROOT / 'src/styles/items.css').write_text('/* 由 tools/item_sheets.py 与 tools/mobile_items.py 生成，勿手改 */\n.mk-thing { display: inline-block; flex: none; vertical-align: middle; background-repeat: no-repeat; }\n' + ''.join(css))


def page_items():
    """页游物品：{分类: [(编号, 名字, 图标目录)]}。"""
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(export, DIRS))
    where = {}
    for d in DIRS:
        for p in (CACHE / d).iterdir():
            if re.fullmatch(r'\d+\.swf', p.name) and int(p.name[:-4]) not in BLANK and (p / '1.svg').exists():
                where.setdefault(int(p.name[:-4]), d)
    table, kinds = (src.REPO / 'MoleRosetta/server/mole/online/conf/items.xml').read_text('utf8'), {}
    for m in re.finditer(r'<Kind\b([^>]*)>(.*?)</Kind>', table, re.S):
        kinds.setdefault(re.search(r'\bName="([^"]*)"', m[1])[1], {}).update({int(i): n.strip() for i, n in re.findall(r'<Item\b[^>]*?\bID="(\d+)"[^>]*?\bName="([^"]*)"', m[2])})
    # 服务端的表缺了后几年的东西，用 2016 年客户端的表补上
    known = {i for t in kinds.values() for i in t}
    for v in json.load(gzip.open(src.REPO / 'MoleRosetta/docs/data/client2016/items2016.json.gz', 'rt', encoding='utf-8')).values():
        if isinstance(v, dict) and str(v.get('id', '')).isdigit() and int(v['id']) not in known and re.sub('待定|不用孵蛋的坐骑', '', v.get('name') or '').strip():
            kinds.setdefault((v.get('typeObject') or {}).get('name') or '其他', {})[int(v['id'])] = v['name'].strip()
    home = {k: g for g, ks in GROUPS.items() for k in ks.split()}
    groups = {g: {} for g in [*GROUPS, '其他']}
    for k, items in kinds.items():
        groups[home.get(k, '其他')].update({i: (i, n, where[i]) for i, n in items.items() if i in where and n})
    return {g: [items[i] for i in sorted(items)] for g, items in groups.items()}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for edition in sys.argv[1:] or ('page', 'hero'):
        table, jobs = [], []
        for g, items in (hero_items() if edition == 'hero' else page_items()).items():
            for i in range(0, len(items), COLS * COLS):
                part = items[i:i + COLS * COLS]
                jobs.append((f'{edition[0]}{len(jobs):03d}.webp', part))
                table.append((g, [(no, name) for no, name, _ in part]))
        for f in OUT.glob(f'{edition[0]}*.webp'):
            f.unlink()
        run = [subprocess.Popen([sys.executable, __file__, '--part'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) for _ in range(4)]
        with ThreadPoolExecutor(4) as pool:
            bad = [x for r in pool.map(lambda a: a[1].communicate(json.dumps(jobs[a[0]::4]))[0], enumerate(run)) for x in json.loads(r or '[]')]
        save(edition, table)
        size = sum(f.stat().st_size for f in OUT.glob(f'{edition[0]}*.webp')) / 1048576
        print(f'{edition} 物品 {sum(len(p) for _, p in jobs)} 件，雪碧图 {len(jobs)} 张 {size:.1f}MB，画不出来的 {len(bad)} 件', bad[:20])


if __name__ == '__main__':
    draw(json.load(sys.stdin)) if '--part' in sys.argv else main()
