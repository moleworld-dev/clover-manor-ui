"""会做动作的角色：每个角色一张图，里面装着全部动作，形状共用一份。全部直接从 SWF 转成矢量（flash.py）。

产物：
  src/assets/actors/<类>/<编号>.svg.gz    动作图；根元素的 data-a 决定露出哪个动作
  src/styles/actors.<类>.css              每个角色一条：--a 动作图地址，--aw --ah 排版用的宽高，--amax 最多放大几倍（原件是小贴图的才有）
  src/actors-data.ts                      名单：编号、名字、分组、有哪些动作

用法：python3 tools/actors.py              全部重做
      python3 tools/actors.py lamu folk  只做这几类
类别：spirit 勇士精灵，creature 页游骑宠和天使，folk 页游地图角色和变身，lamu 拉姆。
"""
import gzip
import json
import re
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import flash  # noqa: E402
import kit_sources as src  # noqa: E402
from flash import IDENT, Clip, Layer, Put, bind, corners, mul  # noqa: E402

ROOT = src.HERE
OUT = ROOT / 'src/assets/actors'
DIRS = ('down', 'leftdown', 'left', 'leftup', 'up', 'rightup', 'right', 'rightdown')


def load(path, fps):
    swf = flash.Swf(path)
    swf.fps = fps
    return swf


def pack(swf, ids):
    """把几个独立的元件拼成一条时间轴，一帧放一个。返回元件号。"""
    c = Clip()
    c.frames = [{1: Put(i, x)} if x is not None else {} for i, x in enumerate(ids)]
    swf.sprites[-1] = c
    return -1


def first(clip, label):
    """标签后面第一个有东西的帧；没有就返回 None。"""
    f = clip.labels.get(label)
    if f is None:
        return None
    end = min([x for x in clip.labels.values() if x > f], default=len(clip))
    return next((i for i in range(f, min(end, len(clip))) if clip.frames[i]), None)


def ways(clip, prefix='', name='run', stand=True):
    """八个方向的走路和站立。站立就是走路的第一帧，引擎里也是这么做的。"""
    acts = {}
    for d in DIRS:
        f = first(clip, prefix + d)
        if f is not None:
            acts[f'{name}-{d}'] = ((f, f + 1), 'loop')
            if stand:
                acts[f'stand-{d}'] = ((f, f + 1), 'still')
    return acts


def shapes(swf, c, span):
    """这几帧里一共用到哪些形状。"""
    seen, todo = set(), [q.char for f in range(*span) for q in swf.clip(c).frames[f].values()]
    while todo:
        x = todo.pop()
        if x not in seen:
            seen.add(x)
            if x in swf.sprites:
                todo += [q.char for f in swf.sprites[x].frames for q in f.values()]
    return {x for x in seen if x in swf._raw}


def lean(layers):
    """右边三个方向如果只是左边的镜像就不存，由界面翻过来；有自己画的（旗子上有字之类）才留。"""
    def own(side):
        return {(i, x) for i, q in enumerate(layers) for n, v in q.acts.items() if ('right' in n) == side for x in shapes(q.swf, q.clip, v[0])}
    if not own(True) - own(False):
        for q in layers:
            q.acts = {n: v for n, v in q.acts.items() if 'right' not in n}
    return layers


def mirror(layers):
    """左右两个方向绕哪条竖线翻转：看原件里两边实际画在哪儿。只有左边的按注册点翻。"""
    pick = [Layer(q.swf, q.clip, {n: v for n, v in q.acts.items() if n in ('stand-left', 'stand-right')}, q.hide, q.sync) for q in layers]
    _, b = bind(pick)
    if 'stand-left' in b and 'stand-right' in b:
        return round((b['stand-left'][0] + b['stand-left'][2] / 2 + b['stand-right'][0] + b['stand-right'][2] / 2) / 2, 1)
    return 0


# ---------- 勇士精灵 ----------
SPIRIT = ('wait', 'forward', 'back', 'down', 'hurt', 'appear', 'recall', 'weak', 'dodge', 'attack', 'magic')  # 战斗引擎里第 1–11 帧


