"""摩尔勇士的精灵和角色立绘：从 hero.61.com 镜像的 swf 直接出图，连同地图的名单。
原件全是 Flash 矢量，直接出 SVG，放多大都不糊。名字、属性、描述取自客户端自带的 beasts_pets.xml 与 maps.xml。
产物：src/assets/heroart/{pet,npc}/*、src/hero-data.ts、src/styles/hero-art.css；地图的画面归 live_scenes.py。
用法：python3 tools/hero_art.py
"""
import json
import re
import shutil
import sys
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import flash  # noqa: E402
import kit_sources as src  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'src/assets/heroart'  # 不叫 hero：build_kit 会清空以版本命名的目录
# 立绘文件里每一帧是一种表情，剧情台词前面的编号指定用哪一帧；多数照这个对应，个别角色的另有所指，见 FEEL
MOOD = {2: 'happy', 3: 'laugh', 4: 'worried', 5: 'proud', 6: 'angry', 7: 'wow', 8: 'excited', 9: 'doubt', 10: 'alt'}
FEEL = {}  # {编号: {第几帧: 表情，空的不收}}
for _row_ in """1 5=laugh 6= 10=|6 9=alt|7,46 2=ask|8 4=|12 2=shy 4=alt 6=cry 7=ask 8=serious|13 5=serious 7=angry 8=laugh|14 2=love|15 3=alt|16 5=doubt 7=alt|17 3=alt|18 2=alt 5=happy|20 7=ask|25,560 9=alt
26 5=love|27 4=serious 6=worried 7=excited|28,357 3=excited 9=serious|31 7=cry|32 3=ask|33 2=worried 6=serious|34 2=shy 4=sad|36 4=sad|39 5=happy 9=shy|51 4=wow|58 3=alt 4=|111 2=excited 3=alt|301 6=worried|304,1048 2=worried
310,315,324,333,334,353,356,815,816,1016,1021,8131,8141,8151,8161,80601,80602,80701,80702,80801,80802,80901,80902 2=alt|313 2=alt 3=|315 3=excited|319 4=wow|326 2=wow|333,353 3=|366 4=excited|359 2=shy 3=happy|410 6=
500 3=alt|703 2=alt 3=shy 4=|813 2=sleepy|998 5=doubt 6=cry 7=excited|102 3=excited""".replace('\n', '|').split('|'):
    _who, *_set = _row_.split()
    for _n in _who.split(','):
        FEEL.setdefault(_n, {}).update({int(k): v for k, _, v in (x.partition('=') for x in _set)})
RACE = ('人型', '昆虫', '植物', '特殊', '龙', '野兽', '飞行', '不死', '金属', '恶魔')
# 地图名里带问号的是客户端占位，没做出来的地方
PLACEHOLDER = re.compile(r'[?？]{2,}|^(测试|临时)')
# 有画面但客户端没写名字的地图；同一处的另几张有名字就沿用，其余留空，组件里按编号显示
NAMELESS = {'30106': '时间缝隙', '30107': '时间缝隙', '30108': '时间缝隙', '30122': '时间缝隙', '21504': '风之洞穴', '21505': '风之洞穴', '21506': '风之洞穴', '22105': '克拉斯外滩', '11409': '时光井底',
            **dict.fromkeys('10000 11223 11506 11606 11607 11608 11609 31614 31615 31616 31618 31619 31620 31621 31622 31623 31624 31625'.split(), '')}


def pets():
    """精灵：图鉴图配 beasts_pets.xml 的名字、种族、四属性。"""
    root = ET.fromstring(re.sub(r'&(?!(amp|lt|gt|quot|apos);)', '&amp;', (src.HERO / 'res/config_embed/beasts_pets.xml').read_text('utf8', errors='replace')))
    rows = []
    for t in root.iter('Type'):
        no, name = t.get('ID'), (t.get('Name') or '').strip()
        art = src.HERO / f'res/bookIcon/rarepet/{no}.swf'
        if not name or not art.exists():
            continue
        desc = re.sub(r'\s+', ' ', (t.get('Desc') or '').strip())
        rows.append((no, name, RACE[int(t.get('Race') or 0)] if (t.get('Race') or '0').isdigit() else '',
                     [int(t.get(k) or 0) for k in ('Earth', 'Water', 'Fire', 'Wind')],
                     '' if desc in ('暂无资料', '') else desc, art))
    return rows


def maps():
    """地图：maps.xml 的中文名；没做出来的占位地名不收。画面由 live_scenes.py 另外画。"""
    root = ET.fromstring((src.HERO / 'res/config_embed/maps.xml').read_text('utf8', errors='replace'))
    area = {}
    for a in ET.fromstring((src.HERO / 'res/config_embed/mapArea.xml').read_text('utf8', errors='replace')).iter('area'):
        area[a.get('id')] = (a.get('name') or '').strip()
    rows = []
    for m in root.iter('Map'):
        no, name = m.get('ID'), (m.get('Name') or '').strip()
        if name and not PLACEHOLDER.search(name) and (src.HERO / f'res/map/{no}.swf').exists():
            rows.append((no, name, area.get(m.get('Area'), '')))
    return [*sorted(rows, key=lambda r: int(r[0])), *((no, name, '') for no, name in sorted(NAMELESS.items()))]


