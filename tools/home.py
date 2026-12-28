"""家里的东西：小屋家具、庄园摆设、小屋和餐厅的外观、餐厅的菜、海底养的。全部直接从 SWF 转成矢量（flash.py）。

产物：
  src/assets/home/<编号>.svg.gz          家具和摆设的动作图，动作名 d朝向s状态，都从 1 数
  src/assets/home/house-<编号>.svg.gz    小屋、餐厅从外面看，动作名 d朝向s1
  src/assets/home/dish-<编号>.svg.gz     菜：pan 空锅、raw 下料、cook 烹饪、done 出锅、burnt 烧糊、plate 装盘、eaten 吃剩
  src/assets/home/fish-<编号>.svg.gz     海底生物：年纪-动作，见 SWIM
  src/styles/home-art.css、src/home-data.ts（内景和地皮归 tools/rooms.py）

用法：python3 tools/home.py              全部重做
      python3 tools/home.py goods dish   只做这几类：goods 家具和摆设，house 外观，dish 菜，fish 海底生物，reef 海底摆设
      python3 tools/home.py --css        图不动，只重写样式和名单
原件：国服 resource/goods、home/item、oneBigStree、restaurant、siren。名字、分类、层级、烹饪时间取自官方物品表，鱼的速度、成长值和简介取自 siren/xml/cultivate.xml。
摆法和原版一样：根时间轴上 mc1 是影子，mc2 是本体，两个都停在「朝向」那一帧；mc2 里最底下那个剪辑停在「状态」那一帧，点一下换下一个。
"""
import gzip
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import kit_sources as src  # noqa: E402
from actors import items, load  # noqa: E402
from angels import plant, shot  # noqa: E402
from flash import Clip, Layer, Shape, bind, union  # noqa: E402

ROOT = src.HERE
OUT = ROOT / 'src/assets/home'
GOODS, YARD, DOORS = src.CN / 'goods/swf', src.CN / 'home/item/swf', src.CN / 'goods/BGinHome'
STREET, FOOD, SEA = src.CN / 'oneBigStree/swf', src.CN / 'restaurant/swf', src.CN / 'siren/swf'

# 别家的：任天堂的蘑菇和栗子怪；戴红盔的 YoYoMan；《滑头鬼之孙》的一家子和他们的屏风；赛尔号的机器人和 NoNo。161103、160498 和别的一模一样
SKIP = {161509, 161510, 161511, 160910, *range(161466, 161470), 161473, *range(1220439, 1220444),
        161103, 160498, 161047, 161053, 161056, 161063, 161064, 161067, 161068, 1220271, 1220272, 1220274, 1220275, 1220392, 1220393}
STAGES = ('pan', 'raw', 'cook', 'done', 'burnt', 'plate', 'eaten')
DYE = ('mole', 'petBody')  # 睡在床上的摩尔、玩玩具的拉姆能换颜色


def free(swf):
    """还没用过的元件号。"""
    swf.spare = getattr(swf, 'spare', -1000) - 1
    return swf.spare


def one(swf, *frames):
    """现做一个剪辑，通常只有一帧。"""
    c = Clip()
    c.frames = list(frames)
    no = free(swf)
    swf.sprites[no] = c
    return no


def swap(q, char):
    p = q.copy()
    p.char = char
    return p


def size(swf, q):
    return len(swf.sprites[q.char]) if q.char in swf.sprites else 0


def pieces(swf):
    """根时间轴上要画的东西：[(层, 摆放)]，不要点击区。"""
    return [(d, q) for d, q in swf.root.frames[0].items() if q.char not in swf.buttons and q.name not in ('btn', 'btnPanel')]


def states(swf, q):
    """这个剪辑分几种状态，每种是哪几帧。一帧一种；一路没有停、又长的是来回飘的动画，算一种；停在头一帧、后面一长串的，是「没动」和「动起来」两种。"""
    k = swf.sprites.get(q.char)
    n = len(k) if k else 1
    if n >= 10 and not k.stops:
        return [(0, n)]
    if n > 20 and k.stops == {0}:
        return [(0, 1), (1, n)]
    return [(i, i + 1) for i in range(n)]


def turn(swf, rows, d, s):
    """朝向 d、状态 s 的那一幕，都从 0 数。"""
    out = {}
    for depth, q in rows:
        if q.name in ('mc1', 'mc2') and q.char in swf.sprites:
            k = swf.sprites[q.char]
            frame = dict(k.frames[min(d, len(k) - 1)])
            if q.name == 'mc2' and frame:
                low = min(frame)
                spans = states(swf, frame[low])
                a, b = spans[min(s, len(spans) - 1)]
                if b - a < size(swf, frame[low]):
                    frame[low] = swap(frame[low], one(swf, *swf.sprites[frame[low].char].frames[a:b]))
            q = swap(q, one(swf, {k: x for k, x in frame.items() if seen(swf, x) > 10}))
        out[depth] = q
    return out


