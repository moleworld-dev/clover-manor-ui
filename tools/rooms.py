"""能摆东西的地方：小屋内景、庄园地皮、餐厅内景、教室、海底。做法和 live_scenes.py 一样，拆成不动的背景、会动的、压在前面的三层。

产物：src/assets/scenes/room/<编号>[-第几间]-{back,live,front}.*、src/styles/rooms.css、src/rooms-data.ts

用法：python3 tools/rooms.py              全部重做
      python3 tools/rooms.py 160250      只做几处
      python3 tools/rooms.py --css       图不动，只重写样式和名单
原件：国服 resource/goods/swf（小屋）、home/item/swf（地皮）、oneBigStree/swf（餐厅、教室）、siren/swf/bg（海底）。舞台 960×560，双层小屋 960×1120。
根时间轴上只有画面那几层进游戏，剩下的是寻路用的色块和热区，不取。地块、灶台、餐台、餐桌的位置也从原件里读。
"""
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import kit_sources as src  # noqa: E402
import live_scenes as ls  # noqa: E402
from actors import items, load  # noqa: E402
from flash import Clip, mul  # noqa: E402

ROOT = src.HERE
FROM = {'house': src.CN / 'goods/swf', 'yard': src.CN / 'home/item/swf', 'restaurant': src.CN / 'oneBigStree/swf', 'sea': src.CN / 'siren/swf/bg'}
KEEP = {'house': ('bg', 'door'), 'yard': ('bg',), 'restaurant': ('bg_mc', 'control_mc', 'depth_mc', 'top_mc'), 'classroom': ('bg_mc', 'control_mc', 'depth_mc', 'top_mc'), 'sea': None}
TALL = {160419, 160611, 160641, 160724, 160772, 160807, 161187, 161226, 161245, 161336, 161383, 161414, 161462, 161475, 161489}  # 主程序里的双层房名单
SKIP = {161068, 161047, 160498}  # 头两处是赛尔号的；后一处叫地下密室，其实是件家具


class Place(ls.Map):
    skip = re.compile(r'^(shuo\d*|showGood|hit|type|test|mask)', re.I)  # 餐厅里 shuo 是空灶台上招呼人做菜的气泡

    def __init__(self, path, kind):
        super().__init__(path, 24)
        root = self.swf.root.frames[0]
        c = Clip()
        c.frames = [{d: q for d, q in root.items() if not KEEP[kind] or q.name in KEEP[kind]}]
        self.swf.root = c
        no = int(path.stem.split('_')[0])
        self.swf.stage = (960.0, 1120.0 if no in TALL and not path.stem.endswith('_2') else 560.0)

    def bubble(self, c, child):  # 招牌留着，只去掉上面由程序填的字
        return c in self.swf.texts and self.swf.texts[c][0] == 37


def spots(path, kind):
    """东西该摆在哪儿：{名字: [[左, 上], …]}，按原件里的号排。"""
    swf = load(path, 24)
    root = {q.name: q for q in swf.root.frames[0].values()}
    out = {}
    if kind == 'yard' and 'hitMC' in root:
        q = root['hitMC']
        out['plot'] = [mul(q.m, x.m)[4:] for _, x in sorted(swf.sprites[q.char].frames[0].items())]
    if kind == 'restaurant':
        q = root['depth_mc']
        for x in sorted(swf.sprites[q.char].frames[0].values(), key=lambda x: int(re.sub(r'\D', '', x.name or '') or 0)):
            m = re.fullmatch(r'(foodTable|table)(\d+)', x.name or '')
            if not m:
                continue
            at, inner = mul(q.m, x.m), swf.sprites[x.char].frames[0].values()
            if m[1] == 'table':  # 餐桌上另有一个放盘子的点
                plate = next(y for y in inner if y.name == 'foodMc')
                out.setdefault('table', []).append(mul(at, plate.m)[4:])
            else:  # 灶台、餐台各有一块看不见的占位，主程序把菜往左上挪一个占位的宽高
                x0, y0, x1, y1 = swf.shape(next(iter(inner)).char).bounds
                out.setdefault('stove' if int(m[2]) < 50 else 'counter', []).append((at[4] - (x1 - x0), at[5] - (y1 - y0)))
    return {k: [[round(x / 20), round(y / 20)] for x, y in v] for k, v in out.items()}


def every():
    """全部地方：[(代号, 文件, 种类, 编号, 第几间)]。"""
    book = {int(v['id']): v for v in items() if str(v.get('id', '')).isdigit()}
    out = []
    for kind in FROM:
        for p in sorted(FROM[kind].glob('*.swf')):
            m = re.fullmatch(r'(\d+)(?:_(\d))?', p.stem)
            no = int(m[1]) if m else 0
            v = book.get(no)
            if not v or no in SKIP or (kind == 'restaurant' and int(v.get('Layer') or 0) != 2) or (kind in ('house', 'yard') and int(v.get('Type') or 0) != 3) or (kind == 'yard') != (no // 10000 == 122):
                continue
            out.append((p.stem.replace('_', '-'), p, 'classroom' if kind == 'restaurant' and int(v['Type']) == 32 else kind, no, int(m[2] or 1)))
    return book, out


def make(job):
    code, path, kind = job
    return ls.layers(Place(path, kind), 'room', code)


def main():
    only = [a for a in sys.argv[1:] if not a.startswith('-')]
    book, todo = every()
    pick = [(c, p, k) for c, p, k, no, _ in todo if not only or str(no) in only or c in only]
    check = []
    if '--css' not in sys.argv:
        with ProcessPoolExecutor(4) as pool:
            done = [r for r in pool.map(make, pick, chunksize=2) if r]
        with ProcessPoolExecutor(3) as pool:
            check = [r for part in pool.map(ls.shoot, [done[i::3] for i in range(3)]) for r in part]
    css = ls.sheet('room', 'mk-room')
    (ROOT / 'src/styles/rooms.css').write_text('/* 由 tools/rooms.py 生成，勿手改。写法同 scenes.page.css */\n' + '\n'.join(css) + '\n')
    rows = {}
    for code, p, kind, no, nth in todo:
        r = rows.setdefault(no, [no, book[no]['name'].strip(), kind, 0, int(no in TALL), spots(p, kind)])
        r[3] = max(r[3], nth)
    (ROOT / 'src/rooms-data.ts').write_text(
        '// 由 tools/rooms.py 生成，勿手改。\n/** 能摆东西的地方：编号、名字、种类、有几间、是不是双层、东西该摆在哪儿（舞台上的左、上） */\n'
        "export const places: readonly (readonly [id: number, name: string, kind: 'house' | 'yard' | 'restaurant' | 'classroom' | 'sea', rooms: number, tall: number, spots: Readonly<Partial<Record<'plot' | 'stove' | 'counter' | 'table', readonly (readonly [x: number, y: number])[]>>>])[] = [\n"
        + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in rows.values()) + '\n]\n')
    size = sum(p.stat().st_size for p in (ls.OUT / 'room').glob('*')) / 1048576
    print(f'这次做了 {len(pick) if check else 0} 张；共 {len(rows)} 处 {len(css)} 张，会动的 {sum("--l" in r for r in css)} 张，{size:.1f}MB')
    print('对账最差的', [(n, round(a, 1), round(f, 1)) for _, n, a, f in sorted(check, key=lambda r: -r[3])[:10]])


if __name__ == '__main__':
    main()
