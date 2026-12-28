"""音乐和音效。产物：src/assets/music、src/assets/sounds、src/music-data.ts、src/sounds-data.ts、src/styles/sounds.css。
用法：python3 tools/sounds.py        需要本机有 ffmpeg、FFDec、UnityPy；取出来的原声缓存在 .cache/kit/sound/。

页游音乐是资源目录里的 mp3，原样复制，曲名取自各版客户端内嵌的「地图配乐表」；页游音效在小游戏的 swf 里，按链接名取。
手游的在安装包里，名字取自官方 SoundTable。勇士的在客户端镜像 res/sound、res/bgm，曲名按各张地图的配置叫。
歌手演唱的歌、翻唱的老歌、别的游戏借来的曲子都不收。
"""
import json
import re
import shutil
import struct
import subprocess
import tempfile
import zipfile
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import kit_sources as src

ROOT = src.HERE
CACHE = src.CACHE / 'sound'
BASE = src.CN.parent  # 国服站点根目录
MUSIC, SOUNDS = ROOT / 'src/assets/music', ROOT / 'src/assets/sounds'

# ---------- 页游音效：文件 链接名 代号 名字；mp3 结尾的是单独文件 ----------
PAGE = {
    '界面': """
resource/soundLib/lib1 S_button click 按钮|module/game/SimuClassRoom ShowPanel_Sound open 打开面板|module/game/Convey _Put_S close 收起|module/game/driverGame sound_choose select 选中|module/game/BuildGame ChangeSound switch 切换
module/game/SimuClassRoom GetItem_sound pick 拿起|module/game/SimuClassRoom PutItem_Sound put 放下""",
    '提示': """
module/game/trimmingLawn sound_sucess success 成功|resource/soundLib/lib1 S_fail fail 失败|module/game/SimuClassRoom Right_round right 答对|module/game/SimuClassRoom Wrong_sound wrong 答错|module/game/SimuClassRoom AddScore_Sound plus 加分|module/game/piaoliu2 S_jianfen minus 减分
module/game/rocket wuya.sound.levelup level-up 升级|module/game/rocket wuya.sound.gamewin win 胜利|module/game/piaoliu2 S_winner champion 冠军|module/game/ppl 过关 clear 过关|module/game/SimuClassRoom GameOver_Sound over 游戏结束|module/game/HitHamster ReadyGoSound ready 准备开始
module/game/Travelmanor warning warning 警告|module/external/hideAndseek wuya.sound.timeWillEnd hurry 时间快到|module/game/piaoliu2 S_djs ticking 倒计时|resource/angelsAndDemons/tdgame/TDGame Get_Star star 得到星星|module/game/trimmingLawn sound_gift gift 收到礼物|module/magic/Magic GETKEY_MUSIC key 拿到钥匙""",
    '动作': """
module/game/ppl 球破了 pop 泡泡破了|module/game/ppl 发射 shoot 发射|module/game/ppl 彩球跳动 bounce 弹跳|module/game/HitHamster HitedSound hit 打中|module/external/mNGame miss miss 没打中|module/external/mNGame match match 配对成功|module/game/Travelmanor EatBeans bean 吃到豆子
module/game/trimmingLawn sound_teletport teleport 传送|module/game/trimmingLawn sound_openDoor door 开门|module/magic/Magic STONEDOOR_MUCIS stone-door 石门|module/game/KulaTreasureHunt fla_s_Diamond diamond 挖到钻石|module/game/KulaTreasureHunt fla_S_Nuggets nugget 挖到金块|module/game/KulaTreasureHunt fla_s_Stones stone 挖到石头
resource/soundLib/boom.mp3 - boom 爆炸|module/game/rocket wuya.sound.lighting thunder 闪电|module/game/rocket wuya.sound.penshe flame 喷火|resource/soundLib/lib1 S_drum drum 鼓声|resource/soundLib/lib1 S_cracker firecracker 鞭炮|resource/soundLib/lib1 S_rocket rocket 冲天炮|resource/soundLib/lihua.mp3 - firework 礼花
module/game/driverGame sound_horn horn 喇叭|module/game/driverGame sound_engine engine 引擎|module/game/momoKart S_shace1 skid 刹车|resource/soundLib/fishGotoWater.mp3 - splash 落水|resource/soundLib/fishup.mp3 - hook 鱼上钩|module/game/ICStore WaterSound water 水声|module/game/BakeBread STEAM_MUSIC steam 蒸汽|module/game/BakeBread MIX_MUSIC mix 搅拌""",
    '动物': """
module/game/driverGame sound_duck duck 鸭子|module/game/ICStore BirdSound bird 小鸟|module/game/driverGame sound_lamu lamu 拉姆|module/singleGame/swf/game3 RABBIT rabbit 兔子|module/external/NewAngelIncubationPanel Sound_Happy angel-happy 天使开心|module/external/NewAngelIncubationPanel Sound_Angry angel-angry 天使生气""",
}
# ---------- 手游音效：包内名 代号 名字（名字按官方表精简） ----------
MOBILE = {
    '界面': 'common$commonbtnclick click 按钮|common$uiopen open 打开界面|common$closebtn close 关闭|common$registerclick enter 点击登录|common$clickorderboard select 点订单板',
    '提示': 'common$guidewarn notice 引导提示|common$bells bell 整点钟声|big$getsuperlam super 获得超拉|big$shenhaihuixiang_rewards wheel 转盘中奖|big$lamuclassbell class-bell 上下课铃',
    '动作': """common$breakground dig 开垦|common$cutgrass grass 割草|common$cuttree tree 砍树|common$foodtoplate plate 放菜|common$baitintowater splash 鱼饵入水|common$swimming swim 游泳|common$catchinsectnet net 捕虫网|common$motorcycle motorcycle 摩托车
common$coinpush coin 收放硬币|common$coinclear coin-clear 消除硬币|common$coinboom coin-boom 爆弹硬币|common$coinflame coin-flame 烈火硬币|common$coinfrozen coin-frozen 冰冻硬币|common$cointhunder coin-thunder 雷电硬币|common$pplclickcolorball pop 点彩虹球|common$pplclickfireball fireball 点火球""",
    '动物': 'common$cicadas cicada 蝉鸣',
}
# ---------- 勇士音效：文件 链接名 代号 名字。按钮经过、按下各一声，原版就是这么配的 ----------
HERO = {
    '界面': "BaseSound sound_button_down click 按下|BaseSound sound_button_over hover 经过|BaseSound sound_button_down1 press 按下大图标|BaseSound femanguid_button_sound guide 新手引导|"
          + '|'.join(f'BaseSound sound_button_00{i} note-{i} 工具栏音{n}' for i, n in enumerate('一二三四五六七', 1)),
    '提示': 'Sound taskComp_sound success 完成任务',
    '动作': 'BattleSound sfx_escape escape 逃跑|BattleSound sfx_rangout knock-out 打出场外',
    '招呼': 'Sound NPC_001_1 girl-1 小女孩一|Sound NPC_001_2 girl-2 小女孩二|Sound NPC_001_3 girl-3 小女孩三|Sound NPC_002_1 villager 村民|Sound NPC_003_1 elder 爷爷|Sound NPC_003_2 uncle 大叔|Sound NPC_003_3 guard 守卫|Sound NPC_004_1 lad 少年|Sound NPC_004_2 boy 小男孩',
}
# 勇士音乐：文件 曲名 还用在哪
HERO_MUSIC = '''001 吉普豆村 奇普力村长家、皮克小屋、废弃的土豆村|002 吉普地道 世界树1F、世界树2F|003 格历尔平原|004 摩尔王国 勇士广场、摩尔城堡吊桥、交易大厅、时空俱乐部|005 皇宫花园 勇士大厅、弓箭手协会、魔法师协会、剑士协会、忍者协会、国王呈见厅
006 麦田村 麦田小道、麦兜仓库、尼康康村长家|007 勇敢者旅馆 皮克司研究所、贝塔商会、贝多罗面包店、爱精灵协会、勇士学院|008 女神大圣堂|009 神秘地道|010 斗技场|011 弗雷基码头 弗雷基商会、弗雷基广场、T商会造船厂|012 修隐岛 锁修塔、克拉斯岩洞外
013 月光湖 草木树海、永夜村、永恒林荫|014 王国军营 史诗战场、巨石战场、各队准备室|015 曲目015 原版地图没有用到|016 曲目016 原版地图没有名字|018 曲目018 原版地图没有用到|019 曲目019 原版地图没有用到
201 下水道 普豆泥王领域、库噜王领域|202 风之洞穴 修炼之域|203 兽王峡谷 兽王洞穴、世界树底、月宫|204 曲目204 原版地图没有用到|205 曲目205 原版地图没有名字|206 曲目206 原版地图没有名字|207 曲目207 原版地图没有名字|301 曲目301 原版地图没有用到
RaceGame 竞速游戏|FT_BGM-001 战斗一|FT_BGM-002 战斗二|FT_BGM-003 战斗三|FT_BGM-11506-2 战斗四|FT_BGM-11506-3 战斗五|PK_BGM 玩家对战'''
# 手游音乐里不收的：署名歌手的歌、翻唱的老歌、载具声
SKIP = re.compile(r'催眠|戒不掉|没有深夜|恋爱频率|陪你到天亮|从前世界|小宇宙|无敌|细碎的烦恼|一条鱼的独白|玫瑰玫瑰|夜上海|匈牙利|满月派对|将军令|康定情歌|送别|四季歌|紫竹调|苏珊娜|手风琴|粉海豚|抓娃娃')
AMBIENT = 'big$castleenviron 城堡环境音|big$snowmountainenviron 雪山环境音|big$sandstorm 沙尘暴|big$wave 海浪|nightbgm 夜晚|0201yanhuayubgm 烟花雨|big$fireworks 烟花秀|miragebgm 海市蜃楼'
RENAME = dict(x.split(' ', 1) for x in '''0201chunjiedlbgm 春节登录|1124cbbgm 初冬城堡|1124dlbgm 初冬登录|20221208dlbgm 冬日登录|929dianjingbgm 电竞风登录|big$blackoutslz 荆棘丛林|big$farmbgmbest 牧场新曲|big$gamehousebest 白熊游戏屋|big$drawandguess 你画我猜|big$happyfarm2 开心农场
big$lammusicbox 拉姆音乐盒|ft_bgm_001 战斗一|ft_bgm_002 战斗二|ft_bgm_003 战斗三|pk_bgm 战斗四|big$startdialogue 三人对话|big$yaolanqu 摇篮曲|miwuzhaozebgm 迷雾沼泽|superlamubgm 超级拉姆|big$skytown 小镇专属|djcbbgm 古风主城|big$hundredflowerseason 百花季城堡|221027cbdtbgm 万圣节城堡'''.replace('\n', '|').split('|'))
TIDY = (('BGM', ''), ('背景音乐', ''), ('背景音', ''), ('音乐', ''), ('-初始版', ''), ('2024春节', '春节 '), ('5.26', ''), ('2022年', ''), ('20221124', '初冬 '), ('20221208', '冬日 '), ('20220929', ''), ('/电竞风', ' 电竞风'), ('（很夏天）', ''), ('2021年', ''), ('2023', ''), ('2022', ''), ('版本', ''), ('界面', ''), ('场景', ''), ('小游戏的', ''), ('全新', ''), ('米米号绑定赠送', ''), ('城堡夜晚基础-', ''), ('：', ' '), ('-', ' '), ('么么公主生日时的城堡限定', '么么公主的生日'))