def spirit(no):
    swf = load(src.HERO / f'res/battle/pet/{no}.swf', 25)
    acts = {n: ((k, k + 1), 'loop' if n in ('wait', 'weak', 'forward', 'back') else 'once') for k, n in enumerate(SPIRIT) if k < len(swf.root) and swf.root.frames[k]}
    still, _ = swf.still(None, 0)
    return [Layer(swf, None, acts)], ('wait',), '<image' in still


# ---------- 骑宠、天使 ----------
WRONG = {'1350170': ('run',)}  # 文件里走路的那几段是别的骑宠留下的


def mount(key):
    """骑宠分前后两层，人坐在中间。新款 a0–a7 是八个方向走路，a8–a15 是站立；老款用方向标签。"""
    no, size = (key[:-1], 'small') if key.endswith('y') else (key, 'big')
    layers = []
    for part in 'ab':
        p = src.CN / f'dragon/swf/{no}_{size}_{part}.swf'
        if not p.exists():
            continue
        swf = load(p, 24)
        if swf.find('a0') is not None:
            c = pack(swf, [swf.find(f'a{i}') for i in range(16)])
            acts = {f'{"run" if i < 8 else "stand"}-{DIRS[i % 8]}': ((i, i + 1), 'loop') for i in range(16)}
            acts = dict(sorted(acts.items(), key=lambda q: not q[0].startswith('stand')))
            acts = {n: v for n, v in acts.items() if n.split('-')[0] not in WRONG.get(no, ())}
        else:
            c = swf.find('prop')
            if c not in swf.sprites:
                continue
            acts = ways(swf.sprites[c])
            acts = dict(sorted(acts.items(), key=lambda q: not q[0].startswith('stand')))
        layers.append(Layer(swf, c, acts))
    return layers, tuple(f'stand-{d}' for d in ('down', 'left')), False


def angel(no):
    """a1–a5 站立，a6–a10 走路，各是下、左下、左、左上、上；右边三个方向由界面镜像。"""
    swf = load(src.CN / f'newAngel/show/{no}.swf', 24)
    c = pack(swf, [swf.find(f'a{i}') for i in range(1, 11)])
    acts = {f'{"stand" if i < 5 else "run"}-{DIRS[i % 5]}': ((i, i + 1), 'loop') for i in range(10)}
    return [Layer(swf, c, acts)], tuple(f'stand-{d}' for d in ('down', 'left')), False


# ---------- 地图上的角色、变身 ----------
MOOD = {'idle': ('routine', '常规待机'), 'touch': ('touch', '触发'), 'happy': ('happy', '高兴'), 'angry': ('angry', '生气'), 'sad': ('sorrow', '悲伤'), 'idea': ('afflatus', '灵感'),
        'lost': ('despond', '失望'), 'bored': ('humdrum', '无聊'), 'like0': ('Attitude_0', '好感度（正常）'), 'like1': ('Attitude_1', '好感度2'), 'like2': ('Attitude_2', '好感度3'),
        'like3': ('Attitude_3', '好感度4'), 'like4': ('Attitude_4', '好感度5'), 'hate1': ('Attitude_-1', '好感度差1'), 'hate2': ('Attitude_-2', '好感度差2'), 'hate3': ('Attitude_-3', '好感度差3')}


def _folk(text, group):
    return {code: (ref, zh, group) for ref, code, zh in (x.split() for x in text.strip().replace('\n', '|').split('|'))}


