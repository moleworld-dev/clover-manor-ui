"""静态检查：类型、属性表、目录与演示一致、样式和图片完整、文字对比度。"""
import gzip
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from common import Check

ROOT = Path(__file__).resolve().parent.parent
c = Check('静态检查')


def sh(*cmd):
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    return r.returncode == 0, (r.stdout + r.stderr).strip()[-400:]


with ThreadPoolExecutor(2) as pool:
    types, props = pool.map(lambda a: sh(*a), (('npx', 'tsc', '--noEmit'), ('node', 'tools/gen_props.mjs', '--check')))
c.that(types[0], f'类型检查：{types[1]}')
c.that(props[0], f'属性表：{props[1]}')

catalog = (ROOT / 'playground/catalog.ts').read_text()
ids = re.findall(r"id: '([\w-]+)'", catalog)
demos = {p.stem for p in (ROOT / 'playground/demos').glob('*.tsx')}
c.that(set(ids) == demos, f'目录与演示不一致：{set(ids) ^ demos}')
table = json.loads((ROOT / 'playground/props.json').read_text())
wanted = {x for group in re.findall(r'props: \[([^\]]*)\]', catalog) for x in re.findall(r"'(\w+)'", group)}
c.that(wanted <= set(table), f'目录里引用了不存在的类型：{wanted - set(table)}')
src = ''.join((ROOT / f'src/{f}.tsx').read_text() for f in ('core', 'general', 'nav', 'input', 'display', 'feedback', 'game', 'wheel', 'book', 'kit', 'play', 'motion', 'items', 'creatures', 'actors', 'farm', 'home', 'news', 'hero', 'sounds'))
public = set(re.findall(r'export (?:function|const) ([A-Z]\w+)', src)) - {'KitContext', 'FieldContext', 'Float', 'Skin', 'Dot', 'Host', 'Motion', 'Actor'}
said = catalog + ''.join(p.read_text() for p in (ROOT / 'playground/demos').glob('*.tsx')) + (ROOT / 'playground/pages/start.tsx').read_text()
c.that(all(re.search(rf'\b{n}\b', said) for n in public), f'没有演示的组件：{[n for n in public if not re.search(rf"\b{n}\b", said)]}')

# 说明文档：版本号是现在的，中英两份一项对一项，链接和锚点都通
pkg, lock = (json.loads((ROOT / f).read_text()) for f in ('package.json', 'package-lock.json'))
version = pkg['version']
c.that(all(lock['packages'][''].get(k) == pkg.get(k) for k in ('version', 'devDependencies', 'peerDependencies')) and lock['version'] == version, 'package-lock.json 和 package.json 对不上，跑一次 npm install')


def plain(f):
    """去掉代码块的正文。"""
    return re.sub(r'^ *```.*?^ *```', '', (ROOT / f).read_text(), flags=re.S | re.M)


def anchors(f):
    """标题在 GitHub 上的锚点：转小写，去标点，空格变连字符。"""
    return {re.sub(r'[^\w\- ]', '', h.strip().lower()).replace(' ', '-') for h in re.findall(r'^#+ (.+)$', plain(f), re.M)}


for f in ('README', 'docs/assets', 'docs/pipeline'):
    pair = [f'{f}.md', f'{f}.en.md']
    shape = [[len(re.findall(p, plain(x), re.M)) for p in (r'^#+ ', r'^\|', r'^- ', r'^\d\. ')] + [(ROOT / x).read_text().count('```')] for x in pair]
    c.that(shape[0] == shape[1], f'{f} 中英两份对不上（标题、表格行、列表、步骤、代码块）：{shape}')
    for x in pair:
        for link in re.findall(r'\]\((?!https?:)([^)\s]+)\)', plain(x)):
            path, _, anchor = link.partition('#')
            to = ((ROOT / x).parent / path).resolve() if path else ROOT / x
            c.that(to.exists() and (not anchor or anchor in anchors(to.relative_to(ROOT))), f'{x} 的链接打不开：{link}')
        if f == 'README':
            c.that(f'gh release download v{version} ' in (ROOT / x).read_text() and f'./clover-manor-ui-{version}.tgz' in (ROOT / x).read_text(), f'{x} 里的版本号不是 {version}')