def table(text):
    return [x.split(' ') for x in text.strip().replace('\n', '|').split('|')]


def body(path):
    """SWF 解压后的内容。"""
    b = Path(path).read_bytes()
    return zlib.decompress(b[8:]) if b[:3] == b'CWS' else b[8:]


def places():
    """曲子编号 -> 用到它的地图名。各年份的面板里嵌着当年的配乐表，合起来看。"""
    names = {int(a): b.strip() for a, b in re.findall(r'<Map\b[^>]*?\bID="(\d+)"[^>]*?\bName="([^"]*)"', (src.REPO / 'MoleRosetta/server/mole/online/conf/maps.xml').read_text('utf8', errors='ignore'))}
    use = {}
    for f in ('module/external/NewsPaperPanel', 'dll/ClientConfigDLL', 'resource/map/Map_10324', 'resource/map/Map_10068', 'module/external/SMCPanel', 'module/external/restaurantMenuBtnMain', 'module/external/angelPark/AngelHospital', 'module/external/TheftGiveBackPanel',
              'module/external/SunshineTrade', 'module/game/PaperCranesGameMain', 'module/external/JobUI/JobUI191', 'module/external/JobUI/JobUI381', 'module/external/Map251UIMain'):
        for no, songs, zh in re.findall(r'<map\s+id="(\d+)"\s+musicId="([^"]*)"[^>]*/>[ \t]*(?:<!--(.*?)-->)?', body(BASE / f'{f}.swf').decode('utf8', 'ignore')):
            for s in songs.split(','):
                s, name = s.split(':')[0].strip(), re.sub(r'任务副本地图|副本$|地图$|\d+$', '', zh.strip() or names.get(int(no), ''))
                if s and len(name) > 1 and name not in use.setdefault(s, []):
                    use[s].append(name)
    return use


