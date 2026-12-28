"""原件取件模块：从本机的 SWF / 安装包里按编号取出图形，只读源文件。

引用写法（ref）：
  s:别名:元件号            DefineShape，导成 SVG
  m:别名:元件号[:帧]       DefineSprite，导成 SVG
  b:别名:元件号[:状态]     DefineButton2，状态为 up / over / down
  B:别名:元件号:状态       同上，由 flash.py 直接转，不经过 FFDec
  S:别名:元件号:几层       形状的前几层，用来去掉画死在底板上的字
  P:别名:元件号:几号,几号   形状里的某几块颜色
  J:别名:元件号            形状由几张贴图拼成的，合成一张（两倍大）
  K:别名:元件号[@帧]:层,层-层[:形状号=块,块-块]  元件里只要这几层；后一段是把某个形状里画死的字按色块剔掉
  F:别名:元件号[@帧]:去掉的元件号  面板去掉按钮和文字，只留边框；不用去掉什么就写 0
  i:别名:元件号            位图，导成 PNG
  a:图集/精灵名            手游安装包里的精灵，导成 PNG
会动的原件写成「别名:元件号或链接名[:第几帧]」，由 flash.py 直接从 SWF 转，不走上面这些。

原始存档不在这个仓库里。默认到本仓库的上一级目录找，换了地方用环境变量指过去：
  MANOR_ARCHIVES  放各个存档的目录      MANOR_APK   手游安装包
  MANOR_FFDEC     ffdec-cli.jar         MANOR_JAVA  java 命令

导出结果缓存在项目的 .cache/kit/，删掉后重跑会自动重建。
"""
import base64
import concurrent.futures as cf
import colorsys
import io
import json
import os
import re
import shutil
import subprocess
import tempfile
import zipfile
from functools import lru_cache
from pathlib import Path

import redraw
from flash import Swf

HERE = Path(__file__).resolve().parent.parent
CACHE = HERE / '.cache' / 'kit'
REPO = Path(os.environ.get('MANOR_ARCHIVES') or HERE.parent)
FFDEC = Path(os.environ.get('MANOR_FFDEC') or Path.home() / 'tools/ffdec-26.3.0/ffdec-cli.jar')
JAVA = os.environ.get('MANOR_JAVA') or next((j for j in ('/opt/homebrew/opt/openjdk/bin/java',) if Path(j).exists()), 'java')
APK = Path(os.environ.get('MANOR_APK') or Path.home() / 'Downloads/01_摩尔庄园/摩尔庄园_小米渠道_2.9.24091002S.apk')
HERO = REPO / 'moleworld-spider/data_hero'  # 摩尔勇士客户端镜像（hero.61.com）

P09 = REPO / 'MoleRosetta/client/PARALLEL/61p-2009/resource'
P19 = REPO / 'MoleRosetta/client/PARALLEL/61p-2019/module'
TW = REPO / 'moleworld-archive-tw-live/data/mole.61.com.tw'
OFF = REPO / 'moleworld-archive-official-2026/mole.61.com/module'
M52 = REPO / 'moleworld-archive-52mole'