def seen(swf, q):
    """这件东西最浓的地方有多不透明，0 到 255。有些影子那层只放了一条几乎透明的线，看不见却会把范围撑大。"""
    memo = swf.__dict__.setdefault('_seen', {})
    if q.char not in memo:
        k = swf.sprites.get(q.char)
        s = None if k else swf.shape(q.char) if q.char in swf._raw or q.char in swf.shapes else None
        if k:
            memo[q.char] = max((seen(swf, x) for f in k.frames for x in f.values()), default=0)
        elif isinstance(s, Shape):
            memo[q.char] = max([f.color[3] if f.kind == 'solid' else 255 for a, _, _ in s.layers for f in a] + [255 if w.fill else w.color[3] for _, b, _ in s.layers for w in b], default=0)
        else:
            memo[q.char] = 255
    return memo[q.char] * q.cx[3] + q.cx[7]


def counts(swf, rows):
    """有几个朝向、每个朝向几种状态。"""
    main = next((q for _, q in rows if q.name == 'mc2' and q.char in swf.sprites), None)
    turns = max((size(swf, q) for _, q in rows if q.name in ('mc1', 'mc2')), default=1) or 1
    looks = [len(states(swf, f[min(f)])) for f in swf.sprites[main.char].frames if f] if main else [1]
    return turns, max(looks, default=1)


def blank(box):
    return not box or box[2] - box[0] < 3 or box[3] - box[1] < 3


def scenes(swf, extra=None):
    """全部朝向和状态。重复的、空白的去掉，剩下的重新编号。返回 [[一幕, …每种状态], …每个朝向]。"""
    rows = pieces(swf)
    turns, looks = counts(swf, rows)
    if extra:  # 状态不在 mc2 里，而是几个并排的剪辑轮流露面
        looks = len(extra)
        pick = lambda s: [(d, q) for d, q in rows if q.name not in extra or q.name == extra[s]]  # noqa: E731
    grid, seen = [], set()
    for d in range(turns):
        line, keys = [], []
        for s in range(looks):
            scene = turn(swf, pick(s) if extra else rows, d, s)
            svg, box = swf.movie(plant(swf, [scene]))
            line.append((scene, svg, box))
            keys.append(svg)
        if tuple(keys) in seen or not keys[0] or all(blank((0, 0, *b[2:])) for _, _, b in line):
            continue
        seen.add(tuple(keys))
        grid.append(line)
    if not grid:
        return []
    keep = []  # 有的文件多写了几帧一模一样的状态
    for s in range(looks):
        now = tuple(line[s][1] for line in grid)
        if now not in [k for _, k in keep] and any(now):
            keep.append((s, now))
    return [[line[s] for s, _ in keep] for line in grid]


def rect(b):
    return b[0], b[1], b[0] + b[2], b[1] + b[3]


def pack(swf, grid):
    """装进一张动作图。返回 (svg, 排版范围, 会不会动)。各朝向常常画在落脚点的两边，所以每个朝向各记一个排版框 data-base-d几：一样大，底边中点对齐，
    单独摆出来转身时不跳；差得离谱的（投影灯打出来的光）不参与定大小。"""
    line, acts = [], {}
    for d, row in enumerate(grid):
        for s, (scene, svg, _) in enumerate(row):
            if svg:
                acts[f'd{d + 1}s{s + 1}'] = ((len(line), len(line) + 1), 'loop')
                line.append(scene)
    svg, boxes = bind([Layer(swf, plant(swf, line), acts, dye=tuple(n for n in DYE if holds(swf, n)))])
    if not svg:
        return None
    own = {d: boxes[f'd{d}s1'] for d in range(1, len(grid) + 1) if f'd{d}s1' in boxes}
    fit = [b for b in own.values() if b[2] * b[3] <= 2.6 * own[1][2] * own[1][3]]
    w, h = max(b[2] for b in fit), max(b[3] for b in fit)
    base = {d: (round(x + bw / 2 - w / 2, 1), round(y + bh - h, 1), w, h) for d, (x, y, bw, bh) in own.items()}
    text = lambda v: ' '.join(f'{x:g}' for x in v)  # noqa: E731
    svg = re.sub(r' data-base="[^"]*"', f' data-base="{text(base[1])}"' + ''.join(f' data-base-d{d}="{text(v)}"' for d, v in base.items() if d > 1), svg, count=1)
    return svg, base[1], '@keyframes' in svg