def page_music():
    """[(文件, 曲名, 别处还用在哪, 是不是环境音)]"""
    folder, out, seen = BASE / 'resource/bgSounds', [], {}
    for song, where in sorted(places().items()):
        file = folder / f'{song}.mp3'
        if not file.exists() or re.search(r'ys|seer|flower', song):
            continue
        ambient = song.startswith('FX')
        name = next((w for w in where if (w, ambient) not in seen), where[0])
        n = seen[(name, ambient)] = seen.get((name, ambient), 0) + 1
        out.append((file, name + ('环境音' if ambient else '') + (f' {n}' if n > 1 else ''), '、'.join([w for w in where if w != name][:4]), ambient))
    return out


def sound_table():
    """手游官方声音表：包内名 -> (名字, 类型)。"""
    import UnityPy

    with zipfile.ZipFile(src.APK) as z:
        blob = z.read(next(n for n in z.namelist() if n.endswith('/config.ab') or n.endswith('config.ab')))
    env = UnityPy.load(blob[blob.find(b'UnityFS'):])
    b = next(o.read().m_Script.encode('utf-8', 'surrogateescape') for o in env.objects if o.type.name == 'TextAsset' and o.read().m_Name == 'SoundTable')
    out, i = {}, 4

    def text(i):
        n = struct.unpack_from('<H', b, i)[0]
        return b[i + 2:i + 2 + n].decode('utf8').strip(), i + 2 + n
    for _ in range(struct.unpack_from('<I', b, 0)[0]):
        name, i = text(i + 4)
        path, i = text(i)
        kind, i = text(i)
        i += 21
        out.setdefault(path.lower().replace('/', '$'), (name, kind))
    return out


