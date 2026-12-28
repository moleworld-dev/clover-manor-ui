"""庄园里种的和养的：作物、牧场动物、池塘里的鱼、会孵的蛋。全部直接从 SWF 转成矢量（flash.py）。

产物：
  src/assets/farm/<编号>.svg.gz    动作图，根元素的 data-a 决定露出哪一个
      作物：阶段[-bug][-dry]，比如 leaf、leaf-bug、leaf-bug-dry；前四个阶段才会生虫缺水
      动物：年纪-方向（走）、年纪-still-方向（站）；鱼和蛋只有 down 一个方向
  src/styles/farm.css、src/farm-data.ts

用法：python3 tools/farm.py
原件：国服 resource/home/seed/swf、farm/Animal/swf、farm/fish、farm/egg。名字、成长值、吃什么、收什么取自官方物品表。
"""
import gzip
import json
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import kit_sources as src  # noqa: E402
from actors import DIRS, items, lean, load, mirror  # noqa: E402
from angels import plant, shot  # noqa: E402
from flash import Clip, Layer, bind  # noqa: E402

ROOT = src.HERE
OUT = ROOT / 'src/assets/farm'
STAGES = ('seed', 'sprout', 'leaf', 'bloom', 'ripe', 'wither', 'gone')  # 原件第 1–7 帧；有的只画到枯萎
STATES = ('', '-bug', '-dry', '-bug-dry')  # 前四个阶段的小剪辑：好好的、生虫、缺水、又生虫又缺水
AGES = ('baby', 'young', 'adult')
SKIP = {1270075, 1230150}  # 前一只是电视台联名；后一种只画了一张苗
REST = 30  # 鱼跳完歇多少帧（每秒 24 帧）
HOME = {'crop': 'home/seed/swf', 'land': 'farm/Animal/swf', 'fish': 'farm/fish', 'egg': 'farm/egg'}


def hold(swf, q, k):
    """把放着的小剪辑换成只有第 k 帧的，位置、颜色、滤镜都不动。"""
    c = Clip()
    c.frames = [swf.sprites[q.char].frames[k]]
    no = -100 - len(swf.sprites)
    swf.sprites[no] = c
    p = q.copy()
    p.char = no
    return p


def length(swf, q):
    return len(swf.sprites[q.char]) if q.char in swf.sprites else 0


def crop(swf):
    top = swf.sprites[swf.find('seed_mc')]
    acts, scenes = [], []
    for f, stage in enumerate(STAGES[:len(top)]):
        for k, state in enumerate(STATES if f < 4 else STATES[:1]):
            acts.append(stage + state)
            scenes.append({d: hold(swf, q, k) if length(swf, q) == 4 and 0 in swf.sprites[q.char].stops else q for d, q in top.frames[f].items()})
    layers = [Layer(swf, plant(swf, scenes), {n: ((i, i + 1), 'loop') for i, n in enumerate(acts)})]
    return layers, tuple(acts), None, len(top)


def beast(swf, kind):
    """牧场动物每个年纪一个剪辑，里面前八帧是八个方向；鱼和蛋没有方向。"""
    named = swf.find('animal_mc')
    top = swf.sprites[named if named is not None else next(q.char for q in swf.root.frames[0].values() if q.char in swf.sprites)]
    ages = AGES if len(top) >= 3 else ('young', 'adult') if len(top) == 2 else ('adult',)
    acts, scenes = {}, []
    for f, age in enumerate(ages):
        put = top.frames[f]
        if kind != 'land':
            main = max(put.values(), key=lambda q: length(swf, q))  # 跳一次、晃一次的那段
            inner, n = swf.sprites[main.char], length(swf, main)
            still = round(n * .2) if kind == 'fish' else 0  # 鱼定在跃出水面那一格
            acts[f'{age}-still-down'] = ((len(scenes), len(scenes) + 1), 'still')
            scenes.append({d: hold(swf, q, still) if q is main else q for d, q in put.items()})
            if inner.stops & {n - 1}:  # 原件跳完就停，等代码不定时再叫；这里歇一会儿自己再来
                acts[f'{age}-down'] = ((len(scenes), len(scenes) + n + REST), 'loop')
                scenes += [shot(inner, k, main.m) for k in range(n)] + [{}] * REST
            else:
                acts[f'{age}-down'] = ((len(scenes), len(scenes) + 1), 'loop')
                scenes.append(dict(put))
            continue
        for i, d in enumerate(DIRS):
            at = (len(scenes), len(scenes) + 1)
            acts[f'{age}-{d}'], acts[f'{age}-still-{d}'] = (at, 'loop'), (at, 'still')
            scenes.append({n: hold(swf, q, i) if length(swf, q) >= 8 else q for n, q in put.items()})
    c = plant(swf, scenes)
    layers = [Layer(swf, c, acts)]
    if kind != 'land':
        return layers, ('adult-down',), None, len(ages)
    side = {f'stand-{d}': (acts[f'adult-still-{d}'][0], 'still') for d in ('left', 'right')}
    return lean(layers), ('adult-still-down', 'adult-still-left'), mirror([Layer(swf, c, side)]), len(ages)


