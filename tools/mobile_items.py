"""手游物品：服装、家具、农场、鱼虫、菜品、任务道具……图标在安装包的 resicon_* 包里，名字和分类取自客户端配置表。
产物：src/assets/items/m*.webp，并更新 src/items-data.ts、src/styles/items.css 里手游那部分。
用法：python3 tools/mobile_items.py      需要 UnityPy 与 Pillow；小游戏那几类取自 tools/build_kit.py 留下的图集缓存。
"""
import re
import struct
import sys
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import kit_sources as src  # noqa: E402
from item_sheets import CELL, COLS, OUT, save  # noqa: E402
from kit_spec import MOBILE_ITEMS  # noqa: E402

BASE, FREE = 8000000, 20000001  # 官方编号加 BASE；小游戏里没有官方编号的从 FREE 起
# 配置表是二进制的，列的顺序照热更程序集里 XxxTableDef.Parse：u/i 四字节整数、f 小数、b 一字节布尔、s 文字；冒号后是要用的列，数字是连着几列
LAYOUT = {
    'ItemsTable': 'u:id s:name s4 u s i2 f2 u3 s f b u4 s:icon s2 u s u11 i2 s i s f2 i u2 i2 u5',
    'SpecialItemTable': 'u:id s s:name s3 s:icon u s u5 s u5 s u2 s u s i2 s u i u s u10',
    'BuildingTable': 'u:id s s:name s2 u5 s2 u3 s u s:icon s f s u b u2 s2 f s3 u5 s3 u2 i u4 f s u s2 i u2 s2 u s3 b u3 s u4 s f s2 f u4 s u4 s7 u2 s2 u s',
    'DressUpTable': 'u:id s3 u:name s2 u:part s2 u4 s u s:icon s i u s4 u2 i u6 s2 f u4 s u4 f u s u2 f2 s2 f u2 s u2 s4 u s3 u',
    'LanguageTable': 's:id s s:name',
    'LahmDressTable': 'u:id s:name s2 s:icon s u2 s2 u7',
    'LahmItemTable': 'u:id s:name s3 s:icon s u3 s u12',
    'AnimalTable': 'u:id s:name u s f u s:icon f2 u s u2 f s u i u i s f u4 f u2 f i u s2 i2 u4 i2 s',
    'PetTable': 'u:id s:name u2 s3 u5 s2 u8 s f3 u2 s f u2 s:icon f3 u6 f',
    'BattleEquitTable': 'u:id s:name s2 s:icon u6 s u2 s u2 f36',
    'MuseumBuildingTable': 'u:id s s:name s2 u6 s:icon s u11 s u',
}
PART = {1: '发型', 2: '头饰', 3: '面部', 4: '颈部', 5: '手部', 6: '身体', 7: '背部', 8: '脚部', 9: '饰品', 10: '座驾', 11: '特效', 12: '特效', 13: '特效', 14: '特效'}
# 物品编号的万位段（ItemTypeTable 里的官方区间）归哪一类
KIND = {40: '种子', 42: '工具', 50: '农产品', 51: '花粉', 52: '鱼类', 53: '鱼类', 54: '采集', 55: '采集', 56: '采集', 57: '礼包', 58: '特殊道具', 80: '工具', 81: '工具', 82: '工具', 84: '投掷变身', 85: '活动道具', 86: '古董碎片', 87: '活动道具', 89: '昆虫',
        100: '任务道具', 110: '礼包', 111: '礼包', 112: '礼包', 120: '喇叭与头像框', 121: '喇叭与头像框', 122: '气泡与头像', 123: '货币与积分', 124: '活动道具', 125: '活动道具', 126: '活动道具', 127: '名片背景', 129: '货币与积分', 130: '菜谱', 135: '菜品',
        230: '勇士道具', 231: '勇士道具', 232: '勇士道具', 233: '勇士道具', 234: '勇士道具', 337: '贴纸', 351: '图纸', 352: '图纸', 353: '图纸', 354: '图纸', 356: '图纸', 359: '图纸', 380: '货币与积分', 390: '探秘寻宝', 391: '探秘寻宝', 392: '探秘寻宝', 399: '探秘寻宝',
        400: '探秘寻宝', 410: '活动道具', 500: '货币与积分', 510: '投掷变身', 520: '货币与积分', 521: '活动道具', 522: '活动道具', 523: '活动道具', 524: '活动道具', 526: '活动道具'}
ROOMS = ((300001, '农庄装饰'), (600001, '小屋外形'), (700001, '小屋装饰'), (1400000, '家园装饰'), (1500000, '社区装饰'), (1600000, '小屋装饰'), (1750001, '农庄装饰'))
OTHER = {'LahmDressTable': '拉姆服装', 'LahmItemTable': '拉姆道具', 'PetTable': '精灵', 'AnimalTable': '牧场动物', 'BattleEquitTable': '勇士装备', 'MuseumBuildingTable': '博物岛'}
JUNK = re.compile(r'弃用|程序用|测试|占位|bug|未解锁|ExcelReplace|SpecialItemName|^[?？]+$', re.I)


def bundle(name):
    with zipfile.ZipFile(src.APK) as z:
        blob = z.read(name)
    return blob[blob.find(b'UnityFS'):]


def tables():
    import UnityPy
    with zipfile.ZipFile(src.APK) as z:
        name = next(n for n in z.namelist() if n.endswith('/config.ab'))
    raw = {}
    for o in UnityPy.load(bundle(name)).objects:
        if o.type.name == 'TextAsset':
            d = o.read()
            if d.m_Name in LAYOUT:
                raw[d.m_Name] = d.m_Script.encode('utf8', 'surrogateescape') if isinstance(d.m_Script, str) else bytes(d.m_Script)
    return {k: rows(raw[k], v) for k, v in LAYOUT.items()}