SWF = {
    'ui': P09 / 'ui/ui.swf',
    'index': P09 / 'ui/index.swf',
    'top': P09 / 'ui/topUI.swf',
    'main': P09 / 'ui/main_resource.swf',
    'loginui': P09 / 'ui/loginUI.swf',
    'login': P09 / 'login/Login.swf',
    'reg': P09 / 'login/RegsiterPanel.swf',
    'lhome': P09 / 'login/LoginHome.swf',
    'parent': P09 / 'login/LoginParentNotes.swf',
    'ment': P09 / 'login/2021ment.swf',
    'wizard': P09 / 'superPetUI/Wizardguard.swf',
    'boss': P09 / 'game/FoolPeopleGame/BossPanel/BossPanel.swf',
    'pay': P09 / 'task/payMC.swf',
    'ingot': P09 / 'task/ExchangeIngot.swf',
    'prince': P09 / 'activityUI/HappyPrince.swf',
    'tease': P09 / 'task/TeasingYouHelpPanel.swf',
    'wmap': P09 / 'worldMap/worldMap.swf',
    'afu': OFF / 'external/AfuSmallShopPanel.swf',
    'spirit': OFF / 'external/MagicSpiritMainPanel.swf',
    'award': OFF / 'external/OnlineAwardPanel.swf',
    'dragon': OFF / 'external/KillBlackDragonIntroPanel.swf',
    'spring': OFF / 'external/SpringFestivalGiftPanel.swf',
    'crop': OFF / 'external/CropGeneralMobilization.swf',
    'book': OFF / 'external/HomeBookShopPanel.swf',
    'wheel': OFF / 'external/DrawBigWhellNewYearPanel.swf',
    'summer': OFF / 'external/HappySummerSwapPanel.swf',
    'word': OFF / 'external/WordMapMainPanel.swf',
    'ice': OFF / 'game/ICStore.swf',
    'work': OFF / 'game/dowork.swf',
    'fruit': OFF / 'game/CullFruit.swf',
    'kart': OFF / 'game/momoKart.swf',
    'ccdll': TW / 'dll/ClientCommonDLL.swf',
    'bank': TW / 'module/external/BankTaomee_cn.swf',
    'collect': TW / 'module/external/CollectView.swf',
    'job': TW / 'module/external/TransportJobUI.swf',
    'study': TW / 'module/external/PetStudyData.swf',
    'login14': M52 / '[未完整]摩尔-2014-6月27日主要缓存/Login[1].swf',
    'friend': P19 / 'external/FriendBoxMain.swf',
    'bag': P19 / 'external/BagViewPanel.swf',
    'tw11': REPO / 'moleworld-wayback-archive/data/TW/sites/molemain.61.com.tw/20111125133502__index.swf',
    'homeui': P19 / 'home/home.swf',
}
CN = REPO / 'moleworld-archive-parallelmole/data/mole.61.com/resource'
MOD = CN.parent / 'module'  # 国服各个面板和小游戏
SWF.update({
    'player': MOD / 'game/MusicTest.swf',           # 拉姆艺术课：音乐播放器
    'note': MOD / 'singleGame/swf/game8.swf',       # 音乐开关
    'divine': MOD / 'external/DivineMainPanel.swf',  # 神秘塔罗牌
    'flip': MOD / 'external/DoubleFlipCardsGamePanel.swf',  # 双人翻牌
    'elcard': MOD / 'external/ElementKnightCardAdvancePanel.swf',  # 元素骑士卡牌
    'moling': MOD / 'external/BagMagicSpiritPanel.swf',  # 摩灵背包
    'momo': MOD / 'external/MomoPhoto.swf',         # 么么公主的大合影
    'cake': MOD / 'game/HitCake.swf',               # READY GO
    'lace': MOD / 'external/mNGame.swf',            # Ready! Go!
    'fool': MOD / 'game/FoolPeopleGameMain.swf',    # 开始
    'npcdlg': MOD / 'external/NPCDialogPanel.swf',  # 和角色说话的对话框
})
# 摩尔勇士：别名一律 hero/ 开头
SWF.update({
    'hero/ui': HERO / 'res/UI/UI.swf',
    'hero/ui2': HERO / 'res/UI/UI2.swf',
    'hero/base': HERO / 'res/UI/BaseUI.swf',
    'hero/battle': HERO / 'res/battle/battleUI.swf',
    'hero/tm': HERO / 'dll/TaomeeLibraryDLL.swf',
    'hero/login': HERO / 'login/Login.swf',
    'hero/app': HERO / 'dll/ClientAppDLL.swf',
    'hero/new': HERO / 'dll/NewDLL.swf',
})
KINDS = {'F': ('sprite', 'svg'), 'K': ('sprite', 'svg'), 'J': ('image', 'png'), 'B': ('button', 'svg'), 'S': ('shape', 'svg'), 'P': ('shape', 'svg'), 's': ('shape', 'svg'), 'm': ('sprite', 'svg'), 'b': ('button', 'svg'), 'i': ('image', 'png'), 'f': ('frame', 'svg')}
NPC = CN / 'NPC/new_face'  # 角色对话立绘（国服，最全的一份）：npc_编号_表情.swf