def holds(swf, name):
    """用得到的剪辑里有没有叫这个名字的。"""
    return any(q.name == name for k in swf.sprites.values() for f in k.frames for q in f.values())


def goods(job):
    no, path = job
    swf = load(path, 24)
    grid = scenes(swf, ('mc_0', 'mc_1', 'mc_2') if no == 1220425 else None)
    got = grid and pack(swf, grid)
    if not got:
        return None
    svg, box, moves = got
    save(str(no), svg)
    return no, box, len(grid), len(grid[0]), moves, next((i + 1 for i, n in enumerate(DYE) if holds(swf, n)), 0)


def save(name, svg):
    (OUT / f'{name}.svg.gz').write_bytes(gzip.compress(svg.encode(), 9, mtime=0))


def centre(b):
    return b[0] + b[2] / 2, b[1] + b[3] / 2


def move(frame, x, y):
    """整幕平移，单位是像素。"""
    box = Clip()
    box.frames = [frame]
    return shot(box, 0, (1, 0, 0, 1, round(x * 20), round(y * 20)))


def door(job):
    """小屋和餐厅从外面看。餐厅的招牌上由程序填店名，字不取。"""
    no, path = job
    swf = load(path, 24)
    if path.parent == STREET:
        grid = [[(s, *swf.movie(plant(swf, [s])))] for s in [{d: q for d, q in swf.root.frames[0].items() if not q.name.startswith('__') and q.char not in swf.texts}]]
    else:
        grid = scenes(swf)
    got = grid and pack(swf, grid)
    if not got:
        return None
    save(f'house-{no}', got[0])
    name = next((q for q in swf.root.frames[0].values() if q.name == 'houseName'), None)
    sign = None
    if name:
        x, y = name.m[4] / 20, name.m[5] / 20  # 文本框是程序放的，原件里只有左上角；店面左右对称，宽度就是到中线的两倍
        sign = [round(x - got[1][0]), round(y - got[1][1]) - 9, round(-2 * x), 20]
    return no, got[1], len(grid), len(grid[0]), got[2], sign


def dish(job):
    """一道菜七个阶段。画布外头偶尔落着作者没删的参考图和小点，离锅太远的不要。"""
    no, path = job
    swf = load(path, 24)
    top = swf.sprites[next(q.char for q in swf.root.frames[0].values() if q.name == 'mc')]
    where = lambda q: rect(swf.still(one(swf, {1: q}), 0)[1])  # noqa: E731
    pot = None
    for f in (0, 5):
        for q in top.frames[f].values():
            pot = union(pot, where(q)) if pot is None or f == 0 or meets(where(q), pot, 30) else pot
    line = [{d: trim(swf, q, pot, where(q)) for d, q in fr.items() if meets(where(q), pot, 30)} for fr in top.frames[:7]]
    acts = {n: ((i, i + 1), 'loop') for i, n in enumerate(STAGES[:len(line)])}
    svg, boxes = bind([Layer(swf, plant(swf, line), acts)], tuple(n for n in acts if n not in ('done', 'burnt')))  # 出锅的光和糊了的烟往上飘，不算进排版
    save(f'dish-{no}', svg)
    return no, boxes['base'], len(line)


def trim(swf, q, pot, box):
    """参考图和菜合并成一个形状的，把离锅太远的那些边去掉。"""
    if q.char in swf.sprites or box[2] - box[0] < 3 * (pot[2] - pot[0]):
        return q
    a, b, c, d, e, f = q.m
    near = lambda p: meets(((a * p[0] + c * p[1] + e) / 20, (b * p[0] + d * p[1] + f) / 20) * 2, pot, 30)  # noqa: E731
    layers = [(fills, lines, [g for g in edges if near(g[3]) and near(g[5])]) for fills, lines, edges in swf.shape(q.char).layers]
    dots = [p for _, _, edges in layers for g in edges for p in (g[3], g[5])]
    no = free(swf)
    swf.shapes[no] = Shape((min(p[0] for p in dots), min(p[1] for p in dots), max(p[0] for p in dots), max(p[1] for p in dots)), layers)
    return swap(q, no)


def meets(a, b, gap):
    return a[0] < b[2] + gap and a[2] > b[0] - gap and a[1] < b[3] + gap and a[3] > b[1] - gap


AGES = ('baby', 'young', 'adult')
SWIM = {'': ('swim', 'loop'), '转': ('turn', 'once'), '吃': ('eat', 'once'), '濒死': ('weak', 'loop')}  # 原件的帧标签：左、左转、左吃、左濒死，后面跟着第几个年纪


