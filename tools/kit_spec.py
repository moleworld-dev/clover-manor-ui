"""部件清单：每个部件用哪张原件、怎么切、怎么加工。来源写法见 kit_sources.py；前面加 rect: 或 ring: 表示把圆角矩形、圆环贴图转成矢量。

选项：
  up / over / down / off   常态、悬停、按下、禁用四种状态的来源；写成列表表示多层叠放
  slice                    九宫格切边（上、右、下、左，单位是原图像素；一个数表示四边相同）
  scale                    显示倍率；'h' 表示跟随组件高度等比缩放。矢量默认 1，手游图默认 0.5（原图是两倍图）
  notext / keep / drop     去掉图里的字 / 只留第几条路径 / 去掉某种填充色的路径
  hue                      换色（转色相度数、饱和度倍率、明度倍率）
  paint                    按顺序替换渐变色标
  swap / ghost             把某个颜色换成另一个 / 把近白的半透明部分染色
  same / drop_paths / under  让第几条路径改用另一条的填充 / 去掉第几条路径 / 在它们下面垫一块同色圆角底
  flip / soft              左右镜像 / 把实心投影改成半透明
  face                     可见面在图里的内缩（上、右、下、左），外圈白边和投影不算在内；组件按可见面对齐
  mirror / crop / frames   补全右半边 / 裁切 / 逐帧动画
  flat                     逐行取平均色，抹掉拉宽后会露出的竖纹
  solid                    把半透明底压实到这个不透明度
  crisp                    去掉贴图压缩留下的半透明噪点（投影改由样式画）
  rot / tint / mul         旋转 / 整张换成某个颜色 / 三个颜色通道各乘一个数
  piece / max              只取整张图里第几大的一片（从 0 数）/ 最长边缩到多少
  live                     会动的版本（别名:元件:帧），静止图也从同一个元件取，两张才对得齐
  once / poster / span     动画只播一遍 / 静止时用第几帧 / 只要第几帧到第几帧
  without / dense          去掉元件里的哪几个子元件 / 半透明的地方加重几倍（原件为深色画面设计，放到浅底上太淡）
"""
import json
import re
from pathlib import Path

PUPPETS = json.loads(Path(__file__).with_name('puppets.json').read_text())


def pill(*refs, cut, **kw):
    """高度固定、左右拉伸的条形件。"""
    d = dict(zip(('up', 'over', 'down'), refs))
    return dict(d, slice=(0, cut, 0, cut) if isinstance(cut, int) else cut, scale='h', **kw)


_TIERS = {'bronze': 'K:hero/m/BookListModule:51:8,22-30', 'silver': 'K:hero/m/BookListModule:65:1,14-22', 'golden': 'K:hero/m/BookListModule:88:8,23-31'}
GLOSSY = ('s:ui:3918', 's:ui:3919', 's:ui:3920')
MPILL = ('m:ccdll:94:1', 'm:ccdll:94:2', 'm:ccdll:94:3')
HERO_RED = ('S:hero/login:270:1', 'S:hero/login:271:1', 'S:hero/login:270:1')
HERO_BLUE = ('S:hero/login:266:1', 'S:hero/login:267:1', 'S:hero/login:266:1')
C2 = 'a:c_common2/'

_TY = 'resicon_i_item_tongyong1'  # 手游一部分界面件和物品图标放在同一个包里