parts = json.loads((ROOT / 'playground/manifest.json').read_text())
linked = set()
for s, prefix in dict(page='mkp', boxy='mkb', round='mkr', mobile='mkm', hero='mkh').items():
    css = (ROOT / f'src/styles/parts.{s}.css').read_text()
    rules = [ln for ln in css.splitlines() if ln and not ln.startswith('/*')]
    c.that(all(ln.startswith(f'.{prefix}-') and ln.endswith('}') for ln in rules), f'parts.{s}.css 有断行的规则')
    c.that(len(rules) == sum(p['set'] == s and not p['file'].startswith('scenes/') for p in parts), f'parts.{s}.css 规则数与清单不符')
    linked |= set(re.findall(r'url\(\.\./assets/([^)]+)\)', css))
linked |= set(re.findall(r'url\(\.\./assets/([^)]+)\)', (ROOT / 'src/styles/items.css').read_text()))
# 会动的：场景、骨骼、演员、勇士立绘。每张图都有人用，每条样式都有图
for folder, sheets_ in dict(scenes=('scenes.page', 'scenes.hero', 'rooms'), home=('home-art',), news=('news-art',), rigs=('rigs',), actors=('actors.spirit', 'actors.creature', 'actors.folk', 'actors.lamu', 'actors.mole'), heroart=('hero-art',)).items():
    used = {re.split('[?#]', u)[0] for f in sheets_ for u in re.findall(r'url\(\.\./assets/([^)]+)\)', (ROOT / f'src/styles/{f}.css').read_text())}
    have = {p.relative_to(ROOT / 'src/assets').as_posix() for p in (ROOT / 'src/assets' / folder).rglob('*') if p.is_file() and p.name not in ('parts.json', '.DS_Store')}
    c.that(used <= have, f'{folder} 样式引用了不存在的图：{sorted(used - have)[:4]}')
    c.that(have <= used, f'{folder} 有没人用的图：{sorted(have - used)[:4]}')
sets = dict(re.findall(r"^  (\w+): '([^']*)',$", (ROOT / 'src/parts.ts').read_text(), re.M))
for s in ('page', 'hero'):
    drawn = set(re.findall(r'^\.mk[ph]-(s-[\w-]+)\{', (ROOT / f'src/styles/scenes.{s}.css').read_text() + (ROOT / f'src/styles/parts.{s}.css').read_text(), re.M))
    c.that({n for n in sets[s].split() if n.startswith('s-')} == drawn, f'{s} 场景名单和图对不上')
for f in (ROOT / 'src/assets/rigs').glob('*.json.gz'):
    d = json.loads(gzip.decompress(f.read_bytes()))
    c.that('idle' in d['acts'] and all(a['t'] > 0 and all(row[0] < len(d['nodes']) and row[1] < 10 for row in a['c']) for a in d['acts'].values()) and all(n[0] < i for i, n in enumerate(d['nodes'])), f'骨骼 {f.stem} 数据不对')
who = dict(re.findall(r"^  (\w+): '([^']*)',$", (ROOT / 'src/actors-data.ts').read_text(), re.M))
for k, v in who.items():
    c.that(set(v.split()) == {p.name[:-7] for p in (ROOT / 'src/assets/actors' / k).glob('*.svg.gz')}, f'{k} 名单和动作图对不上')
# 乐园天使：名单、样式、图三样对得上，种子长成的都在名单里
park = [json.loads(ln.rstrip(',')) for ln in (ROOT / 'src/angels-data.ts').read_text().splitlines() if ln.startswith('[1')]
want = {f'{r[0]}{x}' for r in park for x in ('.svg', *(('-bud.svg',) if r[3] else ()), *(('.svg.gz',) if r[2] & 1 else ()), *(('-walk.svg.gz',) if r[2] > 1 else ()))}
c.that(want == {p.name for p in (ROOT / 'src/assets/angels').iterdir() if p.name != '.DS_Store'}, '乐园天使的名单和图对不上')
c.that({f'angels/{f}' for f in want} == set(re.findall(r'url\(\.\./assets/([^)]+)\)', (ROOT / 'src/styles/angels.css').read_text())), '乐园天使的样式和图对不上')
c.that(len(park) > 380 and all(r[1] for r in park) and {n for r in park for n, _ in r[3]} <= {r[0] for r in park}, '乐园天使有没名字的，或长成的不在名单里')
# 作物和动物：名单、样式、图对得上，吃的收的都在物品图鉴里有名字
farm = [json.loads(ln.rstrip(',')) for ln in (ROOT / 'src/farm-data.ts').read_text().splitlines() if ln.startswith('[1')]
c.that({f'{r[0]}.svg.gz' for r in farm} == {p.name for p in (ROOT / 'src/assets/farm').iterdir() if p.name != '.DS_Store'} == {u.split('/')[-1] for u in re.findall(r'url\(\.\./assets/([^)]+)\)', (ROOT / 'src/styles/farm.css').read_text())}, '作物动物的名单、样式和图对不上')
c.that(len({r[0] for r in farm}) == len(farm) > 260 and all(r[1] for r in farm), '作物动物有重复编号或没名字')
c.that(all(len(r[3]) == 4 and r[3] == sorted(r[3]) and r[2] in (6, 7) for r in farm if len(r) == 5), '有作物的成长值不对')
# 家具、外观、菜、海底：名单和图对得上，每个朝向、每种样子都画了，别家的没混进来