def npc_names():
    """官方名字抄在 hero_names.txt 里；配音表和商店表的注释里还写着身份，例如「近卫士兵长·宾德」。返回 {编号: (名字, 身份)}。"""
    rows = (Path(__file__).parent / 'hero_names.txt').read_text('utf8').split('\n', 1)[1].replace('\n', '|').strip('|').split('|')
    job = {}
    t = (src.HERO / 'res/config_embed/npcSound.xml').read_text('utf8', errors='replace')
    for no, full in re.findall(r'<Npc\s+ID="(\d+)"\s*/>\s*<!--\s*([^->]+?)\s*-->', t):
        if '·' in full:
            job.setdefault(no, full.split('·')[0].strip())
    return {no: (name, '' if name.startswith(job.get(no, '')) else job[no]) for no, name in (r.split(' ', 1) for r in rows)}


def npcs():
    """角色立绘：[(编号, 名字, 身份, 文件)]。"""
    named = npc_names()
    return [(p.stem, *named[p.stem], p) for p in sorted((src.HERO / 'res/npc/illustration').glob('*.swf'), key=lambda p: int(re.sub(r'\D', '', p.stem) or 0)) if p.stem in named]


def faces(job):
    """一位角色的全部表情，各按自己的范围出图。返回 (编号, {表情: (文件名, 左, 上, 宽, 高)})，坐标都从注册点量起。"""
    no, *_, path = job
    swf = flash.Swf(path)
    swf.fps = 25
    book = swf.find('item')  # 人物本身；同一个文件里的 itemName 是名牌
    pages, seen = [], set()
    for i, f in enumerate(swf.sprites[book].frames):
        key = tuple(sorted((d, q.char, q.m) for d, q in f.items()))
        if key and key not in seen:
            seen.add(key)
            pages.append((book, i))
    use = {}
    for k, (c, i) in enumerate(pages):
        mood = '' if k == 0 else FEEL.get(no, {}).get(i + 1, MOOD.get(i + 1, ''))
        if (k and not mood) or mood in use:
            continue
        svg, b = swf.still(c, i)
        if b[2] > 2 and b[3] > 2:
            name = f'{no}-{mood}' if mood else no
            (OUT / 'npc' / f'{name}.svg').write_text(svg)
            use[mood] = name, *b
    return (no, use) if '' in use else None


def portrait(job):
    """精灵图鉴图。返回 (编号, {'': (文件名, 左, 上, 宽, 高)})。"""
    no, path = job
    swf = flash.Swf(path)
    swf.fps = 25
    svg, box = swf.still()
    if box[2] < 2 or box[3] < 2:
        return None
    (OUT / 'pet' / f'{no}.svg').write_text(svg)
    return no, {'': (no, *box)}


TIGHT = """async (list) => {
  const out = []
  for (const text of list) {
    const i = new Image()
    i.src = URL.createObjectURL(new Blob([text], { type: 'image/svg+xml' }))
    await i.decode()
    const k = 480 / Math.max(i.naturalWidth, i.naturalHeight), w = Math.ceil(i.naturalWidth * k), h = Math.ceil(i.naturalHeight * k)
    const g = new OffscreenCanvas(w, h).getContext('2d', { willReadFrequently: true })
    g.drawImage(i, 0, 0, w, h)
    URL.revokeObjectURL(i.src)
    const d = g.getImageData(0, 0, w, h).data
    let x0 = w, y0 = h, x1 = 0, y1 = 0
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (d[(y * w + x) * 4 + 3] > 10) { x0 = Math.min(x0, x); x1 = Math.max(x1, x + 1); y0 = Math.min(y0, y); y1 = Math.max(y1, y + 1) }
    out.push([x0 / w, y0 / h, x1 / w, y1 / h])
  }
  return out
}"""


def tighten(kind, rows):
    """原件里常带着看不见的底板，按实际画出来的笔画把范围收紧。"""
    from playwright.sync_api import sync_playwright
    flat = [(use, mood) for _, use in rows for mood in use]
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page()
        for i in range(0, len(flat), 60):
            part = flat[i:i + 60]
            files = [OUT / kind / f'{use[mood][0]}.svg' for use, mood in part]
            for (use, mood), f, (x0, y0, x1, y1) in zip(part, files, pg.evaluate(TIGHT, [f.read_text() for f in files])):
                name, x, y, w, h = use[mood]
                x, y, w, h = x + w * x0 - .5, y + h * y0 - .5, w * (x1 - x0) + 1, h * (y1 - y0) + 1
                f.write_text(re.sub(r'width="[^"]*" height="[^"]*" viewBox="[^"]*"', f'width="{w:.1f}" height="{h:.1f}" viewBox="{x:.1f} {y:.1f} {w:.1f} {h:.1f}"', f.read_text(), count=1))
                use[mood] = name, round(x, 1), round(y, 1), round(w, 1), round(h, 1)
        b.close()
    return dict(rows)