SPEC = {
    # ================= 两版页游共用 =================
    'page': {
        'search': pill('s:ui:4670', cut=13),
        # 和角色说话：带小尖角的长框、脚边的名牌、右上角关闭、续说的小三角；选项前面的小图标说明点了会怎样
        'dlg': dict(up='F:npcdlg:7:0', slice=(52, 26, 26, 48)),
        'dlg-name': dict(up='K:npcdlg:26:23-28', slice=14),
        'dlg-close': dict(up='B:npcdlg:13:up', over='B:npcdlg:13:over', down='B:npcdlg:13:down'),
        'dlg-next': dict(up='F:npcdlg:28:0'),
        **{f'say-{k}': dict(up=f'F:npcdlg:{n}:0') for n, ks in ((38, 'talk'), (36, 'task plot'), (34, 'done'), (30, 'play shop gift'), (32, 'fight')) for k in ks.split()},
        'search-clear': dict(up='b:ui:4676:up', over='b:ui:4676:over', down='b:ui:4676:down'),
        'search-icon': dict(up='s:wizard:85'),
        'divider': dict(up='s:ui:6940', slice=(0, 10, 0, 10), scale=.45),
        'arrow': dict(up='b:bag:254:up', over='b:bag:254:over', down='b:bag:254:down'),
        'chevron': dict(up='b:ui:6830:up'),
        'radio-off': dict(up='m:ccdll:70'),
        'radio-on': dict(up='m:ccdll:100'),
        'badge-dot': dict(up='s:login:225', scale='h'),
        'badge-pill': pill('s:login:30', cut=12, hue=(-32, 1.1, .98)),
        'step-now': dict(up='s:login:225'),
        'step-done': dict(up='s:login:225', hue=(92, .8, .82)),
        'step-todo': dict(up='s:login:225', hue=(20, .28, 1)),
        'heart-on': dict(up='s:ui:2058'),
        'heart-off': dict(up='s:ui:2058', hue=(0, .08, 1)),
        'badge-new': dict(live='top:101', poster=4),
        'broadcast': dict(up='s:index:160', slice=(0, 180, 0, 180), scale='h'),
        'broadcast-horn': dict(live='index:163'),
        'broadcast-go': dict(up='m:index:170'),
        'icon-frame': dict(up='s:spirit:124'),
        'signal': dict(up=['s:ui:3255', 's:ui:3259', 's:ui:3260', 's:ui:3261', 's:ui:3262', 's:ui:3263', 's:ui:3264'], frames=True),
        'loading': dict(up=['s:login:%d' % n for n in range(2, 14)], frames=True),
        'walk': dict(up=['m:tw11:174:%d' % n for n in range(1, 7)], frames=True),
        'avatar-lamu': dict(up='s:main:42'),
        'wheel': dict(up='wheel:plate'),
        'wheel-lit': dict(up='wheel:lit', cells=10),
        'wheel-stand': dict(up='wheel:stand'),
        'wheel-btn': dict(up='wheel:btn:up', over='wheel:btn:over', down='wheel:btn:down'),
        'level-1': dict(up='s:ui:2043'),
        'level-2': dict(up='s:ui:2045'),
        'level-3': dict(up='s:ui:2047'),
        'level-4': dict(up='s:ui:2049'),
        'level-5': dict(up='s:ui:2051'),
        'level-6': dict(up='s:ui:2053'),
        'level-7': dict(up='s:ui:2055'),
        'rank-1': dict(up='s:ui:2055'),
        'rank-2': dict(up='s:ui:2053'),
        'rank-3': dict(up='s:ui:2051'),
        'medal-wood': dict(up='s:index:436'),
        'medal-iron': dict(up='s:index:438'),
        'medal-bronze': dict(up='s:index:441'),
        'medal-silver': dict(up='s:index:444'),
        'medal-gold': dict(up='s:index:449'),
        'medal-wing': dict(up='s:ui:5463'),
        'medal-goldwing': dict(up='s:ui:5465'),
        'medal-shield': dict(up='s:index:1061'),
        'coin-bean': dict(up='s:spirit:299', keep=tuple(range(2, 20)), crop=(1, 1, 38, 28)),
        'coin-gold': dict(up='s:pay:28', keep=tuple(range(3, 14)), crop=(9, 9, 48, 48)),
        'coin-copper': dict(up='s:afu:54'),
        'coin-pile': dict(up='s:ice:371'),
        'board-wood': dict(up='s:crop:1', slice=(56, 78, 50, 78), scale=.5),
        'board-black': dict(up='s:ice:214', slice=60, scale=.5),
        'board-paper': dict(up='s:summer:124', slice=(40, 60, 34, 60), scale=.6),
        'board-scroll': dict(up='s:book:51', slice=(50, 40, 34, 100), scale=.5, crop=(0, 0, 726, 474)),
        'board-cloud': dict(up='s:book:363'),
        'board-gold': dict(up='s:ui:5862'),
        'bubble-think': dict(up='s:book:363'),
        'bubble-shout': dict(up='s:tease:20'),
        'stamp': dict(up='m:job:10'),
        'result-success': dict(up='s:index:874'),
        'result-danger': dict(up='s:index:409'),
        'result-warning': dict(up='s:login:357'),
        'result-info': dict(up='s:login:358'),
        'empty': dict(up='s:crop:8'),
    },

    # ================= 页游 · 方正 =================
    'boxy': {
        'btn-primary': pill(*GLOSSY, cut=11, notext=True),
        'btn-secondary': pill('s:login:289', 's:login:290', 's:login:289', cut=11, notext=True),
        'btn-info': pill('s:ui:3922', 's:ui:3923', 's:ui:3924', cut=11, notext=True),
        'btn-success': pill(*GLOSSY, cut=11, notext=True, hue=(88, 1, .86)),
        'btn-danger': pill(*GLOSSY, cut=11, notext=True, hue=(-24, 1, .84)),
        'btn-warning': pill('s:login:82', cut=11),
        'btn-cream': pill('s:reg:28', cut=14),
        'btn-pink': pill('s:prince:76', cut=9),
        'btn-festive': pill('s:spring:1', 's:spring:2', 's:spring:1', cut=9, notext=True),
        'text-ok': dict(up='B:ui:3921:up', over='B:ui:3921:over', down='B:ui:3921:down'),
        'text-cancel': dict(up='B:ui:3925:up', over='B:ui:3925:over', down='B:ui:3925:down'),
        'text-delete': dict(up='B:ui:4688:up', over='B:ui:4688:over', down='B:ui:4688:down'),
        'text-buy': dict(up='B:book:65:up', over='B:book:65:over', down='B:book:65:down'),
        'text-pick': dict(up='B:spring:4:up', over='B:spring:4:over', down='B:spring:4:down'),
        'text-swap': dict(up='B:summer:14:up', over='B:summer:14:over', down='B:summer:14:down'),
        'text-login': dict(up='B:reg:48:up', over='B:reg:48:over', down='B:reg:48:down'),
        'text-back': dict(up='B:reg:37:up', over='B:reg:37:over', down='B:reg:37:down'),
        'ibtn': dict(up='b:ui:6819:up', over='b:ui:6819:over', down='b:ui:6819:down', keep=(0, 1), scale='h'),
        'close': dict(up='b:ui:4676:up', over='b:ui:4676:over', down='b:ui:4676:down'),
        'modal-close': dict(up='b:ui:1593:up', over='b:ui:1593:over', down='b:ui:1593:down'),
        'title': dict(up='s:spring:33', mirror=True, lap=6, slice=(0, 60, 0, 60), scale='h'),
        'tab-on': dict(up='s:ui:4516', slice=(12, 14, 3, 14), scale='h'),
        'tab-off': dict(up='s:ui:4517', slice=(12, 14, 3, 14), scale='h'),
        'toast': dict(up='s:ui:4420', slice=18, scale=.7),
        'coin-bar': pill('s:reg:28', cut=14),
        'step-up': dict(up='b:ui:6819:up', over='b:ui:6819:over', down='b:ui:6819:down'),
        'step-down': dict(up='b:ui:6826:up', over='b:ui:6826:over', down='b:ui:6826:down'),
        'field': dict(up='s:ui:3043', slice=8),
        'area': dict(up='s:ui:3043', slice=8),
        'select-arrow': dict(up='m:ccdll:58:1'),
        'panel': dict(up='s:index:422', slice=12),
        'panel-success': dict(up='s:index:422', slice=12, hue=(36, .85, .98)),
        'panel-info': dict(up='s:index:422', slice=12, hue=(140, .62, 1)),
        'panel-danger': dict(up='s:index:422', slice=12, hue=(-52, .7, 1)),
        'check-off': dict(up='m:login14:42:2'),
        'check-on': dict(up='m:login14:42:1'),
        'switch-off': pill('s:index:624', cut=9),
        'switch-on': pill([('s:index:624', 0, 0), ('s:index:625', 2, 2)], cut=9),
        'knob-off': dict(up='m:login14:342', hue=(0, .25, 1)),
        'knob-on': dict(up='m:login14:342'),
        'rate-on': dict(up='s:wizard:219'),
        'rate-off': dict(up='s:wizard:102'),
        'track': pill('s:index:624', cut=9),
        'bar-main': pill('s:index:625', cut=6),
        # 轮廓取经验条，颜色取宠物状态条的原色
        'bar-orange': pill('s:index:625', cut=6, paint=('#ffd34d', '#ff6600')),
        'bar-blue': pill('s:index:625', cut=6, paint=('#9be7ff', '#3399ff')),
        'bar-pink': pill('s:index:625', cut=6, paint=('#ffbfe2', '#ee3399')),
        'bar-green': pill('s:index:625', cut=6, paint=('#dcf66e', '#71d017')),
        'bar-violet': pill('s:index:625', cut=6, paint=('#e8c6ff', '#b55fe0')),
        'thumb': dict(up='m:login14:342'),
        'card': dict(up='s:ui:2180', slice=26),
        'card-gold': dict(up='s:ui:4118', slice=24),
        'modal': dict(up='F:ui:6751:6744,3925,6745,6747,6748,4616,6749,6750', slice=34),  # 确认使用、加好友这类矩形按钮的对话框用的就是这种边
        'tip': dict(up='s:ui:7296', slice=13),
        'bubble': dict(up='s:ui:4704', slice=17),
        'avatar': dict(up='s:ui:4420', slice=16),
        'avatar-face': dict(up='s:lhome:39'),
        'tag': dict(up='s:ui:4420', slice=18, scale=.42),
        'tag-green': dict(up='s:ui:4420', slice=18, scale=.42, hue=(62, .8, .96)),
        'tag-blue': dict(up='s:ui:4420', slice=18, scale=.42, hue=(160, .7, 1)),
        'tag-pink': dict(up='s:ui:4420', slice=18, scale=.42, hue=(-62, .6, 1)),
        'tag-violet': dict(up='s:ui:4420', slice=18, scale=.42, hue=(-128, .55, 1)),
        'tag-orange': dict(up='s:ui:4420', slice=18, scale=.42, hue=(-16, .85, 1)),
        'slot': dict(up='s:ui:2182', slice=10),
        'slot-q1': dict(up='s:ui:2182', slice=10, hue=(52, .85, .92)),
        'slot-q2': dict(up='s:ui:2182', slice=10, hue=(158, .8, 1)),
        'slot-q3': dict(up='s:ui:2182', slice=10, hue=(232, .6, 1)),
        'slot-q4': dict(up='s:ui:2182', slice=10, hue=(-24, 1, 1)),
        'slot-on': dict(up='s:ui:2187'),
        'row': dict(up='m:ccdll:64', over='s:ui:3717', slice=3),
        'thead': dict(up='s:lhome:251', slice=9),
        'bar-head': dict(up='s:ui:1126', slice=8),
        'day-cell': dict(up='s:spring:6', slice=14),
        'day-now': dict(up='s:spring:6', slice=14, swap={'#ffffff': '#ffe37a'}, hue=(-14, 1, 1)),
        'scroll-track': dict(up='s:ccdll:82'),
        'scroll-thumb': dict(up='s:ccdll:86', slice=(14, 0, 14, 0)),
        'scroll-grip': dict(up='s:ccdll:88'),
        'scroll-box': dict(up='s:ccdll:52'),
        'scroll-tri': dict(up='s:ccdll:54'),
    },

    # ================= 页游 · 圆润 =================
    'round': {
        'btn-primary': pill(*MPILL, cut=34),
        'btn-info': pill('m:ccdll:47:1', 'm:ccdll:47:2', 'm:ccdll:47:3', cut=34),
        'btn-success': pill('m:ccdll:24:1', 'm:ccdll:24:2', 'm:ccdll:24:3', cut=34),
        # 这两个原件的投影朝左，镜像后与其它键一致
        'btn-secondary': pill('s:index:1229', 's:index:1231', 's:index:1233', cut=36, flip=True),
        'btn-danger': pill('s:index:1235', 's:index:1237', 's:index:1235', cut=36, flip=True, soft=True),
        'btn-warning': pill(*MPILL, cut=34, hue=(17, 1, 1)),
        'btn-cream': pill('s:ice:274', 's:ice:277', cut=20, drop_paths=(0,)),
        'btn-pink': pill('s:login:260', cut=18),
        'btn-festive': pill('s:login:93', cut=34),
        'text-ok': dict(up='B:ui:1258:up', over='B:ui:1258:over', down='B:ui:1258:down'),
        'text-cancel': dict(up='B:ui:1262:up', over='B:ui:1262:over', down='B:ui:1262:down'),
        'text-agree': dict(up='B:ui:1599:up', over='B:ui:1599:over', down='B:ui:1599:down'),
        'text-refuse': dict(up='B:ui:1603:up', over='B:ui:1603:over', down='B:ui:1603:down'),
        'text-send': dict(up='B:ui:4431:up', over='B:ui:4431:over', down='B:ui:4431:down'),
        'text-next': dict(up='B:ui:5260:up', over='B:ui:5260:over', down='B:ui:5260:down'),
        'text-know': dict(up='B:login:368:up', over='B:login:368:over', down='B:login:368:down'),
        'ibtn': dict(up='s:ui:634', over='s:ui:642', down='s:ui:644', off='s:ui:5535', scale='h'),
        'close': dict(up='b:ui:1593:up', over='b:ui:1593:over', down='b:ui:1593:down'),
        'modal-close': dict(up='b:afu:94:up', over='b:afu:94:over', down='b:afu:94:down'),
        'title': dict(up='s:crop:20', notext=True, slice=(0, 50, 0, 50), scale='h'),
        'tab-on': dict(up='s:homeui:253', slice=(12, 14, 2, 14), scale='h'),
        'tab-off': dict(up='s:homeui:246', slice=(12, 14, 2, 14), scale='h'),
        'page-off': dict(up='s:ui:634', over='s:ui:642', down='s:ui:644', scale='h'),
        'page-on': dict(up='s:ui:642', scale='h'),
        'page-prev': dict(up='b:afu:46:up', over='b:afu:46:over', down='b:afu:46:down'),
        'page-next': dict(up='b:afu:51:up', over='b:afu:51:over', down='b:afu:51:down'),
        'step-side': dict(up='s:friend:157', over='s:friend:158'),
        'field': dict(up='s:prince:60', slice=(12, 16, 12, 16)),
        'area': dict(up='m:ccdll:81', slice=9),
        'select-arrow': dict(up='b:ui:6830:up'),
        'panel': dict(up='s:ui:4058', slice=18),
        'panel-success': dict(up='s:ui:4058', slice=18, hue=(36, .85, .98)),
        'panel-info': dict(up='s:ui:4058', slice=18, hue=(140, .62, 1)),
        'panel-danger': dict(up='s:ui:4058', slice=18, hue=(-52, .7, 1)),
        'toast': pill('s:login:30', cut=12),
        'coin-bar': pill('s:login:30', cut=12),
        'check-off': dict(up='s:friend:122'),
        'check-on': dict(up=[('s:friend:122', 0, 0), ('m:login14:42:1', 6, 6, 40, 40)], layer={1: dict(keep=(2, 3))}),
        'radio-off': dict(up='s:ui:634'),
        'radio-on': dict(up=[('s:ui:634', 0, 0), ('s:ui:642', 13.75, 13.75, 32, 32)]),
        'switch-off': pill('s:spirit:184', cut=12),
        'switch-on': pill([('s:spirit:184', 0, 0), ('s:spirit:182', 1, 1, 78.15, 23.5)], cut=12),
        'knob-off': dict(up='s:ui:5535'),
        'knob-on': dict(up='s:ui:634'),
        'rate-on': dict(up='s:index:321'),
        'rate-off': dict(up='s:index:321', hue=(0, .12, 1)),
        'track': pill('s:spirit:184', cut=12),
        'bar-main': pill('s:spirit:182', cut=11),
        'bar-orange': pill('s:dragon:62', cut=14),
        'bar-violet': pill('s:dragon:34', cut=14),
        'bar-green': pill('s:spirit:182', cut=11, hue=(62, .85, .86)),
        'bar-blue': pill('s:spirit:182', cut=11, hue=(168, .85, 1)),
        'bar-pink': pill('s:spirit:182', cut=11, hue=(-62, .75, 1)),
        'thumb': dict(up='s:ui:634', over='s:ui:642'),
        'card': dict(up='s:ui:4118', slice=24, same={7: 6}, drop_paths=(8,), under=(14, 12, 127, 64, 8)),  # 去掉中间那道波浪，拉高后会压在文字底下
        'card-gold': dict(up='s:afu:64', slice=(36, 36, 20, 36)),
        'modal': dict(up=[('s:award:13', 0, 0), ('s:award:5', 13, 13), ('s:award:13', 0, 0)], slice=34, scale=.6),
        'tip': dict(up='s:friend:122', slice=14, scale=.8),
        'bubble': dict(up='s:friend:122', slice=14),
        'avatar': dict(up='s:spirit:124'),
        'avatar-face': dict(up='s:book:137'),
        'tag': pill('s:login:30', cut=12),
        'tag-green': pill('s:login:30', cut=12, hue=(48, .85, .95)),
        'tag-blue': pill('s:login:30', cut=12, hue=(158, .75, 1)),
        'tag-pink': pill('s:login:30', cut=12, hue=(-70, .55, 1)),
        'tag-violet': pill('s:login:30', cut=12, hue=(-132, .5, 1)),
        'tag-orange': pill('s:login:30', cut=12, hue=(-16, .95, 1)),
        'slot': dict(up='s:afu:72', slice=18),
        'slot-q1': dict(up='s:afu:72', slice=18, hue=(82, .9, .9)),
        'slot-q2': dict(up='s:afu:72', slice=18, hue=(178, .9, 1)),
        'slot-q3': dict(up='s:afu:72', slice=18, hue=(250, .8, 1)),
        'slot-q4': dict(up='s:afu:72', slice=18, hue=(16, 1.5, 1)),
        'slot-on': dict(up='s:spirit:165'),
        'thead': dict(up='s:lhome:174', slice=(0, 22, 0, 22)),
        'row': dict(up='s:prince:60', slice=(12, 16, 12, 16), scale=.9),
        'bar-head': dict(up='m:ccdll:81', slice=9),
        'day-cell': dict(up='s:friend:122', slice=14),
        'day-now': dict(up='s:friend:122', slice=14, swap={'#ffffff': '#ffe68f'}, hue=(-12, 1, 1)),
        'scroll-track': dict(up='s:login14:339'),
        'scroll-thumb': dict(up='s:login14:341', slice=(10, 0, 10, 0)),
        'scroll-grip': dict(up='s:login14:343'),
        'scroll-tri': dict(up='s:login14:346'),
    },

    # ================= 手游 =================
    'mobile': {
        # 和角色说话（TalkPanel）：普通、自言自语、惊呼、旁白四种底；名牌、续说箭头；选项按做什么换底色和图标
        **{f'dlg{k}': dict(up=f'a:{a}/T_Task_bg_dialog_{n}', scale=.42) for k, a, n in (('', _TY, 'zc_'), ('-aside', _TY, 'pb'), ('-shout', 'a_bigbg_t_task_bg_dialog_jy', 'jy'), ('-think', 'a_bigbg_t_task_bg_dialog_zyzy', 'zyzy'))},
        'dlg-name': dict(up=f'a:{_TY}/T_Task_bg_dialog_name', scale=.42),
        'dlg-next': dict(up=f'a:{_TY}/T_Task_btn_arrow'),
        **{f'opt{k}': dict(up=f'a:{_TY}/T_Task_bg_dialog0{n}') for k, n in (('', 1), ('-task', 2), ('-done', 3), ('-plot', 4))},
        **{f'say-{k}': dict(up=f'a:{_TY}/T_Task_icon_{n}') for k, n in (('talk', 'close'), ('task', 'jiaofu'), ('done', 'jiequ'), ('plot', 'juqingrenwu'), ('gift', 'liwu'), ('shop', 'shop'), ('play', 'game'), ('fight', 'game'))},
        # 标准键：贴图有压缩噪点，用 trace_mobile_key.py 描出的矢量模板套原色
        'btn-primary': dict(up='key:primary', slice=(0, 44, 0, 64), scale='h'),
        'btn-secondary': dict(up='key:secondary', slice=(0, 44, 0, 64), scale='h'),
        'btn-success': dict(up='key:success', slice=(0, 44, 0, 64), scale='h'),
        'btn-danger': dict(up='key:danger', slice=(0, 44, 0, 64), scale='h'),
        'btn-off': dict(up='key:off', slice=(0, 44, 0, 64), scale='h'),
        'btn-cream': dict(up='key:cream', slice=(0, 44, 0, 64), scale='h'),
        'btn-warning': dict(up='rect:a:c_common_game/btn_OK', scale='h'),
        'btn-info': dict(up='rect:a:c_common_game/btn_cancel', scale='h'),
        'btn-pink': dict(up='a:c_common4/DJS_btn_back', slice=(0, 90, 0, 40), scale='h', crisp=True),
        'btn-festive': dict(up='a:c_common3/Common_huodong_btn', slice=(0, 40, 0, 40), scale='h', crisp=True),
        'text-buy': dict(up='a:shop/shop_btn_goumai'),
        'text-back': dict(up='a:c_common3/bth_back'),
        'text-skip': dict(up='a:c_common_special/tiaoguo'),
        'ibtn': dict(up='a:c_common1/M_Main_btn_icon', scale='h'),
        'close': dict(up='a:c_common/C_Common_btn_close_window1'),
        'modal-close': dict(up='a:c_common_game/btn_close'),
        'search-clear': dict(up=C2 + 'C_Common_btn_close2'),
        'search-icon': dict(up='a:m_main1/M_Main_icon_sousuo'),
        'divider': dict(up='a:m_main1/fengexian'),
        'title': dict(up='a:c_common_bigbg/title_win2', slice=(0, 150, 0, 150), scale='h'),
        'tab-on': dict(up=C2 + 'common_btn_yeqian1', slice=(0, 40, 0, 66), scale='h'),
        'tab-off': dict(up=C2 + 'common_btn_yeqian2', scale='h'),
        'arrow': dict(up='a:m_main/M_Main_btn_arrow01', flip=True),
        'step-plus': dict(up=C2 + 'C_Common_btn_jiajian1'),
        'step-minus': dict(up=C2 + 'C_Common_btn_jiajian2'),
        'field': dict(up='rect:' + C2 + 'C_Common_bg_SousuoBg'),
        'area': dict(up='rect:' + C2 + 'C_Common_bg_SousuoBg'),
        'search': dict(up='rect:' + C2 + 'C_Common_bg_SousuoBg'),
        'chevron': dict(up='a:m_main/M_Main_btn_arrow01', rot=-90),
        'select-arrow': dict(up='a:m_main/M_Main_btn_arrow01', rot=-90),
        'panel': dict(up='rect:' + C2 + 'common_bg_TipsBg1'),
        'panel-success': dict(up='rect:' + C2 + 'common_bg_TipsBg1', hue=(58, 1.35, .98)),
        'panel-info': dict(up='rect:' + C2 + 'common_bg_TipsBg1', hue=(152, 1.5, 1)),
        'panel-danger': dict(up='rect:' + C2 + 'common_bg_TipsBg1', hue=(-42, 1.7, 1)),
        'toast': dict(up='rect:a:shop/Shop_bg_tips', solid=.93),
        'coin-bar': dict(up='a:c_common1/C_Common_bg_ziyuan', scale='h'),
        'check-off': dict(up=[('a:c_common1/C_Common_bg_selectbg', 0, 0, 80, 80)], slice=0, scale=.25),
        'check-on': dict(up=[('a:c_common1/C_Common_bg_selectbg', 0, 0, 80, 80), (C2 + 'C_Common_xuanze_duigou_', 2, 14)], slice=0, zoom=2, scale=.25),
        'radio-off': dict(up=C2 + 'common_bg_xz'),
        'radio-on': dict(up=[(C2 + 'common_bg_xz', 0, 0), (C2 + 'common_bg_xz1', 6, 6)]),
        'switch-off': dict(up=C2 + 'switch_yinshen_02', slice=(0, 31, 0, 31), scale='h'),
        'switch-on': dict(up=C2 + 'switch_yinshen_02', slice=(0, 31, 0, 31), scale='h', tint=(196, 160, 238)),
        'knob-off': dict(up=C2 + 'switch_yinshen_01'),
        'knob-on': dict(up=C2 + 'switch_yinshen_03'),
        'rate-on': dict(up='a:llk/icon_star'),
        'rate-off': dict(up='a:llk/icon_star', hue=(0, .34, .9)),
        'heart-on': dict(up='a:c_common1/icon_qinmin3', scale=.6),
        'heart-off': dict(up='a:c_common1/icon_qinmin4', scale=.6),
        'track': dict(up='rect:a:n_npc/bg_jinduSJ', scale='h'),
        'bar-pink': dict(up='rect:a:n_npc/fg_shoujijindu', slice=(0, 16, 0, 16), scale='h'),
        'bar-main': dict(up='rect:a:n_npc/fg_shoujijindu', slice=(0, 16, 0, 16), scale='h', hue=(50, 1.5, 1)),
        'bar-orange': dict(up='rect:a:n_npc/fg_shoujijindu', slice=(0, 16, 0, 16), scale='h', hue=(34, 1.35, 1)),
        'bar-green': dict(up='rect:a:n_npc/fg_shoujijindu', slice=(0, 16, 0, 16), scale='h', hue=(116, 1.25, .86)),
        'bar-blue': dict(up='rect:a:n_npc/fg_shoujijindu', slice=(0, 16, 0, 16), scale='h', hue=(214, 1.45, 1)),
        'bar-violet': dict(up='rect:a:n_npc/fg_shoujijindu', slice=(0, 16, 0, 16), scale='h', hue=(280, 1.05, 1)),
        'thumb': dict(up='a:c_cook/btn_huakuai'),
        'ring-track': dict(up='ring:a:c_common3/ProgressCircle'),
        'ring-bar': dict(up='ring:a:c_common3/fg_jindu'),
        'card': dict(up='rect:a:s_setting2/set_bg1'),
        'card-gold': dict(up='a:m_mail/bg6_4', slice=20),
        'modal': dict(up='rect:a:c_common5/common_bg_TipsBg'),
        'tip': dict(up='rect:a:shop/Shop_bg_tips', solid=.93, scale=.3),
        'bubble': dict(up='a:c_chatbubble/bg_paopao04'),
        'bubble-mole': dict(up='a:c_chatbubble/bg_paopao01'),
        'bubble-pig': dict(up='a:c_chatbubble/bg_paopao02'),
        'bubble-clover': dict(up='a:c_chatbubble/bg_paopao03'),
        'bubble-coral': dict(up='a:c_chatbubble/bg_paopao05'),
        'bubble-fox': dict(up='a:c_chatbubble/bg_paopao06'),
        'bubble-cowboy': dict(up='a:c_chatbubble/bg_paopao07'),
        'bubble-penguin': dict(up='a:c_chatbubble/bg_paopao08'),
        'bubble-steel': dict(up='a:c_chatbubble/1220101'),
        'bubble-gold': dict(up='a:c_chatbubble/1220104'),
        'bubble-magic': dict(up='a:c_chatbubble/1220106'),
        **{f'bubble-{k}': dict(up=f'a:c_chatbubble/{n}', **({'slice': (18, 52, 34, 16)} if k == 'groundhog' else {})) for k, n in (  # 土拨鼠那张自带的切边互相重叠，手工定
            ('dream', '1220003'), ('starcat', '1220006'), ('comet', '1220007'), ('super', '1220102'), ('painter', '1220105'), ('artist', '1220107'), ('cream', 'bg_paopao04'), ('angel', 'bg_paopao99'),
            ('groundhog', 'bg_paopao_tuboshu'), ('rabbit', 'bg_paopao_tuxian'))},
        **{f'grade-{k}': dict(up=f'a:c_common3/IcnGrade0{i}') for i, k in enumerate('sabc', 1)},
        'bubble-think': dict(up='a:p_pay7/tanchuang_tipsbg_1', crisp=True),
        'avatar': dict(up='a:m_main/HeadBG', slice=0),
        'avatar-face': dict(up='a:loadingpanel/icon_mole', scale=.25),
        'avatar-lamu': dict(up='a:m_framebase/main_touxiangkuang02'),
        'avatar-vine': dict(up='a:m_framebase/main_touxiangkuang03'),
        'badge-dot': dict(up='a:common_highquality/I_Infor_icon_hongdian', scale='h'),
        'badge-pill': dict(up='a:n_npc/fg_shoujijindu', slice=(0, 16, 0, 16), scale='h', hue=(12, 1.75, 1)),
        'badge-new': dict(up='a:shop/Shop_icon_new'),
        'badge-own': dict(up='a:shop/Shop_icon_yiyongyou'),
        'badge-hot': dict(up='a:s_setting2/tuijian'),
        'tag': dict(up='rect:a:m_main1/C_Chat_bg_fujin', scale=.6),
        'tag-green': dict(up='rect:a:m_main1/C_Chat_bg_benfu', scale=.6),
        'tag-blue': dict(up='rect:a:m_main1/C_Chat_bg_siliao', scale=.6),
        'tag-orange': dict(up='rect:a:m_main1/C_Chat_bg_fujin', scale=.6, hue=(-17, 1.15, 1.04)),
        'tag-violet': dict(up='rect:a:m_main/C_Chat_bg_paidui', scale=.6),
        'tag-pink': dict(up='rect:a:m_main/C_Chat_bg_zonghe', scale=.6),
        'slot': dict(up='rect:a:c_common4/C_Common_bg_item0'),
        'slot-q1': dict(up='rect:a:c_common4/C_Common_bg_item1'),
        'slot-q2': dict(up='rect:a:c_common4/C_Common_bg_item2'),
        'slot-q3': dict(up='rect:a:c_common4/C_Common_bg_item3'),
        'slot-q4': dict(up='rect:a:c_common4/C_Common_bg_item4'),
        'slot-on': dict(up='a:c_common/xuanzhongkuang'),
        'row': dict(up=C2 + 'C_Common_bg_Listbg'),
        'thead': dict(up='rect:' + C2 + 'common_bg_TipsBg2'),
        'bar-head': dict(up='rect:' + C2 + 'common_bg_TipsBg1'),
        'step-done': dict(up='a:common_highquality/I_Infor_icon_hongdian', hue=(104, .8, .86)),
        'step-now': dict(up='a:common_highquality/I_Infor_icon_hongdian', hue=(28, .95, 1)),
        'step-todo': dict(up='a:common_highquality/I_Infor_icon_hongdian', hue=(30, .3, .98)),
        'day-cell': dict(up='a:huodongqiandao/HD_card_qiandao'),
        'day-now': dict(up='a:huodongqiandao/HD_card_qiandao01'),
        'stamp': dict(up='a:c_common3/F_Farm_icon_yiwancheng'),
        'stamp-sold': dict(up='a:c_common_special/C_Common_tips_shouqing'),
        'stamp-claimed': dict(up='a:huodong1/bg_chongjurenwu_yilingqu'),
        'stamp-owned': dict(up='a:shop/Shop_icon_yiyongyou'),
        'signal': dict(up=['a:m_main1/M_Main_btn_wifi1', 'a:m_main1/M_Main_btn_wifi4', 'a:m_main1/M_Main_btn_wifi3', 'a:m_main1/M_Main_btn_wifi2'], frames=True, scale=1, ghost=(176, 156, 126)),
        'loading': dict(up=['a:loadingpanel/icon_mole', 'a:loadingpanel/icon_mole01', 'a:loadingpanel/icon_mole02'], frames=True, scale=.25),
        'walk': dict(up=['a:c_common_loading/Loading_lamu0%d' % n for n in range(1, 7)], frames=True),
        'walk-ring': dict(up='a:c_common_loading/Loading_lamu00'),
        # 加载界面右下角那排字母；升级弹窗的飘带、等级牌、标题；广播的底条
        **{f'load-{k}': dict(up=f'a:ani_202207_ani_loadingpanel/{k}') for k in ('L', 'o', 'a', 'd', 'i', 'n', 'g', '01', '02', '03')},
        'lvup-ribbon': dict(up='a:c_common_bigbg/title_win2'),
        'lvup-badge': dict(up='a:c_common_other/C_Common_shengji_dengji'),
        'lvup-title': dict(up='a:c_common_other/title_dengjietisheng'),
        'broadcast': dict(up='a:m_main_title/bg_piaozi', scale='h'),
        'wheel': dict(up='a:a_bigbg_bg_zhuanpan02/bg_zhuanpan02'),
        'wheel-disc': dict(up='a:huodongwheel/fg_zhuanpan', max=640),
        'wheel-lit': dict(up='a:huodongwheel/fg_xuanzhong'),
        'wheel-hand': dict(up='a:huodongwheel/icon_zhizhen02'),
        'btn-spin': dict(up='a:huodong1/turn_btn'),
        'level-1': dict(up='a:c_common3/IcnGrade04'),
        'level-2': dict(up='a:c_common3/IcnGrade03'),
        'level-3': dict(up='a:c_common3/IcnGrade02'),
        'level-4': dict(up='a:c_common3/IcnGrade01'),
        'rank-1': dict(up='a:r_ranking/R_Rank_font_No_1'),
        'rank-2': dict(up='a:r_ranking/R_Rank_font_No_2'),
        'rank-3': dict(up='a:r_ranking/R_Rank_font_No_3'),
        'rank-row-1': dict(up='a:r_ranking/R_Rank_list_No_1', slice=(0, 40, 0, 120)),
        'rank-row-2': dict(up='a:r_ranking/R_Rank_list_No_2', slice=(0, 40, 0, 120)),
        'rank-row-3': dict(up='a:r_ranking/R_Rank_list_No_3', slice=(0, 40, 0, 120)),
        'medal-record': dict(up='a:c_common3/XinJiLu'),
        'medal-mole': dict(up='a:c_common3/tujian_chaoyue'),
        'medal-gold': dict(up='a:m_mainhudicon/M_Main_icon_7day'),
        'medal-wing': dict(up='a:t_tongxingzheng/frame_tongxingzheng_dengji'),
        'coin-gold': dict(up='a:c_common1/icon_jindou'),
        'coin-silver': dict(up='a:c_common1/icon_yindou'),
        'coin-bean': dict(up='a:c_common1/icon_jindou1'),
        'board-wood': dict(up='a:m_main1/M_Main_xitongyugao_btn1', slice=(20, 30, 20, 30)),
        'board-black': dict(up='a:hx/bg_help'),
        'board-paper': dict(up='a:n_news/N_News_bg_cai', slice=(70, 40, 40, 40)),
        'board-scroll': dict(up='a:m_main1/M_Main_xitongyugao_btn2', slice=(20, 30, 20, 30)),
        'board-cloud': dict(up='a:p_pay7/tanchuang_tipsbg_1', crisp=True),
        'board-gold': dict(up='a:m_mail/bg6_4', slice=20),
        'result-success': dict(up='a:c_common3/H_House_btn_queren'),
        'result-danger': dict(up=C2 + 'C_Common_xuanze_chacha_'),
        'result-warning': dict(up='a:m_mainhighquality/I_Infor_icon_tanhao'),
        'result-info': dict(up='a:n_news/N_News_icon_amy'),
        'empty': dict(up='a:m_main3/main_haoyou_wuhaoyou1'),
    },

    # ================= 摩尔勇士 =================
    # 勇士是 RPG：银灰金属外框、木纹边、米黄羊皮纸内面。原件取自 hero.61.com 镜像的 UI.swf / UI2.swf / battleUI.swf
    'hero': {
        # 是、否、确定、申请四种官方按钮去掉画死的字；别的颜色由红蓝两颗调
        'btn-primary': pill(*HERO_RED, cut=22),
        'btn-secondary': pill(*HERO_BLUE, cut=22),
        'btn-info': pill(*HERO_BLUE, cut=22, hue=(-24, 1.05, 1.02)),
        'btn-success': pill(*HERO_BLUE, cut=22, hue=(-112, .82, .92)),
        'btn-danger': pill(*HERO_RED, cut=22, hue=(-12, 1.02, .86)),
        'btn-warning': pill(*HERO_RED, cut=22, hue=(26, 1, 1.04)),
        'btn-cream': pill('S:hero/ui2:557:1', 'S:hero/ui2:558:1', 'S:hero/ui2:559:1', cut=15),
        'btn-pink': pill(*HERO_RED, cut=22, hue=(-36, .8, 1.06)),
        'btn-festive': pill('S:hero/login:374:2', 'S:hero/login:375:2', 'S:hero/login:376:2', cut=12),
        # 图字按钮：原画上就有字
        'text-ok': dict(up='B:hero/m/ActivityChipExchangeModule:138:up', over='B:hero/m/ActivityChipExchangeModule:138:over', down='B:hero/m/ActivityChipExchangeModule:138:down'),
        'text-cancel': dict(up='B:hero/m/ActivityChipExchangeModule:142:up', over='B:hero/m/ActivityChipExchangeModule:142:over', down='B:hero/m/ActivityChipExchangeModule:142:down'),
        # 发送、接受、卸下、推荐加点、技能表、收回、出战、确认兑换、我再想想、查看全部服务器只有低清位图，不收；组件会用同款矢量底板写字顶上
        'text-yes': dict(up='B:hero/m/PetChangeElementalAttributeModule:24:up', over='B:hero/m/PetChangeElementalAttributeModule:24:over', down='B:hero/m/PetChangeElementalAttributeModule:24:down'),
        'text-no': dict(up='B:hero/m/PetChangeElementalAttributeModule:16:up', over='B:hero/m/PetChangeElementalAttributeModule:16:over', down='B:hero/m/PetChangeElementalAttributeModule:16:down'),
        'text-enter': dict(up='B:hero/ui:2210:up', over='B:hero/ui:2210:over', down='B:hero/ui:2210:down'),
        'text-preset': dict(up='B:hero/ui:3411:up', over='B:hero/ui:3411:over', down='B:hero/ui:3411:down'),
        'ibtn': dict(up='s:hero/ui:2121', scale='h'),
        'close': dict(up='B:hero/m/SystemSettingsModule:55:up', over='B:hero/m/SystemSettingsModule:55:over', down='B:hero/m/SystemSettingsModule:55:down'),
        'modal-close': dict(up='B:hero/m/SystemSettingsModule:55:up', over='B:hero/m/SystemSettingsModule:55:over', down='B:hero/m/SystemSettingsModule:55:down'),
        'arrow': dict(up='b:hero/ui:565:up', over='b:hero/ui:565:over', down='b:hero/ui:565:down'),
        'chevron': dict(up='P:hero/ui2:485:3,4,5'),
        'select-arrow': dict(up='P:hero/ui2:485:3,4,5'),
        'search-icon': dict(up='S:hero/m/TaskListModule:34:99'),
        'search-clear': dict(up='B:hero/m/SystemSettingsModule:55:up', over='B:hero/m/SystemSettingsModule:55:over', down='B:hero/m/SystemSettingsModule:55:down'),
        'divider': dict(up='s:hero/ui:939', slice=(0, 20, 0, 20), scale=.6),
        'title': dict(up='s:hero/ui2:688', slice=(0, 22, 0, 22), scale='h'),
        'tab-on': dict(up='s:hero/ui:408', slice=(10, 14, 10, 14), scale='h'),
        'tab-off': dict(up='s:hero/ui:1690', slice=(10, 14, 10, 14), scale='h'),
        # 面板与底板
        'panel': dict(up='s:hero/ui2:452', slice=9),
        'panel-success': dict(up='s:hero/ui2:452', slice=9, hue=(46, .8, .98)),
        'panel-info': dict(up='s:hero/ui2:452', slice=9, hue=(150, .7, 1)),
        'panel-danger': dict(up='s:hero/ui2:452', slice=9, hue=(-36, 1, 1)),
        'card': dict(up='s:hero/ui2:529', slice=26),
        'card-gold': dict(up='K:hero/m/OnLineAwardModule:57:1,2,11,16,21', slice=(120, 122, 122, 122), scale=.5),  # 每日在线礼包那种四角金花的框
        'modal': dict(up='S:hero/m/SystemSettingsModule:10:99', slice=(78, 66, 34, 66)),  # 系统设置、个人信息那种带木页眉的窗口
        'confirm': dict(up='S:hero/m/RoleShowerBagModule:2:99', slice=(62, 96, 72, 96)),  # 官方提示框、确认框：标题和按钮都在木边上
        'tip': dict(up='s:hero/ui:1715', slice=5),
        'bubble': dict(up='s:hero/ui:2213', slice=(16, 18, 16, 18)),
        'toast': dict(up='s:hero/ui:2118', slice=(9, 12, 9, 12)),
        # 告示牌：都是王国各处立着的那些牌子，字都拿掉了
        'board-wood': dict(up='K:hero/m/boards/FieldRoadSignModule:38:1', slice=(48, 60, 44, 74), scale=.5),
        'board-black': dict(up='K:hero/m/boards/TransHintBoardModule:83:1', slice=(66, 66, 66, 66), scale=.5),
        'board-paper': dict(up='S:hero/m/HalloweenExamModule:1:99', slice=(46, 26, 44, 60), scale=.8),
        'board-scroll': dict(up='K:hero/m/TaskAcceptModule:44:6,7', slice=(70, 60, 60, 60), scale=.6),
        'board-gold': dict(up='K:hero/m/OnLineAwardModule:57:1,2,11,16,21', slice=(120, 122, 122, 122), scale=.4),
        'board-note': dict(up='K:hero/m/boards/HotelNoteBoardModule:37:1'),
        'board-stone': dict(up='K:hero/m/boards/ArenaRockPanel:40:7-35'),
        'board-tablet': dict(up='K:hero/m/boards/CarvedStoneModule:21:3-17,36-41'),
        'board-kingdom': dict(up='K:hero/m/boards/LostKingdomBoardModule:34:1-33'),
        'board-signpost': dict(up='K:hero/m/boards/RoadSign_1Module:32:2-8'),
        'board-flag': dict(up='K:hero/m/activity/CallUpFriendsModule:45:2-5'),
        'board-shield': dict(up='K:hero/m/SocietyActivityModule:92:2-6'),
        'board-news': dict(up='K:hero/m/TaskBulletinModule:59:5'),
        'board-rank': dict(up='K:hero/m/HeroPracticeModule:27:2-6,24,50:5=25-42', slice=(140, 150, 90, 110), scale=.7),  # 勇士成长修行排行榜
        # 录入
        # 输入框：填写密码、找回密码那种弹窗里的
        'field': pill('S:hero/m/InputSecretModule:16:99', cut=10),
        'area': dict(up='S:hero/m/InputSecretModule:16:99', slice=(10, 10, 10, 10)),
        'search': pill('S:hero/m/InputSecretModule:16:99', cut=10),
        'row': dict(up='s:hero/ui:407', slice=(11, 14, 11, 14)),
        'thead': dict(up='s:hero/ui2:688', slice=(17, 24, 8, 24)),
        'bar-head': dict(up='s:hero/ui2:688', slice=(17, 24, 8, 24)),
        'day-cell': dict(up='s:hero/ui2:214', slice=16),
        'day-now': dict(up='s:hero/ui2:214', slice=16, hue=(-18, 1.2, 1.04)),
        # 勾选来自邮箱，单选来自精灵培养的排序面板；对勾伸到框外，没勾的那张留出同样的空
        'check-off': dict(up='F:hero/m/MailModule:158@1:0', room=(0, 4.6, 8.6, 0)),
        'check-on': dict(up='F:hero/m/MailModule:158@2:0'),
        'radio-off': dict(up='F:hero/m/PetCultivationModule:25@1:0'),
        'radio-on': dict(up='F:hero/m/PetCultivationModule:25@2:0'),
        # 系统设置里的拨动开关和音量条，批量使用道具里的加减框
        'switch-off': pill('S:hero/m/SystemSettingsModule:26:99', cut=15),
        'switch-on': pill('S:hero/m/SystemSettingsModule:26:99', cut=15),
        'knob-off': pill('B:hero/m/SystemSettingsModule:19:up', cut=15),
        'knob-on': pill('B:hero/m/SystemSettingsModule:19:up', cut=15),
        'slider': dict(up='K:hero/m/SystemSettingsModule:47:6,7,18', slice=(0, 62, 0, 62), scale='h'),
        'slider-fill': pill('F:hero/m/SystemSettingsModule:39@500:0', cut=7),
        'num': pill('S:hero/m/RoleShowerBagModule:24:99', cut=30),
        'step-plus': dict(up='B:hero/m/RoleShowerBagModule:32:up', over='B:hero/m/RoleShowerBagModule:32:over', down='B:hero/m/RoleShowerBagModule:32:down'),
        'step-minus': dict(up='B:hero/m/RoleShowerBagModule:28:up', over='B:hero/m/RoleShowerBagModule:28:over', down='B:hero/m/RoleShowerBagModule:28:down'),
        'rate-on': dict(up='s:hero/ui:759'),
        'rate-off': dict(up='s:hero/ui:759', hue=(0, .1, 1.1)),
        'heart-on': dict(up='s:hero/ui:255'),
        'heart-off': dict(up='s:hero/ui:255', hue=(0, .08, 1.15)),
        'thumb': dict(up='s:hero/ui:2121'),
        # 进度
        'track': pill('s:hero/ui:297', cut=12),
        'bar-main': pill('s:hero/ui2:700', cut=7),
        'bar-orange': pill('s:hero/ui2:700', cut=7, hue=(-14, 1.1, 1)),
        'bar-green': pill('s:hero/ui2:700', cut=7, hue=(80, .9, .9)),
        'bar-blue': pill('s:hero/ui2:700', cut=7, hue=(185, .9, 1)),
        'bar-pink': pill('s:hero/ui2:700', cut=7, hue=(-55, .8, 1.05)),
        'bar-violet': pill('s:hero/ui2:700', cut=7, hue=(-115, .75, 1)),
        # 两条会动的进度条：锻造（银边，绿的是还没敲完的，锤子跟着走）、配药（金边花枝，十字插着往右走）
        'forge': pill('S:hero/m/EquipCreatModule:373:99', cut=26),
        'forge-rest': dict(up='S:hero/m/EquipCreatModule:375:99', slice=(0, 44, 0, 2), scale='h'),
        'forge-hammer': dict(up='S:hero/m/EquipCreatModule:381:99', room=(-33, 0, 0, 0)),
        'forge-spark': dict(up='S:hero/m/EquipCreatModule:382:99'),
        'brew': pill('K:hero/m/EquipCreatModule:462:23,27:454=0-15', cut=24, room=(-15.8, -20.2, 0, 0)),
        'brew-done': pill('K:hero/m/EquipCreatModule:462:25,27', cut=19),
        'brew-mark': dict(up='F:hero/m/EquipCreatModule:460:0'),
        'brew-curl': dict(up='K:hero/m/EquipCreatModule:462:23:454=16-60', room=(0, 0, -410.4, -34)),
        'brew-scroll': dict(up='K:hero/m/EquipCreatModule:462:11-12'),
        'icon-frame': dict(up='s:hero/ui:224'),
        # 物品格
        'slot': dict(up='s:hero/ui2:214', slice=16),
        'slot-q1': dict(up='s:hero/ui2:214', slice=16, hue=(80, .85, .95)),
        'slot-q2': dict(up='s:hero/ui2:214', slice=16, hue=(170, .8, 1)),
        'slot-q3': dict(up='s:hero/ui2:214', slice=16, hue=(-110, .75, 1)),
        'slot-q4': dict(up='s:hero/ui2:214', slice=16, hue=(-22, 1.15, 1)),
        'slot-on': dict(up='s:hero/battle:554', slice=14),
        # 头像与标记
        'avatar': dict(up='s:hero/ui:320'),
        'avatar-face': dict(up='s:hero/ui:740'),
        'avatar-lamu': dict(up='S:hero/ui:640:99'),
        'badge-dot': dict(up='s:hero/ui:316', hue=(-14, 1.6, .92), scale='h'),
        'badge-pill': pill('s:hero/ui2:700', cut=7, hue=(-12, 1.3, .98)),
        'badge-new': dict(up='s:hero/ui:421'),
        'broadcast': dict(up='s:hero/ui2:491', slice=(0, 90, 0, 90), scale='h'),
        'broadcast-horn': dict(live='hero/ui2:RES_heroBroadcast'),
        'tag': pill('s:hero/ui:407', cut=11),
        'tag-green': pill('s:hero/ui:407', cut=11, hue=(84, 1, .92)),
        'tag-blue': pill('s:hero/ui:407', cut=11, hue=(178, .95, 1)),
        'tag-pink': pill('s:hero/ui:407', cut=11, hue=(-58, .8, 1.04)),
        'tag-violet': pill('s:hero/ui:407', cut=11, hue=(-118, .7, 1)),
        'tag-orange': pill('s:hero/ui:407', cut=11, hue=(-16, 1.2, 1)),
        'step-now': dict(up='s:hero/ui:2121', hue=(-16, 1.25, 1)),
        'step-done': dict(up='s:hero/ui:2121', hue=(84, .9, .92)),
        'step-todo': dict(up='s:hero/ui:2121', hue=(0, .2, 1.08)),
        # 签到：登录奖励里的格子、红飘带、箭头、三种按钮
        'sign-box': dict(up='B:hero/m/LoadingAwardModul:38:up'),
        'sign-ribbon': dict(up='K:hero/m/LoadingAwardModul:50:20,22'),
        'sign-arrow': dict(up='F:hero/m/LoadingAwardModul:22:0'),
        'sign-go': dict(up='F:hero/m/LoadingAwardModul:27@1:0', over='F:hero/m/LoadingAwardModul:27@2:0', down='F:hero/m/LoadingAwardModul:27@1:0'),
        'sign-done': dict(up='F:hero/m/LoadingAwardModul:27@3:0'),
        # 精灵图鉴的铜、银、金卡：背面是花窗，正面是卡身、四角和写名字的飘带
        **{f'back-{t}': dict(up=f'F:hero/m/BookListModule:{n}:0') for t, n in (('bronze', 52), ('silver', 66), ('golden', 89))},
        **{f'face-{t}': dict(up=ref) for t, ref in _TIERS.items()},
        **{f'collect-q{i}': dict(up=_TIERS[t]) for i, t in enumerate(('bronze', 'bronze', 'silver', 'silver', 'golden'))},
        **{f'orb-{t}': dict(up=f'F:hero/m/StoneWarCardModule:{n}:0') for t, n in (('wind', 183), ('water', 194), ('fire', 208), ('earth', 218))},
        # 翻页书：四种内页，封面在 COVERS 里
        'spread-leather': dict(up='F:hero/m/ArcherBookModule:16:0'), 'leaf-leather': dict(up='F:hero/m/ArcherBookModule:19:0'),
        'spread-battle': dict(up='F:hero/m/BattleBookModule:21:0'), 'leaf-battle': dict(up='F:hero/m/BattleBookModule:24:0'),
        'spread-diary': dict(up='F:hero/m/PipikekeModule:41:0'), 'leaf-diary': dict(up='F:hero/m/PipikekeModule:49:0'),
        'spread-notes': dict(up='F:hero/m/QiqiModule:38:0'), 'leaf-notes': dict(up='F:hero/m/QiqiModule:43:0'),
        # 结果与状态
        'result-success': dict(up='S:hero/m/HonorBoxModule:130:99'),
        'result-danger': dict(up='s:hero/ui:583'),
        'result-warning': dict(up='s:hero/ui:761'),
        'result-info': dict(up='s:hero/ui:576'),
        'empty': dict(up='s:hero/ui:86'),
        # 圆章来自精灵挑战，方章来自冲级活动，斜签来自技能学习
        'stamp': dict(up='S:hero/m/PetChallengeModule:31:99'),
        'stamp-claimed': dict(up='S:hero/m/activity/ActivityLevelRushModule2013:15:99'),
        'stamp-owned': dict(up='F:hero/m/PurifyPetPanelModule:262:0'),
        **{f'stamp-{k}': dict(up=f'S:hero/m/trades/SkillStudy_PetModule:{n}:99') for k, n in (('learned', 86), ('low-level', 68), ('wrong-job', 70), ('cannot', 88))},
        # 货币与等级
        'coin-gold': dict(up='s:hero/ui:720'),
        'coin-bean': dict(up='s:hero/ui:763'),
        'coin-copper': dict(up='s:hero/ui:544'),
        'coin-pile': dict(up='s:hero/ui:541'),
        'coin-bar': pill('s:hero/ui2:688', cut=12),
        **{f'level-{i}': dict(up=f'F:hero/ui:1336@{i}:0') for i in range(1, 11)},  # 好友列表里那套金翼徽章
        'rank-1': dict(up='s:hero/ui:747'),
        'rank-2': dict(up='s:hero/ui:748'),
        'rank-3': dict(up='s:hero/ui:749'),
        # 动画与零碎
        'loading': dict(up=['F:hero/ui2:545@%d:0' % n for n in range(4, 26, 2)], frames=True),  # 原件第一格是金色的，只闪一帧；最后两格是加载失败的字
        'walk': dict(up=['S:hero/ui2:%d:99' % n for n in (65, 67, 69, 71, 73)], frames=True),
        'wheel': dict(up='S:hero/m/TurnTableGameModule:10:99'),
        'wheel-disc': dict(up='F:hero/m/TurnTableGameModule:15:0'),
        'wheel-hand': dict(up='F:hero/m/TurnTableGameModule:20:0'),
        'scroll-track': dict(up='s:hero/ui:1891', slice=(10, 0, 10, 0), scale=.5),
        'scroll-thumb': dict(up='s:hero/ui:2021', slice=(12, 0, 12, 0), scale=.5),
        'scroll-tri': dict(up='draw:scroll-key:s:hero/ui:90'),
        # 对话框：ui.swf 里那套是低清位图，精灵收集模块里有同尺寸的矢量；只有翻页小箭头照位图重画
        'dlg': dict(up='K:hero/m/PetCollectModule:16:3-14', slice=(48, 80, 58, 112)),
        'dlg-paper': dict(up='S:hero/ui:2365:99', slice=12),
        'dlg-name': dict(up='K:hero/m/PetCollectModule:36:1-4', slice=(22, 24, 22, 24)),
        'dlg-foot': dict(up='K:hero/m/PetCollectModule:16:1'),
        'dlg-key': dict(up='draw:turn-key:S:hero/ui:2376:99'),
        # 选项条：普通、任务、商店三种底色，各有指到时的颜色（$dialogMenuItem 的六帧）
        **{f'opt{k}': dict(up='S:hero/m/UseItemPanelModel:105:99', over='S:hero/m/UseItemPanelModel:105:99', slice=14, scale=.75, up_=dict(swap={'#ead387': rest}), over_=dict(swap={'#ead387': hot}))
           for k, rest, hot in (('', '#e8d386', '#e0a059'), *((k, '#cf7b27', '#c56232') for k in ('-task', '-done', '-plot')), ('-shop', '#ffc53d', '#fa9e15'))},
        'sheet': dict(up='S:hero/m/RoleShowerBagModule:2:99', slice=(62, 96, 72, 96), scale=.72),
    },
}