# 文件名（或 ui.swf 里的 body_编号）、代号、名字。角色代号和立绘 Npc 一致；带别家商标的没有收
FOLK = {
    **_folk("""puti puti 菩提大伯|momo_temp meme 么么公主|momo meme-gown 礼服么么|jack jieke 捷克|kevin kaiwen 凯文|mason meisen 梅森|tommy2 tangmi 汤米|david dawei 大卫|may lieren 猎人M
yali yali 丫丽|didila xisuo 西索|silkyNew siert 丝尔特|fred fulide 弗礼德|william weilian 威廉|chevalier qishi 骑士|yoyo youyou 尤尤|huashen huashen 花婶|qiqi qiqi 奇奇|tulin tulinzhanglao 土林长老
maibaolang maibaolang 卖报郎|mysticPeople shenmiren 神秘人|mofashi mofashi 魔法师|momoAndCar meme-car 么么花车|jackAndCar jieke-car 捷克飞车|dance_1 dancer1 面具舞者一|dance_2 dancer2 面具舞者二
dance_3 dancer3 面具舞者三|dance_4 dancer4 面具舞者四|dance_5 dancer5 面具舞者五|dance_6 dancer6 面具舞者六|dance_7 dancer7 面具舞者七|dance_8 dancer8 面具舞者八""", '角色'),
    **_folk("""feifei feifei 飞飞|chouchou chouchou 臭臭|defend aqi 阿七|cottage aqi-copy 山寨阿七|momo_mali mali 玛丽|lamu lamu 拉姆|jackPet jieke-pet 捷克的拉姆|kevinPet kaiwen-pet 凯文的拉姆
turinPet glasses-lamu 老花镜拉姆|petFeiLi feili 菲利|elainePet crown-lamu 皇冠拉姆|lazai262 cube-lamu 方块拉姆|shElaine leaf-lamu 红巾拉姆|newPets yellow-lamu 黄拉姆|sheik melon-lamu 花苞拉姆|tree wood-spirit 木精灵|water water-spirit 水精灵""", '拉姆'),
    **_folk("""cat1 cat1 黑猫一|cat2 cat2 黑猫二|cat3 cat3 黑猫三|cat4 cat4 黑猫四|cat5 cat5 黑猫五|catCar cat-car 黑猫车|fatRaccoon raccoon 胖浣熊|poodles poodle 贵宾犬|redPig piggy 粉红猪|snake cobra 眼镜蛇
xuanfirefly spiny-fox 刺毛狐|yanfirefly flame-fox 火尾狐|yangtuo flame-camel 火焰驼|threeEye ram 彩毛羊|defend3 sad-rabbit 委屈兔|bark longear 长耳兽|redBoy redhorn 红角兽|bean bean 豆芽鸟""", '动物'),
    **_folk("""bossOne flower-orange 橙食人花|bossTwo flower-pink 粉食人花|bossThree bat-yellow 黄蝠怪|bossFour bat-purple 紫蝠怪|bossFive spark-blue 蓝电角|bossSeven spark-yellow 黄电角|bossSix frog-green 绿独眼蛙|bossEight frog-yellow 黄独眼蛙
bossNine crab-eye 独眼蟹|boss15 fish-fin 鱼鳍怪|boss16 bulb-octopus 灯泡章鱼|boss17 purple-spike 紫刺球|corpse mummy 木乃伊|ghost ghost 幽灵|oldBook spellbook 魔法书|jjWood old-tree 老树精|food1 hotdog 热狗怪|food2 burger 汉堡怪""", '怪物'),
    **_folk("""17001 scarecrow 稻草人|17002 drum 劳动锤|17005 mushroom 蘑菇|17006 melon 西瓜|17007 statue 石像|17008 snowman 雪人|17004 bubble 泡泡|17010 bird 飞鸟|17011 robot 机器人|17012 lollipop 棒棒糖
17013 knight 皇家骑士|17014 spook 幽灵变身|17015 strawberry 草莓|17016 apple 苹果|17017 peach 水蜜桃|17018 angel-egg 天使蛋|17019 bean-purse 豆豆钱袋|17020 dots-bean 点点豆|17021 cracker 大爆竹|17022 barrel 摩罗岛木桶
17023 explorer1 一号探险服|17024 explorer2 二号探险服|17025 explorer3 三号探险服|17026 pig-suit 猪馆装扮|17027 super-mushroom 超级蘑菇|17028 lelexia 乐乐侠|17029 kula 库拉|17030 magician-lamu 变身拉姆|17031 nono 变身nono
17032 evil-lamu 邪恶拉姆|17033 crab 螃蟹|17035 torchbearer 火炬手|17036 kate 灵猫凯特|17037 circus-dog 马戏团狗|17038 circus-bear 马戏团熊|17039 circus-lion 马戏团狮子|17040 circus-monkey 马戏团猴子|17041 circus-elephant 马戏团大象
17044 hot-tub 热水桶|17045 penguin 企鹅人|17046 sesame 芝麻|17047 ball-red 红色汤圆|17048 ball-green 绿色汤圆|17049 ball-purple 紫色汤圆|17050 joke-box 愚人节果实
10000 pirate 独眼海盗|10001 black-cat 黑猫变身|10002 pumpkin 南瓜头|10020 bucket 水桶|150017 tangyuan 汤圆|19000 angel 天使|egg ribbon-egg 彩带蛋""", '变身'),
}


