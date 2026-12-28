# 素材清单

**中文** | [English](assets.en.md) · [回到说明](../README.md)

每个组件收了多少原件，用什么函数查。编号就是游戏里的物品编号，名字基本取自官方配置，都是中文。每张图的出处在 [PROVENANCE.md](PROVENANCE.md)，页游素材的年代考证在 [ERA_EVIDENCE.md](ERA_EVIDENCE.md)。

## 有哪些，怎么查

| 组件 | 页游 | 手游 | 勇士 | 怎么查 |
|---|---|---|---|---|
| `Npc` 角色 | 296 位 | 180 位，表情一千两百多种，会呼吸说话 | 359 位 | `npcNames(edition)`、`npcMoods(edition, name)` |
| `Scene` 场景 | 315 处 | 35 处 | 263 处 | 文档站「场景」页按地名搜；页游和勇士大多会动 |
| `Clip` 动画片段 | 1,147 段，分 12 组 | 没有 | 128 段，分 8 组 | `clipGroups(edition)`、`clipNames(edition, 'once' \| 'loop', 组代号)`、`clipLabel(edition, name)` |
| `Digits` 图字数字 | 30 套字形 | 3 套 | 11 套 | `digitFonts(edition)` |
| `Item` 物品 | 10,769 件 | 11,835 件 | 1,550 件 | `findItems('南瓜', { edition: 'mobile' })` |
| `Emote` 表情 | 29 个 | 80 个 | 30 个 | 文档站「表情」页 |
| `ArtButton` 图字按钮 | 圆润版 41 个、方正版 22 个 | 3 个 | 130 个 | `letterings(edition)` |
| `Banner` 横幅 | 10 张官方海报 | 53 张活动横幅 | 没有 | 文档站「横幅」页 |
| `Postcard` 明信片 | 117 张 | 33 张，多数是剧情照片 | 没有 | 文档站「明信片」页 |
| `Sticker` 贴纸 | 51 张 | 175 张 | 没有 | 文档站「贴纸」页 |
| `Cover` 封面 | 14 本 | 93 张 | 7 本 | 文档站「封面」页 |
| `NameCard` 名片 | 26 款背景 | 19 款配色 | 没有 | `nameCardThemes(edition)` |
| `Medal` 勋章 | 47 枚 | 29 枚 | 15 枚徽记 | `medals(edition)` |
| `PhotoFrame` 相框 | 1 款 | 16 款 | 没有 | `photoFrames(edition)` |
| `TarotCard` 塔罗牌 | 22 张，带官方解读 | 没有 | 没有 | `tarotNames`、`drawTarot()`、`tarotMeaning(name)` |
| `ThrowField` 投掷 | 24 种 | 没有 | 没有 | `throwNames(edition)` |
| `Mole` 摩尔换装 | 522 件衣服、127 套，八个方向，六种动作 | 没有 | 没有 | `findClothes('帽')`、`suit('圣诞老人')` |
| `Lamu` 拉姆 | 五个级别，会走、洗澡、吃东西、跳舞 | 没有 | 没有 | `lamuLevels`、`lamuFood(level)` |
| `MapNpc` 地图角色 | 137 位 | 没有 | 没有 | `mapNpcs('菩提')` |
| `Creature` 摩灵骑宠 | 466 只 | 没有 | 没有 | `findCreatures('普蓝')`、`evolution(1720016)` |
| `Angel` 乐园天使 | 384 只：127 颗种子（花苞、幼年、打盹），257 只长大的 | 没有 | 没有 | `findAngels('怪气球')`、`angelInfo(1353224)?.grows` |
| `Crop` 作物 | 151 种，从种子到收过七个阶段，前四个还分生虫、缺水 | 没有 | 没有 | `findCrops('浆果')`、`cropAt(id, 成长值)` |
| `Livestock` 牧场动物 | 117 种：98 种牧场里走的，17 种池塘里跳的鱼，2 种蛋 | 没有 | 没有 | `findLivestock('兔')`、`ageAt(id, 成长值)` |
| `Room` 能摆东西的地方 | 176 处 209 张：小屋内景 104、庄园地皮 51、餐厅 15、教室 3、海底 3 | 没有 | 没有 | `findRooms('城堡', { kind: 'house' })`、`roomInfo(id)?.spots` |
| `Furniture` 家具摆设 | 1,711 件；大多能转向，501 件点一下会变样 | 没有 | 没有 | `findFurniture('沙发', { group, place })` |
| `House` 小屋外观 | 112 座：104 座小屋、7 家招牌能写店名的餐厅、一块招商牌 | 没有 | 没有 | `findHouses('蘑菇')` |
| `Dish` 餐厅的菜 | 73 道，从空锅到吃剩七步，带烹饪时间和份数 | 没有 | 没有 | `findDishes('南瓜')`、`dishAt(id, 烧了多少秒)` |
| `Fish` 海底生物 | 45 种，会游、转身、吃东西、饿晕；`Shoal` 让它们自己游 | 没有 | 没有 | `findFish('菠萝')` |
| `Newspaper` 摩尔时报 | 14 种版面，内容自己放；`NewsCover` 是 323 期头版原样 | 没有 | 没有 | `newsLooks`、`newsIssues()` |
| `Spirit` 勇士精灵 | 没有 | 没有 | 176 只，带四系属性和图鉴说明 | `findSpirits('植物')`、`topElement(row)` |
| 音效 | 59 个 | 27 个 | 23 个 | `listSounds('page' \| 'mobile' \| 'hero')` |
| 音乐 | 165 首 | 119 首 | 33 首 | `findMusic('神秘湖')` |