# ================= 可见面在图里的内缩（上、右、下、左），由实测得出 =================
FACE = {
    'boxy': {
        'btn-primary btn-secondary btn-info btn-success btn-danger': (1.8, 1.6, 4.2, 1.8),
        'btn-warning': (2, 2, 2, 2),
    },
    'page': {'badge-dot': (4.2, 4.2, 4.2, 4.2)},
    'round': {
        'btn-primary btn-info btn-success btn-warning': (4.2, 8.2, 8.2, 7.8),
        'btn-secondary btn-danger': (3, 4.6, 7.5, 5),
        'btn-cream': (0, 0, 5.6, 0),
        'btn-festive': (1.2, 1.2, 1.5, 1.2),
    },
    'mobile': {
        'btn-primary btn-secondary btn-success btn-danger btn-cream btn-off': (6, 7, 8, 7),
        'btn-pink': (2.5, 2.8, 2.5, 2.8),
        'btn-festive': (0, .6, 4.5, .6),
        'tab-on': (1.5, 3.5, 3.5, 1.5),
        'ibtn': (8.2, 11.2, 14.2, 11.2),
        'badge-dot': (3.5, 4.5, 7.5, 4.5),
        'row': (6.2, 9.2, 10.5, 8.2),
        'slot-on': (6, 6, 6, 6),
    },
}

# ================= 图标：名字 -> (来源, 中文名) =================
_H, _W = 'a:m_mainhudicon/', 'a:m_map/'  # 手游主界面图标与地图图标


def _it(name):
    """页游物品图标合集里的一张。"""
    return f'file:../moleworld-archive-52mole/【超清】5582个摩尔物品图标合集/{name}.png'


ICONS = {
    'page': {
        'home': ('s:ui:4529', '家园'), 'farm': ('s:ui:4528', '田地'), 'fire': ('s:ui:4521', '热门'), 'clock': ('s:ui:4631', '时间'),
        'pencil': ('s:ui:2014', '编辑'), 'search': ('s:wizard:85', '搜索'), 'trash': ('s:ui:5839', '回收'), 'warn': ('s:ui:5833', '注意'),
        'mail': ('s:index:1083', '信件'), 'gift': (_it('12327_圣诞节的礼物'), '礼物', dict(max=150)), 'bag': ('s:spirit:198', '背包'), 'book': ('s:spirit:219', '图鉴'),
        'shop': ('s:spirit:226', '商店'), 'music': ('s:ice:240', '音乐'), 'mute': ('s:ice:236', '静音'), 'back': ('b:ui:4699:up', '返回'),
        'heart': ('s:ui:2058', '爱心'), 'star': ('s:wizard:219', '星星'), 'crown': ('s:ui:2049', '皇冠'), 'podium': ('s:ui:2088', '排行'),
        'horn': ('s:top:94', '喇叭'), 'cow': ('s:ui:6918', '奶牛'), 'friend-add': ('s:ui:4652', '加好友'), 'friend-del': ('s:ui:4662', '删好友'),
        'trophy': ('s:index:291', '奖杯'), 'battle': ('s:spirit:241', '竞技'), 'map': ('s:index:1072', '地图'), 'news': ('s:index:645', '时报'),
        'cake': ('s:ui:2091', '蛋糕'), 'study': ('s:ui:2067', '学业'), 'shield': ('s:wizard:210', '守护'), 'wand': ('s:wizard:216', '魔杖'),
        'key': ('s:wizard:204', '钥匙'), 'card': ('s:wizard:206', '卡片'), 'skate': ('s:wizard:193', '溜冰鞋'), 'chest': ('s:lhome:72', '宝箱'),
        'scroll': ('s:lhome:190', '卷轴'), 'purse': ('s:ice:376', '钱袋'), 'flower': ('s:ice:374', '花朵'), 'boots': ('s:index:1080', '飞靴'),
        'task': ('s:ui:5830', '任务'), 'balloon': ('s:ui:7382', '气球'), 'glasses': ('s:wizard:198', '眼镜'), 'friends': ('s:ui:4617', '好友'), 'butterfly': ('s:index:352', '蝴蝶'), 'medal': ('s:index:1061', '奖章'),
        'lantern': ('s:top:371', '灯笼'), 'sun': ('s:index:335', '太阳'), 'castle': ('s:reg:60', '城堡'),
        'camera': (_it('14918_相机'), '相机', dict(max=150)), 'can': (_it('13411_金色小水壶'), '水壶', dict(max=150)), 'bell': (_it('12268_金色铃铛'), '铃铛', dict(max=150)),
        'fish': (_it('1270140_冰泉金鱼'), '金鱼', dict(max=150)), 'tea': (_it('15750_欧式红茶壶'), '下午茶', dict(max=150)), 'umbrella': (_it('14785_南瓜伞'), '南瓜伞', dict(max=150)),
        'guitar': (_it('12285_古典木吉他'), '吉他', dict(max=150)), 'candy': (_it('14467_彩色棒棒糖'), '棒棒糖', dict(max=150)), 'sword': (_it('12953_蓝宝石巨剑'), '巨剑', dict(max=150)),
    },
    'mobile': {
        'home': (_H + 'M_Main_icon_jiayuan', '家园'), 'farm': (_H + 'btn_laozuo', '田地'), 'fire': (_H + 'M_Main_icon_redu', '热门'), 'clock': ('a:c_common3/icon_time', '时间'),
        'pencil': ('a:m_main1/haoyou_btn_xiugaibeizhu', '编辑'), 'search': ('a:m_main1/M_Main_icon_sousuo', '搜索'), 'trash': ('a:m_mail/icon_zhilou', '回收'),
        'warn': ('a:m_main1/M_Main_icon_jubao', '注意'), 'mail': ('a:m_main1/M_Main_icon_mail', '信件'), 'gift': (_H + 'M_Main_icon_huodong', '礼物'), 'bag': (_H + 'M_Main_icon_beibao', '背包'),
        'book': (_H + 'M_Main_icon_gongneng', '图鉴'), 'shop': (_H + 'M_Main_icon_shop', '商店'), 'music': ('a:s_setting2/set_icon_yinyue', '音乐'), 'back': ('a:m_mail/btn_back', '返回'),
        'heart': ('a:e_chatemoji/ChatEmoji_1003', '爱心'), 'star': ('a:llk/icon_star', '星星'), 'crown': ('a:drawguess/D_DrawGuess_icon_huangguan', '皇冠'), 'podium': (_H + 'I_Infor_btn_paihangbang', '排行'),
        'horn': ('a:huodong230824/0824_PXSK_icon_laba', '喇叭'), 'cow': (_H + 'M_Main_icon_gonggao', '奶牛'), 'friend-add': (_H + 'M_Main_icon_yaoqing', '加好友'), 'friends': (_H + 'M_Main_icon_haoyou', '好友'),
        'map': (_H + 'M_Main_icon_ditu', '地图'), 'news': (_H + 'M_Main_icon_baozhi', '时报'), 'cake': (_H + 'M_Main_icon_party', '蛋糕'), 'study': (_H + 'I_Infor_icon_zhili', '学业'),
        'trophy': ('a:huodong230921/0921HSBPH_jiangbei_01', '奖杯', dict(max=140)), 'task': (_H + 'M_Main_icon_dingdan', '任务'), 'key': ('a:s_smc0929/929smc_icon_yaoshi', '钥匙', dict(max=140)),
        'camera': (_H + 'M_Main_icon_baocun', '相机'), 'bell': (_H + 'M_Main_icon_huodong01', '铃铛'), 'fish': (_W + 'Map_icon_diaoyu', '钓鱼'), 'tea': (_H + 'M_Main_icon_jucan', '下午茶'),
        'flower': (_H + 'F_Farm_icon_huafen', '花朵'), 'can': ('a:m_main1/jiaoshui', '水壶'), 'medal': (_H + 'M_Main_icon_7day', '奖章'), 'butterfly': (_W + 'Map_Kunchong', '蝴蝶'),
        'settings': (_H + 'I_Infor_btn_setting', '设置'), 'album': (_H + 'M_Main_icon_xiangce', '相册'), 'water': (_H + 'F_Farm_icon_ganhe', '水滴'), 'seed': ('a:m_main/main_icon_TYzhongzhi', '种子'),
        'like': (_H + 'M_Main_icon_dianzan', '点赞'), 'chat': ('a:common_highquality/haoyou_btn_xiaoxi', '聊天'), 'game': (_H + 'M_Main_icon_MulGame', '游戏'), 'pin': (_W + 'PlayerPosition_001', '位置'),
        'upload': (_H + 'btn_shangchuan', '上传'), 'download': (_H + 'icon_siliaohuishou', '收进箱子'), 'doc': (_H + 'M_Main_icon_zhangdan', '账单'), 'send': (_H + 'icon_chongju', '寄信'), 'diary': (_H + 'M_Main_icon_riji', '日记'),
        'sofa': (_H + 'I_Infor_icon_zhuangshi', '家具'), 'dress': (_W + 'Map_Dressshop_001', '服装'), 'museum': (_H + 'btn_museum', '博物馆'), 'garden': (_W + 'Map_houhuayuan', '花园'), 'fruit': (_W + 'Map_game_xxl', '水果'),
        'rake': (_W + 'Map_Plantshop_001', '农具'), 'axe': (_W + 'Map_famulin', '伐木'), 'hammer': (_W + 'Map_Bulidshop', '木槌'), 'repair': (_H + 'H_House_btn_zhuangxiu', '装修'), 'orb': (_W + 'Map_icon_zhanbu', '水晶球'),
        'cheers': (_H + 'M_Main_icon_paidui', '干杯'), 'luckybag': (_H + 'M_Main_icon_fudai', '福袋'), 'snow': (_H + 'M_Main_icon_pinkesnowBuff', '雪花'), 'truck': (_H + 'M_Main_icon_qiqishop', '餐车'),
        'lock': (C2 + 'icon_lock1', '锁'), 'bulb': ('a:m_main1/dengpao', '灯泡'), 'energy': (C2 + 'icon_hxchongdian', '能量'), 'palette': (C2 + 'icon_moerhuanfu', '调色板'), 'door': ('a:m_main1/M_Main_icon_likai', '离开'),
        'help': ('a:resicon_i_item_tongyong1/T_Task_icon_jiequ', '帮助'), 'info': ('a:resicon_i_item_tongyong1/T_Task_icon_jiaofu', '详情'), 'stop': ('a:m_main1/M_Main_icon_lahei', '禁止'), 'refresh': ('a:c_common/F_Farm_icon_shuaxin', '刷新'),
        'tomato': ('a:resicon_i_item_nongchang2/500035', '番茄'), 'sakura': ('a:resicon_huodong230223/Icon_yinghua', '樱花'),
    },
    # 勇士：界面上的圆形图标键，取按钮的平常态
    'hero': {
        # ui.swf 里的图标平时那帧多是低清位图，矢量原画在按下那帧或功能模块里
        'shop': ('K:hero/m/MallModule:198:5:192=24-31', '商店'), 'trophy': ('F:hero/m/RoleRankingModule:8:0', '奖杯'), 'bell': ('F:hero/m/QiqiModule:175:0', '铃铛'),
        'flower': ('F:hero/m/boards/FlowerBoardModule:28:0', '花朵'), 'fire': ('F:hero/m/StoneWarCardModule:1025:0', '火焰'), 'cake': ('F:hero/i/230012:root:0', '蛋糕'),
        'boots': ('F:hero/i/80012:root:0', '靴子'), 'candy': ('F:hero/i/160002:root:0', '糖'), 'lantern': ('F:hero/m/HalloweenPumpkinModule:19:0', '南瓜灯'),
        'task': ('F:hero/m/HonorBoxModule:39:0', '任务'), 'study': ('F:hero/m/HonorBoxModule:72:0', '学业'), 'farm': ('F:hero/i/150015:root:0', '田地'),
        'home': ('S:hero/ui:664:99', '家园'), 'map': ('B:hero/ui:626:down', '地图'), 'bag': ('S:hero/ui2:584:99', '背包'),
        'book': ('S:hero/m/TaskPanelModule:49:99', '图鉴'), 'battle': ('S:hero/ui:652:99', '战斗'), 'sword': ('S:hero/ui:672:99', '武器'),
        'shield': ('B:hero/ui:1524:down', '防具'), 'chest': ('b:hero/ui:1537:up', '宝箱'), 'gift': ('b:hero/ui:621:up', '赠送'),
        'mail': ('B:hero/ui:591:down', '信件'), 'horn': ('S:hero/m/SystemSettingsModule:2:99', '喇叭'), 
        'music': ([('B:hero/ui:2462:down:2461', 0, 0), ('S:hero/m/SystemSettingsModule:2:99', 17.5, 10.5)], '音乐'), 'settings': ('S:hero/m/SystemSettingsModule:12:99', '设置'), 'search': ('S:hero/m/TaskListModule:34:99', '搜索'),
        'trash': ('S:hero/m/ItemStorageModuel:74:99', '回收'), 'pencil': ('S:hero/m/HonorBoxModule:128:99', '编辑'), 'scroll': ('S:hero/m/TaskPanelModule:52:99', '卷轴'),
        'crown': ('S:hero/m/TalentShowModule:110:99', '皇冠'), 'star': ('s:hero/ui:759', '星星'), 'heart': ('s:hero/ui:255', '爱心'),
        'friends': ('S:hero/ui:658:99', '好友'), 'friend-add': ('F:hero/ui:1871:0', '加好友'), 'friend-del': ('b:hero/ui:1870:up', '删好友'),
        'medal': ('s:hero/ui:3002', '徽章'), 'key': ('F:hero/i/260032:root:0', '钥匙'), 'orb': ('S:hero/ui:720:99', '宝石'),
        'refresh': ('b:hero/ui:2139:up', '刷新'), 'hammer': ('b:hero/ui:2131:up', '锤子'), 'can': ('b:hero/ui:2135:up', '罐子'),
        'help': ('s:hero/ui:576', '帮助'), 'stop': ('s:hero/ui:583', '禁止'), 'warn': ('s:hero/ui:761', '注意'),
        'wand': ('b:hero/ui:1528:up', '羽毛笔'), 'card': ('B:hero/ui:718:down:594', '卡牌'), 'energy': ('S:hero/ui:683:99', '经验'),
        'purse': ('B:hero/ui:543:down', '钱袋'), 'news': ('b:hero/ui:1511:up', '公告'), 'doc': ('B:hero/ui:1485:down', '信纸'),
        'podium': ('b:hero/ui:2435:up', '排行'), 'repair': ('b:hero/ui:1532:up', '修理'), 'game': ('S:hero/m/VipBoardModule:220:99', '活动'),
        'castle': ('S:hero/m/MapAllModule:193:99', '城堡'), 'team': ('S:hero/m/SocietyActivityModule:47:99', '队伍'),
    },
}

# ================= 表情 =================
_P = ['smile 微笑', 'sing 唱歌', 'glad 开心', 'calm 淡定', 'annoyed 无奈', 'bye 拜拜', 'angry 生气', 'upset 难过', 'shock 惊讶', 'heart 爱心',
      'okay 没问题', 'tongue 吐舌', 'cry 大哭', 'fight 加油', 'question 疑问', 'cool 酷', 'eyeroll 白眼', 'sick 恶心', 'sweat 流汗', 'coffee 咖啡',
      'icecream 冰淇淋', 'rock 石头', 'scissors 剪刀', 'paper 布', 'candy 捣蛋糖', 'ice 冻住了', 'flame 冒火', 'cloud 郁闷', 'help 救命']
_M = {'Emoji1': 'smile 微笑', 'Emoji2': 'sing 唱歌', 'Emoji3': 'sleep 睡觉', 'Emoji4': 'shock 惊讶', 'Emoji5': 'eyeroll 白眼', 'Emoji6': 'upset 难过',
      'Emoji7': 'sweat 流汗', 'Emoji8': 'wish 期待', 'Emoji9': 'question 疑问', 'EmojiB': 'cry 大哭', 'EmojiC': 'sick 恶心', 'EmojiD': 'angry 生气',
      'EmojiE': 'cool 酷', 'EmojiF': 'drool 流口水', 'EmojiG': 'heart 爱心', 'EmojiH': 'broken 心碎', 'EmojiI': 'bone 肉骨头', 'EmojiJ': 'okay 没问题',
      'EmojiK': 'help 救命', 'EmojiL': 'star 星星', 'ChatEmoji_1001': 'cake 蛋糕', 'ChatEmoji_1002': 'mole 摩尔', 'ChatEmoji_1003': 'redheart 红心',
      'ChatEmoji_1004': 'goldheart 金心', 'ChatEmoji_1005': 'lamu 拉姆'}
_E = ['smile 微笑', 'sing 唱歌', 'sweat 流汗', 'sleep 睡觉', 'shock 惊讶', 'eyeroll 白眼', 'upset 难过', 'wish 期待', 'cry 大哭', 'angry 生气',
      'sick 恶心', 'puppy 卖萌', 'question 疑问', 'cool 酷', 'drool 流口水', 'heart 爱心', 'broken 心碎', 'sword 亮剑', 'bone 肉骨头', 'okay 没问题',
      'help 救命', 'star 星星', 'team 加好友', 'fight 加油', 'alert 小心', 'go 出发', 'potion 药水', 'rescue 救救我', 'rush 快攻', 'bandage 受伤的心']
# 手游动作表情的图标，名字照动作图鉴（MotionIllustratedTable、MotionTable）
_POSES = ('laugh 大笑 14daxiao|thrilled 激动 21jidongqidai|excited 兴奋 18xingfen|cheer 欢呼 20huanhu|clap 拍手 5paishou|smitten 心动 23aixinyan|love 飞吻 16aixin|idea 灵感 3linggan|greet 拜年 25bainian|pray 祈祷 26qidao|eat 干饭 24ganfan|work 劳动 27laodong|'
          'wave 挥手 12dazhaohu|dance 跳舞 10tiaowu|sway 摇摆 11tiaowu|sit 坐下 13zuoxia|prone 趴下 24pa|drowsy 犯困 15kun|lie 躺下 21shuijiao|nod 点头 8diantou|shake 摇头 9yaotou|puzzled 疑惑 7yihuo|speechless 无语 19wuyu|awkward 尴尬 20ganga|'
          'sigh 叹气 22tanqi|down 失落 1shiluo|weep 哭泣 22daku|heartbroken 伤心 17xinsui|timid 怕怕 4papa|scared 惊吓 2jingya|mad 气呼呼 6shengqi|yeah 耶！ dongzuo2|kite 放风筝 fangfengzheng|parasol 撑伞 dongzuo_kaisan|closed-parasol 收伞 dongzuo_hesan|'
          'puddle 踩水洼 shuiwa|snowflake 吹雪花 xuehua|fireworks 放烟花 yanhua|duck 躺平鸭 yaya|nuzzle 蹭鼻子 shuangren1|bump 屁屁舞 shuangren2|hug 拥抱 shuangren4|pat 拍拍手 shuangren5|twirl 转圈 shuangren6|pile 堆高高 shuangren12|snowball 打雪仗 shuangren13|'
          'lamu-laugh 拉姆大笑 shuangren07|lamu-jump 拉姆跳高 shuangren08|lamu-lift 拉姆举高高 shuangren9|lamu-cry 拉姆哭 shuangren10|flag-red 热情红队 shouqi_red|flag-yellow 力量黄队 shouqi_yellow|flag-green 信心绿队 shouqi_green|flag-blue 智慧蓝队 shouqi_blue|flag-black 勇气黑队 shouqi_black')