def main():
    pet, world, who = pets(), maps(), npcs()
    shutil.rmtree(OUT, ignore_errors=True)
    for k in ('pet', 'npc'):
        (OUT / k).mkdir(parents=True)
    with ProcessPoolExecutor(3) as pool:
        beasts = [r for r in pool.map(portrait, [(r[0], r[-1]) for r in pet], chunksize=8) if r]
        people = [r for r in pool.map(faces, who, chunksize=8) if r]
    beasts, people = tighten('pet', beasts), tighten('npc', people)
    pet = [r for r in pet if r[0] in beasts]
    who = [r for r in who if r[0] in people]
    once, same = {}, set()  # 换个编号又用一遍的画面只留一份；连名字都一样的，后面那几个编号不收
    for no, name, *_ in who:
        for mood, (file, *box) in list(people[no].items()):
            f = OUT / 'npc' / f'{file}.svg'
            first = once.setdefault(f.read_bytes(), file)
            if first != file:
                f.unlink()
                people[no][mood] = first, *box
        look = name, tuple(sorted((mood, v[0]) for mood, v in people[no].items()))
        if look in same:
            del people[no]
        same.add(look)
    who = [r for r in who if r[0] in people]
    (ROOT / 'src/hero-data.ts').write_text(
        '// 由 tools/hero_art.py 生成，勿手改。摩尔勇士的精灵、地图、角色立绘。\n'
        '/** 精灵：编号、名字、种族、地水火风（0–10）、图鉴说明 */\n'
        'export const pets: readonly (readonly [id: string, name: string, race: string, element: readonly [number, number, number, number], desc: string])[] = [\n'
        + ',\n'.join(_row([r[0], r[1], r[2], r[3], r[4]]) for r in pet) + '\n]\n\n'
        '/** 地图：编号、名字、所属区域 */\n'
        'export const maps: readonly (readonly [id: string, name: string, area: string])[] = [\n'
        + ',\n'.join(_row(list(r[:3])) for r in world) + '\n]\n\n'
        '/** 角色立绘：编号、名牌上的名字、身份 */\n'
        'export const folks: readonly (readonly [id: string, name: string, job: string])[] = [\n'
        + ',\n'.join(_row(list(r[:3])) for r in who) + '\n]\n')
    # 立绘和地图并进部件体系（mkh-n-、mkh-s-），Npc 和 Scene 就能直接用；精灵走 clover-manor-ui/hero 入口
    css, parts = [], []
    for no, use in ((r[0], people[r[0]]) for r in who):
        _, x0, y0, *_ = use['']
        for mood, (file, x, y, w, h) in use.items():  # 表情比平常那张偏多少：叠上去时人不会挪位置
            name = f'{no}-{mood}' if mood else no
            css.append(f'.mkh-n-{name}{{--i:url(../assets/heroart/npc/{file}.svg);--iw:{w:g};--ih:{h:g};--u:1px{f";--fx:{x - x0:.4g};--fy:{y - y0:.4g}" if mood else ""}}}\n')
            parts.append(f'n-{name}')
    css += [f'.mkh-p-{no}{{--i:url(../assets/heroart/pet/{no}.svg);--iw:{w:g};--ih:{h:g}}}\n' for no, _, _, w, h in (beasts[r[0]][''] for r in pet)]
    parts += [f's-{r[0]}' for r in world]
    (ROOT / 'src/styles/hero-art.css').write_text(
        '/* 由 tools/hero_art.py 生成，勿手改。勇士的角色立绘和精灵。 */\n'
        '.mk-spirit { --k: calc(var(--s) / max(var(--iw), var(--ih))); display: inline-block; flex: none; vertical-align: middle;'
        ' width: calc(var(--iw) * var(--k)); height: calc(var(--ih) * var(--k)); background: var(--i) 0 0 / 100% 100% no-repeat; }\n'
        + ''.join(css))
    label = {f'n-{r[0]}': r[1] for r in who if r[1]} | {f's-{r[0]}': (f'{r[2]}·{r[1]}' if r[2] else r[1]) for r in world}
    (ROOT / 'src/assets/heroart/parts.json').write_text(json.dumps({'parts': parts, 'labels': label}, ensure_ascii=False))
    mb = sum(p.stat().st_size for d in OUT.iterdir() if d.is_dir() for p in d.iterdir()) / 1048576
    print(f'勇士：精灵 {len(pet)}，地图 {len(world)}，立绘 {len(who)}、表情 {sum(len(people[r[0]]) - 1 for r in who)} 张，共 {mb:.1f}MB')


def _row(v):
    return json.dumps(v, ensure_ascii=False)


if __name__ == '__main__':
    main()
