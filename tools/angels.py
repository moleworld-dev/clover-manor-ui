"""天使乐园的天使：种子先开出花苞，再长成幼年，最后变成两种大天使里的一种。全部直接从 SWF 转成矢量（flash.py）。

产物：
  src/assets/angels/<编号>.svg            静止图；种子另有一张 <编号>-bud.svg
  src/assets/angels/<编号>.svg.gz         动作图：种子 bud 花苞、young 幼年、sleep 打盹；长大的 stand 醒着、sleep 打盹
  src/assets/angels/<编号>-walk.svg.gz    八个方向的站和走，长大的里有一半多有
  src/styles/angels.css、src/angels-data.ts

用法：python3 tools/angels.py
原件：国服 resource/angelPark/items/swf。编号_1.swf 是格子里的样子，编号.swf（长大的）是变身后满地走的样子；名字和会长成谁取自官方物品表。
"""
import gzip
import json
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import kit_sources as src  # noqa: E402
from actors import items, lean, load, mirror, ways  # noqa: E402
from flash import IDENT, Clip, Layer, bind, mul  # noqa: E402

ROOT = src.HERE
FROM = src.CN / 'angelPark/items/swf'
OUT = ROOT / 'src/assets/angels'
SKIP = {1353218, 1354097, 1354162, 1353799}  # 前两只是快餐联名；一只官方还没起名；一只是拿来占位的奖品


def shot(clip, f, outer):
    """某个剪辑的某一帧，按外层的位置放好。"""
    out = {}
    for d, q in clip.frames[f].items():
        p = q.copy()
        p.m = mul(outer, q.m)
        out[d] = p
    return out


def moods(swf, clip, f):
    """阶段剪辑第 f 帧里面还分三种样子：不动、醒着、打盹。返回醒着和打盹两个场面；只画了一张的只有一个。"""
    for q in clip.frames[f].values():
        k = swf.sprites.get(q.char)
        if k is not None and len(k) == 3 and 0 in k.stops:
            return [shot(k, 1, q.m), shot(k, 2, q.m)]
    return [shot(clip, f, IDENT)]


def plant(swf, scenes):
    """几个场面拼成一条时间轴，一帧一个。"""
    c = Clip()
    c.frames = scenes
    swf.sprites[-1] = c
    return -1


def save(name, layers, base, axis=None):
    svg, boxes = bind(layers, base, axis=axis)
    if not svg:
        return None
    (OUT / f'{name}.svg.gz').write_bytes(gzip.compress(svg.encode(), 9, mtime=0))
    return boxes


def make(job):
    """画一只。返回 [编号, 宽, 高, 会不会动, 能不能走, 走的宽, 走的高]。"""
    no, seed = job
    file = next((p for p in (FROM / f'{no}_1.swf', FROM / f'{no}.swf') if p.exists()), None)
    swf = file and load(file, 24)
    top = swf and next((swf.sprites[q.char] for q in swf.root.frames[0].values() if q.char in swf.sprites and len(swf.sprites[q.char]) == 3), None)
    if not top:
        return None
    if seed:
        scenes = dict(zip(('bud', 'young', 'sleep'), [shot(top, 0, IDENT), *moods(swf, top, 1)]))
        base = ('bud', 'young')
    else:
        scenes, base = dict(zip(('stand', 'sleep'), moods(swf, top, 0))), ('stand',)
    c = plant(swf, list(scenes.values()))
    layer = Layer(swf, c, {n: ((i, i + 1), 'loop') for i, n in enumerate(scenes)})
    moves = '@keyframes' in swf.movie(c, frames=(0, 1))[0] or len(scenes) > 1
    boxes = save(no, [layer], base) if moves else bind([layer], base)[1]
    x, y, w, h = boxes['base']
    for name, f in (('-bud', 0), ('', 1)) if seed else (('', 0),):
        (OUT / f'{no}{name}.svg').write_text(swf.still(c, f, box=(x, y, x + w, y + h))[0])
    walk = None
    body = FROM / f'{no}.swf'
    if not seed and body.exists():
        swf = load(body, 24)
        c = next((c for c, k in swf.sprites.items() if 'left' in k.labels), None)
        if c is not None:
            acts = dict(sorted(ways(swf.sprites[c], name='walk').items(), key=lambda q: not q[0].startswith('stand')))
            layers = [Layer(swf, c, acts)]
            walk = save(f'{no}-walk', lean(layers), ('stand-down', 'stand-left'), mirror(layers))
    return [no, w, h, moves, bool(walk), *(walk['base'][2:] if walk else (0, 0))]


def main():
    book = {int(v['id']): v for v in items() if str(v.get('id', '')).isdigit()}
    have = {int(p.stem.split('_')[0]) for p in FROM.glob('135*.swf')}
    seeds = [n for n in range(1353201, 1353400) if n in have and n in book and n not in SKIP]
    grown = [n for n in range(1353401, 1354400) if n in have and n in book and n not in SKIP]
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir(parents=True)
    with ProcessPoolExecutor(3) as pool:
        done = [r for r in pool.map(make, [(n, True) for n in seeds] + [(n, False) for n in grown], chunksize=4) if r]
    made = {r[0] for r in done}
    rows, css = [], []
    for no, w, h, moves, walks, ww, wh in done:
        v = book[no]
        into = [[int(a), int(b)] for a, b in zip(str(v.get('Variate') or '').split(','), str(v.get('Probability') or '').split(',')) if a.strip().isdigit() and b.strip().isdigit() and int(a) in made]
        rows.append([no, v['name'].strip(), int(moves) + 2 * int(walks), into])
        live = f'--a:url(../assets/angels/{no}.svg.gz);' if moves else ''
        size = f'--aw:{w:g};--ah:{h:g}'
        css.append(f'.mk-an-{no}{{--i:url(../assets/angels/{no}.svg);{live}{size}}}')
        if no in set(seeds):
            css.append(f'.mk-an-{no}-bud{{--i:url(../assets/angels/{no}-bud.svg);{live}{size}}}')
        if walks:
            css.append(f'.mk-an-{no}-walk{{--a:url(../assets/angels/{no}-walk.svg.gz);--aw:{ww:g};--ah:{wh:g}}}')
    (ROOT / 'src/styles/angels.css').write_text('/* 由 tools/angels.py 生成，勿手改 */\n' + '\n'.join(css) + '\n')
    (ROOT / 'src/angels-data.ts').write_text('// 由 tools/angels.py 生成，勿手改。每行：编号、名字、1 会动 2 能走（相加）、种子会长成谁和机会（百分比）。\n'
                                             'export const angels: readonly (readonly [id: number, name: string, can: number, grows: readonly (readonly [id: number, chance: number])[]])[] = [\n'
                                             + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n]\n')
    mb = sum(p.stat().st_size for p in OUT.iterdir()) / 1048576
    print(f'{len(rows)} 只（种子 {len([r for r in rows if r[0] in set(seeds)])}），会动 {sum(r[2] & 1 for r in rows)}，能走 {sum(r[2] > 1 for r in rows)}，{mb:.1f}MB；没做出来 {sorted(set(seeds + grown) - made)}')
    print('没人能长成的大天使', len([n for n in grown if n in made and not any(n == a for r in rows for a, _ in r[3])]), '；种子没写会长成谁的', [r[1] for r in rows if r[0] in set(seeds) and not r[3]][:20])


if __name__ == '__main__':
    main()