def tidy(name):
    for a, b in TIDY:
        name = name.replace(a, b)
    return re.sub(r'\s+', ' ', name).strip(' ·') or '登录'


def fetch_flash(jobs, home, tag):
    """页游和勇士的音效：同一个 swf 一次导完。"""
    group = {}
    for file, link, code, _zh in jobs:
        if not (CACHE / f'{tag}-{code}.mp3').exists():
            group.setdefault(file, []).append((link, code))

    def one(item):
        file, want = item
        if file.endswith('.mp3'):
            return shutil.copy(home / file, CACHE / f'{tag}-{want[0][1]}.mp3')
        with tempfile.TemporaryDirectory(prefix='kit-snd-') as d:
            subprocess.run([src.JAVA, '-Xmx900m', '-jar', str(src.FFDEC), '-onerror', 'ignore', '-format', 'sound:mp3_wav', '-export', 'sound', d, str(home / f'{file}.swf')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=300)
            for link, code in want:
                hit = next((p for p in Path(d).rglob('*') if re.fullmatch(rf'\d+(_{re.escape(link)})+\.(mp3|wav)', p.name)), None)
                if hit:
                    encode(hit, CACHE / f'{tag}-{code}.mp3')
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(one, group.items()))


def encode(a, b, rate='96k'):
    if a.suffix == '.mp3':
        return shutil.copy(a, b)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(a), '-b:a', rate, str(b)], check=True)