EMOTES = {
    'page': {t.split()[0]: (f'live:ui:7374:{n}', t.split()[1]) for n, t in enumerate(_P, 1)},
    'mobile': {**{t.split()[0]: ('a:e_chatemoji/' + n, t.split()[1]) for n, t in _M.items()}, **{c: (f'a:resicon_m_main_icon/M_Main_icon_{n}', z) for c, z, n in (t.split() for t in _POSES.split('|'))}},
    'hero': {t.split()[0]: (f'live:hero/ui:e{n}', t.split()[1]) for n, t in enumerate(_E)},
}

# ================= 动画片段：清单在 clips.txt，按组写；CLIPS 是 代号 → (元件, 名字, 选项)，CLIP_GROUPS 是 版 → {组代号: (组名, 代号…)} =================
def _clips():
    table, groups, sect, group = {}, {}, '', ''
    for line in (Path(__file__).parent / 'clips.txt').read_text().splitlines():
        if line.startswith('=='):
            _, sect, group, zh = line.split()
            groups.setdefault(sect, {})[group] = (zh, [])
        elif line and not line.startswith('#'):
            ref, code, zh, *rest = line.split()
            o = {}
            for t in rest:
                if t == 'once' or t[0] == '@':
                    o['once'] = True
                if t[0] in '@~':
                    o['poster'] = int(t[1:])
                elif '-' in t:
                    o['span'] = tuple(map(int, t.split('-')))
            assert code not in table.get(sect, ()), f'片段重名：{sect} {code}'
            table.setdefault(sect, {})[code] = (ref, zh, o)
            groups[sect][group][1].append(code)
    return table, groups


CLIPS, CLIP_GROUPS = _clips()
# 页游四条会动的进度条：雪地（六子棋的加载条）、珠串（每日签到）、能量格（天使乐园）、石框（打怪的血条）
_SNOW, _CELL, _BEAD, _STONE = 'mod/game/SixChessGameMain', 'mod/external/angelPark/AngelParkMenuMain', 'mod/external/DayAttendancePanel', 'mod/game/NewSingleCardGame'
SPEC['page'].update({
    'snow': pill(f'S:{_SNOW}:11:99', cut=20), 'snow-in': pill(f'S:{_SNOW}:5:99', cut=11), 'snow-bar': dict(up=f'F:{_SNOW}:10:0', slice=(0, 1, 0, 1), scale='h'),
    'snow-cap': pill(f'K:{_SNOW}:15:25-27', cut=22), 'snow-sprout': dict(up=f'F:{_SNOW}:4:0'), 'snow-lamu': dict(up=f'F:{_SNOW}:14:0'),
    'beads': dict(up=f'S:{_BEAD}:29:99'), 'beads-full': dict(up=f'K:{_BEAD}:40@22:6-145'),
    'cells': pill(f'F:{_CELL}:235:0', cut=7), **{f'cell-{n}': dict(up=f'S:{_CELL}:{c}:99', room=(0, 0, 1.75, 0)) for n, c in (('off', 239), ('red', 237), ('orange', 240), ('blue', 242), ('green', 260))},
    'stone': pill(f'F:{_STONE}:683@100:0', cut=13), 'stone-bar': dict(up=f'K:{_STONE}:683@1:4', slice=(0, 12, 0, 6), scale='h'),
})
# 投掷物：官方编号 代号 名字。原件第 1 帧拿在手里，第 2 帧飞行，第 3 帧砸中
THROWS = {code: (int(no), zh) for no, code, zh in (x.split() for x in """150001 water 水弹|150002 tomato 番茄|150003 cracker 炮竹|150004 party-bomb 礼花弹|150005 fire-fruit 霹雳火焰果实
150006 drop-fruit 神奇水滴果实|150007 vine-fruit 弹力树藤果实|150008 sport-fruit 运动烟花果实|150010 candy 魔法糖果|150011 chalk 爱心粉笔|150012 snowball 雪球|150013 bubble 泡泡水弹|150014 wreath 爱心花环
150015 snowflake 冬之雪花|150016 spring 春之花朵|150017 tangyuan 汤圆|150018 blossom 鲜花|150019 mud 泥巴|150020 flower 花朵|150021 zongzi 粽子|150022 octopus 章鱼水弹
150023 petal-spring 花瓣泉|150024 ice-spring 冰片泉|150026 torch 小火把""".replace('\n', '|').split('|'))}

# ================= 插画 =================
ILLUS = {
    'page': {
        'cheer': ('s:book:226', '欢呼'), 'welcome': ('s:parent:14', '欢迎'), 'hi': ('s:reg:6', '打招呼'), 'worker': ('s:book:361', '工头'),
        'farmer': ('s:top:445', '梅森'), 'sad': ('s:login:359', '趴着难过'), 'shy': ('s:login:361', '害羞'), 'puzzled': ('s:login:358', '挠头'),
        'warn': ('s:login:357', '警示牌'), 'wave': ('s:index:876', '挥手'), 'sit': ('s:index:376', '坐着'), 'lamu': ('s:crop:8', '拉姆'),
        'super-lamu': ('s:book:225', '超级拉姆'), 'scarecrow': ('s:award:6', '稻草人'), 'jump': ('s:wizard:262', '蹦跳'), 'clap': ('s:wizard:268', '拍手'),
        'surprise': ('s:wizard:264', '惊喜'), 'beans': ('s:wizard:304', '摩尔豆满盆'), 'waiter': ('s:work:1', '侍者'), 'castle': ('s:reg:60', '城堡'),
        'house': ('s:reg:61', '小屋'), 'face': ('s:book:137', '橙摩尔头像'), 'face-blue': ('s:lhome:39', '蓝摩尔头像'),
        'field': ('s:reg:57', '麦田'), 'hill': ('s:reg:71', '草坡'), 'grass': ('s:crop:10', '草皮'),
    },
    'mobile': {
        **{k: (f'a:w_weather/{n}', zh, dict(soft=True)) for n, k, zh in (  # 天气
            ('icon_sunny', 'sunny', '晴天'), ('icon_cloudy', 'cloudy', '多云'), ('icon_rain', 'rainy', '雨天'), ('icon_thunderstorm', 'storm', '雷雨'), ('icon_snow', 'snowy', '雪天'), ('icon_shachenbao', 'sandstorm', '沙尘暴'),
            ('icon__snow_yinling', 'bell-snow', '银铃雪'), ('icon_pinksnow', 'pink-snow', '粉雪'), ('icon_petalrain', 'petal-rain', '花瓣雨'), ('icon_mapleleafrain', 'maple-rain', '枫叶雨'), ('icon_guihua', 'osmanthus-rain', '桂花雨'),
            ('icon_yinxing', 'ginkgo-rain', '银杏雨'), ('icon_candyrain', 'candy-rain', '糖果雨'), ('icon_pixelrain', 'pixel-rain', '像素雨'), ('Icon_StarRain', 'star-rain', '流星雨'), ('icon_Firework', 'fireworks', '烟花'))},
        'amy': ('a:n_news/N_News_icon_amy', '艾米查案'), 'rider': ('a:m_main1/icon_dingdan', '送货员'),
        'party': ('a:i_infor/I_Infor_icon_jieri', '礼花'), 'love': ('a:i_infor/I_Infor_icon_miyou', '飞吻'), 'lamu': ('a:m_main2/M_Main_icon_LaMu', '拉姆'),
        'balloon': ('a:loadingpanel2/reqiqiu', '热气球'), 'bird': ('a:loadingpanel2/shenti', '飞鸟'), 'sign': ('a:xinshouyindaoicon/95039', '告示牌'),
        'sleep': ('a:m_main3/main_haoyou_wuhaoyou1', '打盹'), 'face': ('a:loadingpanel/icon_mole', '橙摩尔头像', dict(scale=.25)),
        'smug': ('a:loadingpanel/icon_mole01', '得意', dict(scale=.25)), 'wink': ('a:loadingpanel/icon_mole02', '眯眼笑', dict(scale=.25)),
        'face-blue': ('a:xinshouyindao/moer', '蓝摩尔头像'), 'dry': ('a:xinshouyindao1/manhua_1', '干旱', dict(crop=(0, 0, 410, 240))),
        'watering': ('a:xinshouyindao1/manhua_2', '浇水', dict(crop=(0, 0, 425, 244))),
    },
}

# ================= 图字按钮：代号 字样 同色普通按钮的色调 | 各版原件（三态都取） =================
LETTERS = {c: (z, t) for c, z, t in (x.split() for x in """
ok 确认 primary|cancel 取消 info|delete 删除 danger|buy 购买 warning|pick 选择 festive|swap 兑换 danger|login 登录 festive|back 返回 cream|agree 同意 primary|refuse 拒绝 info|send 发送 primary|next 继续 primary|know 知道了 primary|skip 跳过 cream
register 注册 primary|go 马上过去 secondary|help 愿意帮忙 secondary|later 下次再说 danger|submit 投稿 primary|ready 准备好了 secondary|return 以后再来 danger|claim 马上领取 secondary|pray 马上祈祷 secondary|apply 我要办理 secondary|look 别处逛逛 danger|want 我要一只 success
start 开始任务 secondary|gift 赠送浆果 secondary|records 领取记录 danger|class 开始课程 secondary|candy 用糖果换 secondary|give 继续分发 secondary|team 我要选队 secondary|join 我要参赛 secondary|summon 我要召唤 secondary|smash 我要砸蛋 secondary|deliver 开始运输 secondary
retry 我再试试 secondary|place 下个地点 secondary|history 聊天记录 secondary|tour 带我逛逛 danger|guide 查看帮助 secondary|relogin 重新登陆 danger|enter-game 进入游戏 danger|password 修改密码 secondary|bone 购买骨头 danger|hire 雇佣阿七 secondary
request 申请 primary|uncheck 取消勾选 info|confirm-submit 确认提交 danger|login-now 马上登陆 danger|save-password 保存密码 info|find-password 找回密码 warning|protect 密码保护 warning|clear-account 清空本地帐号 warning|local-account 查看本地帐号 warning
all-servers 查看全部服务器 primary|best-server 返回推荐服务器 pink|quick-start 快速开始 pink|other-mole 用其他摩尔登录 warning
accept 接受 cream|yes 是 danger|no 否 info|enter 快速进入 primary|preset 预设 cream|diary 写日记 cream|photo 传照片 cream|post 发歪歪 cream|take-off 卸下 cream|advise 推荐加点 cream|save 保存 cream|skills 技能表 cream|recall 收回 cream|fight 出战 cream
begin 开始 danger|code 领取激活码 cream|watch-out 退出观战 cream|auto 自动战斗 cream|auto-off 取消自动战斗 cream|skill 技能 cream|defend 防御 cream|attack 攻击 cream|item 道具 cream|call 召唤 cream|shift 换位 cream|flee 逃跑 cream|catch 抓捕 cream
again 再来一次 secondary|quit 我不玩了 danger|sign-up 我要报名 secondary|battle 参战 danger|award 领取奖励 warning|want-swap 我要兑换 warning|play 开始游戏 secondary|big 大 warning|small 小 info|same 一样 cream|appraise 鉴定 secondary|write 写信 cream
mail 发送 info|reply 回复 info|forward 转发 cream|clear 清空 danger|next-step 下一步 secondary|prev-letter 上一封 secondary|next-letter 下一封 secondary|expedition 探险队寻宝 secondary|inlay 装备镶嵌宝石 secondary|fuse 宝石合成 secondary|draw 抽奖 danger|rules 规则说明 danger
honor-rank 成就排行 danger|challenge 挑战模式 danger|match 推荐搭配 danger|ranking 排行榜 danger|past-rank 历届排名 danger|choose 我选他 cream|manual 操作手册 warning|foster 寄养 warning|bump 碰 warning|collect 收取 warning|speed-up 加速 warning|refresh 刷新 warning
join-team 加入队伍 warning|to-list 返回列表 warning|view 查看 warning|invite 我要去邀请 warning|take-part 我要参加 warning|get-prize 我要去领奖 warning|hut 小屋 warning|sort 系别 warning|detail 详细 cream|growth 成长 warning|by-level 等级 warning|take-along 带走 warning
release 解约 danger|vote 投票 warning|prize 领奖 warning|receive 领取 warning|buy-set 整套购买 warning|open-chest 开启宝箱 warning|sure-swap 确定兑换 warning|fix-now 立即修复 info|treasure 马上寻宝 primary|set-gem 镶嵌 info|upgrade 升级宝石 primary|to-battle 前往挑战 primary
head-to 前往 info|use-now 现在使用 info|confirm-swap 确认兑换 cream|think 我再想想 cream|submit-form 提交问卷 warning|next-page 下一页 warning|arranged 分配好了 warning|no-thanks 不用了，谢谢 cream|confirm-buy 确认购买 cream|confirm-sell 确认售出 cream|prev-step 上一步 cream|brew 调制 cream
cook 烹饪 cream|craft 合成 cream|give-up 放弃 cream|take-on 受理 cream|decided 决定了 cream|not-sure 还不确定 cream|enough 不听你说了 cream|want-use 我要使用 cream|use-later 下次再用 cream|reselect 重新选择 cream|replace 替换 cream|use-item 使用道具 cream
put-in 放入 warning|take-out 取出 warning|open-shop 开设商店 warning|edit-goods 修改商品 warning|sales 销售记录 warning|close-shop 关闭商店 warning|share-exp 分享经验 warning|hint 游戏提示 warning|leave-game 退出游戏 warning|common-spirit 普通精灵 warning|rare-spirit 稀有精灵 info|phantom-spirit 幻之精灵 pink
new-account 注册米米号 cream|ruby-start 开始 danger|info 信息 cream|region 地域 warning
""".strip().replace('\n', '|').split('|'))}


def _lettering(table):
    """「别名:元件号 代号」，三态都取。"""
    return {f'text-{code}': dict(up=f'B:{ref}:up', over=f'B:{ref}:over', down=f'B:{ref}:down') for ref, code in (x.split() for x in table.replace('\n', '|').split('|'))}


SPEC['boxy'].update(_lettering("""ui:4684 uncheck|ui:6703 confirm-submit|login:47 request|login:304 login-now|login:307 save-password|login:86 find-password|login:89 password|login:92 protect|login:109 clear-account
login:174 local-account|login:221 all-servers|login:224 best-server|login:265 quick-start|login:81 other-mole"""))
SPEC['round'].update(_lettering("""index:1119 register|index:1138 go|index:1142 help|index:1147 later|index:1151 submit|index:474 ready|index:478 return|index:482 claim|index:1155 pray|index:1160 apply|index:1164 look|index:1170 want|index:1174 start|index:1179 gift
index:1184 records|index:1188 class|index:1192 candy|index:1196 give|index:1221 team|index:1224 join|index:1228 summon|index:1245 swap|index:1250 smash|index:1259 deliver|index:1264 retry|index:1274 place|index:1210 bone|index:1216 hire
ui:4439 history|ui:4068 tour|login:381 guide|login:385 relogin|login:389 enter-game|login:393 password"""))
SPEC['hero'].update(_lettering("""hero/ui:1056 diary|hero/ui:1060 photo|hero/ui:1053 post|hero/ui2:560 save|hero/login:218 request|hero/login:272 begin|hero/login:460 code
hero/login:486 password|hero/login:489 enter-game|hero/battle:184 watch-out|hero/battle:110 auto|hero/battle:106 auto-off"""))
# 战斗按钮：图标和字是矢量，木底在 battleUI 里是位图，换成手册里同款的矢量木底；指上去放大一成
SPEC['hero'].update({f'text-{k}': dict(up=v, more=['--oz:1.1']) for k, v in {
    'skill': [('S:hero/m/BattleBookModule:66:99', 0, 0, 99.5, 48.0), ('S:hero/battle:45:99', 8.8, 8.7, 30.5, 30.5), ('S:hero/battle:47:99', 11.8, 10.5, 77.5, 25.9)],
    'defend': [('S:hero/m/BattleBookModule:66:99', 0, 0, 99.5, 48.0), ('S:hero/battle:45:99', 8.8, 8.6, 30.5, 30.5), ('S:hero/battle:58:99', 12.1, 11.5, 77.7, 24.9)],
    'attack': [('S:hero/m/BattleBookModule:66:99', 0, 0, 99.5, 48.0), ('S:hero/battle:45:99', 8.3, 8.6, 30.5, 30.5), ('S:hero/battle:64:99', 14.1, 11.4, 75.6, 24.5)],
    'item': [('S:hero/m/BattleBookModule:66:99', 0, 0, 99.5, 48.0), ('S:hero/battle:45:99', 8.2, 8.6, 30.5, 30.5), ('S:hero/battle:70:99', 11.8, 11.2, 77.2, 25.5)],
    'call': [('S:hero/m/BattleBookModule:66:99', 0, 0, 99.5, 48.0), ('S:hero/battle:45:99', 8.3, 8.7, 30.5, 30.5), ('S:hero/battle:76:99', 10.8, 10.8, 78.2, 25.3)],
    'shift': [('S:hero/m/BattleBookModule:66:99', 0, 0, 99.5, 48.0), ('S:hero/battle:45:99', 8.5, 8.7, 30.5, 30.5), ('S:hero/battle:82:99', 11.5, 10.8, 78.9, 25.5)],
    'flee': [('S:hero/m/BattleBookModule:66:99', 0, 0, 99.5, 48.0), ('S:hero/battle:45:99', 8.2, 8.7, 30.5, 30.5), ('S:hero/battle:88:99', 13.1, 10.8, 75.8, 25.6)],
    'catch': [('S:hero/m/BattleBookModule:66:99', 0, 0, 99.5, 48.0), ('S:hero/battle:45:99', 8.6, 8.5, 30.6, 30.6), ('S:hero/battle:94:99', 12.7, 7.7, 23.8, 32.5), ('S:hero/battle:96:99', 40.1, 10.8, 50.2, 26.0)],
}.items()})

# 功能模块里的图字按钮：木牌、挂牌、红石板、橙条、灰条
SPEC['hero'].update(_lettering("""hero/m/TurnTableGameModule:29 again|hero/m/TurnTableGameModule:33 quit|hero/m/boards/HeroCupRegisterPanelModule:26 sign-up|hero/m/TiantiModule:43 battle|hero/m/LoadingAward2Module:21 award
hero/m/BigStoneDealPanelMoudle:15 swap|hero/m/SpecialExchangeModule:38 want-swap|hero/m/BowGameModule:70 play|hero/m/NumberGameModule:39 big|hero/m/NumberGameModule:113 small
hero/m/NumberGameModule:108 same|hero/m/EquipCreatModule:151 appraise|hero/m/MailModule:292 write|hero/m/MailModule:114 mail|hero/m/MailModule:173 reply
hero/m/MailModule:169 forward|hero/m/MailModule:108 back|hero/m/MailModule:165 delete|hero/m/MailModule:296 clear|hero/m/MailModule:126 next-step
hero/m/MailModule:177 prev-letter|hero/m/MailModule:181 next-letter|hero/m/GemAppModule:167 expedition|hero/m/GemAppModule:181 inlay|hero/m/GemAppModule:174 fuse
hero/m/RaceGameModule:92 draw|hero/m/RaceGameModule:96 rules|hero/m/RaceGameModule:100 honor-rank|hero/m/RaceGameModule:104 challenge|hero/m/TalentShowModule:139 match
hero/m/TalentShowModule:153 ranking|hero/m/TalentShowModule:160 past-rank|hero/m/TalentShowModule:178 choose|hero/m/PetJiYangModule:95 manual|hero/m/PetJiYangModule:92 foster
hero/m/PetPangModule:78 bump|hero/m/PetJiYangModule:82 collect|hero/m/PetJiYangModule:99 speed-up|hero/m/JoinMassTeamModule:99 refresh|hero/m/JoinMassTeamModule:62 join-team
hero/m/JoinMassTeamModule:65 to-list|hero/m/JoinMassTeamModule:119 view|hero/m/NewspaperModule:51 go|hero/m/activity/CallUpFriendsModule:39 invite|hero/m/activity/CallUpFriendsModule:44 take-part
hero/m/activity/CallUpFriendsModule:35 get-prize|hero/m/PetStorehouseShowModule:265 hut|hero/m/PetStorehouseShowModule:271 sort|hero/m/PetStorehouseShowModule:107 detail|hero/m/PetStorehouseShowModule:131 growth
hero/m/PetStorehouseShowModule:27 by-level|hero/m/PetStorehouseShowModule:111 take-along|hero/m/PetStorehouseShowModule:81 release|hero/m/NationVoteModule:22 vote|hero/m/SelectMiniGameModule:25 prize
hero/m/OnLineAwardModule:28 receive|hero/m/boards/ADExpPotionModule:48 buy|hero/m/MallModule:118 buy-set|hero/m/boards/ADMission39003Module:14 open-chest|hero/ui2:179 sure-swap
hero/m/GemExplorationModule:103 fix-now|hero/m/GemExplorationModule:126 treasure|hero/m/GemSettingModule:158 set-gem|hero/m/GemUpgradeModule:63 upgrade|hero/m/boards/ADMission39003Module:29 to-battle
hero/m/boards/ADMission39004Module:13 head-to|hero/m/boards/ADMission39004Module:37 use-now|hero/m/QuestionnaireModule:24 submit-form
hero/m/QuestionnaireModule:107 next-page|hero/m/TaskTeacherMovieModule:173 arranged|hero/m/trades/BreadShop_SaleModule:158 no-thanks|hero/m/trades/BreadShop_BuyModule:86 confirm-buy|hero/m/trades/BreadShop_SaleModule:206 confirm-sell
hero/m/trades/BreadShop_SaleModule:183 prev-step|hero/m/EquipCreatModule:217 brew|hero/m/EquipCreatModule:220 cook|hero/m/EquipCreatModule:214 craft|hero/m/TaskListModule:48 give-up
hero/m/PublicShouLiModule:25 take-on|hero/m/Task25Module:24 decided|hero/m/PurifyPetPanelModule:335 not-sure|hero/m/UpgradeCourse:220 enough|hero/m/SpiritSkillStudyModule:91 want-use
hero/m/SpiritSkillStudyModule:95 use-later|hero/m/SpiritSkillStudyModule:131 reselect|hero/m/PetStorehouseShowModule:187 replace|hero/m/PetCultivationModule:303 use-item|hero/m/ItemStorageModuel:15 put-in
hero/m/ItemStorageModuel:19 take-out|hero/m/TradingChangeItemPanelModule:39 open-shop|hero/m/TradingMyShopModule:27 edit-goods|hero/m/TradingMyShopModule:30 sales|hero/m/TradingChangeItemPanelModule:35 close-shop
hero/m/ExpTreeModule:77 share-exp|hero/m/BowGameModule:49 hint|hero/m/BowGameModule:52 leave-game|hero/m/RarityModule:291 common-spirit|hero/m/RarityModule:278 rare-spirit
hero/m/RarityModule:284 phantom-spirit|hero/login:385 other-mole|hero/login:98 new-account|hero/login:90 ruby-start
hero/m/BookListModule:159 info|hero/m/BookListModule:162 region"""))

# ================= 场景：手游安装包里的剧情背景。线稿勾边的归页游，厚涂的归手游 =================
def _bg(n):
    return f'a:a_bigbg_jqbj_{n}/JQBJ_{n}'


# 页游地图：编号 代号 名字。名字按官方地图表，画面后来换过的按画面叫；带对话框、气泡、整屏黑的没有收
MAPS = """14 castle-cellar 城堡地下|15 castle-hall 城堡大厅|18 church 爱心教堂|19 toy-shop 道具店|22 game-house 游戏小屋|24 magic-wagon 魔法马车|26 mushroom-cave 蘑菇洞|28 lamu-academy 拉姆学院|31 smc-base SMC基地|34 hunter-lodge 猎人小屋
36 racetrack 摩摩赛车场|42 rainbow-falls 彩虹瀑布|44 police-station 警察局|46 guide-club 爱心向导社|47 lili-square 粒粒小广场|48 volcano 火山|50 seabed 摩罗地海海底|54 maze 搞怪迷宫|56 meisen-house 梅森小屋|58 siert-house 丝尔特小屋
62 knight-camp 骑士训练营|63 fortress-top 骑士要塞塔顶|64 knight-base 骑士秘密基地|65 graffiti-hall 涂鸦馆|66 afu-cabin 阿福号船舱|67 afu-ship 阿福号|69 bank 摩尔银行|70 lamu-hospital 拉姆医院|72 potato-airship 土豆号飞艇|74 taotao-street 淘淘乐街
75 fire-station 消防署|76 gift-shop 礼品店|77 university 摩尔大学|78 university-hall 摩尔大学大厅|79 straw-house 阳光草舍|80 nier-tower 尼尔拉塔|81 magic-attic 魔法阁楼|82 meteor-garden 神秘流星花园|84 nier-tower-1 尼尔拉塔第一层|85 traffic-hall 交通署大厅
93 nier-tower-2 尼尔拉塔第二层|94 magic-yard 魔法练习场|101 pumpkin-ghost 幽灵南瓜屋|102 cake-party 蛋糕派对|103 magic-party 魔术派对|104 knight-party 骑士派对|105 brothers-house 三兄弟小屋|106 youyou-house 尤尤小屋|109 meme-garden 么么公主花园
110 meme-bedroom 么么的卧室|111 meme-den 么么密室|114 christmas-gate 圣诞城大门|115 christmas-house 圣诞屋|116 santa-room 圣诞老人的房间|117 gift-factory 礼品秘密制作基地|119 footprint-dome 大脚印纪念房|120 misty-bridge 云雾谜桥|122 lamu-jungle 拉姆世界丛林
123 lamu-world 拉姆神秘世界|124 lamu-clouds 拉姆世界云端|125 flame-cave 拉姆世界火焰洞|126 fire-chief-cave 火焰酋长洞穴|127 flame-arena 拉姆火焰试炼场|128 spirit-forest 精灵之森|130 wood-chief-cave 木系酋长洞穴|131 wood-arena 木系试炼场|132 wood-forbidden 木之禁地
133 ice-cave 冰之洞穴|134 water-chief-cave 水系酋长洞穴|135 ice-arena 冰之试炼场|136 treasure-temple 藏宝神殿|138 mole-castle 摩尔城堡|140 taotao-plaza 淘淘乐街广场|147 nifei-diner 尼菲餐厅|148 diner-school 餐厅培训室|149 chamber 摩摩商会|150 miller-street 米勒街区
151 vine-forest 藤蔓森林|152 forest-camp 森林训练场|153 lamu-school 拉姆学校|154 sky-park 天空游乐场|155 banquet-hall 宴会厅|158 pumpkin-hall 南瓜大厅|160 pumpkin-night 南瓜之夜|161 mentor-room 导师教室|172 popcorn-land 爆米花异度空间|173 octopus-land 章鱼异度空间
174 kaku-train 卡酷列车|175 cloud-garden 云上花园|176 lake-pier 神秘湖码头|178 lake-clouds 神秘湖云海|179 moluo-beach 摩罗岛海滩|180 moluo-swamp 摩罗岛洼地|181 moluo-jungle 摩罗岛丛林|182 moluo-rocks 摩罗岛岩地|183 moluo-cave 摩罗岛山洞|184 old-gate 摩尔古城门
204 sky-tree 天空树|205 royal-garden 王国后花园|206 queen-chamber 皇后寝宫|207 royal-hall 王国前殿|208 royal-gate 王国城堡口|209 yasa-yard 亚撒训练场|210 aisa-habitat 爱萨栖息地|211 bubble-isle 奇幻泡泡岛|212 tree-hollow 灵奇树洞|214 maomao-village 毛毛头村落
215 naqila-swamp 呐奇拉沼泽|216 slide-house 大力酷滑屋|219 aisa-deep 爱萨栖息地深处|220 arena 勇者竞技场|221 brave-camp 勇者训练营|222 tv-wall 电视墙|223 meme-cradle 么么公主的摇篮|225 dark-land 暗黑之地|226 dark-room 黑暗密室|227 dark-nest 暗黑巢穴|228 momo-yard 摩摩训练场
229 masquerade 假面舞会|231 pumpkin-hut 南瓜小屋|232 theater-gate 剧院门口|233 food-park 美食乐园|234 dimsum-park 点心乐园|235 variety-stage 综艺舞台|236 chouchou-house 臭臭的肥肥馆|237 brothers-room 布多多布少少的房间|238 brothers-den 布多多布少少的小屋
239 molele-home 摩乐乐家|240 kula-castle 库拉城堡|241 bone-land 埋骨之地|242 beanstalk 豆茎云堡|244 tea-party 皇家茶会|251 wreck 摩达尼号遗迹|252 sea-city 海之谜城|253 mermaid-palace 人鱼宫殿|254 siren-land 海妖国|256 water-park 水上乐园|257 octopus-bay 章鱼海湾
258 sea-festival 海底庆典|260 whale-belly 鲸鱼肚子|308 amethyst-cave 紫晶洞|310 blue-hut 蓝顶小屋|313 glow-forest 荧光森林|315 forest-ruins 林中遗迹"""