def blocks(file):
    """生成的名单，按导出的名字分开。"""
    return {m[1]: [json.loads(ln.rstrip(',')) for ln in m[2].splitlines() if ln.startswith('[')] for m in re.finditer(r'export const (\w+)[^\n]*= \[\n(.*?)\n\]', (ROOT / file).read_text(), re.S)}


home = blocks('src/home-data.ts')
art = {p.name[:-7]: p for p in (ROOT / 'src/assets/home').glob('*.svg.gz')}
c.that({str(r[0]) for r in home['goods']} | {f'house-{r[0]}' for r in home['houses']} | {f'dish-{r[0]}' for r in home['menu']} | {f'fish-{r[0]}' for r in home['shoal']} == set(art), '家里的名单和图对不上')
c.that(all(len({r[0] for r in t}) == len(t) and all(r[1].strip() for r in t) for t in home.values()) and len(home['goods']) > 1700, '家里有重复编号或没名字的')
acts = {k: set(re.findall(r' data-([\w-]+)=', gzip.decompress(p.read_bytes())[:40000].decode(errors='ignore').split('<style>')[0])) for k, p in art.items()}
c.that(all(f'd{t}s1' in acts[str(r[0])] for r in home['goods'] for t in range(1, r[4] + 1)) and all(any(f'd{t}s{r[5]}' in acts[str(r[0])] for t in range(1, r[4] + 1)) for r in home['goods']), '有家具少画了朝向或样子')
c.that(all({'pan', 'raw', 'cook', 'done', 'burnt', 'plate', 'eaten'} <= acts[f'dish-{r[0]}'] for r in home['menu']) and [r[1] for r in home['menu'] if not (r[2] and r[3])] == ['五彩沙拉'], '有菜缺一步，或没写烧多久')  # 五彩沙拉官方表里就没写
c.that(all('adult-swim-left' in acts[f'fish-{r[0]}'] and (r[2] == 1 or 'baby-swim-left' in acts[f'fish-{r[0]}']) and r[4] > 0 and ('adult-weak-left' in acts[f'fish-{r[0]}']) == bool(r[3]) for r in home['shoal']), '有海底生物缺动作')
c.that(not {161509, 161510, 161511, 160910, 161473, 161068, 1220439, 1220443} & {r[0] for t in home.values() for r in t}, '混进了别家的东西')
rooms_ = blocks('src/rooms-data.ts')['places']
codes = set(re.findall(r'^\.mk-room-([\w-]+)\{', (ROOT / 'src/styles/rooms.css').read_text(), re.M))
c.that({f'{r[0]}-{i + 1}' if r[3] > 1 else str(r[0]) for r in rooms_ for i in range(r[3])} == codes and len(rooms_) > 170, '能摆东西的地方，名单和图对不上')
c.that(all(0 <= x <= 960 and 0 <= y <= 1120 for r in rooms_ for t in r[5].values() for x, y in t) and all(r[5].get('stove') and r[5].get('counter') for r in rooms_ if r[2] == 'restaurant'), '有位置落在画面外，或餐厅没有灶台')
# 时报：版面的每块地方都在纸上，头版的期号不重
paper = (ROOT / 'src/news-data.ts').read_text()
looks = {k: json.loads(v) for k, v in re.findall(r'^  "([\w-]+)": (\{.*\})', paper, re.M)}
inside = lambda b, s: -1 <= b[0] and -1 <= b[1] and b[0] + b[2] <= s[0] + 1 and b[1] + b[3] <= s[1] + 1  # noqa: E731
c.that(len(looks) == 17 and all(inside(v[k], v['size']) for v in looks.values() for k in ('body', 'date', 'extra', 'hole', 'prev', 'next', 'close') if k in v) and all(inside(t, v['size']) and len(t) == 8 for v in looks.values() for t in v['tabs']), '时报有地方画到纸外面')
c.that(all('next' in v and 'close' in v for v in looks.values()), '时报有版面缺翻页或关闭')
print_ = blocks('src/news-data.ts')['issues']
c.that(len({r[0] for r in print_}) == len(print_) > 300 and not {274, 307, 308} & {r[0] for r in print_} and all(not r[3] or re.fullmatch(r'20\d\d-\d\d-\d\d', r[3]) for r in print_), '头版期号重复、日期不对，或收了不该收的')
c.that([r[3] for r in print_ if r[3]] == sorted(r[3] for r in print_ if r[3]), '头版日期和期号的先后不一致')
# 单独的入口各有样式，类名不能和别的组件撞上：招牌叫过 mk-sign，一引入家具样式「连续签到」就点不动了
names_in = {f.name: set(re.findall(r'(?<![\w-])mk-[\w-]+', f.read_text())) for f in (ROOT / 'src').glob('*.tsx')}
for entry in ('home', 'news', 'farm', 'actors', 'creatures', 'items', 'sounds'):
    text = re.sub(r'/\*.*?\*/|\{[^{}]*\}', '', (ROOT / f'src/styles/{entry}.css').read_text(), flags=re.S)
    clash = {n: f for n in set(re.findall(r'\.(mk-[\w-]+)', text)) - {'mk-actor', 'mk-art', 'mk-root'} for f, all_ in names_in.items() if f != f'{entry}.tsx' and n in all_}
    c.that(not clash, f'{entry}.css 的类名和别的组件撞了：{clash}')
