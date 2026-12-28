import { useKit } from 'clover-manor-ui'

/** 演示里摆的物品：每一版用自己游戏里的。 */
const page = { bean: '摩尔豆', seed: '毛毛豆种子', apple: '大红苹果', pumpkin: '南瓜', can: '金色小水壶', candy: '糖果篮', camera: '相机', kite: '胡萝卜风筝', spellbook: '魔法书', bell: '铃铛', goldfish: '冰泉金鱼', guitar: '木吉他', cookie: '云朵饼干', tomato: '番茄', umbrella: '南瓜伞', sword: '蓝宝石巨剑', present: '大礼包', orange: '黄金秘橘', wand: '颠倒魔杖', lollipop: '棒棒糖', ruby: '红宝石徽章', basket: '胡萝卜小餐篮' }
const hero: Record<Thing, string> = { bean: '星豆', seed: '希望种子', apple: '绿色果实', pumpkin: '橙色果实', can: '1级重生药', candy: '糖', camera: '闪灵胶片', kite: '幸运卡牌', spellbook: '白宝书', bell: '摇铃兔精灵蛋', goldfish: '伊夫特的蛋', guitar: '红心之弓', cookie: '猫爪面包', tomato: '紫色果实', umbrella: '红心护盾', sword: '红心之剑', present: '在线礼包', orange: '黄色果实', wand: '蓝宝石星杖', lollipop: '拉姆蛋糕', ruby: '水蓝宝石', basket: '组合药箱' }
const mobile: Record<Thing, string> = { bean: '金豆', seed: '胡萝卜种子', apple: '苹果', pumpkin: '南瓜', can: '金水壶', candy: '圣诞糖果', camera: '街拍小摩相机', kite: '蓝色拉姆风筝', spellbook: '金火魔法书', bell: '圣诞铃铛', goldfish: '金鱼', guitar: '树苗吉他', cookie: '一袋小饼干', tomato: '番茄', umbrella: '彩虹伞', sword: '旅行长剑', present: '生日礼盒', orange: '气泡甜橙', wand: '正义魔法棒', lollipop: '彩色棒棒糖', ruby: '火晶石', basket: '田园小餐篮' }
export type Thing = keyof typeof page

/** 按代号取一件：名字和图片地址。 */
export function useThings() {
  const { edition } = useKit()
  const [names, folder] = edition === 'hero' ? [hero, 'hero/'] : edition === 'mobile' ? [mobile, 'mobile/'] : [page, '']
  return (key: Thing) => ({ name: names[key], image: `items/${folder}${key}.png` })
}