def folk(code):
    ref, _zh, group = FOLK[code]
    if group == '变身':
        swf = src.flash('ui')
        c = swf.find(f'body_{ref}')
    else:
        swf = load(src.CN / f'NPC/{ref}.swf', 24)
        c = next((c for c, k in swf.sprites.items() if 'left' in k.labels), None if 'left' in swf.root.labels else -9)
        if c == -9:
            return [], (), False
    clip = swf.clip(c)
    acts = dict(sorted(ways(clip, name='walk').items(), key=lambda q: not q[0].startswith('stand')))
    for name, labels in MOOD.items():
        f = next((x for x in (first(clip, n) for n in labels) if x is not None), None)
        if f is not None:
            acts[name] = ((f, f + 1), 'loop')
    return [Layer(swf, c, acts)], ('stand-down', 'stand-left'), False


# ---------- 拉姆 ----------
LEVELS = {'1': 'pet1_walk', '2': 'pet2_walk', '3': 'pet3_walk', '4': 'pet4_walk', 'super': 'pet101_walk'}
JUNK = (652, 2233, 3025)  # 衣服、挖宝、光柱的空槽


def lamu(level):
    """第 1–8 帧走路，11–18 帧站立，20 洗澡，21 吃西红柿，22 跳舞；身体单独一层，可以染色。"""
    swf = src.flash('ui')
    c = swf.find(LEVELS[level])
    acts = {f'stand-{d}': ((10 + i, 11 + i), 'loop') for i, d in enumerate(DIRS)} | {f'walk-{d}': ((i, i + 1), 'loop') for i, d in enumerate(DIRS)}
    if level != '1':
        acts |= {'bathe': ((19, 20), 'loop'), 'tomato': ((20, 21), 'loop'), 'dance': ((21, 22), 'loop')}
    return [Layer(swf, c, acts, hide=JUNK, sync=('pet',), dye=('pet',) if level != '1' else True)], ('stand-down', 'stand-left'), False


def where(swf, c, name, inner=0):
    """名字叫 name 的里层剪辑一开始在哪儿：(左, 上, 右, 下)。"""
    def walk(clip, m):
        for q in clip.frames[0].values() if clip.frames else ():
            at = mul(m, (*q.m[:4], q.m[4] / 20, q.m[5] / 20))
            if q.name == name:
                _, (x, y, w, h) = swf.still(q.char, inner, pad=0)
                return corners((x, y, x + w, y + h), at)
            if q.char in swf.sprites:
                got = walk(swf.sprites[q.char], at)
                if got:
                    return got
        return None
    return walk(swf.clip(c), IDENT)


def feed(key):
    """喂食、洗澡、玩耍：每种道具一段，从头播到尾。排版范围按拉姆自己来，和平时站着一样大、脚底对齐，道具画到外面。"""
    level, no = key.split('-')
    swf = load(src.CN / f'pet/swf/pet{"101" if level == "super" else level}/{no}.swf', 24)
    body = where(swf, None, 'petBody')
    home = src.flash('ui')
    c = home.find(LEVELS[level])
    calm = where(home, c, 'pet', 10)
    layers, base, _ = lamu(level)
    _, boxes = bind([Layer(home, c, {n: v for n, v in layers[0].acts.items() if n in base}, hide=JUNK, sync=('pet',))], base, axis=mirror(layers))
    if not body or not calm:
        return [], (), False
    x, y, w, h = boxes['base']
    k = (body[2] - body[0]) / (calm[2] - calm[0])
    fx, fy, sx, sy = (body[0] + body[2]) / 2, body[3], (calm[0] + calm[2]) / 2, calm[3]
    frame = (fx + (x - sx) * k, fy + (y - sy) * k, fx + (x + w - sx) * k, fy + (y + h - sy) * k)
    return [Layer(swf, None, {'use': ((0, 1), 'once')}, dye=('petBody',))], frame, False