# 后补的地图：以前带着弹板、对话框、血条没法收，现在能按件去掉；10001 往后是后期重画的一批，画面挂在链接名上。
# 名字按客户端自带的地图表（MapsConfig）；同名的几张按画面区分
MAPS_MORE = """10001 castle-snow 冬日摩尔城堡|10002 street 冬日爱心广场|10003 taotao-snow 冬日淘淘乐街|10004 mountain-foot 摩尔拉雅山脚|10005 ice-rink 摩尔拉雅滑冰场|10006 west-park 西部游乐场|10007 east-park 东部游乐场|10008 seaside 神秘湖|10009 ranch 阳光牧场|10010 happy-farm 开心农场
10016 castle-upstairs 城堡二楼|10028 lamu-academy-new 新拉姆学院|10038 football-field 摩尔足球场|10039 melon-beach 西瓜争夺战|10060 drive-in 露天影院|10068 lamu-sports 拉姆运动场|10109 castle-garden 城堡露天花园|10137 sunflowers 葵花原野|10258 siren-throne 海妖王座|10260 siren-nest 海妖巢穴
10264 siren-treasure 海妖王宝藏|10271 knight-bonfire 骑士训练营地|10272 battle-camp 实战训练营|10317 fairy-yard 仙堡前院|10318 fairy-hall 仙堡大厅|10319 fairy-garden 仙堡后庭|10320 my-street 我的商业街|10321 mba-base MBA基地|10322 moon-terrace 明月云台|10323 haunted-graves 鬼屋墓道
10325 haunted-pumpkin 鬼屋南瓜堆|10326 kula-hall 库拉城堡大厅|10328 toy-zone 童玩区|10329 lost-cottage 遗忘田园|10331 vow-cabin 誓言小屋|10332 lost-garden 遗忘田园花车|10333 meadow 粒粒草地|10334 circus 马戏团内景|10335 element-camp 元素骑士训练营
10336 time-temple 时光圣殿|10337 mushroom-forest 蘑菇森林|10339 dragon-maze 龙巢迷宫|10340 icecream-hut 冰淇淋小屋|10341 volcano-land 火山地带|10342 night-post 永夜哨站|10343 moria-city 摩利亚王城|10344 lava-volcano 熔岩火山|10345 kings-hall 王者大厅|10347 wasteland 荒芜大陆
10348 gloomy-bedroom 阴暗的么么卧室|10349 twisted-attic 扭曲的书阁|10350 cat-market 猫的夜市|10352 maomao-tribe 毛毛怪部落|10353 ruins 遗迹|10354 ruins-hall 遗迹大厅|10355 beach 东部沙滩码头|10356 iceberg-bay 浮冰岛海湾|10357 snow-town 积雪镇|10359 pirate-deck 海盗船甲板
10360 rainbow-temple 神殿彩虹桥|10361 snow-temple 积雪神殿|10362 flower-sea 神秘花海|10364 underground 地下洞穴|10365 jeep-village 吉普豆村|10366 world-tree 世界树|10367 gelir-plain 格历尔平原|10368 chief-house 奇普力村长家|10369 wheat-village 麦田村
10370 time-well 时光井底|10371 grass-sea 草木树海|10372 wild-horizon 视界原野|10373 grass-plaza 草目信奉广场|10374 deep-water-city 水脉深水之城|10375 ash-abyss 火幻灰烬深渊|10377 sand-maze 沙爪沙之迷穴|10378 ice-ridge 冰沁冰脊之巅|10379 feather-isle 飞翼羽冠之岛
10380 eye-altar 目灵祭台|10381 spring-bloom 春暖花开|10382 rain-secret 雨昙秘境|10383 moon-forest 月灵之森|10384 national-garden 国家花园|10385 farm-town 开心农场小镇|10386 alice-castle 爱丽丝城堡|10387 fair 淘淘乐街喷泉|10388 love-square 爱心广场|10389 mojie-gate 摩界之门
10390 eater-garden 食人花园|10391 coral-plain 珊瑚平原|10392 crystal-maze 水晶迷宫|10393 obsidian-maze 曜石迷宫|10394 rock-desert 风岩沙漠|10395 seal-land 封印之地|10396 ice-prison 寒心水牢|10397 mirror-flower 镜花水月|10398 thorn-bridge 荆棘桥|10400 moling-palace 摩灵宫殿
10401 bright-garden 璨之花园|10403 cream-moon 奶油月亮|10404 moling-arena 摩灵斗兽场|10405 ghost-tree 幽灵树|10406 dark-academy 黑魔法学院|10408 nameless-village 无名村庄|10409 new-year-room 新春小屋
20 dress-shop 服装店|21 greenhouse 宠物店|27 invent-house 农场发明屋|32 academy 城堡书房|35 fashion-show 靓靓屋|37 ski 摩尔拉雅山顶|41 jungle 浆果丛林|43 power-spring 力量之泉|45 newspaper 摩尔报社|49 lava-cave 熔岩山洞|51 modern-pier 摩登码头|52 lamu-class 拉姆课堂|53 academy-office 学院教导处
57 birthday-airship 生日飞艇|59 theater 咕噜艺术街|60 grand-theater 摩尔大剧场|61 castle 前哨站|73 old-farm 开心农场旧貌|83 traffic-office 交通署|86 sprint-start 炫风赛道起点|88 sprint-cloud 炫风赛道三段|90 sprint-robot 炫风赛道五段|92 sprint-finish 炫风赛道终点
95 magic-space 魔法空间|96 spider-cave 蜘蛛洞穴|97 magic-range 魔法农庄|107 nursery 阳光培育室|108 gallery 长廊|112 bug-valley 虫虫谷|113 flower-heart 神秘花蕊|121 hourglass-forest 沙漏丛林|129 tree-cave 树木洞穴|137 autumn-woods 摩尔大厅|139 diner 摩尔餐厅|143 construction 建设署
156 maginot-camp 马其诺营地|157 pumpkin-corridor 南瓜长廊|159 coffin-hall 幽灵大厅|171 boutique 云裳镜界|177 frontline 前沿阵地|185 golden-avenue 黄金大道|186 plaza-ruins 广场遗迹|188 ruined-camp 荒废的训练场|189 dungeon-post 地下城岗哨
213 jieke-memory 捷克的回忆|217 music-cloud 花仙神枪屋|218 music-road 奇变精灵屋|249 meme-fountain 么么公主喷泉花园|250 meme-boudoir 么么的闺房|255 dragon-train 龙王丸一号车厢|259 rap-show 说唱秀场|261 octopus-arena 冰之章鱼试炼场|263 dragon-arena 恶龙试炼场
301 dark-forest 荆棘丛林一|302 thorn-pond 荆棘丛林二|303 thorn-vines 荆棘丛林三|304 thorn-glade 荆棘丛林四|306 momu-statue 摩姆神像|307 great-banyan 千年榕树|309 banyan-room 榕树密室|311 mystery-cave 神秘洞穴|312 misty-swamp 迷雾沼泽|314 swamp-cabin 沼泽木屋|327 old-tree 老树广场"""

# 各张地图里要去掉的弹板、血条、提示：元件名或元件号
MAP_HIDE = {
    'magic-space': 'bookMC', 'nursery': 'smelly_mc', 'jieke-memory': '126 201', 'dragon-arena': '461', 'rap-show': '131', 'misty-swamp': 'fog', 'maomao-tribe': '263',
    'dark-forest': 'showMC', 'thorn-pond': 'showMC', 'thorn-vines': 'showMC', 'thorn-glade': 'showMC', 'rain-secret': 'talk_mc bar_mc', 'moon-forest': '74 75 76 77 78 79',
    'grass-plaza': '53', 'deep-water-city': '90', 'ash-abyss': '64', 'sand-maze': '60', 'feather-isle': '53', 'water-park': 'mc_bar', 'castle-hall': '309', 'police-station': 'LLBox', 'miller-street': '87',
    'rainbow-falls': '403', 'jungle': '219', 'kula-castle': '86', 'power-spring': '187', 'seaside': '170', 'invent-house': 'page_mc',
}
MAP_CROP = {  # 画面没铺满舞台的，裁掉空边；数字代号是勇士的
    'old-tree': (10, 0, 960, 554), 'santa-room': (0, 0, 960, 544), 'siren-land': (2, 4, 960, 560), 'ice-arena': (0, 3, 957, 560), 'mirror-flower': (3, 0, 960, 560), 'moling-arena': (3, 0, 960, 551), 'pumpkin-ghost': (0, 3, 960, 560),
    'lamu-academy-new': (0, 0, 957, 560), 'pumpkin-hut': (0, 3, 960, 560), '31621': (2, 6, 800, 560), '30121': (3, 0, 800, 560), '30122': (3, 0, 800, 560), '30107': (4, 0, 800, 560), '30103': (4, 0, 800, 560), '11201': (3, 0, 800, 560),
    '11215': (0, 0, 796, 560), '11102': (0, 0, 1342, 560),
}


def _maps():
    """{代号: (取件位置, 名字)}。编号过万的文件名是 Map_编号。"""
    rows = (x.split(' ', 2) for x in (MAPS + '|' + MAPS_MORE).replace('\n', '|').split('|'))
    return {code: (f'r:map.{no if int(no) < 10000 else "Map_" + no}', zh) for no, code, zh in rows}


SCENES = {
    'page': {
        **_maps(),
        # 点歌台三块天幕，适合垫在整页后面
        **{k: (f'file:../moleworld-archive-parallelmole/data/mole.61.com/resource/song/gfx/{n}.jpg', zh) for n, k, zh in ((1, 'sky-notes', '音符天幕'), (2, 'sky-bubbles', '泡泡天幕'), (3, 'sky-clouds', '白云天幕'))},
    },
    'mobile': {
        'windmill': (_bg(300004), '风车小屋'), 'flowers': (_bg(300006), '花野'), 'town': (_bg(300012), '小镇'), 'beach': (_bg(300005), '沙滩'),
        'castle': (_bg(300003), '黄昏城堡'), 'waterfall': (_bg(300009), '瀑布花海'), 'garden': (_bg(300029), '梦幻花园'), 'snow': (_bg(300008), '雪地'),
        'night': (_bg(300002), '夜晚庭院'), 'undersea': (_bg(300010), '海底'), 'classroom': (_bg(300017), '教室'), 'fortune': (_bg(300014), '占卜屋'),
        'desert': (_bg(300046), '沙漠'),
        **{k: (f'a:a_bigbg_{n}/{n}', zh) for n, k, zh in (  # 名片背景，名字取自官方物品表
            (1270002, 'aurora', '极光'), (1270003, 'dreamwood', '繁花缀梦'), (1270004, 'bloom-season', '百花季'), (1270005, 'sunny-town', '阳光小镇'), (1270006, 'taotao', '淘淘乐街'), (1270007, 'first-bloom', '百花初绽'),
            (1270008, 'birthday', '生日庆典'), (1270009, 'summer-breeze', '夏日晚风'), (1270010, 'lantern-night', '花灯忆情'), (1270011, 'opera', '歌剧绘影'), (1270012, 'sea-dream', '山海浮梦'), (1270013, 'firework-night', '烟花之夜'),
            (1270014, 'studio', '小画手'), (1270015, 'snow-moon', '雪国恋歌'), (1270016, 'spring-lake', '春风雨露'), (1270017, 'star-river', '满船星梦'), (1270018, 'fairyland', '童话国度'), (1270019, 'coral-sea', '深海幻境'),
            (1270020, 'fireside', '冬予瑰梦'), (1270021, 'spring-hill', '万象回春'), (1270023, 'magic-forest', '魔法启源'), (1270024, 'magic-city', '魔法觉醒'))},
    },
}

# ================= 贴纸、明信片、封面（手游的名字取自官方配置：物品表 1272xxx、NpcAlbumTable、MainChapterTable） =================
def _table(text, ref):
    """每行若干组「编号 代号 名字」，用竖线隔开；ref(编号) 给出取件位置。"""
    out = {}
    for item in text.strip().replace('\n', '|').split('|'):
        no, code, zh = item.split(' ', 2)
        out[code] = (ref(no), zh)
    return out