def swf_path(alias):
    """别名对应的文件；带点的是国服资源目录里的路径，如 worldMap.icon.121；hero: 开头是勇士镜像里的路径，hero/m/ 开头是勇士的功能模块，hero/i/ 开头是勇士的物品图标；mod/ 开头是国服的面板和小游戏。"""
    if alias.startswith('hero/i/'):  # 勇士的物品图标
        return next(p for d in ('collection/icon', 'cloth/icon', 'commodity') if (p := HERO / 'res/items' / d / f'{alias[7:]}.swf').exists())
    if alias.startswith('mod/'):  # 国服的面板和小游戏
        return MOD / f'{alias[4:]}.swf'
    if alias.startswith('hero/m/'):
        return HERO / 'module/com/mole2/module/app' / f'{alias[7:]}.swf'
    if alias.startswith('hero:'):
        return HERO / alias[5:].replace('.', '/').replace('/swf', '.swf')
    if '.' in alias and alias not in SWF:
        return CN / (alias.replace('.', '/') + '.swf')
    return NPC / f'{alias}.swf' if alias.startswith('npc_') else SWF[alias]


FPS = {'page': 24, 'hero': 25}  # 两个游戏主程序的帧率；素材加载进去都跟着它走，和文件自己写的无关


@lru_cache(maxsize=24)
def flash(alias):
    swf = Swf(swf_path(alias))
    swf.fps = FPS['hero' if alias.startswith('hero') else 'page']
    swf.redrawn = {no: draw for (where, no), draw in redraw.BITS.items() if where == alias}
    return swf


def reel(ref):
    """会动的原件：拆出 (Swf, 元件号, 第几帧)；帧从 1 数，没写就是整段。"""
    alias, c, *f = ref.split(':') if not ref.startswith('hero:') else ref.rsplit(':', 1)
    swf = flash(alias)
    if c == 'root':
        c = None
    else:
        c = int(c) if c.isdigit() else swf.find(c)
        if c is None:
            raise KeyError(f'{alias} 里没有叫这个名字的元件：{ref}')
    return swf, c, int(f[0]) if f else None


STATE = {'up': '1_up', 'over': '2_over', 'down': '3_down'}


def split(ref):
    kind, rest = ref.split(':', 1)
    if kind == 'a':
        return kind, rest, None, None
    parts = rest.split(':')
    return kind, parts[0], parts[1], (parts[2] if len(parts) > 2 else None)


def _outdir(alias, kind):
    return CACHE / 'swf' / alias / KINDS[kind][0]


def _find(alias, kind, cid, sub):
    d = _outdir(alias, kind)
    if kind == 'f':
        p = d / f'{cid}.svg'
        return p if p.exists() else None
    if kind in ('s', 'i'):
        for ext in ('svg', 'png', 'jpg', 'gif'):
            p = d / f'{cid}.{ext}'
            if p.exists():
                return p
        return None
    want = STATE.get(sub or 'up', sub) if kind == 'b' else (sub or '1')
    for folder in list(d.glob(f'Define*_{cid}')) + list(d.glob(f'Define*_{cid}_*')):
        p = folder / f'{want}.svg'
        if p.exists():
            return p
    return None


def _export(job):
    alias, kind, ids = job
    name, fmt = KINDS[kind]
    src = swf_path(alias)
    if not src.exists():
        return f'源文件不存在：{src}'
    out = _outdir(alias, kind)
    out.mkdir(parents=True, exist_ok=True)
    for i in range(0, len(ids), 120):
        subprocess.run([JAVA, '-Xmx1200m', '-jar', str(FFDEC), '-onerror', 'ignore', '-selectid', ','.join(ids[i:i + 120]),
                        '-format', f'{name}:{fmt}', '-export', name, str(out), str(src)],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)
    return None