# ---------- 摩尔和衣服 ----------
SLOTS = {5: '鞋', 10: '翅膀', 15: '衣服', 25: '脖子', 35: '脸', 45: '头', 55: '手', 65: '头饰'}  # 官方物品表的 layer
# 收哪些套装：写衣服名字开头的几个字，同名的帽子、鞋、手持物自动配上
SUITS = """斗士 牛仔 白色国王 黑色国王 滑雪 酋长 警官 向导 小兔子 潜水 小火龙 滑稽小丑 记者 海盗 巫师 圣诞老人装 圣诞女孩 猎人 消防 资优小博士 拉姆救治师 甜蜜梦乡 蝙蝠公爵 万圣节 牡丹 蛋糕侍卫
宫廷淑女 宫廷绅士 新年女式 新年男式 新年财神 蓝色店小二 哞哞奶牛 勇士探险 火虎 建筑师 钓鱼龟 机械昆虫 炫酷溜冰 青森 红龙 萨诺巨龙 小豆子 天神 女神战 紫蘑菇 扑克 猫王 麋鹿 观音 咕唧 星星超人 考古探险 土豆
兔子先生 爱丽丝 超人战袍 水手服（女） 水手服（男） 小木偶 恶魔领主 玉兔 摇滚洛奇 摇滚甜心 小恶魔 超级蘑菇 神龙战甲 宇宙海盗 击剑 哈士奇 灰姑娘 王子礼服 高尔夫 库拉袍 游戏王 瑞琪战斗 RK神秘 黑森林探险 侦察兵 刺客 灯神
弓箭手盔甲 鸢尾仙子 荷花仙子 星宫宫主 功夫猫娘 黄金骑士 白金骑士 香蕉鱼 食人花花 船夫 稻草人 守护宝 公主生日 草莓团子 水灵骑士 火灵骑士 风灵骑士 地灵骑士 卡罗拉婚纱 塞拉王子 葡葡 雷神 库贝萨 雪樱 绯樱 顽皮狸猫
阳光少年 阳光少女 我爱熊猫 春之精灵 摇铃兔 松鼠男孩 阿拉丁 清凉 田园 比酷蜜蜂 小浣熊 科学怪人 南瓜女 小骑手 美食家 拉姆导师 荣耀龙骑士 时光守护 丛林花瓣 小猪背带裤""".split()
ALONE = """飞天扫帚 冬天翅膀 春天翅膀 丑小鸭之翼 王子披风 星星翅膀 九尾妖精的尾巴 蜻蜓翅膀 蝴蝶公主之翼 烈焰火神之翼 寒雪火神之翼 夜莺翅膀 金色爆破发型 七彩爆破发型 可爱包子头 可爱长卷发 凯特发型 西瓜帽 小熊帽 爸爸的草帽
扮酷眼镜 小墨镜 害羞的红晕 心心眼表情眼罩 黑框眼镜 红色大胡子 蝴蝶舞会面具 微笑表情眼罩 黑珍珠项链 红领巾 天使翅膀 老爷爷的白胡子 星形背包 豆豆卡 火神杯金牌 仙人锤 双节棍 扫把 七彩气球 甜筒冰激凌 小荷叶伞 野营水壶
粉色棉花糖 棒棒糖 篮球 古典木吉他 金话筒 放大镜 手持南瓜灯 教师的书本 火神火炬 精致小王冠 趴趴章鱼 爱心天使光环 蝴蝶触角 小狗狗耳朵 春天的绿苗 小铃铛猫耳 小青龙角 魅力大红花""".split()


def items():
    import gzip
    return [v for v in json.load(gzip.open(src.REPO / 'MoleRosetta/docs/data/client2016/items2016.json.gz', 'rt', encoding='utf-8')).values() if isinstance(v, dict)]