STICKERS = {
    'page': _table("""
001 sunflower 葵花拉姆|004 black-rabbit 黑兔子|006 violin 小提琴|009 squirrel 小松鼠|010 hedgehog 小刺猬|011 helmet 安全帽|012 putao 葡萄|013 radio 收音机|014 coat 蓝大衣|015 mailbox 信箱|016 cow 奶牛|020 flower-lamu 花仙拉姆|022 meme 么么公主
023 ufo 飞碟|024 chef 厨神徽章|025 sakura 樱花|026 camera 相机|028 melon-clock 西瓜钟|29 mali 玛丽|30 balloons 金气球|31 toast 面包猫|115 shop 小店|116 molefan 红发摩尔|118 bread 面包|121 stump 木桩|122 steam 冒烟拉姆|123 duckling 小鸭|124 pirate 海盗拉姆
125 flame 小火苗|126 drop 小水滴|127 leaf 小绿叶|128 elements 元素徽章|129 puti 菩提大伯|130 portrait 画像|131 sushi 寿司|132 aier 艾尔|133 statue 金像|134 jieke 捷克|135 zongzi 粽子拉姆|137 cloak 蓝披风|138 merchant 神秘商人|140 ninja 忍者拉姆
145 fulanke 弗兰克|147 spellbook 魔法书|148 corn 玉米苗|149 knight 骑士|150 dress 粉裙子|152 mushroom 蘑菇凳|154 cloche 餐盘罩|155 volcano 火山|156 magic-hat 魔术帽
""", lambda n: f'f:worldMap.icon.{n}:1'),
    'mobile': {
        **_table("""
1/1272001 peach 桃花枝|1/1272002 peach-table 桃花桌|1/1272003 sweetheart 甜蜜的心|1/1272004 quiet 我想静静|3/1272005 rainbow 缤纷彩虹|3/1272006 smile-lamu 微笑拉姆|3/1272007 party-balloons 庆典气球|3/1272008 cake 生日蛋糕
4/1272009 concert 夏日演唱会|4/1272010 beach 海滩泳具|4/1272011 sky-lantern 孔明灯|4/1272012 deer 小香香|5/1272013 plum 梅花落雪|5/1272014 knot 双鱼赐福|5/1272015 paint 颜料彩绘|8/1272016 lamus 小拉姆|8/1272017 meme 么么
8/1272018 meme-cake 么么蛋糕|6/1272019 plum-branch 梅蕊初绽|9/1272020 daffodil 小黄花|9/1272021 trophy 万象奖杯|10/1272022 dream-lamu 绮幻拉姆|10/1272023 origin 魔法启源|9/1272024 castle 摩尔城堡|9/1272025 firework 纪念烟花
6/1274001_001 peach-tree 桃花树|6/1274002 kitten 小萌猫|6/1274007 koi 锦鲤跃潮|_summer/3370205 study 好好学习|_summer/3370206 progress 天天向上|_summer/3370207 summer 夏日倾情|_summer/3370208 swim-ring 游泳圈
9/3370215 wrap 大饼卷肉|9/3370216 zibo 美味淄博|9/3370217 jars 彩色调料瓶|9/3370218 yummy 超美味
""", lambda n: f'a:d_decorate{n}'),
        **_table("""
01 arc 彩虹云|02 donut 甜甜圈|03 apple-pink 粉苹果|04 apple-green 青苹果|05 pear 梨|06 slice 切块蛋糕|07 logo 摩尔茶歇|08 daisy-blue 蓝花|09 daisy-yellow 黄花|10 tulip 郁金香|11 lamu-pink 粉拉姆|12 lamu-red 红拉姆|13 letter 飞信|14 palace 城堡|15 painter 画画
""", lambda n: f'a:m_mail_sticker_tiezhi/CameraTiezhi_{n}'),
        **_table("""
aixin hearts 爱心|dadaniao chicks 大小鸟|dazhaxie crab 大闸蟹|fenhaitun dolphin 粉海豚|hudie butterfly 蝴蝶|lalamei chili 辣辣妹|meigui rose 玫瑰|mifeng bee 蜜蜂|mingyue moon 明月|piaodai ribbon 飘带|shuizhizhu spider 水蜘蛛
spmeigui bouquet 玫瑰花束|xiongmao panda 熊猫|yixinyiyi love-you 一心一意|yuebing mooncake 月饼
""", lambda n: f'a:m_mail_sticker_tiezhi2/Jizhetiezhi_{n}'),
        **_table("""
Jizhetiezhi_yuetu moon-rabbit 月兔|tiezhi_LB1 meme-wave 么么公主|tiezhi_LB2 puti 菩提大伯|tiezhi_LT1 banner 飘带横幅|tiezhi_LT2 sky 彩虹白云|tiezhi_RB1 gifts 礼物|tiezhi_RB2 air-balloon 热气球|tiezhi_RT1 birthday 生日快乐|tiezhi_RT2 sun 太阳花
""", lambda n: f'a:m_mail_sticker_tiezhi3/{n}'),
        **_table('''
230620/0620_PDSK_icon01 geese 大鹅合唱团|230620/0620_PDSK_icon011 mushroom-pig 蘑菇猪|230620/0620_PDSK_icon02 guitarist 吉他手|230620/0620_PDSK_icon03 cheers 干杯|230620/0620_PDSK_icon04 gashapon 扭蛋机|230620/0620_PDSK_icon05 store 小商店|230620/0620_PDSK_icon06 outfits 换装
230620/0620_PDSK_icon07 rice-dumpling 粽子|230620/0620_PDSK_icon08 memo 便签|230620/0620_PDSK_icon09 zongzi-balloon 粽子热气球|230620/0620_PDSK_icon10 dragon-drum 龙舟鼓|230620/0620_PDSK_icon12 bbq 烧烤架|230620/0620_PDSK_fg_TX01 zongzi-bow 粽子姑娘|230824/0824_CYSK_icon01 reading 读书
230824/0824_CYSK_icon02 vortex 时空漩涡|230824/0824_CYSK_icon03 mirror 镜子碎片|230824/0824_CYSK_icon04 cottage 小屋|230824/0824_CYSK_icon05 photos 照片|230824/0824_CYSK_icon06 compass 星空罗盘|230824/0824_CYSK_icon07 certificate 奖状|230824/0824_CYSK_icon08 clipboard 任务板|230824/pay_icon_shenhai deep-sea 深海浪花
230914/0914_HSB_icon01 cheerleader 拉拉队|230914/0914_HSB_icon05 teammates 火神队友|230914/0914_HSB_icon07 war-drum 战鼓|230914/0914_HSB_icon08 mooncakes 月饼和兔子|230914/0914_HSB_icon10 flame-crest 火神徽章|230914/0914_HSB_icon11 button-lamu 纽扣拉姆|230914/0914_HSB_icon12 lottery 抽奖机
230914/0914_HSB_icon13 ticket 彩票|230914/0914_HSB_icon14 duel 对战|230914/0914_HSB_icon15 mime 黑衣摩尔|230914/0914_HSB_icon16 podium 领奖台|230914/0914HSB_qizi_01 flag-brave 勇气黑队|230914/0914HSB_qizi_02 flag-passion 热情红队|230914/0914HSB_qizi_03 flag-power 力量黄队
230914/0914HSB_qizi_04 flag-wisdom 智慧蓝队|230914/0914HSB_qizi_05 flag-faith 信心绿队|230914/0914HSB_qizi_06 flag-violet 紫队|231019/1019_WSJ_icon01 cat-prints 黑猫脚印|231019/1019_WSJ_icon02 pumpkin-umbrella 南瓜伞|231019/1019_WSJ_icon03 pumpkin-fire 南瓜火|231019/1019_WSJ_icon04 witch-gashapon 女巫扭蛋机
231019/1019_WSJ_icon06 black-cat 黑猫|231019/1019_WSJ_icon07 cauldron 魔药锅|231019/1019_WSJ_icon08 puti-wave 菩提挥手|231019/1019_WSJ_icon09 candy-basket 糖果篮|231019/1019_WSJ_icon10 cat-chest 黑猫宝箱|231019/1019_WSJ_icon11 contract 契约|231116/1116_SRKP_icon01 house-robot 小屋机器人
231116/1116_SRKP_icon03 buddies 好搭档|231116/1116_SRKP_icon04 meme-point 么么指路|231116/1116_SRKP_icon06 travelers 旅行二人组|231116/1116_SRKP_icon08 flower-cloud 花朵云|231116/1116_SRKP_icon09 happy-birthday 生日快乐字|231123/1123_SRYQH_bg_lamu1 super-lamu 超级拉姆|231123/1123_SRYQH_bg_lamu2 cool-lamu 墨镜超拉
240111/0111MDZS_pendant pink-fox 粉色狐狸|240222/0222GSYX_zhuangsh1 tangyuan-bath 汤圆泡澡|240425/0425LXTX_lamu1 feather-lamu 羽帽拉姆|240613/0613_HXYG_zhuangshi coral-lamu 珊瑚拉姆|240725/0725_ZRZS_zhuangshi1 deer-mole 小鹿摩尔|240725/0725_ZRZS_zhuangshi2 forest-mole 森林摩尔
240808/0808_WWJX_zhuangshi1 bug-catcher 捉虫小队|240808/0808_WWJX_zhuangshi2 blue-butterfly 蓝蝴蝶|240822/0822_YWXQ_zhuangshi1 little-angel 小天使|231228/1228YDQDL_zhuangshi1 winter-mole 冬帽摩尔|231228/1228YDQDL_zhuangshi2 wink-lamu 眨眼拉姆|231228/JQTJ_damo_yeqian desert 沙漠
231228/JQTJ_ruiqi_yeqian ruiqi 瑞琪|231228/JQTJ_xiaozhuli_yeqian piggy 小猪|231228/JQTJ_xinghe_yeqian xinghe 星河|231228/JQTJ_zhuangyuan_yeqian manor-gate 庄园|230302/413011 owl 雪鸮|230302/icon_colorthunder color-thunder 彩雷云|230302/icon_musicrain music-rain 音乐雨|1/TMGD_btn3 mailbox 信箱
240530/BubbleGroupA balloons-animal 动物气球|240530/BubbleGroupB balloons-mole 摩尔气球|240530/BubbleGroupC balloons-cat 猫咪气球|game/Game_1 lamu-pair 大小拉姆|game/Game_2 dodgeball 躲避球|game/Game_3 jump-rope 跳绳|game/Game_4 beach-ball 沙滩球|game/Game_5 swimming 游泳|game/Game_6 running 跑步|game/Game_7 rowing 划船
''', lambda n: f'a:huodong{n}'),
        **_table('''
battle_jiesuan/title_win victory 胜利|battle_jiesuan/title_lost defeat 失败|p_puzzlebobble/icon_tongguan cleared 通关|p_puzzlebobble/bg_jieshu game-over 游戏结束|p_puzzlebobble/icon_lamu sleepy-lamu 睡着的拉姆|p_puzzlebobble/sgame_lamu1 sad-lamu 难过的拉姆|m_mulgame_lzc/M_MulGame_LZC_icon_timeover time-up 时间到了
m_mulgame_lzc/M_MulGame_LZC_icon_win all-found 全部找出|xiaozhenllinju/L_linju_icon_sidang besties 死党|xiaozhenllinju/L_linju_icon_zhiji soulmates 知己|xiaozhenllinju/L_linju_icon_guimi sisters 闺蜜|xiaozhenllinju/L_linju_icon_jiyou mates 铁哥们|xiaozhenllinju/juminrenshu neighbours 邻居
''', lambda n: f'a:{n}'),
    },
}
# 明信片：页游是官方明信片，手游是带「MOLE TIMES」相框的剧情照片和三张明信片
POSTCARDS = {
    'page': _table("""
001 welcome 欢迎来到摩尔庄园|002 morning 快乐早晨|003 good-night 祝你好梦|004 water-fight 一起打水仗|005 tomato-fight 番茄大战|006 transform 摩尔大变身|007 house-party 小屋派对|008 birthday 生日派对|016 holiday 悠长假期|017 torch 火炬传递|018 nursery 彩虹姐姐托管小拉姆
019 setting-off 拉姆出门|022 classroom 拉姆教室|023 puti-letter 菩提写信|024 back-home 放学回家|026 super-lamu 超级拉姆|027 national-day 国庆节快乐|029 night-home 夜里回家|034 maomao 毛毛怪来过|035 messy-room 到此一游|036 meme 么么公主|037 candies 满地糖果|038 cleaning 一起收拾
039 night-chase 夜里追凶|043 band 乐队要排练啦|044 new-year 新年快乐|047 spring-festival 过年好呀|049 dragon-dance 一起舞龙灯|054 banyan 大榕树的秘密世界|060 gift-for-you 送你一个礼物|061 no-rumor 拒绝谣言|063 classmates 让我们成为同学吧|064 lamu-heroes 超级拉姆总动员
066 love 传递友爱之心|067 sick-lamu 拉姆生病了|070 congrats 祝贺祝贺|074 champions 火神勇士|075 go-out 我要出去逛逛|076 came-back 玩得真开心呀|079 builder-card 建设卡金卡|080 fun-class 好像很有趣的课哦|081 good-class 好有趣的课啊|082 school 上学咯|084 explore 出门去探个险
085 surprise 我的惊喜发现|086 show-power 展现一下我的力量|087 good-stuff 我带回了好东西哟|088 lamu-returned 把你的小拉姆送回来了|090 guard-home 我们的家园由我来守护|095 mid-autumn 中秋节快乐|098 runaway 小动物们逃跑啦|099 love-gift 这个礼物我好喜欢啊
103 trick-or-treat 没糖就捣乱咯|107 welcome-party 欢迎派对|108 keep-warm 天冷啦注意保暖哦|109 level-up 恭喜你升级啦|110 level-up-farm 牧场升级啦|114 christmas 开盖有喜|118 tiger-year 虎年大吉|120 chased-back 逃跑的小动物追回来啦|122 gardener 花园小匠|125 tiger-cub 送你一只小母虎
126 kitten 糯米团子来咯|127 off-to-work 我去餐厅打工啦|128 off-work 我从餐厅打工回来啦|129 love-mom 爱妈妈计划|130 calf 小奶牛到你家喽|132 open-diner 快去开设餐厅吧|133 leaving 我要离开你的餐厅啦|136 regain 重新获取超级力量|137 evolve 进化为神力拉姆|138 lamu-king 接受拉姆王的考验
139 own-super 拥有超级拉姆咯|143 notice 餐厅经验补偿通知|144 power-hen 新的超级力量|145 power-cow 新的力量伙伴|148 thanks 感谢你的帮助|198 got-gift 收礼物啦|204 happy-new-year 过年好
009 skiing 滑雪|010 racing 赛车|011 gobang 五子棋|012 chess 象棋|013 bubble-game 泡泡龙|014 football 足球|015 drifting 漂流|020 lamu-visit 拉姆访友|021 lamu-game 拉姆游戏|025 tug-of-war 拔河|032 halloween 万圣节|042 holly 圣诞冬青叶|050 mushroom-guide 金蘑菇向导
062 childrens-day 儿童节快乐|065 class-activity 参加班级活动|068 cup-signup 报名参加火神杯|069 cup-soon 火神杯即将开赛|071 forward 前进格子啦|072 backward 后退格子啦|078 magic-class 魔法课堂报名|089 english-day 英语节开赛啦|091 potato-airship 土豆号起飞啦
092 rally 炫风拉力赛开赛啦|094 lamu-level-up 拉姆升级啦|096 rally-prize 炫风杯领奖啦|097 english-prize 英语节领奖啦|100 visit-me 来我家做客吧|101 candy-share 一起传递怪怪糖豆豆|102 sheep 一起去放羊喽|104 mowing 比赛修剪小草坪啦|105 dance 快来跳舞吧
106 ghost-house 勇闯幽灵南瓜屋|115 reindeer 驯鹿飞天车|123 garden-master 恭喜你成为花园工匠|131 clapper 传递加油手拍|189 friendship 友谊Top1|242 calling 好友的呼唤|265 teachers-day 教师节祝福传递
""", lambda n: f'r:postcard.preIcon.1000{n}'),
    'mobile': {
        **{f'photo-{i}': (f'a:n_npcxiangche{a}/picture_{i:02d}_01', zh) for a, i, zh in (
            (1, 1, '命运的岔路'), (1, 2, '绝对实力'), (1, 3, '年轻气盛'), (2, 4, '往昔伤痕'), (2, 5, '别离之曲'), (3, 6, '骑士传承'), (4, 7, '姐妹之间'), (4, 8, '初见与重逢'), (5, 9, '拉姆大作战'), (5, 10, '月光变奏曲'),
            (6, 11, '小女孩的别扭'), (7, 12, '童年回忆'), (7, 13, '重振商业街'), (8, 14, '极限运动爱好'), (8, 15, '冲击金牌'), (9, 16, '孩提的憧憬'), (11, 17, '成长的第一步'), (11, 18, '最好的改变'), (10, 19, '永远的伙伴'), (10, 20, '特别的种子'),
            (12, 21, '羁绊的建立'), (13, 22, '拉姆骑士'), (13, 23, '天生拍档'), (14, 24, '逐二兔者'), (14, 25, '星星与星星'), (15, 26, '睡美人之谜'), (16, 27, '昔日荣光'), (16, 28, '稚拙的行政官'), (17, 29, '新生的讴歌'), (17, 30, '勇闯黑森林'))},
        'post-1': ('a:a_bigbg_postcard_1/Postcard_1', '餐厅明信片'), 'post-2': ('a:a_bigbg_postcard_2/Postcard_2', '画廊明信片'), 'post-3': ('a:a_bigbg_postcard_3/Postcard_3', '家园明信片'),
    },
}
_STORY = """诡异虫灾 黑色之花 禁忌之词 夺宝怪盗 重获钟声 金色鸢尾花 失踪之谜 幽灵摩尔 寻找身世 是敌是友 暗流涌动 魔法初现 营救公主 神秘丝线 摩尔之心 时之使命 探险小队 丛林探险 冰蜂后续 圣器预言 黄金之谜
心魔难消 忘年之交 金色花田 初次见面 最好的朋友 勇士再现 点点星空 迪鲁纳之弓 电子摩心 骑士精神 科技与魔法 神秘的叶精灵村 传说中的姑姑 归来的挚友 伊斯特的守护 月精灵与六角龙 永远的塞拉王子 沙漠奇遇 星光玫瑰 命运转折
第四十二章 荣耀之诗 噩梦 魔王的玩具 来者 哈哈的计划 蔽日浮云 第四十九章 第五十章""".split()
COVERS = {
    # 勇士的书能翻：封面、内页都来自功能模块（见 Book 组件）
    'hero': {
        'archer': ('K:hero/m/ArcherBookModule:69:1,24', '弓箭手手册'), 'magic': ('K:hero/m/MagicBookModule:73:1,24', '魔法师手册'),
        'sword': ('K:hero/m/SwordsmanBookModule:62:1,24', '剑士手册'), 'priest': ('K:hero/m/ChurchmanBookModule:68:1,24', '信仰手册'),
        'battle': ('F:hero/m/BattleBookModule:111:11,109,110', '战斗心得'), 'diary-pipi': ('F:hero/m/PipikekeModule:158:14,156', '皮皮可的日记本'), 'white-magic': ('F:hero/m/QiqiModule:198:28,197', '白魔法笔记'),
    },
    'page': _table("""
BlackForesBook diary 神秘日记|MagicBook magic-class 魔法课堂手册|SLPetSecret super-lamu 超级拉姆的秘密|betaBook meisen-diary 梅森日记|celebrationBook first-year 摩尔庄园一周年纪念册|drama drama 编剧我做主|driveBook driver 驾驶员手册|elaineBookView money 伊莲小理财
glory knight 骑士荣耀|great2009Book chronicle 2009大事记|lanDocBookView lamu-doctor 拉姆救治师手册|my2014 my-2014 我的2014|pwdBook password 神奇密码|1 graffiti 乐涂涂第一辑
""", lambda n: f'r:besmearBook.{n}'),
    'mobile': {
        **{f'story-{i + 1}': (f'a:chapter{1 if i + 1 <= 21 or i + 1 >= 47 else 2}/Chapter_{i + 1}_1', zh) for i, zh in enumerate(_STORY)},
        **{f'forest-{i + 1}': (f'a:chapter_forest/Forest_1_{i + 1}', zh) for i, zh in enumerate(('黑森林预热', '荆棘丛林探险', '玄冰妖蜂', '荆棘毒花', '幻影骑士', '石魔', '红龙'))},
        **{f'museum-{i + 1}': (f'a:chapter_museum/Museum_{i + 1}_0', zh) for i, zh in enumerate(('博物志预热', '梦想之地', '天籁之声', '骑士荣耀', '真正的摩物志'))},
        **{f'star-{i + 1}': (f'a:chapter_museum/star_{i + 1}_0', zh) for i, zh in enumerate(('思念的凝聚', '友谊的馨香', '成长的勇气', '分离的悲伤'))},
        **{f'job-{k}': (f'a:a_bigbg_card_{i:02d}/card_{i:02d}', zh) for i, k, zh in ((1, 'police', '警官'), (2, 'fire', '消防员'), (3, 'guide', '向导'), (4, 'reporter', '记者'), (5, 'farmer', '农场主'), (6, 'chef', '厨师'), (7, 'warrior', '勇士'), (8, 'curator', '馆长'), (9, 'explorer', '探险家'))},
        **{f'book-{i}': (f'a:a_bigbg_book_{i}/book_{i}', f'第{zh}本书') for i, zh in ((1, '一'), (2, '二'), (3, '三'), (4, '四'), (6, '六'), (7, '七'), (8, '八'), (9, '九'))},
        **{f'game-{k}': (f'a:c_common_mulgame_bg/C_Common_MulGame_{n}', zh) for n, k, zh in (('LLK', 'link', '连连看'), ('NHWC', 'draw', '你画我猜'), ('PPL', 'bubble', '泡泡龙'), ('XXL', 'match', '消消乐'), ('duomaomao', 'hide', '躲猫猫'), ('lhqdzz', 'coins', '零花钱大作战'),
                                                                                                        ('shuishiwodi', 'undercover', '谁是卧底'), ('xueqiu', 'snowball', '雪球滚滚'), ('yxws', 'night', '夜行无声'), ('zhaocha', 'differences', '摩摩来找茬'))},
    },
}
# 手游名片「摩尔身份证」：图集/编号 代号 名字色 正文色 名字。两种字色取自官方预览图，压深到读得清
IDCARDS = """d_decoratecard1/1278001_ plain #8b683f #af572b 默认|d_decoratecard2/1278002_ aurora #416f91 #336d9e 极光|d_decoratecard3/1278003_ blossom #567c3a #3a813d 繁花|d_decoratecard402/1278004_ flowers #d20048 #cb1747 百花
d_decoratecard5/1278005_ birthday #8b683f #af572b 生日庆典|d_decoratecard6/1278006_ breeze #c22f93 #995599 夏日晚风|d_decoratecard7/1278007_ opera #a05f21 #a6580a 歌剧绘影|d_decoratecard8/1278008_ dream #0f7673 #30746e 山海浮梦
d_decoratecard9/1278009_ firework #a05f21 #a6580a 烟花之夜|d_decoratecard10/1278010_ painter #a05f21 #ab5a0a 小画手|d_decoratecard11/1278011_ snow #1c6cc8 #186fb0 雪国恋歌|d_decorate/1278013_ starboat #455ade #4959da 满船星梦
d_decoratecard12/1278014_ fairy #a445c1 #a829e7 童话国度|d_decoratecard13/1278015_ abyss #215e98 #1d6690 海底幻境|d_decoratecard14/1278016_00 rose #d22c25 #e00d00 冬予瑰梦|d_decoratecard15/1278017_00 spring #498049 #657c35 春回万象
d_decoratecard16/1278018_ moleid #a46122 #aa5a0a MOLE_ID|d_decoratecard17/1278019_00 origin #467e68 #2b7e5f 魔法启源|d_decoratecard18/1278020_00 awaken #a55d1d #a95c0e 魔法觉醒"""
# 页游名片：个人资料里站在摩尔身后的背景，名字取自官方物品表
IDCARDS_PAGE = """12499 homeland 温馨的家园|12023 view 美丽风景|12024 goal 绿茵门将|12025 plaid 粉色格子|12026 daisy 鲜花之中|12500 springtime 春天来了|12594 childrens-day 甜蜜儿童节|12524 mole-birthday 摩尔生日快乐|12501 punk 摩尔朋克风
12298 snowflake 冬天的飘雪|12327 xmas-gift 圣诞节的礼物|12328 reindeer 圣诞节的麋鹿|12329 snowman 圣诞节的雪人|12395 newyear 新年吉祥|12396 fortune 福气降临|12446 lamu-sport 拉姆加油|12447 team-red 太阳红队|12448 team-yellow 闪电黄队
12449 team-pink 旋风粉队|12450 team-blue 巨浪蓝队|12497 earth-hour 拯救地球一小时|12498 justice 伸张正义的天使|12593 magician 魔术师|12661 black-forest 魔幻黑森林|12877 lamu-magic 拉姆的魔法世界|12945 our-race 我们的比赛"""
CARDS_PAGE = _table(IDCARDS_PAGE, lambda n: f'f:cloth.prevIcon.{n}:1')
for _code, (_ref, _zh) in CARDS_PAGE.items():
    SPEC['page'][f'idcard-{_code}'] = dict(up=_ref, crop=(0, 0, 200, 220))  # 面板里露出来的就是这么大
SPEC['page']['idcard-our-race']['crop'] = (0, 18, 163, 179.3)  # 这张原图只画到 163 宽，取画满的那一块
# 勋章：页游的运动会、拉姆学院、魔法勋章和餐厅奖杯，名字取自官方物品表
MEDALS = {
    'page': {
        'wood': (None, '木质勋章'), 'iron': (None, '铁质勋章'), 'bronze': (None, '铜质勋章'), 'silver': (None, '银质勋章'), 'gold': (None, '金质勋章'), 'wing': (None, '飞翼勋章'), 'goldwing': (None, '金翼勋章'), 'shield': (None, '盾牌勋章'),
        **_table("""
1210001 marathon 马拉松勋章|1210002 swim 游泳勋章|1210003 jump 跳高勋章|1210004 cup-gold 拉姆学院杯金牌|1210005 cup-silver 拉姆学院杯银牌|1210006 team-red 太阳红队|1210007 team-yellow 闪电黄队|1210008 team-pink 旋风粉队|1210009 team-blue 巨浪蓝队|1210010 friendship 友谊运动勋章
1210011 build 拉姆建设勋章|1210013 guard 魔法守护勋章|1210014 power 魔法力量勋章|1210015 sense 魔法感应勋章|1210016 change 魔法变身勋章|1210017 english 英语勋章|1310001 language 语言课证书|1310002 english-class 英语课证书|1310003 mud 清泥巴课证书|1310004 fly 飞行课证书
1310005 dive 潜水课证书|1310006 animal 动物课证书|1310007 craft 手工课证书
""", lambda n: f'f:pethonor.icon.{n}:1'),
        **{f'{k}-{m}': (f'f:restaurant.honor.{i * 4 + j + 1}:1', f'{mz}{kz}') for i, (k, kz) in enumerate((('ladle', '汤勺奖杯'), ('abacus', '算盘奖杯'), ('chef', '厨师奖杯'), ('star', '星炮奖杯'))) for j, (m, mz) in enumerate((('copper', '铜'), ('silver', '银'), ('gold', '金'), ('diamond', '钻石')))},
    },
    'mobile': {
        'record': (None, '新纪录'), 'mole': (None, '摩尔之星'), 'gold': (None, '金质勋章'), 'wing': (None, '飞翼勋章'),
        'achieve': ('a:j_jiazhuangbianjiqi/JZ_icon_chengjiu', '成就奖杯'), 'badge': ('a:j_jiazhuangbianjiqi/JZ_icon_chengjiujifen', '成就积分'), 'crest': ('a:j_jiazhuangbianjiqi/JZ_icon_chengjiuwenshi', '成就纹饰'),
        **{f'seal-{m}': (f'a:huodong1/jiaoyin{m}', f'{m // 100}年{m % 100}月脚印') for m in (202201, 202202, 202208, 202212)},
        **{f'seal-{m}': (f'a:n_npcjiaoyin/jiaoyin{m}', f'{m // 100}年{m % 100}月脚印') for m in (202204, 202303, 202305, 202307, 202308, 202309, 202310, 202311, 202312, 202401, 202402, 202403, 202404, 202405, 202406, 202407, 202408, 202409)},
    },
    # 勇士：成长七级徽章，加上界面上的徽记
    'hero': {
        **{k: (f'F:hero/m/boards/MatureExperiencePanelModule:{n}:{text}', zh) for k, n, text, zh in (('rank-novice', 25, 23, '学员徽章'), ('rank-trainee', 31, 29, '见习徽章'), ('rank-full', 37, 35, '正式徽章'), ('rank-knight', 43, 41, '骑士徽章'), ('rank-royal', 49, 47, '王国徽章'), ('rank-legend', 55, 53, '传奇徽章'), ('rank-hero', 65, 63, '勇士徽章'))},
        'guild': ('s:hero/ui:3002', '公会徽章'), 'feather': ('s:hero/ui:225', '飞翼徽记'), 'cross': ('s:hero/ui:116', '治疗徽记'),
        'loot': ('s:hero/ui:632', '宝箱徽记'), 'xp': ('s:hero/ui:681', '经验徽记'),
        'party': ('s:hero/ui:570', '组队徽记'), 'manor': ('s:hero/ui:664', '家园徽记'), 'spark': ('s:hero/ui:759', '星星徽记'),
    },
}
for _set, _list in MEDALS.items():
    SPEC[_set].update({f'medal-{k}': dict(up=ref) for k, (ref, _zh) in _list.items() if ref})
for _item in IDCARDS.replace('\n', '|').split('|'):
    _at, _code, _ink, _line, _zh = _item.split()
    SPEC['mobile'][f'idcard-{_code}'] = dict(up=f'a:{_at}2', more=[f'--ink1:{_ink}', f'--ink2:{_line}'])
    SPEC['mobile'][f'idcard-{_code}-top'] = dict(up=f'a:{_at}1')

# ================= 播放器、卡牌、相框、倒数这些庄园组件用的件 =================
SPEC['page'].update({
    # 音乐播放器：页游「拉姆艺术课」的整套，进度条的滑块就是那只拉姆
    'player': dict(up='s:player:19', slice=30),
    'player-title': dict(up='s:player:36', keep=(5, 6, 7), slice=(0, 32, 0, 32), scale='h'),
    'player-track': dict(up='s:player:90', slice=(0, 22, 0, 22), scale='h'),
    'player-dot': dict(up='s:player:93'),
    'player-prev': dict(up='m:player:106'),
    'player-next': dict(up='m:player:114'),
    'player-stop': dict(up='m:player:108'),
    'player-play': dict(up='m:player:112:1'),
    'player-pause': dict(up='m:player:112:2'),
    'player-vol': dict(up='s:player:97', slice=(0, 4, 0, 4), scale='h'),
    'player-knob': dict(up='s:player:99'),
    'sound-on': dict(up='b:note:152:up'), 'sound-off': dict(up='b:note:101:up'),
    # 占卜与翻牌
    'back-sun': dict(up='f:divine.show.888888:1', crop=(0, 0, 193, 303)),
    'back-moon': dict(up='s:flip:95'),
    'card-blank': dict(up='m:flip:83', without=(82,)),
    'divine-plate': dict(up='s:divine:72', slice=12),
    'divine-horn': dict(up='s:divine:128'),
    'divine-stand': dict(up='m:divine:105', without=(102,)),
    # 收集卡：元素骑士卡牌的外框、五档底色和星；左上角的属性珠前五种取自摩灵传说
    'collect': dict(up='s:elcard:53'),
    **{f'collect-q{i}': dict(up=f'm:elcard:50:{n}', crop=(9, 15, 130, 158)) for i, n in enumerate((1, 3, 4, 5, 6))},
    'collect-star': dict(up='s:elcard:56'),
    'collect-ribbon': dict(up='s:elcard:96'),
    **{f'orb-{k}': dict(up=f'm:moling:493:{n}') for n, k in enumerate(('water', 'fire', 'wood', 'light', 'dark'), 1)},
    'orb-earth': dict(up='m:elcard:73:4'),
    # 属性牌：摩灵背包里点开一只摩灵时的绿牌子
    'sheet': dict(up='m:moling:476', slice=(44, 18, 18, 44)),
    # 相框：么么公主大合影，原图只画了左半边
    'photo-gold': dict(up='s:momo:96', mirror=True, lap=10),
    # 开场与数字
    **{f'digit-{n}': dict(up=f's:player:{139 + n}') for n in range(10)}, 'digit-plus': dict(up='s:player:137'), 'digit-minus': dict(up='s:player:156'),
    **{f'led-{n}': dict(up=f's:player:{5 + n}') for n in range(10)},
    # 飘落
    **{f'fall-note{i}': dict(up=f's:player:{n}') for i, n in enumerate((67, 70, 73, 76, 79, 82), 1)},
    'fall-star': dict(up='s:divine:179'), 'fall-moon': dict(up='s:divine:248'),
})
SPEC['mobile'].update({
    'player-deck': dict(up='a:s_shenken/S_Shenken_img_dipan', max=400),
    'player-platter': dict(up='a:s_shenken/S_Shenken_img_kuang', max=340),
    'player-disc': dict(up='a:huodongchangpian/changpian01'),
    'player-arm': dict(up='a:s_shenken/S_Shenken_img_zhuangan'),
    'player-title': dict(up='a:y_yinfujiaju/0302yinfu_btn_yijian', slice=(0, 60, 0, 60), scale='h'),
    'player-play': dict(up='a:hx/fx2', trim=True, dense=2.2), 'player-pause': dict(up='a:hx/stop', dense=2.2),
    'sound-on': dict(up='a:t_treasurehunter/825smc_icon_yuyin2'), 'sound-low': dict(up='a:t_treasurehunter/825smc_icon_yuyin1'), 'sound-off': dict(up='a:t_treasurehunter/825smc_icon_yuyin3'),
    'back-tree': dict(up='a:huodong240516/0516_LYXM_card00'),
    'back-wall': dict(up='a:huodong240201/240201_WXWS_card00'),
    **{f'face-{k}': dict(up=f'a:huodong240516/0516_LYXM_card0{i}') for i, k in enumerate(('rainbow', 'cloud', 'sakura'), 1)},
    **{f'face-{k}': dict(up=f'a:huodong240201/240201_WXWS_card0{i}') for i, k in enumerate(('beacon', 'brick', 'coin', 'desert'), 1)},
    **{f'collect-q{i}': dict(up=f'a:n_npc_big/N_NPC_card_0{i + 1}') for i in range(5)},
    **{f'quality-{i}': dict(up=f'a:b_battle/icon_pinzhi_{i + 1}') for i in range(5)},
    'sheet': dict(up='a:c_cook_big/bg_caipu', slice=(84, 24, 24, 24)),
    'board-note': dict(up='a:f_farm_bg/F_Farm_bg_liuyan2', slice=(40, 70, 60, 40)),
    'board-order': dict(up='a:f_farm_bg/bg_dingdan1', slice=(40, 40, 100, 40)),
    'crystal': dict(up='a:z_zhanbu/Z_Zhanbu_ball', max=480),
    'crystal-say': dict(up='a:z_zhanbu/Z_Zhanbu_paopao', max=420),
    **{f'rune-{i}': dict(up=f'a:z_zhanbu/Z_Zhanbu_fu_{i}', max=260) for i in range(1, 8)},
    'ready-3': dict(up='a:hx_num/3'), 'ready-2': dict(up='a:hx_num/2'), 'ready-1': dict(up='a:hx_num/1'), 'ready-go': dict(up='a:hx_num/go'),
    **{f'digit-{n}': dict(up=f'a:battle/baoji_{n}') for n in range(10)},
    **{f'led-{n}': dict(up=f'a:w_werewolf/W_Werewolf_font_{n}') for n in range(10)},
    'battery-0': dict(up='a:f_farm/F_Farm_zt_meidian'), 'battery-1': dict(up='a:f_farm/F_Farm_zt_didian'), 'battery-2': dict(up='a:f_farm/F_Farm_zt_zhongdengdian'),
    'battery-3': dict(up='a:f_farm/F_Farm_zt_mandian'), 'battery-charge': dict(up='a:f_farm/F_Farm_zt_chongdian'),
})
# 图字数字的字形：版 代号 原件 名字 [1：原件从 1 排到 9 再到 0]。--dh 是一套里最高那个字的高，构建时量。digit 和 led 两套在上面，页游手游各写各的
DIGIT_FONTS = {'page': {'digit': '圆胖大字', 'led': '记分牌'}, 'mobile': {'digit': '圆胖大字', 'led': '记分牌'}, 'hero': {}}
for _sect, _font, _ref, _zh, *_from1 in (x.split() for x in """page gold mod/angelPark/AngelPark:44 金黄|page shine mod/external/EveryDayLuckNumPanel:75 高光金|page orange mod/external/CosplayRacePanel:380 亮橙|page red mod/pig/ui/uplevel:43 亮红
page green mod/game/CrazyLamuGame:241 翠绿|page lime mod/external/LongEggMain:40 嫩绿|page teal mod/pig/BeautyActiveMatch:25 青|page blue mod/external/NewRoleBagPanel:86 白字蓝边|page navy mod/game/MouseSnake:123 深蓝
page purple mod/angelPark/AngelPark:75 紫|page white mod/game/CrazyLamuGame:230 白|page black mod/game/PowerBattle:166 黑|page brown mod/external/HitRiceCakeGamePanel:113 棕|page pink mod/game/tthinice:817 粉方块 1
page sunset mod/external/ElementKnightCardMatch:129 橙粉渐变|page sky mod/external/ElementKnightCardMatch:210 天蓝渐变|page cocoa mod/external/ElementKnightCardMatch:392 焦糖渐变|page lagoon mod/external/exeModule/danceGame:146 黄蓝渐变
page block-red mod/external/ElementKnightLvUpPanel:139 红方体|page block-lime mod/external/ElementKnightLvUpPanel:128 黄绿方体|page block-green mod/external/ElementKnightCardMatch:356 绿方体|page block-blue mod/external/ElementKnightPanel:39 蓝紫方体
page wood mod/external/LVSTest:21 木刻|page stone mod/game/weeding/weedingGame:228 石刻|page cheese mod/game/ICStore:45 奶酪|page twig mod/game/deerGoHome/deerGoHome:200 树枝|page hit mod/game/FoolPeopleGameMain:273 战斗红|page boost mod/game/FoolPeopleGameMain:210 战斗黄
hero digit hero/ui:1925 红橙斜体|hero gold hero/ui:1964 金斜体|hero blue hero/m/PetBagModule:2604 蓝斜体 1|hero sky hero/ui2:211 天蓝|hero red hero/m/ArenaMaskModule:79 红橙|hero orange hero/m/ArenaMaskModule:66 橙黄
hero yellow hero/battle:497 战斗黄|hero amber hero/m/boards/RoyalGuardEntryModule:52 琥珀|hero silver hero/m/activity/ActivityPreviewModule:45 银|hero ice hero/m/BowGameModule:748 冰蓝|hero tall hero/m/NumberGameModule:146 高斜体""".replace('\n', '|').split('|')):
    DIGIT_FONTS[_sect][_font] = _zh
    for _n in range(10):
        SPEC[_sect][f'digit-{_n}' if _font == 'digit' else f'num-{_font}-{_n}'] = dict(up=f'F:{_ref}@{(_n or 10) if _from1 else _n + 1}:0', more=['--dh:auto'])