def make(job):
    kind, no = job
    swf = load(src.CN / HOME[kind] / f'{no}.swf', 24)
    layers, base, axis, steps = crop(swf) if kind == 'crop' else beast(swf, kind)
    svg, boxes = bind(layers, base, axis=axis)
    if not svg:
        return None
    (OUT / f'{no}.svg.gz').write_bytes(gzip.compress(svg.encode(), 9, mtime=0))
    return kind, no, *boxes['base'][2:], steps


def main():
    book = {int(v['id']): v for v in items() if str(v.get('id', '')).isdigit()}
    todo, taken = [], set()
    for kind in ('crop', 'fish', 'egg', 'land'):  # 鱼在牧场目录里也有同号的文件，画的是占位的猪，所以先认鱼
        for p in sorted((src.CN / HOME[kind]).glob('*.swf')):
            no = int(p.stem) if p.stem.isdigit() else 0
            if no in book and no not in SKIP and no not in taken:
                taken.add(no)
                todo.append((kind, no))
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir(parents=True)
    with ProcessPoolExecutor(3) as pool:
        done = [r for r in pool.map(make, todo, chunksize=4) if r]
    lost = sorted({n for _, n in todo} - {r[1] for r in done})
    num = lambda v: int(v) if str(v).isdigit() and int(v) in book else 0  # noqa: E731
    crops, herd = [], []
    for kind, no, _, _, steps in done:
        v = book[no]
        grow = [int(x) for x in v.get('LevelArray') or [] if str(x).isdigit()]
        if kind == 'crop':
            name = (v.get('plantName') or v['name']).strip() or v['name'].strip()
            crops.append([no, name, steps, grow, num(v.get('Fruit'))])
        else:
            herd.append([no, v['name'].strip(), kind, steps, grow, num(v.get('Food')), num(v.get('Fruit')), (v.get('quantifier') or '').strip()])
    herd.sort(key=lambda r: r[0])
    (ROOT / 'src/styles/farm.css').write_text('/* 由 tools/farm.py 生成，勿手改 */\n' + ''.join(f'.mk-farm-{no}{{--a:url(../assets/farm/{no}.svg.gz);--aw:{w:g};--ah:{h:g}}}\n' for _, no, w, h, _ in done))
    rows = lambda t: ',\n'.join(json.dumps(r, ensure_ascii=False) for r in t)  # noqa: E731
    (ROOT / 'src/farm-data.ts').write_text(
        '// 由 tools/farm.py 生成，勿手改。\n/** 作物：编号、名字、画了几个阶段、成长值到多少进下一阶段、收什么（物品编号） */\n'
        'export const crops: readonly (readonly [id: number, name: string, steps: number, growth: readonly number[], fruit: number])[] = [\n' + rows(crops) + '\n]\n'
        '/** 动物：编号、名字、种类、画了几个年纪、成长值到多少进下一步、吃什么、收什么（物品编号）、量词 */\n'
        "export const herd: readonly (readonly [id: number, name: string, kind: 'land' | 'fish' | 'egg', steps: number, growth: readonly number[], food: number, fruit: number, unit: string])[] = [\n" + rows(herd) + '\n]\n')
    mb = sum(p.stat().st_size for p in OUT.iterdir()) / 1048576
    print(f'作物 {len(crops)}，动物 {len(herd)}，{mb:.1f}MB；没做出来 {lost}')


if __name__ == '__main__':
    main()