def wardrobe():
    """收进来的衣服：[(编号, 名字, 槽位, 套装)]。同一套的按编号相近、名字开头相同来配。"""
    book = {int(v['id']): (v['name'].strip(), int(v['layer'])) for v in items() if int(v.get('layer') or 0) in SLOTS and (src.CN / f"cloth/swf/{v['id']}.swf").exists()}

    def same(a, b):
        n = 0
        while n < min(len(a), len(b)) and a[n] == b[n]:
            n += 1
        return n
    out = {}
    for key in SUITS:
        body = next((i for i, (n, lay) in sorted(book.items()) if lay == 15 and n.startswith(key)), None)
        if body is None:
            print('没有这套', key)
            continue
        name = book[body][0]
        suit = re.sub(r'(战袍|礼服|战甲|盔甲|背带裤|装|袍|战)$', '', key).replace('服（', '（')
        out.setdefault(body, (name, 15, suit))
        for lay in SLOTS:
            near = [(same(name, n), -abs(i - body), i) for i, (n, k) in book.items() if k == lay and lay != 15 and abs(i - body) < 60]
            if near and max(near)[0] >= 2:
                i = max(near)[2]
                out.setdefault(i, (*book[i], suit))
    for name in ALONE:
        i = next((i for i, (n, _) in sorted(book.items()) if n == name), None)
        if i is None:
            print('没有这件', name)
        else:
            out.setdefault(i, (*book[i], ''))
    return [(i, *v) for i, v in sorted(out.items())]


def gestures(clip):
    """衣服和身体用同一套标签：八方向走、站，坐、挥手、跳舞、投掷。"""
    acts = dict(sorted(ways(clip, name='walk').items(), key=lambda q: not q[0].startswith('stand')))
    for name, label, mode in (('sit-down', 'sit_down', 'once'), ('sit-leftdown', 'sit_leftdown', 'once'), ('wave', 'wave_down', 'once'), ('dance', 'dance_down', 'loop'), ('throw', 'throw_leftdown', 'once')):
        f = first(clip, label)
        if f is not None:
            acts[name] = ((f, f + 1), mode)
    return acts


def mole(part):
    """body 身体（能染色）、face 脸和肚皮、shadow 影子；数字是衣服编号。"""
    if not part.isdigit():
        swf = src.flash('index')
        c = swf.find({'body': 'body1', 'face': 'kyte', 'shadow': 'shadow'}[part])
        return [Layer(swf, c, gestures(swf.sprites[c]), dye=part == 'body')], ('stand-down', 'stand-left'), False
    swf = load(src.CN / f'cloth/swf/{part}.swf', 24)
    c = swf.find('prop')
    clip = swf.sprites.get(c)
    if clip is not None and len(clip) == 1:  # 有的外面多套了一层
        c = next((p.char for p in clip.frames[0].values() if p.char in swf.sprites and 'down' in swf.sprites[p.char].labels), c)
        clip = swf.sprites[c]
    if clip is None:
        return [], (), False
    return [Layer(swf, c, gestures(clip))], ('stand-down',), False


def make(job):
    """做一个角色。返回 (类, 编号, 宽, 高, 是不是小贴图, 动作名)。"""
    kind, no, fn = job
    layers, base, soft = globals()[fn](no)
    if not layers:
        return None
    turns = len(base) > 1 and isinstance(base[0], str)  # 有方向的
    axis = mirror(layers) if turns else None
    # 摩尔的身体和衣服要拼进同一张图，编号前面各加记号错开。记号得以字母开头：以数字开头的动画名浏览器整条不认，衣服一走就乱
    svg, boxes = bind(lean(layers) if turns or kind == 'mole' else layers, base, tag=f'm{no}_' if kind == 'mole' else '', axis=axis)
    if not svg:
        return None
    p = OUT / kind / f'{no}.svg.gz'  # 由脚本取来拼，存压缩的，取到后再解
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(gzip.compress(svg.encode(), 9, mtime=0))
    w, h = boxes.pop('base')[2:]
    return kind, no, w, h, soft, list(boxes)


def jobs(kinds):
    out = []
    if 'folk' in kinds:
        out += [('folk', code, 'folk') for code in FOLK]
    if 'mole' in kinds:
        out += [('mole', k, 'mole') for k in ('body', 'face', 'shadow', *(str(r[0]) for r in wardrobe()))]
    if 'lamu' in kinds:
        out += [('lamu', k, 'lamu') for k in LEVELS]
        out += [('lamu', f'{k}-{p.stem}', 'feed') for k in ('2', '3', '4', 'super') for p in sorted((src.CN / f'pet/swf/pet{"101" if k == "super" else k}').glob('180*.swf')) if p.stem.isdigit()]
    if 'spirit' in kinds:
        out += [('spirit', no, 'spirit') for no in re.findall(r'^\["(\d+)"', (ROOT / 'src/hero-data.ts').read_text().split('maps:')[0], re.M)]
    if 'creature' in kinds:
        for key, kind in re.findall(r'^\["(\w+)", \d+, "[^"]*", "(骑宠|天使)"', (ROOT / 'src/creatures-data.ts').read_text(), re.M):
            out.append(('creature', key, 'mount' if kind == '骑宠' else 'angel'))
    return out