def export_pictures(refs):
    """地图这类满屏画面直接导成 PNG。"""
    with tempfile.TemporaryDirectory(prefix='kit-map-') as d:
        src, out = Path(d) / 'in', Path(d) / 'out'
        src.mkdir()
        for r in refs:
            os.symlink(swf_path(r[2:]), src / f'{r[2:]}.swf')
        subprocess.run([JAVA, '-Xmx3g', '-Djava.awt.headless=true', '-jar', str(FFDEC), '-onerror', 'ignore', '-select', '1', '-format', 'frame:png', '-export', 'frame', str(out), str(src)],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)
        for r in refs:
            made = next(iter(sorted((out / f'{r[2:]}.swf').glob('*.png')) or sorted(out.glob('*.png'))), None)
            if made:
                shutil.copy(made, path_of(r))


def export_frames(aliases):
    """角色立绘每张是一个独立文件：放进一个目录一次导完，比逐个起进程快几十倍。"""
    with tempfile.TemporaryDirectory(prefix='kit-npc-') as d:
        src, out = Path(d) / 'in', Path(d) / 'out'
        src.mkdir()
        for a in aliases:
            os.symlink(swf_path(a), src / f'{a}.swf')
        subprocess.run([JAVA, '-Xmx2g', '-jar', str(FFDEC), '-onerror', 'ignore', '-select', '1', '-format', 'frame:svg', '-export', 'frame', str(out), str(src)],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)
        for a in aliases:
            made = next((p for p in (out / f'{a}.swf' / '1.svg', out / '1.svg') if p.exists()), None)  # 只有一个文件时 FFDec 不另建子目录
            if made:
                to = _outdir(a, 'f')
                to.mkdir(parents=True, exist_ok=True)
                shutil.copy(made, to / '1.svg')


def fetch_swf(refs):
    """把缺的元件一次性导出来。"""
    jobs = {}
    for r in refs:
        kind, alias, cid, sub = split(r)
        if kind == 'a' or _find(alias, kind, cid, sub):
            continue
        jobs.setdefault((alias, kind), set()).add(cid)
    frames = [a for (a, k), v in jobs.items() if k == 'f' and swf_path(a).exists()]
    if frames:
        export_frames(frames)
    todo = [(a, k, sorted(v, key=int)) for (a, k), v in jobs.items() if k != 'f']
    if todo:
        with cf.ThreadPoolExecutor(4) as ex:
            for err in ex.map(_export, todo):
                if err:
                    print('  ', err)


def fetch_apk(names):
    """按「图集/精灵名」取手游精灵；同时记录切图边距（上右下左）。"""
    import UnityPy  # 只有取手游件时才需要

    idx_path = CACHE / 'apk' / 'borders.json'
    borders = json.loads(idx_path.read_text()) if idx_path.exists() else {}
    need = {}
    for n in names:
        atlas, sprite = n.split('/', 1)
        if not (CACHE / 'apk' / atlas / (sprite + '.png')).exists():
            need.setdefault(atlas, set()).add(sprite)
    if not need:
        return borders
    with zipfile.ZipFile(APK) as z:
        entries = {e.split('pngatlas$')[1].split('$')[0]: e for e in z.namelist() if 'pngatlas$' in e and e.endswith('.ab')}
        entries |= {e.split('animation$')[1][:-3].replace('$', '_'): e for e in z.namelist() if 'animation$ani_' in e and e.endswith('.ab')}  # 有些界面小图和动画放在一起，如 ani_202207_ani_loadingpanel
        entries |= {e.split('/')[-1][:-3]: e for e in z.namelist() if '/resicon_' in e and e.endswith('.ab')}  # 物品、头像和一部分界面件不在图集目录里
        for atlas, sprites in need.items():
            if atlas not in entries:
                print('   安装包里没有图集', atlas)
                continue
            blob = z.read(entries[atlas])
            env = UnityPy.load(blob[blob.find(b'UnityFS'):])  # 剥掉淘米加的 16 字节前缀
            out = CACHE / 'apk' / atlas
            out.mkdir(parents=True, exist_ok=True)
            for o in env.objects:
                if o.type.name != 'Sprite':
                    continue
                s = o.read()
                safe = ''.join(c if c.isalnum() or c in '_-' else '_' for c in s.m_Name)
                if safe not in sprites:
                    continue
                s.image.save(out / (safe + '.png'))
                b = s.m_Border
                borders[f'{atlas}/{safe}'] = [round(b.w), round(b.z), round(b.y), round(b.x)]
    idx_path.parent.mkdir(parents=True, exist_ok=True)
    idx_path.write_text(json.dumps(borders, ensure_ascii=False, indent=0))
    return borders