同一个图标、表情或片段代号，在各版里画的东西不一样，名字用 `artLabel(edition, 代号)` 查。

## 只有部分版本有的组件

| 哪几版有 | 组件 |
|---|---|
| 页游（方正、圆润） | `Mole` `Lamu` `MapNpc` `Creature` `Angel` `Crop` `Livestock` `Room` `Furniture` `House` `Dish` `Fish` `Newspaper` `TarotCard` `ThrowField` `Dice` |
| 手游 | `Battery` `CrystalBall` |
| 勇士 | `Spirit` `Book` |
| 页游和手游 | `Grade` `Signal` `NameCard` `Sticker` `Postcard` `Banner` `PhotoFrame` `Illus` `Falling` `MusicPlayer` |
| 页游和勇士 | `Clip` `ClickEffect` |

其余的四版都有。文档站里缺原件的页面会提示换版本；代码里用 `useKit().has(部件名)` 查。

## 各版照各自的原版来

同一个组件在四版里不只是换皮，结构和动作也照那个游戏的来：

```tsx
import { Clip, Dialogue, Dice, Empty, Loading, Progress, ReadyGo, Stamp } from 'clover-manor-ui'

export function Extras({ open, start, times }: { open: boolean; start: () => void; times: number }) {
  return (
    <>
      {/* 对话：页游整句直出、选项写在框里；手游逐字打、没说话的人变暗；勇士是木牌加翻页，选项弹在右上 */}
      <Dialogue npc="meme" lines={[{ text: '地里的南瓜熟啦！', mood: 'happy' }]} options={[{ key: 'go', label: '帮你收菜', kind: 'task' }]} />

      {/* 进度条：页游有 snow、beads、cells、stone，勇士有 forge、brew；这一版没有的自动画成普通的 */}
      <Progress look="snow" label="载入中" value={40} />

      {/* 印章：勇士另有已习得、等级不足、职业不符、无法习得四种斜签 */}
      <Stamp kind="low-level" />

      {/* 倒数开场：classic 四版都有，cheer、start 是页游的，count 是三二一 */}
      <ReadyGo look="count" open={open} onDone={start} />

      {/* 动画片段：循环的直接放；只播一遍的播完停住，换一个 run 就再播一遍 */}
      <Clip name="sand-timer" size={96} />
      <Clip name="gift-open" size={140} run={times} />

      {/* 等待和空状态能换成片段，这一版没有那段时用回原来的 */}
      <Loading clip="busy-quill" label="正在写信" />
      <Empty clip="cat-yarn" title="今天没有新消息" />

      {/* 骰子：点数可以由服务器定，pick 返回 Promise 就等到有结果再转 */}
      <Dice pick={() => fetch('/roll').then((r) => r.json())} />
    </>
  )
}
```

## 清晰度

原件是 Flash 矢量的，都出 SVG，放多大都不糊：页游和勇士的控件、家具、作物、动物、勇士的角色和精灵。路径太多的大画面（地图、场景）出 webp，是照矢量重画到 1600 像素宽的，不是把小图放大。手游来自 Unity 贴图，本来就是位图，只能按原始分辨率收。

## 不是原件的部分

游戏里没有对应的界面，按原版色板用代码画的：骨架屏、表格格线、时间轴与步骤条的连线、日历格子、上传区虚线框、「已售罄」印章、气泡尖角、手游滚动条、页游播放器进度条里的填充、属性牌的内框、手游翻牌没给牌面时的白底、勇士版的开关底。换过颜色的原件，在素材出处里都标了「换色」。

原件只有小位图、照着重画成矢量的：勇士的号角、飞翼号角、感叹号、等一等、说话、交战、队长徽、修理、日晷、前进箭头、点击落点、格挡、闪避、滚动条箭头、对话翻页箭头，页游的 NEW 角标。每张都缩回原尺寸和原图逐像素比过，画法在 `tools/redraw.py`。

另外几处和原版有出入：

- 时报的奶油版、万圣版、圣诞木屋，原版中间是一整幅画，没有空白的纸，这里垫了一层从同一张原件里取的浅色；正文和日期的字号按版面大小定。
- 餐厅招牌上店名的高低是照着招牌调的，原件里只有左上角的位置。
- 菜和海底生物的几个动作名（下料、烧着、饿晕……）是按画面起的。
- 池塘里的鱼原版是不定时跳一下，这里跳完歇一秒多再跳。
- 勇士版的转圈少收了一格，原件里那格是金色的，只闪四十毫秒。

没有收的：画着别家角色或商标的物品和版面，露出玩家名字、号码的画面，以及 334、336、337 期时报（原文件是坏的）。没收的角色编号写在 `tools/kit_spec.py` 的角色表上方，没收的歌写在 `tools/sounds.py` 开头。