def fetch_mobile(keys):
    import UnityPy

    todo = [k for k in keys if not (CACHE / f'mobile-{k}.mp3').exists()]
    if not todo:
        return
    with zipfile.ZipFile(src.APK) as z:
        where = {re.sub(r'^.*\$sound\$|\$(mp3|wav|ogg)\.ab$', '', n): n for n in z.namelist() if '$sound$' in n}
        for k in todo:
            blob = z.read(where[k])
            env = UnityPy.load(blob[blob.find(b'UnityFS'):])
            clip = next(o.read() for o in env.objects if o.type.name == 'AudioClip')
            (CACHE / f'mobile-{k}.wav').write_bytes(next(iter(clip.samples.values())))
    wavs = [CACHE / f'mobile-{k}.wav' for k in todo]
    with ThreadPoolExecutor(5) as pool:
        list(pool.map(lambda w: encode(w, w.with_suffix('.mp3'), '48k'), wavs))
    for w in wavs:
        w.unlink()


def measure(file, aim):
    """时长，和把响度拉到差不多所需的倍率（只降不升）。"""
    log = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(file), '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True, errors='replace').stderr
    h, m, s = re.search(r'Duration: (\d+):(\d+):([\d.]+)', log).groups()
    mean = float(re.search(r'mean_volume: (-?[\d.]+)', log)[1])
    return round(int(h) * 3600 + int(m) * 60 + float(s), 1), round(min(1, 10 ** ((aim - mean) / 20)), 2)