def joined(alias, cid):
    """一个形状由几张贴图拼成的（左右各半、右半镜像），按原位拼成一张再放大一倍，中间就没有接缝。"""
    from PIL import Image

    out = CACHE / 'joined' / f'{alias.replace("/", "-")}-{cid}.png'
    if out.exists():
        return out
    swf = flash(alias)
    tiles = []
    for _, fill, _, _ in swf.shape(int(cid)).parts():
        if fill and fill.kind == 'bitmap':
            w, h, data = swf.image(fill.bits)
            im = Image.open(io.BytesIO(base64.b64decode(data.split(',', 1)[1]))).convert('RGBA')
            a, _b, _c, d, e, f = fill.m
            if a < 0:
                im = im.transpose(Image.FLIP_LEFT_RIGHT)
            if d < 0:
                im = im.transpose(Image.FLIP_TOP_BOTTOM)
            tiles.append((im, round(e / 20 - (w if a < 0 else 0)), round(f / 20 - (h if d < 0 else 0))))
    x0, y0 = min(t[1] for t in tiles), min(t[2] for t in tiles)
    x1, y1 = max(t[1] + t[0].width for t in tiles), max(t[2] + t[0].height for t in tiles)
    page = Image.new('RGBA', (x1 - x0, y1 - y0))
    for im, x, y in tiles:
        page.alpha_composite(im, (x - x0, y - y0))
    out.parent.mkdir(parents=True, exist_ok=True)
    page.convert('RGBa').resize((page.width * 2, page.height * 2), Image.LANCZOS).convert('RGBA').save(out)
    return out


def path_of(ref):
    if ref.startswith('r:'):
        return CACHE / 'page' / f'{ref[2:]}.png'
    if ref.startswith('J:'):
        return joined(*ref.split(':')[1:3])
    kind, alias, cid, sub = split(ref)
    if kind == 'a':
        return CACHE / 'apk' / (alias + '.png')
    return _find(alias, kind, cid, sub)


def label(ref):
    """给人看的出处。"""
    if isinstance(ref, str) and ':' in ref and ref.split(':', 1)[1].startswith(('hero/', 'hero:')):
        kind, rest = ref.split(':', 1)
        what = {'s': '形状', 'S': '形状', 'P': '形状', 'm': '元件', 'b': '按钮', 'B': '按钮', 'i': '位图', 'J': '贴图拼合', 'F': '边框', 'K': '底板', 'f': '画面'}.get(kind, kind)
        bits = rest.split(':')
        return f'勇士 {swf_path(bits[0]).relative_to(HERO)} · {what} {bits[1] if len(bits) > 1 else ""}'.strip()
    if ref.startswith('r:'):
        return f'页游 resource/{ref[2:].replace(".", "/")}.swf'
    kind, alias, cid, sub = split(ref)
    if kind == 'a':
        return f'手游安装包 · {alias}'
    what = {'s': '形状', 'S': '形状', 'P': '形状', 'm': '元件', 'b': '按钮', 'B': '按钮', 'i': '位图', 'J': '贴图拼合', 'F': '边框', 'K': '底板', 'f': '画面'}[kind]
    return f'{swf_path(alias).name} · {what} {cid}' + (f'（{sub}）' if sub else '')