def rows(b, layout):
    cols = []
    for tok in layout.split():
        m = re.fullmatch(r'([uifbs])(?::(\w+)|(\d*))', tok)
        cols += [(m[1], m[2])] * int(m[3] or 1)
    n, i, out = struct.unpack_from('<i', b, 0)[0], 4, []
    for _ in range(n):
        r = {}
        for t, key in cols:
            if t == 's':
                size = struct.unpack_from('<H', b, i)[0]
                v = b[i + 2:i + 2 + size].decode('utf8', 'replace')
                i += 2 + size
            else:
                size = 1 if t == 'b' else 4
                v = struct.unpack_from('<?' if t == 'b' else f'<{"I" if t == "u" else t}', b, i)[0]
                i += size
            if key:
                r[key] = v
        out.append(r)
    if i != len(b):
        raise ValueError(f'表没读完：{i}/{len(b)}')
    return out


def names():
    """[(分类, 编号, 名字, 图标名)]，照官方的部位和编号区间分类。"""
    t = tables()
    said = {r['id']: r['name'] for r in t['LanguageTable']}
    out = [(PART[r['part']], r['id'], said.get(str(r['name']), ''), r['icon']) for r in t['DressUpTable'] if r['part'] in PART]
    for r in t['BuildingTable']:
        room = [g for lo, g in ROOMS if lo <= r['id']]
        if room and r['id'] < 1760000:
            out.append((room[-1], r['id'], r['name'], r['icon']))
    for k, g in OTHER.items():  # 精灵和牧场动物在物品表里也有一条，用专门那张表的图
        out += [(g, r['id'], r['name'], r['icon']) for r in t[k]]
    for k in ('ItemsTable', 'SpecialItemTable'):
        out += [('精灵蛋' if r['name'].endswith('精灵蛋') else KIND.get(r['id'] // 10000, '活动道具'), r['id'], r['name'], r['icon']) for r in t[k]]
    return [(g, i, n.strip().replace('|', ''), p) for g, i, n, p in out if p and n.strip() and n.strip() != g and not JUNK.search(n)]


def cut(job):
    """从一个包里把要的图标缩到格子大小。返回 {图标名: 像素}。"""
    import UnityPy
    name, want = job
    got = {}
    for o in UnityPy.load(bundle(name)).objects:
        if o.type.name != 'Sprite':
            continue
        s = o.read()
        if s.m_Name in want and s.m_Name not in got:
            got[s.m_Name] = fit(s.image.convert('RGBA'))
    return got


def fit(im):
    """裁掉四周的空白再缩进格子，和页游那几张一样大。返回 (宽, 高, 像素)；空图返回 None。"""
    box = im.getchannel('A').point(lambda v: 255 if v > 12 else 0).getbbox()
    if not box:
        return None
    im = im.crop(box)
    k = (CELL - 4) / max(im.size)
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    return *im.size, im.tobytes()


def main():
    import UnityPy  # noqa: F401 先确认装了
    items = names()
    want = {p for *_, p in items}
    with zipfile.ZipFile(src.APK) as z:
        packs = [n for n in z.namelist() if n.endswith('.ab') and ('/resicon_' in n or 'pngatlas$' in n)]
    packs.sort(key=lambda n: ('/resicon_' not in n, 'b_battle' in n))  # 物品包优先；战斗包里有重名的小图，放后面
    art = {}
    with ProcessPoolExecutor(5) as pool:
        for got in pool.map(cut, [(n, want) for n in packs], chunksize=8):
            for k, v in got.items():
                if v:
                    art.setdefault(k, v)
    groups, seen, ids, lost = {}, set(), set(), 0
    for g, i, n, p in items:
        if p not in art:
            lost += 1
            continue
        if (g, n, art[p][2]) in seen or i in ids:  # 同名同图的只留一件
            continue
        seen.add((g, n, art[p][2]))
        ids.add(i)
        groups.setdefault(g, []).append((BASE + i, n, art[p]))
    free = FREE
    for g, more in MOBILE_ITEMS.items():  # 小游戏和活动里的小图，配置表里没有
        for i, n, ref in more:
            if i < 9000001 or i > 9999999:
                if i - BASE in ids:
                    continue
            else:
                i, free = free, free + 1
            groups.setdefault(g, []).append((i, n, fit(Image.open(src.path_of(ref)).convert('RGBA'))))
    files, table = [], []
    for g, some in groups.items():
        for k in range(0, len(some), COLS * COLS):
            part = some[k:k + COLS * COLS]
            sheet = Image.new('RGBA', (CELL * COLS, CELL * -(-len(part) // COLS)))
            for at, (_, _, (w, h, raw)) in enumerate(part):
                sheet.paste(Image.frombytes('RGBA', (w, h), raw), (at % COLS * CELL + (CELL - w) // 2, at // COLS * CELL + (CELL - h) // 2))
            files.append(sheet)
            table.append((g, [(i, n) for i, n, _ in part]))
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob('m*.webp'):
        old.unlink()
    for k, sheet in enumerate(files):
        sheet.save(OUT / f'm{k:03d}.webp', quality=80, method=5)
    save('mobile', table)
    print(f'手游物品 {sum(len(t[1]) for t in table)} 件，{len(files)} 张 {sum(f.stat().st_size for f in OUT.glob("m*.webp")) / 1048576:.1f}MB；没有图标的 {lost} 件')
    print('，'.join(f'{g} {len(v)}' for g, v in groups.items()))


if __name__ == '__main__':
    main()