# 动图里的动画名要以字母开头，不然浏览器整条不认：摩尔的衣服就这样坏过，站着没事，一走全乱
odd = []
for p in (ROOT / 'src/assets').rglob('*.svg*'):
    text = (gzip.decompress(p.read_bytes()) if p.suffix == '.gz' else p.read_bytes()).decode(errors='ignore')
    if '@keyframes' in text:
        made = set(re.findall(r'@keyframes ([^\s{]+)', text))
        if any(not re.match(r'[A-Za-z_]', k) for k in made) or set(re.findall(r'animation:([\w-]+)', text)) - made - {'none'}:
            odd.append(p.name)
c.that(not odd, f'动画名不合法或没定义：{odd[:4]}（共 {len(odd)}）')
# 动画片段：每段正好在一组里，分组和部件清单一致
sets_ = json.loads(re.search(r'clipSets[^=]*= (\{.*\})', (ROOT / 'src/parts.ts').read_text()).group(1))
for s, groups in sets_.items():
    all_ = [n for _, names_ in groups.values() for n in names_.split()]
    c.that(len(all_) == len(set(all_)) and set(all_) == {n[2:] for n in sets[s].split() if n.startswith('a-') and not n.startswith('a-burst-')}, f'{s} 片段分组有重复或遗漏')
# 图字数字：每套字形十个数字齐全
fonts = json.loads(re.search(r'digitSets = (\{.*\}) as const', (ROOT / 'src/parts.ts').read_text()).group(1))
for s, t in fonts.items():
    have = set(sets[s].split())
    c.that(all(f'{f if f in ("digit", "led") else "num-" + f}-{n}' in have for f in t for n in range(10)), f'{s} 有字形缺数字')
c.that(all((ROOT / 'src/assets' / f).exists() for f in linked), f'样式引用了不存在的图：{[f for f in linked if not (ROOT / "src/assets" / f).exists()][:4]}')
sheets = json.loads((lambda t: t[t.index('= ') + 2:])((ROOT / 'src/items-data.ts').read_text()))
ids = [x.split(':', 1)[0] for s in sheets for x in s[2].split('|')]
for name in ('creatures', 'sounds'):
    linked |= set(re.findall(r'url\(\.\./assets/([^)]+)\)', (ROOT / f'src/styles/{name}.css').read_text()))
c.that(all((ROOT / 'src/assets' / f).exists() for f in linked), f'图鉴或音效缺文件：{[f for f in linked if not (ROOT / "src/assets" / f).exists()][:4]}')