# ---------- SVG 清理 ----------
def _polys(d):
    """把路径摊成折线（Flash 导出的路径只有 M、L、Q 三种命令，坐标都是绝对值）。"""
    out, cur, cmd, buf = [], None, 'M', []
    for tok in re.findall(r'[MLQZ]|-?\d+(?:\.\d+)?', d):
        if tok in 'MLQZ':
            cmd, buf = tok, []
            continue
        buf.append(float(tok))
        if cmd == 'M' and len(buf) == 2:
            cur = [tuple(buf)]
            out.append(cur)
            cmd, buf = 'L', []
        elif cmd == 'L' and len(buf) == 2:
            cur.append(tuple(buf))
            buf = []
        elif cmd == 'Q' and len(buf) == 4:
            (x0, y0), (x1, y1, x2, y2) = cur[-1], buf
            cur += [((1 - t) ** 2 * x0 + 2 * t * (1 - t) * x1 + t * t * x2, (1 - t) ** 2 * y0 + 2 * t * (1 - t) * y1 + t * t * y2) for t in (.25, .5, .75, 1)]
            buf = []
    return out


def _inside(polys, x, y):
    hit = False
    for p in polys:
        for (x1, y1), (x2, y2) in zip(p, p[1:] + p[:1]):
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                hit = not hit
    return hit


def _overlap(da, db):
    """两块面是否真的有重叠：在外接框交集里撒点数一数。"""
    a, b = _polys(da), _polys(db)
    pa, pb = [q for p in a for q in p], [q for p in b for q in p]
    if not pa or not pb:
        return False
    x0, x1 = max(min(q[0] for q in pa), min(q[0] for q in pb)), min(max(q[0] for q in pa), max(q[0] for q in pb))
    y0, y1 = max(min(q[1] for q in pa), min(q[1] for q in pb)), min(max(q[1] for q in pa), max(q[1] for q in pb))
    if x1 - x0 < .3 or y1 - y0 < .3:
        return False
    n = 14
    both = sum(_inside(a, x, y) and _inside(b, x, y) for i in range(n) for j in range(n)
               for x, y in [(x0 + (i + .47) * (x1 - x0) / n, y0 + (j + .53) * (y1 - y0) / n)])
    return both > n * n * .03


def merge_seams(text):
    """原图常把一块面切成好几条拼起来，放大后露出发丝缝。
    相邻几条若用的是同一种渐变（色标相同、沿渐变方向的位置相同），合并成一条路径，结果等价且没有缝。"""
    grads = {}
    for m in re.finditer(r'<(linear|radial)Gradient ([^>]*)>(.*?)</\1Gradient>', text, re.S):
        gid = re.search(r'\bid="([^"]+)"', m.group(2)).group(1)
        t = re.search(r'gradientTransform="matrix\(([^)]*)\)"', m.group(2))
        key = ('自身', gid)
        if m.group(1) == 'linear' and t:
            a, b, _c, _d, e, f = (float(x) for x in t.group(1).split(','))
            if abs(a) < 2e-4:      # 竖向：只有 b、f 起作用
                key = ('竖', round(b, 4), round(f, 1), m.group(3))
            elif abs(b) < 2e-4:    # 横向：只有 a、e 起作用
                key = ('横', round(a, 4), round(e, 1), m.group(3))
        grads[gid] = key

    def paint(attrs, name):
        v = re.search(r'\b%s="([^"]*)"' % name, attrs)
        v = v.group(1) if v else None
        g = re.match(r'url\(#(.+)\)$', v or '')
        return grads.get(g.group(1), v) if g else v

    def run(m):
        out, last = [], None
        for pm in re.finditer(r'<path ([^>]*?)/>', m.group(0)):
            attrs = pm.group(1)
            d = re.search(r'\bd="([^"]*)"', attrs).group(1)
            rest = re.sub(r'\b(d|fill|stroke)="[^"]*"', '', attrs)
            key = (paint(attrs, 'fill'), paint(attrs, 'stroke'), ' '.join(rest.split()))
            if key == last and not any(_overlap(d, o) for o in out[-1][1]):
                out[-1][1].append(d)
            else:
                out.append([attrs, [d]])
                last = key
        return ''.join('<path ' + re.sub(r'\bd="[^"]*"', lambda _: 'd="%s"' % ' '.join(ds), a, count=1).strip() + '/>' for a, ds in out)

    text = re.sub(r'(?:<path [^>]*?/>\s*){2,}', run, text)
    used = set(re.findall(r'url\(#([^)]+)\)', text))
    return re.sub(r'<(linear|radial)Gradient ([^>]*)>.*?</\1Gradient>\s*',
                  lambda m: m.group(0) if re.search(r'\bid="([^"]+)"', m.group(2)).group(1) in used else '', text, flags=re.S)