DIGIT_FONTS['mobile']['gold'] = '金'
SPEC['mobile'].update({f'num-gold-{_n}': dict(up=f'a:p_paynum/tanchuang_text_{_n}', more=['--dh:auto']) for _n in range(10)})
# 塔罗：编号 代号 名字。只收正位，逆位就是倒过来；名字和解读取自官方 divine_cards_info.xml
TAROT = _table("""
1351638 fool 愚者|1351640 magician 魔术师|1351642 priestess 女祭司|1351644 empress 女皇|1351646 emperor 皇帝|1351648 pope 教皇|1351650 lovers 恋人|1351652 chariot 战车|1351654 strength 力量|1351656 hermit 隐士|1351658 fortune 命运之轮
1351660 justice 正义|1351662 hanged 倒吊人|1351664 death 死神|1351666 temperance 节制|1351668 devil 恶魔|1351670 tower 塔|1351672 star 星星|1351674 moon 月亮|1351676 sun 太阳|1351678 judgement 审判|1351680 world 世界
""", lambda n: f'r:divine.show.{n}')
SPEC['page'].update({f'tarot-{k}': dict(up=ref, soft=True, limit=600) for k, (ref, _zh) in TAROT.items()})
# 照相亭：景在后、装饰在前，人站中间。按画面取名
PHOTOS = {
    'page': {'gold': (None, '金色大相框')},
    'mobile': _table("""
01 stars 星星月亮|02 sunflower 向日葵|03 lantern 海边夜灯|04 classroom 彩旗教室|05 claw 娃娃机|06 beach 椰林沙滩|07 plum 灯笼梅枝|08 rose 玫瑰花园|09 treehouse 森林树屋|10 aurora 极光|11 castle 城堡拉姆|12 dragon 巨龙宝藏|13 cinema 露天影院|14 football 足球场|15 meme 么么的画像|16 lion 舞狮贺岁
""", lambda n: n),
}
for _k, (_n, _zh) in PHOTOS['mobile'].items():
    _a = f"a:p_photobooth{'1' if int(_n) >= 11 else ''}/33710{_n}"
    SPEC['mobile'][f'photo-{_k}'] = dict(up=f'{_a}_Background', soft=True, limit=600)
    SPEC['mobile'][f'photo-{_k}-front'] = dict(up=f'{_a}_Decoration', soft=True, limit=600)
# 横幅：页游是十张官方海报，手游是活动横幅，名字按图上的字
BANNERS = {
    'page': _table("""
1 knight 元素骑士行动起来|2 oath 骑士的誓言|3 summer 清凉一夏|4 dragon 龙巢迷宫|5 cup 火神杯开赛啦|6 coin 命运的硬币|7 eye 第二个摩尔之眼|8 tears 女神之泪|9 song 摩利亚之歌|10 manor 摩尔庄园
""", lambda n: f'file:../moleworld-archive-parallelmole/data/mole.61.com/resource/wallpaper/{n}.jpg'),
    'mobile': _table("""
081701 crystal-home 水晶扭蛋 小屋家具|092601 firefly 萤火之约|20230601_1 time-wheel 时之光轮|2023070601 zibo 美味派对扭蛋|20230716 party 派对扭蛋机|2023072701 cloud-new 全新的云彩扭蛋|2023082401 deep-sea 深海回响|2023082402 bean-sport 豆豆扭蛋|2023110201 pumpkin 幻梦金瓜节
2023111601 deep-sea-2 深海回响|2023111602 bean-raccoon 豆豆扭蛋|2023112301 pink-winter 粉冬甜雪|2023120701 flash-snow 闪光扭蛋|2023122101 frost 霜糖雪夜扭蛋|2024020101 cloud-dragon 云彩扭蛋|2024020102 bean-poker 豆豆扭蛋|2024020601 star-lantern 星灯千愿|2024020602 dream-rose 彩晶幻梦
2024022201 time-wheel-2 时之光轮返场|2024030701 flash-green 闪光扭蛋|2024032101 dream-star 星辰幻梦|2024032102 crystal-sky 碧空水晶|2024041101 sea-song 星海鸣音扭蛋|2024042501 deep-sea-3 深海回响|2024042502 cookie 酥脆饼干|2024060101 starfall 星光落羽扭蛋|2024062701 flash-gold 闪光扭蛋
2024071101 cloud-mushroom 云彩扭蛋|2024072501 lotus 星梦莲华|2024072502 bean-choco 豆豆扭蛋|2024080801 summer-sky 夏日晴空|2024080802 crystal-love 浪漫水晶|23091901 time-wheel-3 时之光轮返场|23092101 time-wheel-4 时之光轮返场|_caihongshuijing crystal-rainbow 彩虹水晶|_fanhuashuijing crystal-flower 繁花水晶
_feihongpuke cloud-poker 云彩扭蛋返场|_gubaochuanqi castle-tale 古堡传奇|_gubaochuanshuo castle-legend 古堡传说|_guochaoqingyu guochao-jade 国潮青玉|_guochaoqingyun guochao-cloud 国潮青云|_haoyouzengli gift-moon 好友赠礼|_haoyouzengli2 gift-lantern 好友赠礼|_langmanshuangmo sweet-pair 浪漫双摩|_mengxin newbie 新手礼包
_tulingling cloud-rabbit 云彩扭蛋返场|_xiarijingling summer-elf 夏日精灵|_xiariyangguang summer-sun 夏日阳光|_xingqiushuijing crystal-planet 星球水晶|_xingxuechuanqi snow-tale 星雪传奇|_xingxuechuanshuo snow-legend 星雪传说|_xinxinxiangrong thriving 欣欣向荣|_xinxinxiangyang sunward 欣欣向阳
""", lambda n: f'a:a_bigbg_banner{n}/banner{n}'),
}
SPEC['page'].update({f'banner-{k}': dict(up=ref, photo=True, max=1400) for k, (ref, _zh) in BANNERS['page'].items()})
SPEC['mobile'].update({f'banner-{k}': dict(up=ref, soft=True, limit=1024) for k, (ref, _zh) in BANNERS['mobile'].items()})
# 飘落的零碎：手游取自官方名片特效（物品表 1276001–1276013），整张图里一片片取出来。种类 -> (名字, [(来源, 第几大的一片)])
_D = 'a:d_decorate'
FALLS = {
    'page': {'note': ('音符', 6), 'star': ('金星', 1), 'moon': ('星月', 1)},
    'mobile': {'petal': ('花瓣', [(_D + '6/1276001', i) for i in range(3)]), 'star': ('流星', [(_D + '7/1276002', 0)]), 'heart': ('爱心', [(_D + '7/1276004', 0)]), 'lantern': ('孔明灯', [(_D + '7/1276003', 0)]),
               'bubble': ('泡泡', [(_D + '7/1276008', i) for i in range(3)]), 'feather': ('飞羽', [(_D + '/1276010', i) for i in range(3)]), 'clover': ('草叶', [(_D + '/1276011', i) for i in range(3)]),
               'puzzle': ('拼图', [(_D + '8/1276012', i) for i in range(5)]), 'block': ('方块', [(_D + '8/1276013', i) for i in range(5)])},
}
for _k, (_zh, _of) in FALLS['mobile'].items():
    SPEC['mobile'].update({f'fall-{_k}{i}': dict(up=ref, piece=n, max=120) for i, (ref, n) in enumerate(_of, 1)})
SPEC['page'].update({'fall-star1': SPEC['page'].pop('fall-star'), 'fall-moon1': SPEC['page'].pop('fall-moon')})

# ================= 手游物品：图集/精灵 名字（进物品图鉴，由 tools/item_sheets.py 拼图） =================
# 投掷类的编号和名字是官方的，和页游编号会撞，统一加 8000000；其余在官方表里对不上编号，按画面取名，编号自 9000001 起
_MOBILE_ITEMS = {
    '投掷变身': """t_throwitemicon1 14106 红色小呲花|14107 黄色小呲花|14108 绿色小呲花|14109 白色小呲花|14112 变身萌物|14119 变身粽子|14121 变身鬼火|14122 颠倒果实|14123 金火神烟花|14124 银火神烟花|14125 铜火神烟花
t_throwitemicon2 840001 水球|840002 番茄|840003 炮竹|840004 石像果|840005 变身蘑菇|840006 稻草人|840007 庆典星花|840008 星星
t_throwitemicon3 840016 花飘飘|840021 木灵珠|840022 火灵珠|840023 超能球
t_throwitemicon4 840031 放大蘑菇|840032 缩小蘑菇|840041 元宵汤团|840042 水母烟花
t_throwitemicon5 14110 蓝色小呲花|14111 紫色小呲花|840014 粽子宝宝|840025 幽幽
t_throwitemicon6 840024 南瓜|840044 爱心|HongBaoBao 红包|LiHua 礼花
t_throwitemicon7 1408752 烧烤架|840043 玫瑰花|840052 警长烟花|840053 摩尔烟花|840054 摩尔豆烟花|840055 蝴蝶烟花|840056 爱心烟花|840057 糖果烟花|840072 大头蘑菇|840073 红鼻子蘑菇|840074 伪装宝箱|850103 守岁礼花""",
    '小物件': """l_llkicon llk1 花帽子|llk2 香蕉|llk3 桃子|llk4 奶牛|llk5 绵羊|llk6 哼哼猪|llk7 灯笼椒|llk8 木盆|llk9 黄金果|llk10 足球|llk11 洗洗果|llk12 背带裤|llk13 白花|llk14 蘑菇果|llk15 仙人果|llk16 苹果|llk17 小鸡|llk18 种子袋|llk19 羽毛礼帽|llk20 沐浴露|llk21 蘑菇|llk22 番茄|llk23 油漆桶|llk24 鸡蛋|llk25 冰晶石|llk26 木芙蓉|llk27 黄浆果|llk28 草莓|llk29 石像果|llk30 小木屋""",
    '博物岛': """m_museumicon icon_ticket_ruchangquan 入场券|icon_ticket_cheku 车库门票|icon_ticket_fuzhuang 服装馆门票|icon_ticket_jingling 精灵馆门票|icon_ticket_kunchong 昆虫馆门票|icon_ticket_shenkeng 深坑门票|icon_ticket_shuizu 水族馆门票|icon_ticket_zhiwu 植物馆门票|icon_xican 汉堡|icon_zhongcan 包子|icon_yinpin 饮料|icon_tianpin 冰淇淋|icon_lingshi 棒棒糖|icon_youke 观光巴士|icon_baifang 帆船|icon_banshou 扳手|icon_chuizi 锤子|icon_chuxu 存钱罐|icon_fenchen 药水瓶|M_Museum_icon_jingyingjifen 经营积分|M_Museum_icon_manyidu 满意度|M_Museum_icon_youke 游客相机""",
    '职业': """s_smc icon_SMC01 警官礼帽|icon_SMC02 消防帽|icon_SMC03 向导帽|icon_SMC04 记者相机|icon_SMC05 农场主草帽|icon_SMC06 厨师帽|icon_SMC08 占星杖|icon_SMC09 魔法杖|icon_SMC10 博物馆|icon_SMC11 神殿|icon_SMC_canting 灶台|icon_story 故事书|entry_xiulian 修炼徽章
t_treasurehunter icon_SMC12 望远镜|icon_SMC_hoe 铲子|icon_SMC_lamp 提灯|icon_SMC_radar 雷达|825smc_icon_beibao 冒险背包|825smc_icon_zhuaqu 手套""",
    '厨房': """c_cookicon icon_fanqiejiang 番茄酱|icon_jiangyou 酱油|icon_jijing 鸡精|icon_yan 盐|icon_fire_01 小火|icon_fire_02 中火|icon_fire_03 大火|icon_clock 计时器""",
    '拉姆学院': """p_pet 0526_lmxy_icon_lingshi1 香蕉片|0526_lmxy_icon_lingshi2 酸奶|0526_lmxy_icon_shu2 练习册|0526_lmxy_icon_wanju1 笔袋|0526_lmxy_icon_wanju2 玩具盒|1230071 拉姆币|P_Pet_btn_aixinxiaobenben 记事本|P_Pet_btn_bag 拉姆背包|P_Pet_btn_guangguang 飞靴|P_Pet_btn_huijia 拉姆小屋|P_Pet_btn_shouce 手册|P_Pet_btn_shoumai 金币|P_Pet_btn_weiyang 食物篮|P_Pet_btn_zhurenxinxi 名牌""",
    '消消乐': """xxl icon_caomei 红果|icon_lanmei 蓝果|icon_pingguo 橙果|icon_putao 青葡萄|icon_taozi 桃子|icon_xiangjiao 香蕉串|icon_huojian 火箭|icon_zhadan 炸弹|icon_mobang 星星魔棒|icon_chongneng 能量瓶|icon_bingkuai 冰块""",
    # 带 # 的编号和名字都是官方的
    '活动道具': """huodong230727 #851162 祥云魂魄
huodong230810 #851190 粉色珍珠|#851191 粉色向日葵
huodong230914 #851195 火神徽章|#5210000 勇气羽毛|#5210001 力量羽毛|#5210002 信心羽毛|#5210003 智慧羽毛|#5210004 热情羽毛
huodong230921 #851300 勇气积分|#851301 热情积分|#851302 信心积分|#851303 力量积分|#851304 智慧积分
huodong231012 #851306 迷你金奖杯|#851308 迷你银奖杯|#851310 迷你铜奖杯
huodong231019 #851401 黑猫奶糖|#851403 鞋印线索
huodong231102 #851413 派对棒棒糖|#851414 派对糖果|#851415 派对蛋糕
huodong231116 #850338 幸运币|#850339 生日幸运币|#851428 强力粉色药水|#851429 永恒冰晶|#851430 心愿云朵
huodong231207 #851439 凛冬币|#840065 热情元气
huodong231221 #851448 摩力水晶
huodong240111 #851462 特殊零件|#851463 记忆碎片
huodong240201 #851480 长城砖|#851481 柴火|#851482 通关文牒|#851483 石灰|#851484 玉石|#851485 课件|#851491 冰域币
huodong240206 #851486 寿比南山联|#851487 金玉满堂联|#851488 吉祥如意联|#851489 事业有成联|#851490 喜得连科联
huodong2402307 #851513 浆果蜜|#851514 天空水|#851515 晨露|#851516 肥沃土
huodong2402321 #851530 彩色浆果
huodong240402 #851535 蛋黄青团|#851536 原味青团|#851537 红豆青团|#851538 艾草|#851540 鸡蛋|#851542 红豆|#851544 糯米
huodong240411 #851553 未知日记本
huodong240516 #851576 彩虹元素|#851577 白云元素|#851578 樱花元素
huodong240530 #851588 漂流币
huodong240606 #851593 藏宝图碎片
huodong240627 #851649 不稳定元素|#851650 元素晶石|#851651 大卫的扳手
huodong240808 #851666 碎骨化石
huodong240822 #851674 云云相力
huodong240905 #851675 奇幻的碎片
g_game_zgz #851573 玻璃碎片|#851574 玻璃球|#851575 水元素
m_magicicon #4100001 魔法云朵|#4100002 魔法羽毛|#4100003 魔法章鱼
n_npcdiary #5230000 钥匙
huodong230302 #890048 蜜蜂|#890201 寄居蟹|#890204 花漾寄居蟹
f_firestore #840066 水母烟花|#840067 新年烟花|#840068 礼花弹|#840069 闪耀烟花|#840070 恭喜发财烟花|#840071 财源滚滚烟花
m_main2 #840030 彩带球
t_throwitemicon7 #850081 么么生日星花""",
    '炼金': """l_lamuxyuan #5240001 普通矿石碎片|#5240002 铜矿石碎片|#5240003 银矿石碎片|#5240004 金矿石碎片|#5240005 钻石矿石碎片|#5240101 普通火纹石|#5240102 铜火纹石|#5240103 银火纹石|#5240104 金火纹石|#5240105 彩钻火纹石
l_lamuxyuan #5240201 普通火魔法书|#5240202 铜火魔法书|#5240203 银火魔法书|#5240204 金火魔法书|#5240205 彩钻火魔法书|#990001 初级恢复药水|#990002 强化恢复药水|#990003 精炼恢复药水|#990004 秘法恢复药水
c_cxxw #5240501 普通水魔法书|#5240502 铜水魔法书|#5240503 银水魔法书|#5240504 金水魔法书|#5240505 彩钻水魔法书""",
    '技能': """skill2 #10101 追击|#10201 毁伤|#10301 崩牙|#10401 狂击
skill3 #20101 陨石术|#20201 霜冻术|#20301 流火术|#20401 旋风术
skill4 #20501 生命汲取|#20601 巨石咒|#20701 寒冰咒|#20801 烈火咒
skill5 #20901 狂风咒|#30101 石化魔法|#30201 遗忘魔法|#30301 混乱魔法
skill6 #30401 昏睡魔法|#30501 治愈之阵|#30601 救赎|#30701 冰清之阵
skill #30801 治愈领域|#30901 冰清领域""",
    '棋子': """c_chinesechess R0 红帅|R1 红仕|R2 红相|R3 红马|R4 红车|R5 红炮|R6 红兵|B0 黑将|B1 黑士|B2 黑象|B3 黑马|B4 黑车|B5 黑炮|B6 黑卒
w_wzq WZQ_icon_haizi 白拉姆棋子|WZQ_icon_heizi 黑拉姆棋子""",
    '泡泡': """p_puzzlebobble icon_paopao01 红泡泡|icon_paopao02 蓝泡泡|icon_paopao03 橙泡泡|icon_paopao04 绿泡泡|icon_paopao09 粉泡泡|icon_paopao10 紫泡泡|icon_paopao05 彩虹球|icon_paopao06 放大镜球|icon_paopao07 火焰球|icon_paopao08 火球""",
    '零花钱': """g_game_lhq LHQ_coin_1 硬币 1|LHQ_coin_5 硬币 5|LHQ_coin_10 硬币 10|LHQ_coin_50 硬币 50|LHQ_coin_100 硬币 100|LHQ_coin_500 硬币 500|LHQ_coin_bing 冰冻硬币|LHQ_coin_dian 雷电硬币|LHQ_coin_huo 烈火硬币|LHQ_coin_zhandan 爆弹硬币""",
    '太空训练营': """w_werewolf yuhang_001 红色头盔|yuhang_002 黄色头盔|yuhang_003 蓝色头盔|yuhang_004 绿色头盔|yuhang_005 紫色头盔|yuhang_006 黑色头盔|yuhang_007 白色头盔|W_Werewolf_icon_candou01 蚕豆|W_Werewolf_icon_canger01 苍耳|W_Werewolf_icon_guazi01 瓜子|W_Werewolf_icon_huasheng01 花生米|W_Werewolf_icon_jianguo01 橡果|W_Werewolf_icon_songzi01 松子|W_Werewolf_icon_wandou01 豌豆|W_Werewolf_icon_yangji01 洋蓟|W_Werewolf_icon_yezi01 枫叶|W_Werewolf_icon_yezi02 橡树叶|W_Werewolf_icon_yezi03 黄叶
w_werewolf6 W_Werewolf_icon_cooking01 肉饼|W_Werewolf_icon_cooking02 番茄片|W_Werewolf_icon_cooking03 生菜|W_Werewolf_icon_cooking04 汉堡上层|W_Werewolf_icon_cooking05 汉堡下层|W_Werewolf_icon_cooking06 洋葱圈|W_Werewolf_icon_cooking_panzi 白盘子""",
    '花瓣与能量': """huodong2402307 HYQY_01 粉花瓣|HYQY_02 紫花瓣|HYQY_03 淡粉花瓣|HYQY_04 紫罗兰花瓣|HYQY_05 蝴蝶兰|HYQY_06 黄花瓣|HYQY_07 白花瓣|HYQY_08 月光石|HYQY_09 绿松石
huodong240425 LXNL_01 红色能量球|LXNL_02 蓝色能量球|LXNL_03 金色能量球|LXNL_04 紫色能量球|LXNL_05 橙色能量球|LXNL_06 绿色能量球|LXNL_07 粉色能量球|LXNL_08 彩色能量球""",
    '平行时空': """huodong230824 0824_PXSK_icon_item00 胡萝卜|0824_PXSK_icon_item01 通缉令|0824_PXSK_icon_item02 旧画稿|0824_PXSK_icon_item03 地图卷|0824_PXSK_icon_item04 摩尔书|0824_PXSK_icon_item05 番茄|0824_PXSK_icon_item06 广告牌|0824_PXSK_icon_item07 红宝石|0824_PXSK_icon_item08 橙宝石|0824_PXSK_icon_item09 机器人|0824_PXSK_icon_item10 画筒|0824_PXSK_icon_item11 拉姆挂饰|0824_PXSK_icon_item12 沙漏|0824_PXSK_icon_item13 相机|0824_PXSK_icon_item14 石碑|0824_PXSK_icon_item15 证书|0824_PXSK_icon_item16 蚱蜢|0824_PXSK_icon_item17 浆果|0824_PXSK_icon_item18 荷叶|0824_PXSK_icon_item19 符文板|0824_PXSK_icon_item20 黑番茄|0824_PXSK_icon_item21 护身符|0824_PXSK_icon_item24 弩|0824_PXSK_icon_item26 蓝虫子|0824_PXSK_icon_item27 RK 的画像|0824_PXSK_icon_item28 提灯|0824_PXSK_icon_laba 小喇叭""",
    '节日礼物': """huodong1 EasternEgg01 绿纹彩蛋|EasternEgg02 红纹彩蛋|EasternEgg03 青花彩蛋|EasternEgg04 蓝天彩蛋|hailuo_01 金海螺|hailuo_02 蓝贝壳|hailuo_03 粉海螺|icon_libao3 粉色礼盒
huodong240206 icon_suit_jinse 金色礼盒|icon_suit_zise 紫色礼盒|icon_teixiao 红色礼盒
huodong240530 ZNQD01 周年礼盒|ZNQDB 周年纪念币|0530BFXL_item_jinquan 金奖券|0530BFXL_item_yinquan 银奖券""",
}


def _mobile_items():
    out, spare = {}, 9000001
    for group, text in _MOBILE_ITEMS.items():
        out[group] = []
        for line in text.splitlines():
            atlas, rest = line.split(' ', 1)
            for item in rest.split('|'):
                sprite, zh = item.split(' ', 1)
                official = sprite.startswith('#') or (sprite.isdigit() and atlas.startswith('t_throw'))
                sprite = sprite.lstrip('#')
                no = 8000000 + int(sprite) if official else spare
                spare += no == spare
                out[group].append((no, zh, f'a:{atlas}/{sprite}'))
    return out


MOBILE_ITEMS = _mobile_items()

# ================= 角色：名字来自官方配置（页游 NPCInfoList.xml，手游 UnitTable） =================
MOODS = {'normal': '平常', 'happy': '开心', 'laugh': '大笑', 'excited': '激动', 'moved': '感动', 'love': '喜欢', 'proud': '得意', 'shy': '害羞', 'worried': '着急', 'sad': '难过', 'cry': '流泪',
         'angry': '生气', 'furious': '暴怒', 'serious': '严肃', 'doubt': '怀疑', 'ask': '疑问', 'wow': '惊讶', 'sleepy': '犯困', 'guilty': '心虚', 'evil': '坏笑', 'pray': '祈祷', 'alt': '另一张'}