def fish(job):
    """海底生物。每个动作停在自己那一帧，里面的小剪辑在动；原版按画面中心摆放。右边的动作是左边翻过来的，不存。"""
    no, path = job
    swf = load(path, 24)
    top = swf.sprites[next(iter(swf.root.frames[0].values())).char]
    marks = {m.groups(): f for k, f in top.labels.items() if (m := re.fullmatch(r'(左|右)(转|吃|濒死)?(\d?)', k))}
    steps = sorted({g for _, _, g in marks})
    line, acts = [], {}
    for i, g in enumerate(steps):
        x, y = centre(box := swf.still(one(swf, top.frames[marks['左', None, g]]), 0)[1])
        for (side, what, k), f in marks.items():
            if k == g and side == '左':
                name, mode = SWIM[what or '']
                acts[f'{AGES[i - len(steps)]}-{name}-left'] = ((len(line), len(line) + 1), mode)
                line.append(move(top.frames[f], -x, -y))
    svg, boxes = bind([Layer(swf, plant(swf, line), acts)], (-box[2] / 2, -box[3] / 2, box[2] / 2, box[3] / 2), axis=0)  # 成年静着时多大就排多大，甩出去的尾巴、棍子画到外面
    save(f'fish-{no}', svg)
    return no, boxes['base'], len(steps), int(any('weak' in a for a in acts))


def reef(job):
    """海底的摆设：只有一个样子，底边中点当作落脚点。"""
    no, path = job
    swf = load(path, 24)
    x, y, w, h = swf.still(None, 0)[1]
    svg, boxes = bind([Layer(swf, plant(swf, [move(dict(swf.root.frames[0]), -x - w / 2, -y - h)]), {'d1s1': ((0, 1), 'loop')})])
    save(str(no), svg)
    return no, boxes['base'], 1, 1, '@keyframes' in svg


CALL = {1633040: '黑珍珠', 1633041: '蓝珍珠'}  # 官方表里这两个名字填反了，图标和摆放图都是反的
KINDS = ('goods', 'house', 'dish', 'fish', 'reef')
MAKE = {'goods': goods, 'house': door, 'dish': dish, 'fish': fish, 'reef': reef}


