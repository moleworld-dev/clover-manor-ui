"""演示用的物品图：从本机的物品图标合集里取，裁掉空边，缩到 144 像素。用法：python3 tools/pick_items.py"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT.parent / 'moleworld-archive-52mole/【超清】5582个摩尔物品图标合集'
OUT = ROOT / 'playground/public/items'
PICK = {
    'bean': '0_摩尔豆', 'star': '12168_银河之星', 'apple': '13625_大红苹果', 'flower': '12384_魅力大红花', 'honey': '12077_咬花', 'seed': '1230009_毛毛豆种子', 'camera': '14918_相机',
    'lollipop': '14467_彩色棒棒糖', 'sunflower': '12587_可爱向日葵', 'guitar': '12285_古典木吉他', 'spellbook': '13987_古老魔法书', 'can': '13411_金色小水壶', 'pumpkin': '1351467_南瓜',
    'present': '12327_圣诞节的礼物', 'goldfish': '1270140_冰泉金鱼', 'bell': '12268_金色铃铛', 'kite': '13989_胡萝卜风筝', 'balloon': '12110_七彩气球', 'tomato': '150002_番茄',
    'candy': '13010_万圣节糖果篮', 'ruby': '13212_红宝石徽章', 'cookie': '1351019_云朵饼干', 'basket': '13728_胡萝卜小餐篮', 'wand': '13892_颠倒魔杖', 'umbrella': '14785_南瓜伞',
    'sword': '12953_蓝宝石巨剑', 'orange': '1230051_黄金秘橘种子', 'pack': '13719_胡萝卜探险包',
}
OUT.mkdir(parents=True, exist_ok=True)
for name, file in PICK.items():
    p = SRC / f'{file}.png'
    if not p.exists():
        print('缺', file)
        continue
    im = Image.open(p).convert('RGBA')
    im = im.crop(im.getbbox())
    im.thumbnail((144, 144), Image.LANCZOS)
    im.save(OUT / f'{name}.png', optimize=True)