def clean_svg(text, drop_text=False, drop=(), keep=None, recolor=None):
    """去掉 FFDec 的私有属性和完全透明的占位矩形。
    drop_text：去掉字形路径（按钮里的字是一条上千字符的长路径，图形不会这么长）。
    drop：按填充色去掉路径；keep：只保留这些序号的路径；recolor：对每个颜色做换算。
    """
    text = re.sub(r'<\?xml[^>]*\?>\s*', '', text)
    text = re.sub(r'<style>.*?</style>\s*', '', text, flags=re.S)  # 嵌套按钮：只留常态那一帧
    text = re.sub(r'<g class="button-frame button-frame-(?:over|down|hittest)".*?</g>\s*', '', text, flags=re.S)
    text = re.sub(r'<rect [^>]*(?:100%|height="\d{3,}(?:\.\d+)?(?:px)?")[^>]*/>\s*', '', text)  # 舞台的整页底色
    stage = [re.search(rf'<svg[^>]*?\b{k}="([\d.]+)', text) for k in ('width', 'height')]
    if all(stage):  # 小图标的舞台也有底色，尺寸和画面一样大
        text = re.sub(r'<rect (?=[^>]*\bwidth="%s(?:px)?")(?=[^>]*\bheight="%s(?:px)?")[^>]*/>\s*' % tuple(re.escape(m[1]) for m in stage), '', text)
    text = re.sub(r'\s+ffdec:[\w-]+="[^"]*"', '', text)
    text = re.sub(r'\s+xmlns:ffdec="[^"]*"', '', text)
    text = re.sub(r'<path (?=[^>]*fill-opacity="0(?:\.0)?")(?=[^>]*stroke="none")[^>]*/>\s*', '', text)
    if drop_text:
        text = re.sub(r'<path (?=[^>]*\bd="[^"]{900,}")[^>]*/>\s*', '', text)
    for color in drop:
        text = re.sub(r'<path (?=[^>]*fill="%s")[^>]*/>\s*' % re.escape(color), '', text)
    if keep is not None:
        n = -1

        def pick(m):
            nonlocal n
            n += 1
            return m.group(0) if n in keep else ''
        text = re.sub(r'<path [^>]*/>\s*', pick, text)
    if recolor:
        text = re.sub(r'#[0-9a-fA-F]{6}\b', lambda m: recolor(m.group(0)), text)
    text = merge_seams(text)
    w = float(re.search(r'\bwidth="([\d.]+)(?:px)?"', text).group(1))
    h = float(re.search(r'\bheight="([\d.]+)(?:px)?"', text).group(1))
    head = re.search(r'<svg[^>]*>', text).group(0)
    new = f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w:g}" height="{h:g}" viewBox="0 0 {w:g} {h:g}">'
    text = text.replace(head, new, 1)
    # 只压缩路径坐标；渐变矩阵里全是很小的小数，截断会让渐变失效
    text = re.sub(r'\bd="[^"]*"', lambda m: re.sub(r'(\d+\.\d{2})\d+', r'\1', m.group(0)), text)
    text = re.sub(r'>\s+<', '><', text).strip()
    return text, w, h


def hue_shift(deg, sat=1.0, val=1.0):
    """换色：转色相，并按倍率调饱和度和明度。近白、近灰、近黑的颜色不动，白边和投影才不会发脏。"""
    def f(c):
        r, g, b = (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        if s < .09:
            return c
        r, g, b = colorsys.hsv_to_rgb((h + deg / 360) % 1, min(1, s * sat), min(1, v * val))
        return '#%02x%02x%02x' % (round(r * 255), round(g * 255), round(b * 255))
    return f



if __name__ == '__main__':
    missing = [k for k, v in SWF.items() if not v.exists()]
    print('源文件', len(SWF), '缺', missing or '无', '| 安装包', '在' if APK.exists() else '不在', '| FFDec', '在' if FFDEC.exists() else '不在')