def tasks():
    """每一类要做哪些：{类: [(编号, 文件)]}。小屋内景、庄园地皮由 rooms.py 做。"""
    book = {int(v['id']): v for v in items() if str(v.get('id', '')).isdigit()}

    def files(d, ok=lambda no: True):
        return {int(p.stem): p for p in sorted(d.glob('*.swf')) if p.stem.isdigit() and int(p.stem) in book and int(p.stem) not in SKIP and ok(int(p.stem))}
    kind = lambda no: int(book[no].get('Type') or 0)  # noqa: E731
    home, yard = files(GOODS, lambda n: kind(n) != 3), files(YARD, lambda n: kind(n) != 3)
    both = {**yard, **home, **{n: p for n, p in yard.items() if n // 10000 == 122}}  # 有些两边都放了一份，各用自己家的
    return book, {'goods': sorted(both.items()),
                  'house': [*files(DOORS).items(), *files(STREET, lambda n: int(book[n].get('Layer') or 0) != 2).items()],
                  'dish': list(files(FOOD).items()),
                  'fish': [(n, p) for n, p in files(SEA).items() if n < 1633000],
                  'reef': [(n, p) for n, p in files(SEA).items() if n >= 1633000]}


def run(job):
    kind, no, path = job
    try:
        return kind, MAKE[kind]((no, path))
    except Exception as e:  # noqa: BLE001
        return kind, (no, repr(e))


GROUP = {'home': {1: 'furniture', 2: 'appliance', 3: 'furniture', 4: 'other', 5: 'decor', 6: 'gift', 7: 'honor'}, 'yard': {1: 'decor', 4: 'furniture', 5: 'gift', 6: 'honor', 7: 'other'}}  # 两块仓库面板的页签各有各的编号
PLACE = {'home': {1: 'floor', 2: 'rug', 4: 'wall'}, 'yard': {4: 'yard', 6: 'lawn'}}


def main():
    want = [k for k in KINDS if k in sys.argv[1:]] or list(KINDS)
    OUT.mkdir(parents=True, exist_ok=True)
    book, todo = tasks()
    memo = src.CACHE / 'home.json'
    done = json.loads(memo.read_text()) if memo.exists() else {}
    if '--css' not in sys.argv:
        with ProcessPoolExecutor(4) as pool:
            got = list(pool.map(run, [(k, no, p) for k in want for no, p in todo[k]], chunksize=6))
        for k in want:
            rows = [r for q, r in got if q == k and r]
            done[k] = [r for r in rows if not isinstance(r[1], str)]
            print(k, len(done[k]), '出错', [r for r in rows if isinstance(r[1], str)], '没画出来', sorted({n for n, _ in todo[k]} - {r[0] for r in rows}))
        memo.write_text(json.dumps(done))
    keep = {(f'{r[0]}' if k in ('goods', 'reef') else f'{k}-{r[0]}') + '.svg.gz' for k in KINDS for r in done.get(k, [])}
    for f in OUT.iterdir():
        if f.name not in keep:
            f.unlink()
    css = [f'.mk-home-{r[0] if k in ("goods", "reef") else f"{k}-{r[0]}"}{{--a:url(../assets/home/{r[0] if k in ("goods", "reef") else f"{k}-{r[0]}"}.svg.gz);--aw:{r[1][2]:g};--ah:{r[1][3]:g}}}' for k in KINDS for r in done.get(k, [])]
    (ROOT / 'src/styles/home-art.css').write_text('/* 由 tools/home.py 生成，勿手改 */\n' + '\n'.join(css) + '\n')
    name = lambda no: CALL.get(no) or book[no]['name'].strip()  # noqa: E731
    rows = []
    for no, _, turns, looks, moves, tint in done.get('goods', []):
        side = 'yard' if no // 10000 == 122 else 'home'
        rows.append([no, name(no), GROUP[side].get(int(book[no].get('Type') or 0), 'other'), PLACE[side].get(int(book[no].get('Layer') or 0), 'yard' if side == 'yard' else 'floor'), turns, looks, int(moves), tint])
    rows += [[no, name(no), 'sea', 'sea', turns, looks, int(moves), 0] for no, _, turns, looks, moves in done.get('reef', [])]
    text = lambda t: ',\n'.join(json.dumps(r, ensure_ascii=False) for r in t)  # noqa: E731
    num = lambda no, k: int(book[no].get(k) or 0)  # noqa: E731
    pond = {}
    for tag in re.findall(r'<Fish .*?/>', (src.CN / 'siren/xml/cultivate.xml').read_text(encoding='utf-8-sig'), re.S):  # 有一行少了引号，不能当 XML 读
        e = dict(re.findall(r'(\w+)="([^"]*)"', tag))
        pond[int(e['ID'])] = int(e.get('Speed') or 3), [int(x) for x in e.get('LevelNum', '').split(',') if x], int(e.get('Star') or 0), e.get('Intro', '').strip()
    (ROOT / 'src/home-data.ts').write_text(
        '// 由 tools/home.py 生成，勿手改。\n'
        '/** 家具和摆设：编号、名字、分类、摆在哪儿、几个朝向、几种样子、会不会动、里面睡着玩着的谁能换颜色（1 摩尔、2 拉姆） */\n'
        "export const goods: readonly (readonly [id: number, name: string, group: 'furniture' | 'appliance' | 'decor' | 'gift' | 'honor' | 'other' | 'sea', place: 'floor' | 'rug' | 'wall' | 'yard' | 'lawn' | 'sea', turns: number, looks: number, moves: number, tint: number])[] = [\n" + text(rows) + '\n]\n'
        '/** 小屋和餐厅从外面看：编号、名字、几个朝向、餐厅招牌上写店名的地方 */\n'
        'export const houses: readonly (readonly [id: number, name: string, turns: number, sign: readonly number[] | null])[] = [\n' + text([no, name(no), turns, sign] for no, _, turns, _, _, sign in done.get('house', [])) + '\n]\n'
        '/** 菜：编号、名字、烧多少秒、出锅后多少秒会糊、一锅几份、几级能做 */\n'
        'export const menu: readonly (readonly [id: number, name: string, cook: number, burn: number, servings: number, level: number])[] = [\n' + text([no, name(no), num(no, 'NeedTimer'), num(no, 'Timeout'), num(no, 'Count'), num(no, 'Condition')] for no, _, _ in done.get('dish', [])) + '\n]\n'
        '/** 海底生物：编号、名字、画了几个年纪、有没有饿晕的样子、游得多快、长大要的成长值、几星、简介 */\n'
        'export const shoal: readonly (readonly [id: number, name: string, steps: number, faints: number, speed: number, growth: readonly number[], stars: number, intro: string])[] = [\n' + text([no, name(no), steps, faints, *pond.get(no, (3, [], 0, ''))] for no, _, steps, faints in done.get('fish', [])) + '\n]\n')
    print(f'共 {len(css)} 件，{sum(p.stat().st_size for p in OUT.iterdir()) / 1048576:.1f}MB')


if __name__ == '__main__':
    main()