RULE = {'spirit': '.mkh-p-{}', 'creature': '.mk-cr-{}', 'folk': '.mk-folk-{}', 'lamu': '.mk-lamu-{}', 'mole': '.mk-mole-{}'}


def main():
    kinds = sys.argv[1:] or list(RULE)
    for k in kinds:
        shutil.rmtree(OUT / k, ignore_errors=True)
    todo = jobs(kinds)
    with ProcessPoolExecutor(3) as pool:
        done = [r for r in pool.map(make, todo, chunksize=4) if r]
    lost = {j[1] for j in todo} - {r[1] for r in done}
    for k in kinds:
        rows = [r for r in done if r[0] == k]
        css = ''.join(f'{RULE[k].format(no)}{{--a:url(../assets/actors/{k}/{no}.svg.gz);--aw:{w:g};--ah:{h:g}{";--amax:1.6px" if soft else ""}}}\n' for _, no, w, h, soft, _ in rows)
        (ROOT / f'src/styles/actors.{k}.css').write_text('/* 由 tools/actors.py 生成，勿手改 */\n' + css)
        mb = sum(p.stat().st_size for p in (OUT / k).iterdir()) / 1048576
        print(f'{k}：{len(rows)} 个 {mb:.1f}MB，动作 {sum(len(r[5]) for r in rows)} 段')
    # 名单：只重做几类时，其余的沿用上次的
    data = ROOT / 'src/actors-data.ts'
    old = dict(re.findall(r"^  (\w+): '([^']*)',$", data.read_text(), re.M)) if data.exists() else {}
    old.update({k: ' '.join(r[1] for r in done if r[0] == k) for k in kinds})
    extra = {'folk': [], 'food': [], 'clothes': []}
    if data.exists():
        for k in extra:
            m = re.search(rf'^export const {k}[^=]*= (\[.*\])$', data.read_text(), re.M)
            extra[k] = json.loads(m[1]) if m else []
    if 'folk' in kinds:
        extra['folk'] = [[r[1], FOLK[r[1]][1], FOLK[r[1]][2], ' '.join(a for a in r[5] if '-' not in a)] for r in done if r[0] == 'folk']
    if 'lamu' in kinds:
        book = {str(v.get('id')): v['name'].strip() for v in items()}
        got = {}
        for r in done:
            if r[0] == 'lamu' and '-' in r[1]:
                got.setdefault(r[1].split('-')[1], []).append(r[1].split('-')[0])
        extra['food'] = [[int(no), book.get(no, no), ' '.join(v)] for no, v in sorted(got.items())]
    if 'mole' in kinds:
        made = {r[1] for r in done if r[0] == 'mole'}
        extra['clothes'] = [list(r) for r in wardrobe() if str(r[0]) in made]
    more = ('/** 页游地图角色：代号、名字、分组、情绪动作 */\nexport const folk: readonly (readonly [code: string, name: string, group: string, moods: string])[] = ' + json.dumps(extra['folk'], ensure_ascii=False)
            + '\n/** 能给拉姆用的道具：官方编号、名字、哪几级有动画 */\nexport const food: readonly (readonly [id: number, name: string, levels: string])[] = ' + json.dumps(extra['food'], ensure_ascii=False)
            + '\n/** 摩尔的衣服：官方编号、名字、槽位、属于哪一套 */\nexport const clothes: readonly (readonly [id: number, name: string, slot: number, suit: string])[] = ' + json.dumps(extra['clothes'], ensure_ascii=False) + '\n')
    data.write_text('// 由 tools/actors.py 生成，勿手改。\n/** 有原版动作的角色，按类列出编号。 */\nexport const moving = {\n' + ''.join(f"  {k}: '{v}',\n" for k, v in sorted(old.items())) + '} as const\n' + more)
    if lost:
        print('没做出来', sorted(lost)[:30])


if __name__ == '__main__':
    main()