def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    fx = [('page', g, *x) for g, t in PAGE.items() for x in table(t)]
    fetch_flash([x[2:] for x in fx], BASE, 'page')
    brave = [('hero', g, *x) for g, t in HERO.items() for x in table(t)]
    fetch_flash([x[2:] for x in brave], src.HERO / 'res/sound', 'hero')
    small = [('mobile', g, *x) for g, t in MOBILE.items() for x in table(t)]
    names = sound_table()
    with zipfile.ZipFile(src.APK) as z:
        packed = {re.sub(r'^.*\$sound\$|\$(mp3|wav|ogg)\.ab$', '', n) for n in z.namelist() if '$sound$' in n}
    air = dict(x for x in table(AMBIENT))
    used = {x[2] for x in small}
    songs = sorted(k for k in packed if k in names and names[k][1] == '背景音乐' and k not in air and k not in used and not SKIP.search(names[k][0]))
    fetch_mobile([x[2] for x in small] + songs + list(air))

    lost = [x[4] for x in fx + brave if not (CACHE / f'{x[0]}-{x[4]}.mp3').exists()]
    if lost:
        raise SystemExit(f'没取到：{lost}')
    for d in (MUSIC, SOUNDS):
        shutil.rmtree(d, ignore_errors=True)
        for e in ('page', 'mobile', 'hero'):
            (d / e).mkdir(parents=True)
    out_fx, out_music = [], []
    for ed, g, *x in fx + small + brave:
        code, zh = x[-2:]
        shutil.copy(CACHE / (f'mobile-{x[0]}.mp3' if ed == 'mobile' else f'{ed}-{code}.mp3'), SOUNDS / ed / f'{code}.mp3')
        out_fx.append([ed, code, zh, g])
    for file, name, more, ambient in page_music():
        shutil.copy(file, MUSIC / 'page' / file.name)
        out_music.append(['page', file.name, name, more, '环境音' if ambient else '音乐'])
    seen = {}
    for k in songs + list(air):
        name = air.get(k) or RENAME.get(k) or tidy(names[k][0])
        n = seen[name] = seen.get(name, 0) + 1
        file = re.sub(r'^big\$', '', k) + '.mp3'
        shutil.copy(CACHE / f'mobile-{k}.mp3', MUSIC / 'mobile' / file)
        out_music.append(['mobile', file, name + (f' {n}' if n > 1 else ''), '', '环境音' if k in air else '音乐'])
    for no, name, *more in (x.split(' ') for x in HERO_MUSIC.replace('\n', '|').split('|')):
        file = f'{no}.mp3' if 'BGM' in no else f'BGM-{no}.mp3'
        shutil.copy(src.HERO / 'res/bgm' / file, MUSIC / 'hero' / file)
        out_music.append(['hero', file, name, ''.join(more), '音乐'])
    with ThreadPoolExecutor(5) as pool:
        for row, (sec, gain) in zip(out_fx, pool.map(lambda r: measure(SOUNDS / r[0] / f'{r[1]}.mp3', -20), out_fx)):
            row += [sec, gain]
        for row, (sec, gain) in zip(out_music, pool.map(lambda r: measure(MUSIC / r[0] / r[1], -22), out_music)):
            row += [sec, gain]

    def rows(x):
        return '[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in x) + '\n]\n'
    head = '// 由 tools/sounds.py 生成，勿手改。'
    voice = {f'NPC_{link[4:]}': code for _f, link, code, _z in table(HERO['招呼'])}
    said = (src.HERO / 'res/config_embed/npcSound.xml').read_text()
    greet = {n: voice[m[1]] for m in re.finditer(r'<Sound ID="\d+" res="([^"]+)">(.*?)</Sound>', said, re.S) for n in re.findall(r'<Npc ID="(\d+)"', m[2])}
    (ROOT / 'src/sounds-data.ts').write_text(head + "每行：版本、代号、名字、分类、秒数、播放倍率。\nexport const rows = " + rows(out_fx).rstrip() + " as const\n"
                                             + "/** 勇士角色开口时的招呼声：角色编号 → 音效名，照官方的配音表。 */\nexport const greet: Readonly<Record<string, string>> = " + json.dumps(greet) + "\n")
    (ROOT / 'src/music-data.ts').write_text(head + "每行：版本、文件、曲名、还用在哪、分类、秒数、播放倍率。\nexport const rows: readonly (readonly [edition: 'page' | 'mobile' | 'hero', file: string, title: string, note: string, group: string, seconds: number, gain: number])[] = " + rows(out_music))
    (ROOT / 'src/styles/sounds.css').write_text('/* 由 tools/sounds.py 生成，勿手改。音频地址借背景图带出来：打包器会连文件一起处理，元素不显示就不会下载 */\n'
                                                + ''.join(f'.mk-snd-{ed}-{code}{{background-image:url(../assets/sounds/{ed}/{code}.mp3)}}\n' for ed, code, *_ in out_fx))

    def mb(d):
        return sum(p.stat().st_size for p in d.rglob('*.mp3')) / 1048576
    print(f'音效 {len(out_fx)} 个 {mb(SOUNDS):.1f}MB，音乐 {len(out_music)} 首 {mb(MUSIC):.1f}MB')


if __name__ == '__main__':
    main()