MOOD_NO = {2: 'happy', 3: 'worried', 4: 'sad', 5: 'furious', 6: 'cry', 7: 'angry', 8: 'doubt', 9: 'love', 11: 'ask', 12: 'wow', 13: 'shy'}
# 每行：编号 代号 名字 表情。
#   表情写官方编号，含义见 MOOD_NO；个别角色的编号另有所指，写成「编号=表情」；「编号_n=表情」借用别的编号的图
#   编号=别的编号  官方给这两位用的是同一张画，共用一份文件
#   编号:n         没有 1 号「平常」、或 1 号不是平常的，拿 n 号当平常
#   名字里的下划线是空格；「侍女」官方名单写成了「待女」
# 国服目录一共 304 个编号、621 张图。没有收的：2、10005、10014、10017 四个编号是占位骰子；1、10035、10044、10046 名单里没有名字，
# 分别是捷克、花婶、彩虹姐姐、RK 的旧图，只取了彩虹姐姐和 RK 多出来的两张；10052_4 和 10099_12 放错了人，10222_8 是一团模糊的影子；
# 其余没收的都是同一个姿势的重复图（多为没描外轮廓的旧稿）。
_NPC = """
10000 molele 摩乐乐 2,3,4,5,7,8,11,12
10002 meme 么么公主 2,3,4,7,8,9,11,12,0=alt
10007 puti 菩提大伯 3,4,7,9=doubt,11,12
10009 yali 丫丽 3,4,6,7,11,12
10003 kula 库拉 2,3,7,8,12,13,10=alt
10047 luoke 洛克 2,3,4,5,7=serious,11,12
10019 aier 艾尔 2,3,7,11,10=alt
10045 ruiqi 瑞琪 0=alt
10021 aimi 艾米 0=wow
10041 meisen 梅森 3,11,0=serious
10034 hanqing 汉青 4
10013 huashen 花婶 4,7
10012 lili 粒粒 2,7,11,0=alt
10010 buduoduo 布多多 2,3,4,12
10011 bushaoshao 布少少 2,3,4
10016 dawei 大卫 2,11,12
10038 kaiwen 凯文 0=serious
10037 jiexi 杰西 0=worried
10039 kuluo 库洛
10042 nike 尼克 3
10050 youyou 尤尤 3,12
10052 caihong 彩虹姐姐 3,10044_2=sad
10055 siert 丝尔特
10063 tangmi 汤米 3,11
10026 kelao 克劳 0=alt
10020 andi 安迪 2,3,7=serious
10023 yasa 亚撒长老
10029 fulanke 弗兰克 3,11,12
10030 fulide 弗礼德 0=happy
10031 jielade 杰拉德 0=furious
10032 jina 吉娜
10033 haha 哈哈魔法师
10015 tutu 兔兔主编 3,0=alt
10027 xisuo 西索 3,0=serious
10040 lelexia 乐乐侠
10043 qiqi 奇奇 0=alt
10099 qishi 骑士
10122 ailisha 爱丽莎 2
10090 baoluo 保罗王子 2=angry
10095 renyu 人鱼公主 4
10064 huiguniang 灰姑娘
10065 xiaohongmao 小红帽
10142 xuejian 雪剑哥哥
10158 santa 圣诞老人
10159 xiaochou 小丑
10103 longerxia 龙二侠 2=love,4,13=moved
10024 yesha 夜煞
10001 lazai 拉仔 2,3=sad
10004 shaizi 骰子 4,11,13=moved
10008 putao 葡萄 10=worried
10018 xiaoguai 小乖 0=sad
10022 aqi 阿七 4
10025 chouchou 臭臭
10150 lamuwang 拉姆王 2,7
10148 xuejingling 雪精灵 3,7
10219 momotu 摩摩兔 9
10006 lubi 鲁比
10028:0 dike 迪克
10036 jieke 捷克 3,4,5,7,11,12
10048 xiaoruiqi 小瑞琪
10049 weier 威尔
10051 xiaozi 小仔
10053 lieren 猎人M
10054 shinv 侍女
10056 chouchouerhao 臭臭二号
10057 mali 玛丽 2,4,12,0=angry
10058 yilian 伊莲 3
10059 laonaodai 老脑袋
10060 tulinzhanglao 土林长老
10061 suofeiya 索菲亚
10062 beita 贝塔
10066 chouxiaoya 丑小鸭
10067 renyushixiang 神秘的人鱼石像
10069 shanhu 珊瑚
10070 siwanglamu 死亡的拉姆
10071 xiaoxiaoyasa 小小亚撒
10072 muxiqiuzhang 木系酋长 0=sad
10073 xiaohuohua 小火花
10074 xiaohuozhu 小火烛
10075 xiaohuoxing 小火星
10076 huoxiqiuzhang 火系酋长
10077 xiaoshuye 小树叶
10078 xiaoshugen 小树根
10079 xiaoshuzhi 小树枝
10080 xiaoshuizhu 小水珠
10081 xiaoshuidi 小水滴
10082 xiaoshuizhu2 小水柱
10083 shuixiqiuzhang 水系酋长
10084 woniu 神秘蜗牛先生
10085 shenmishangren 神秘商人
10086 gufengji 棉花糖鼓风机
10087 qisehua 七色花
10088=10090 shenmiren 神秘人 2=angry
10089 lamu 拉姆
10091=10001 chuntianhuahua 春田花花
10093 taizi 汰渍除菌小精灵
10094 daxiangzi 大箱子
10096 qiqi3 其其
10097 longdaxia 龙大侠 2,13=moved
10098:2 xiaohaiyao 小海妖 4
10100 jiangchengxin 蒋诚信
10101 zhenni 珍妮 2
10102 hehuaxian 荷花仙
10104 zhangyuwang 章鱼王
10105 papajiong 帕帕囧 2,4
10106 haiyaowang 海妖王
10107 baoluo2 保罗
10108 zifenglingyun 紫风灵云
10109:4 xiaodongwu 小动物
10110 momojun 蘑蘑菌
10111:3 xiaodongwu2 小动物
10112:4 xiaodongwu3 小动物
10113 jingjibaobao 荆棘宝宝
10114 doupengguniang 斗篷姑娘 2
10115 maomaotouqiuzhang 毛毛头酋长
10116 xiaomaomaotou 小毛毛头
10117 feinikesi 菲尼克斯 4
10118 xiaokula 小库拉 7
10119 xiaoruiqi2 小瑞琪
10120 puti2 菩提大伯
10121 kulafenshen 库拉分身
10123 yuanweixianzi 鸢尾仙子
10124 baoluo3 保罗
10125 luosi 箩丝
10126 xiaotuzi 小兔子
10127 zhahua 炸花校长
10128 luren 路人
10129 zhanxingshi 神秘占星师
10130 meme2 么么公主
10131:2 yali2 丫丽
10132 yali3 丫丽 2,7
10133 minixing 迷你星
10134 yanhuijiabin 宴会嘉宾
10135 baozouyuebing 暴走月饼 7
10136 yuebingshangren 月饼商人
10137 fengzhishen 风之神
10138 yuzhishen 雨之神
10139 shizhishen 时之神
10140 guangzhishen 光之神
10141 dadizhishen 大地之神
10143=10136 yanhuidachu 宴会大厨
10144:2 kfc KFC小店员
10145 buduoduo2 布多多
10146 buduoduo3 布多多
10147 yali4 丫丽
10149:2 xiaomeme 幼年么么公主 4,11,12
10151 heiyiren 黑衣人
10152:4 heimaojieke 黑猫捷克
10153 didila 迪迪拉 2,3
10154 gudemo 古德摩.零 2,12
10155 zhubaoshangren 珠宝商人
10156 gudemo2 古德摩.零
10157 heiantianshi 黑暗天使
10160 pala 帕拉 7
10161 nierlafashi 尼尔拉法师
10162 xilanglang 喜狼狼
10163 huiyangyang 灰羊羊
10164=10058 lilian 莉莲
10165=10050 ruiqiu 瑞秋
10166=10037 taini2 泰尼
10167=10021 youruike2 尤瑞克
10168=10029 yisen 伊森
10169 mana 玛纳
10170=10039 weilian 威廉
10171 hansi 汉斯
10172 zhangangqishi 站岗骑士
10173 kula2 库拉
10174 diandian 点点
10175 lamuzhiyuanzhe 拉姆志愿者
10176 jigesi 吉格斯
10177 lulu 鲁鲁
10178 feisi 菲斯
10179 pala2 帕拉 7
10180 jigesi2 吉格斯
10181 feisi2 菲斯
10182 lulu2 鲁鲁
10183 tianshibaobao 神秘天使宝宝
10184 xuyuanxing 许愿星
10188 rk RK 4=worried,10046_1=alt
10189 mengxiangshouhuzhe 梦想守护者
10191 oude 偶得 2
10192 youruike 尤瑞克 2,4,6,7,12
10193 bobo 波波
10194 xiaomengniu 小萌妞_羊羊
10195:4 nianqingyouruike 年轻尤瑞克
10196 kaluola 卡罗拉
10197 xiaomoer 小摩尔 2,3,4,11,12
10198 ruiqi2 瑞琪
10199 emoxianqiandui F4：恶魔先遣队
10200 kaluola2 卡罗拉 4
10201 panen 潘恩 7,12
10202 lingling 零零 12
10203 lukasi 卢卡斯 3=sad
10204 shizhinushen 时之女神石像
10205 zhaocaishizhe 招财使者
10206 meme3 么么公主 2,9=proud,12
10207 yali5 丫丽 12
10208 molele2 摩乐乐
10209 puti3 菩提大伯
10210 hualifu 华利弗
10211 yisite 伊丝特 4,12
10212 labite 拉比特 4,7
10213 batulu 巴图鲁 3=angry,4
10214 baiyishiwei 白衣侍卫
10215 huoshen 火神
10216 ailianna 艾莲娜 3,4
10217 shoushangmomotu 受伤的摩摩兔
10218:7 momotuma 摩摩兔妈
10220 nushenzhilei 女神之泪
10221 yisite2 伊丝特 2
10222 heiyiren2 黑衣人 2,9=proud
10223 moerwang 摩尔王灵魂
10224 hamuleite 哈姆雷特 3,7
10225 keluodiasi 克洛帝阿斯 3,7
10226 gechurui 葛楚瑞 4
10227 oufeiliya 欧菲莉亚 3
10228 boluoniesi 波洛涅斯 12
10229 leideasi 雷地阿斯 3=sad,7
10231 shashimoya 莎士摩亚 7
10232 miaomiaogongzhu 喵喵公主
10233 heimaoxiansen 黑猫先森
10234 shibing 士兵
10235 youruike3 尤瑞克 3,13=happy
10236 wenlurenjia 奇怪的问路人甲
10237 wenlurenyi 奇怪的问路人乙
10238=10234 putongshibing 普通士兵
10239 meme4 么么公主 2,11
10240 xiaoen 肖恩
10241 jiexi2 杰西 3
10244 laochao 老超 2,4=ask,10=sad,13=cry
10245 santa2 圣诞老人
10246 jiandabaobao 健达宝宝
10247 doudou 豆豆 4
10248 santa3 圣诞老人
10249 dandan 蛋蛋 2=moved,6
10250:3 poka 泼卡
10251:3 beiluo 贝罗
10252 xiaobensheng 小笨生 8=sad,11
10253 hanqing2 汉青
10254:8 koukou 扣扣 2,10=sad
10257 haizeixiaobing 海贼小兵
10258 feifei 飞飞 2,3,10=sad,11
10260 kula3 库拉 2,4,13
10261 aoding 奥丁
10262 tuoer 托尔 7
10263 luoji 洛基 2
10264 yilisi 伊莉丝 3,4,9,11
10265 yilisi2 伊莉丝 2,3,7
10266 dian2 2点 11
10267 dian6 6点
10268 dian4 4点
10269 xiaodoudou 小豆豆 4
10270 dian5 5点 3,7
10271 dian1 1点 2,4
10272 dian3 3点 3,12
10273 beierdandi 贝尔丹蒂
10274 pipikeke 皮皮克克 12
10275 qipulicunzhang 奇普力村长 2
10276 xuerongcao 雪绒草
10277=10223 moerwangbashi 摩尔王八世之魂
10278 kaluolazhihun 卡罗拉之魂
10279 yisitezhihun 伊丝特之魂
10280 s S
10281 lusha 露莎 2
10282 mengsite 蒙斯特 2,5,12
10283 xiaomeng 小萌
10284 meme5 么么公主 3
10285 yanzi 燕子
10286 chuidiren 吹笛人
10287 xiaoc 小C 2,3,10=sad,11,12,9=alt
10288 heianxiaoc 黑暗小C 7
10289 shirenhuayao 食人花妖 4
10290 jinjideciqiu 进击的刺球
10291 puti4 菩提大伯 2
10292 moyu 摩鱼 7
10293 xiaomeng2 小萌 5=angry
10294 taini 泰尼 2,4,7
10295 xiaoente 小恩特 3
10296 cixie 刺蝎
10297 heilong 黑龙
10298 shuiqingting 水蜻蜓 7
10299 huajingteng 花荆藤 2
10300 can 璨 13=alt
10301 ming 明
10302 dianguang 电光
10303 zhubajie 猪八戒
10304 tianpengyuanshuai 天蓬元帅
10305 rx RX 10=worried,11
10306:2 huaihuai 坏坏 8=sad
10307:2 shasha 沙沙 3,7,10=sad,11
10308 xiaomiaomi 小喵咪
10309:13 laofuren 老妇人 6
10310 nianqingmoer 年轻摩尔
10311 laonianmoer 老年摩尔
10316 kuailexiaojingling 快乐小精灵
10323 hesitiya 赫斯提亚 2,7=alt
"""
# 手游角色全身：立绘名 代号 名字。安装包里是拆开的零件，由 tools/puppets.py 拼好；每位有哪些表情见 tools/puppets.json。
# 名字取自官方 UnitTable，查不到的按立绘名和长相归到同一角色。没有收：rkdad 只有脸没有身体；xiaoshaozi_001、xiaoshaozi_qing_001 是重复的。
_PUPPETS = """
puti puti 菩提大伯|memegongzhu_01 meme 么么公主|ruiqi ruiqi 瑞琪|aier aier 艾尔警官|amy aimi 艾米|meisen meisen 梅森|klaw kelao 克劳|luoke luoke 洛克|hanqing hanqing 汉青
huashen huashen 花婶|kuluo kuluo 库洛|fulanke fulanke 弗兰克|kaiwen kaiwen 凯文|dawei dawei 大卫|nike nike 尼克|jesse jiexi 杰西|tommy tangmi 汤米|sierte siert 丝尔特
caihong caihong 彩虹姐姐|yoyo youyou 尤尤|alex ailikesi 埃里克斯|rk rk RK|qiqi qiqi2 琦琦|qianqian xixi 茜茜|beiqi beiqi 贝琪|dali dali 大力|fulide fulide 弗礼德
haha haha 哈哈魔法师|lili lili 粒粒|lingling lingling 零零|lelexia lelexia 乐乐侠|jiekewangzi jieke 捷克王子|moleking8 moerwangbashi 摩尔王八世|hana hana 哈娜皇后|nina nina 妮娜|shinv shinv 侍女
batulu batulu 巴图鲁|yisite yisite 伊斯特|ailianna ailianna 艾莲娜|bitu bitu 彼兔|jason jiesen 杰森|wendi wendi 温蒂|dashuguai wudong 雾冬|saila saila 塞拉|1124memgongzhu memeshamo 么么公主
baimaobanzhang baimaobanzhang 白猫警探|baimumu baimumu 白木木|baiyiluoke luokemianju 面具洛克|bwd_shouwei qiu 丘|caihongmama caihongmama 彩虹妈妈|fanpaishenmiren shenmiren 神秘人|fulanke_camouflage fulankejiaoguan 教官弗兰克|fulanke_zs fulankezhansun 战损弗兰克|gui nvgui 女鬼
haha_changfu hahaxuezhe 学者哈哈|haha_notblack hahabai 哈哈魔法师|haidaoxiaodi pite 皮特|heimaojingzhang heimaojingzhang 黑猫警长|heimumu heimumu 黑木木|houzi ruirui 睿睿|ice aisi 艾斯|jackcat heimaojieke 小黑猫捷克|jin jin 金
kaci kaci 卡茨|kemeng kemeng 科萌|klaw_kuijia kelaoqishi 青年骑士克劳|klaw_young kelaojumin 居民克劳|kuluo_kuijia kuluoqishi 骑士库洛|kuluo_zs kuluozhansun 战损库洛|luoboteking luobote 罗伯特·金|luoke_kuijia luokeqishi 青年骑士洛克|m1 xiaochou 小丑M
m2 xiaochou2 小丑M|maomaojiao maomaojiao 毛毛脚|maomaoorange maomaocheng 暴食毛毛头|maomaopurple maomaozi 哀伤毛毛头|maomaored maomaohong 暴怒毛毛头|maomaoyellow maomaohuang 贪婪毛毛头|maomaotou maomaotou 毛毛头|maomaoqiuzhang maomaotouqiuzhang 毛毛头酋长|meizizi meizizi 美淄淄
memegongzhu_black memehei 黑化么么公主|meme_nvwang memejiamian 加冕么么|meme_queen memenvwang 么么女王|moleking8_kuijia moerwangkaijia 摩尔王八世|mxt_motan motan 魔毯|mxt_xiaochou pukexiaochou 扑克小丑|npc jumin 居民|nuoya nuoya 诺亚|yiou yiou 伊欧
peini peini 佩妮|puer puer 普尔|puti_kuijia putiqishi 骑士菩提|puti_red putihongfa 红发菩提|puti_winter putidongzhuang 菩提大伯|qiete_lifu qiete 切特|qiete_xizhuang yuesefu 约瑟夫|qiqi_young qiqiduanfa 短发琦琦|qiqiwu qiqiwu 奇奇巫
ruimeng ruimeng 瑞蒙|ruiqi_cloak ruiqidoupeng 斗篷瑞琪|saidelisi saidelisi 塞德里斯|saila_young saila2 塞拉|sailawangzi sailawangzi 塞拉王子|szns beierdandi 时之女神|tubo tubo 土伯伯|tuxian tuxian 兔仙|wanxiang wanxiang 万象
weibing weibing 卫兵|xhx_chun chun 花仙子椿|xhx_mglt magelite 花仙子玛格丽特|xiangbobo xiangbobo 香博博|xiangxiang yueyue 月月|xiangyun xiangyun 祥云|xiaoshaozi xiaoshaozi 小勺子|xiaoshaozi_qing xiaoshaozi2 小勺子|xiaozhuli xiaozhuli 小猪狸
xin xin 辛|xingdaila xingdaila 星黛拉|xinghe xinghe 星河|xingzai xingzai 星仔|xxls xixilongsuo 西西隆索|yaoshi yaokangkang 药康康|yejingling yejingling 叶精灵|yizhier yizhier 一只耳|yuanweihua yuanweihua 鸢尾花
yuejingling yuejingling 月精灵|lamu_alice ailisi 爱丽丝|lamu_blue lamulan 拉姆|lamu_chuizi chuizi 锤子|lamu_flash shandian 闪电|lamu_gouzai gouzai 狗仔|lamu_huabao huabao 花宝|lamu_huo huolamu 火拉姆|lamu_lingling linglinglamu 零零的拉姆
lamu_lubi lubilamu 鲁比|lamu_mali mali 玛丽|lamu_pink lamufen 拉姆|lamu_putao putao 葡萄|lamu_red lamuhong 拉姆|lamu_rednose maxituanlamu 马戏团拉姆|lamu_shui shuilamu 水拉姆|lamu_waixing waixinglamu 外星拉姆|lamu_xingxing xingxing 星星
lamu_yellow lamuhuang 拉姆|lamu_yuhang_baise yuhangbai 宇航拉姆|lamu_yuhang_heise yuhanghei 宇航拉姆|lamu_yuhang_hongse yuhanghong 宇航拉姆|lamu_yuhang_huangse yuhanghuang 宇航拉姆|lamu_yuhang_lanse yuhanglan 宇航拉姆|lamu_yuhang_lvse yuhanglv 宇航拉姆|lamu_yuhang_zise yuhangzi 宇航拉姆|lamu_zhenli zhenli 真理
10172 yueying 月莹|10173 jinni 金猊|10174 yuemengshou 月梦兽|0824_pxsk_honglong honglong 红龙|baibaoxiang baibaoxiang 百宝箱|dw_linxiangjun_01 linxiangjun 临香君|dw_linxiangjun_04 linxiangjun2 临香君|dw_shashu_01 shashu 沙鼠|dw_shashu_02 shashu2 沙鼠
dw_yangtuo_01 lvxingmie 旅行咩|lanyangyang lanyangyang 懒羊羊|ljl_01 taotao 桃桃|ljl_02 ningning 凝凝|ljl_03 bobo2 啵啵|ljl_04 sangsang 桑桑|ljl_05 guagua 瓜瓜|ljl_06 meimei 莓莓|ljl_07 titi 提提
ljl_gugu xinyue 心月姑姑|mrshayu shayu 鲨鱼先生|nianshou2d nianshou 年兽|qingyuelu qingyuelu 青月鹭|suanni suanni 狻猊|xiaoai xiaoai 小爱|xiaolan xiaolan 小蓝|xin_pokemon01 gugu 鼓鼓|xin_pokemon02 leilei 蕾蕾
"""
# 这几只动物的「开心」其实只是头上一个感叹号，不算表情
_NOT_HAPPY = {'dw_linxiangjun_01', 'dw_shashu_01', 'dw_shashu_02', 'dw_yangtuo_01'}
_HEADS = """
10001 puti 菩提大伯
10002 aier 艾尔警官
10003 aimi 艾米
10004 jiexi 杰西
10006 caihong 彩虹姐姐
10007 siert 丝尔特
10008 ailikesi 埃里克斯
10009 meisen 梅森
10010 kelao 克劳
10012 meme 么么公主
10015 nike 尼克
10016 tangmi 汤米
10017 rk RK
10018 xiaochou 小丑M
10019 fulide 弗礼德
10020 huashen 花婶
10027 ruiqi 瑞琪
10029 kaiwen 凯文
10030 luoke 洛克
10031 qiqi2 琦琦
10032 xixi 茜茜
10034 dali 大力
10035 youyou 尤尤
10038 beiqi 贝琪
10039 wudong 雾冬
10057 jiesen 杰森
10058 bitu 彼兔
10059 wendi 温蒂
20001 putao 葡萄
20029 shandian 闪电
"""

# 头像框：自动定位不准的（没有红鼻子，或把红珠子、红衣服当成了鼻子）在这里手工定。
# 横向中心、纵向中心、边长，前者按画面宽、后两者按画面高的比例；只写名字的取全身。名字后带表情的只管那几张。
HEAD = {}
for _ln in """
yasa .45 .57 .55|nierlafashi .45 .57 .55|longerxia .52 .6 .55|longdaxia .5 .58 .55|kaluola .62 .3 .58|kaluola2 .62 .3 .58|can .6 .26 .5
aoding .47 .27 .55|tuoer .47 .27 .58|luoji .45 .32 .62|haizeixiaobing .42 .3 .58|koukou .5 .29 .58|xiaoen .52 .28 .6|jiexi2 .5 .24 .5|laochao .45 .24 .52
zhubajie .52 .38 .65|shuiqingting .5 .3 .58|heimaojieke .55 .33 .68|zhaocaishizhe .5 .36 .68|baiyishiwei .52 .27 .56|wenlurenyi .5 .32 .62
renyushixiang .48 .27 .58|papajiong .5 .3 .62|haiyaowang .55 .42 .8|moyu .64 .27 .58|taizi .6 .36 .6|xiaoshuzhi .5 .72 .6|xiaoshuizhu2 .5 .72 .58
xiaohuohua .5 .7 .62|xiaohuozhu .5 .65 .74|santa3 .45 .27 .56|xilanglang .6 .3 .58|tianpengyuanshuai .42 .3 .62|zhangyuwang .42 .4 .82
qiqi .5 .17 .4|dian5 .5 .66 .72|jiandabaobao .5 .3 .62|poka .55 .28 .6|dianguang .68 .35 .68|doudou .5 .42 .84|shirenhuayao .5 .33 .64
jinjideciqiu .5 .35 .68|huajingteng .5 .3 .62|xiaohaiyao .5 .34 .66|kula .5 .34 .56|xiaokula .5 .42 .64|kula3 .5 .32 .62|kula2 .5 .34 .62
xiaoxiaoyasa .5 .4 .8|aqi .5 .35 .72|xiaotuzi .5 .45 .78|xuejingling .47 .36 .7|minixing .5 .3 .58|hehuaxian .6 .33 .7|miaomiaogongzhu .5 .31 .62
heimaoxiansen .5 .3 .62|buduoduo .5 .3 .6|buduoduo2 .5 .3 .6|buduoduo3 .5 .3 .6|bushaoshao .52 .28 .56|yali2 .47 .3 .62|yali3 .45 .3 .62|xiaomeme .45 .33 .64|kaluolazhihun .62 .3 .58|yali .48 .3 .62
molele .62 .28 .58|molele-happy .36 .28 .6|molele-worried,sad,furious,angry,doubt,ask,wow .43 .27 .6|meme-alt .5 .31 .62|can-alt .72 .38 .76|qiqi-alt .44 .2 .42|shaizi-moved|baozouyuebing
dandan .38 .42 .86|xiaomengniu .55 .3 .6|xiaoc .55 .35 .72|heianxiaoc .6 .36 .72
yesha|beiluo|shizhinushen|mengxiangshouhuzhe|heilong|didila|xiaodongwu2|siwanglamu|xiaoguai|mali|shasha|jiangchengxin|laonaodai|emoxianqiandui|huiyangyang
""".strip().replace('\n', '|').split('|'):
    _who, *_at = _ln.split()
    _who, _, _felt = _who.partition('-')
    HEAD.update({f'{_who}-{_m}' if _m else _who: tuple(map(float, _at)) for _m in _felt.split(',')})


def _npc_page():
    out = {}
    for line in _NPC.strip().splitlines():
        no, code, name, *more = line.split()
        own, same, base = re.match(r'(\d+)(?:=(\d+))?(?::(\d+))?$', no).groups()
        name = name.replace('_', ' ')
        out[f'n-{code}'] = (f'f:npc_{same or own}_{base or 1}:1', name)
        for item in more[0].split(',') if more else []:
            num, _, mood = item.partition('=')
            out[f'n-{code}-{mood or MOOD_NO[int(num)]}'] = (f"f:npc_{num if '_' in num else f'{same or own}_{num}'}:1", name)
    return out


# 手游头像框，自动定位不准的在这里手工定，写法同上，键是立绘名
PUPPET_HEAD = {'jackcat': (.56, .3, .62), '10172': (.5, .5, 1.04), 'xiangbobo': (.42, .33, .62), 'haidaoxiaodi': (.5, .27, .5)}


def _npc_mobile():
    out = {}
    for row in _PUPPETS.strip().replace('\n', '|').split('|'):
        art, code, name = row.split(' ', 2)
        out[f'n-{code}'] = (f'p:{art}', name)
        out.update({f'n-{code}-{m}': (f'p:{art}:{m}', name) for m in PUPPETS[art]['moods'] if not (m == 'happy' and art in _NOT_HAPPY)})
    return out


NPCS = {
    'page': _npc_page(),
    'mobile': {**_npc_mobile(),
               **{f'h-{n}': (f'a:m_map/Headicon_NPC_{i}', zh) for i, n, zh in (ln.split() for ln in _HEADS.strip().splitlines())}},
}