def table_rows(file):
    """生成的数据表：一行一条。"""
    return [json.loads(ln.rstrip(',')) for ln in (ROOT / file).read_text().splitlines() if ln.startswith('["')]


beasts, sounds, music = table_rows('src/creatures-data.ts'), table_rows('src/sounds-data.ts'), table_rows('src/music-data.ts')
c.that({f'creatures/{r[0]}.webp' for r in beasts} <= linked and len({r[0] for r in beasts}) == len(beasts) > 400, '摩灵骑宠的名单和图对不上')
c.that(all(r[2].strip() for r in beasts) and all(any(x[1] == r[7] for x in beasts) for r in beasts if r[7]), '有摩灵没名字，或进化目标不存在')
c.that({f'sounds/{r[0]}/{r[1]}.mp3' for r in sounds} <= linked and all(r[2] and r[4] > 0 and 0 < r[5] <= 1 for r in sounds), '音效名单和文件对不上')
on_disk = {p.relative_to(ROOT / 'src/assets/music').as_posix() for p in (ROOT / 'src/assets/music').rglob('*.mp3')}
c.that({f'{r[0]}/{r[1]}' for r in music} == on_disk and len({(r[0], r[2]) for r in music}) == len(music), '音乐名单和文件对不上，或曲名重复')
words = json.loads(re.search(r'= (\{.*\})', (ROOT / 'src/tarot-data.ts').read_text(), re.S).group(1))
c.that(len(words) == 22 and all(len(s) > 8 for v in words.values() for side in v[1:] for s in side), '塔罗解读不全')
c.that(len(sheets) == len(list((ROOT / 'src/assets/items').glob('*.webp'))) and len(ids) == len(set(ids)), '物品图鉴的索引和雪碧图对不上，或有重复编号')


sys.path.insert(0, str(ROOT / 'tools'))
from kit_spec import MOODS, NPCS  # noqa: E402

names = json.loads(re.search(r'npcTitles[^=]*= (\{.*\})', (ROOT / 'src/parts.ts').read_text()).group(1))
file = {(p['set'], p['name']): p['file'] for p in parts}
said_as = json.loads(re.search(r'artLabels[^=]*= (\{.*\})', (ROOT / 'src/parts.ts').read_text()).group(1))
bare = [p['name'] for p in parts if re.match(r'(?:[iexstcb]|banner|tarot|photo|medal)-', p['name']) and not p['name'].endswith('-front') and not said_as.get(p['name'])]
c.that(not bare, f'有素材没有中文名：{bare[:6]}')
gone = [p['name'] for p in parts if not (ROOT / 'src/assets' / p['file']).is_file()]
c.that(not gone, f'有部件缺图：{gone[:6]}')
for s, who in NPCS.items():
    c.that(all(names[s].get(n.split('-')[1]) for n in who), f'{s} 有角色没有中文名：{[n for n in who if not names[s].get(n.split("-")[1])][:5]}')
    lost = [n for n in who if not (ROOT / 'src/assets' / file.get((s, n), '-')).is_file()]
    c.that(not lost, f'{s} 有角色缺图：{lost[:5]}')
    felt = [n for n in who if n.count('-') > 1]
    c.that(all(n.rsplit('-', 1)[0] in who and n.rsplit('-', 1)[1] in MOODS for n in felt), f'{s} 有表情找不到主人或叫错名字')


def lum(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in v]
    return .2126 * r + .7152 * g + .0722 * b


base = (ROOT / 'src/styles/base.css').read_text()
for e in ('boxy', 'round', 'mobile', 'hero'):
    block = re.search(rf"\.mk-root\[data-kit='{e}'\] \{{(.*?)\n\}}", base, re.S).group(1)
    tok = dict(re.findall(r'--mk-([\w-]+): (#[0-9a-f]{3,6})', block))
    tok = {k: '#' + ''.join(x * 2 for x in v[1:]) if len(v) == 4 else v for k, v in tok.items()}
    for ink in ('ink', 'soft', 'faint', 'link', 'good', 'bad'):
        for bg in ('ground', 'paper', 'well', 'hover'):
            a, b = sorted((lum(tok[ink]), lum(tok[bg])))
            ratio = (b + .05) / (a + .05)
            need = 3 if (ink, bg) == ('faint', 'hover') else 4.5
            c.that(ratio >= need, f'{e} {ink} 在 {bg} 上对比度只有 {ratio:.2f}')
c.done()
