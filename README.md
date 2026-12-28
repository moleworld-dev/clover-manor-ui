# 摩尔庄园组件库

**中文** | [English](README.en.md)

用原版游戏素材做的 React 组件库，包名 `clover-manor-ui`。一套代码，四版外观，换一个属性就切换。

![同一个页面的四版外观：左上方正版，右上圆润版，左下手游版，右下勇士版](docs/images/editions.webp)

| `edition` | 外观 | 素材来自 |
|---|---|---|
| `boxy` | 方正版 | 《摩尔庄园》页游，直角面板、红蓝亮面按键 |
| `round` | 圆润版 | 《摩尔庄园》页游，圆角面板、胶囊按键 |
| `mobile` | 手游版 | 《摩尔庄园》手游 |
| `hero` | 勇士版 | 《摩尔勇士》页游 |

一共 110 个组件。按钮、表单、对话框这些通用的都有，也有背包、签到、转盘、角色对话，还有能摆家具的小屋、会长大的作物、会自己游的鱼。

![页游的小屋、庄园、餐厅和海底](docs/images/manor.webp)

> [!IMPORTANT]
> **版权声明**
>
> - 《摩尔庄园》《摩尔勇士》的美术、音乐、角色等素材，版权归上海淘米所有；标题字体的版权归华康所有。
> - 如有侵权，请[提 Issue](https://github.com/moleworld-dev/clover-manor-ui/issues) 联系我们，我们会立即配合下架。
> - 这是非商业的个人开源项目，与淘米没有关联，不鼓励用于商业项目。
> - 使用者需自行承担全部版权风险，本项目不承担任何责任。

[看效果](#看效果) · [用到你的项目里](#用到你的项目里) · [开发](#开发) · [测试](#测试) · [发新版](#发新版) · [出问题时](#出问题时) · [素材清单](docs/assets.md)

## 看效果

需要 [Node.js](https://nodejs.org) 20.19 或 22.12 以上，以及 Git。

```bash
git clone https://github.com/moleworld-dev/clover-manor-ui.git
cd clover-manor-ui
npm install
npm run dev
```

打开 <http://127.0.0.1:5197/>。图多，第一次克隆要下载约 750 MB。

- 右上角切换四版外观。
- 每个组件一页：能操作的演示、可复制的代码、属性表、键盘操作。
- 「四版对照」把所有组件并排摆出来，「素材库」能查每张图的出处。

## 用到你的项目里

### 1. 安装

在你的项目根目录里，直接装[发布页](https://github.com/moleworld-dev/clover-manor-ui/releases)上的安装包：

```bash
npm install https://github.com/moleworld-dev/clover-manor-ui/releases/download/v1.0.1/clover-manor-ui-1.0.1.tgz
```

安装包约 740 MB，装好约 930 MB。

### 2. 写第一个页面

```tsx
import { createRoot } from 'react-dom/client'
import { Button, Card, ManorKit, Npc, useToast } from 'clover-manor-ui'
import 'clover-manor-ui/boxy.css'
import 'clover-manor-ui/font.css' // 可选：标题用的海报体

function Farm() {
  const toast = useToast()
  return (
    <Card title="我的菜地">
      <Npc name="puti" mood="happy" size={160} />
      <Button onClick={() => toast('浇好水了')}>浇水</Button>
    </Card>
  )
}

createRoot(document.getElementById('root')!).render(
  <ManorKit edition="boxy" ground style={{ minHeight: '100dvh', padding: 24 }}>
    <Farm />
  </ManorKit>,
)
```

所有组件都要放在 `ManorKit` 里：外观由它的 `edition` 决定，提示和确认框也由它提供。`ground` 给它自己铺上这一版的底色，要铺满整页就像上面这样给 `minHeight`，再去掉 `body` 的默认边距。`motion={false}` 关掉全部动画。

### 3. 选样式表

用哪一版就引哪一份；要在一页里混用或随时切换，引 `style.css`。

| 样式表 | 外观 | 样式（压缩后） | 打包时带上的图 |
|---|---|---|---|
| `boxy.css` | 方正版 | 119 KB | 235 MB |
| `round.css` | 圆润版 | 129 KB | 235 MB |
| `mobile.css` | 手游版 | 74 KB | 61 MB |
| `hero.css` | 勇士版 | 79 KB | 168 MB |
| `style.css` | 四版都有 | 257 KB | 465 MB |

打包时这些图会全部复制到产物里，但浏览器只下载页面上真正出现的那几张。

Vite 默认把 4 KB 以下的小图塞进样式表，样式会大一倍多，关掉它：

```ts
// vite.config.ts
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({ plugins: [react()], build: { assetsInlineLimit: 0 } })
```

上线时给图片设长缓存，例如 `Cache-Control: public, max-age=31536000, immutable`（文件名里带校验码，不怕旧图不更新）。设成 `no-cache` 的话，Safari 会反复核对图片，画面可能闪一下。

### 4. 图鉴和声音各走一个入口

不引入就不会打包进去。除了 `hero` 和 `music`，每个入口都要引同名的样式表，例如 `clover-manor-ui/home.css`。

| 入口 | 里面有 | 素材来自 |
|---|---|---|
| `clover-manor-ui/items` | `Item` 物品图，两万四千件 | 页游、手游、勇士 |
| `clover-manor-ui/creatures` | `Creature` 摩灵骑宠、`Angel` 乐园天使 | 页游 |
| `clover-manor-ui/actors` | `Mole` 摩尔换装、`Lamu` 拉姆、`MapNpc` 地图角色 | 页游 |
| `clover-manor-ui/farm` | `Crop` 作物、`Livestock` 牧场动物和鱼 | 页游 |
| `clover-manor-ui/home` | `Room` 小屋、庄园、餐厅、海底，`Furniture` 家具，`House` 小屋外观，`Dish` 菜，`Fish` 海底生物 | 页游 |
| `clover-manor-ui/news` | `Newspaper` 摩尔时报、`NewsCover` 历期头版 | 页游 |
| `clover-manor-ui/hero` | `Spirit` 勇士精灵（图在 `hero.css` 里） | 勇士 |
| `clover-manor-ui/sounds` | `UiSounds`、`playSound` 音效 | 页游、手游、勇士 |
| `clover-manor-ui/music` | `findMusic` 查曲子；曲子本身按文件引 | 页游、手游、勇士 |

每个入口都带查找函数，用游戏里的中文名找编号：`findItems('南瓜')`、`findRooms('城堡')`。完整的一张表在[素材清单](docs/assets.md)。

### 5. 几个例子

布置小屋。舞台宽 960、高 560，`x`、`y` 是家具的落脚点，整间屋子跟着容器缩放：

```tsx
import { useState } from 'react'
import { Room, type RoomItem } from 'clover-manor-ui/home'
import 'clover-manor-ui/home.css'

export function MyHouse() {
  const [items, setItems] = useState<RoomItem[]>([
    { key: 'bed', id: 160525, x: 235, y: 372 },           // 宫廷爱心床
    { key: 'lamp', id: 160530, x: 100, y: 420, look: 2 }, // 皇冠台灯，亮着
  ])
  return <Room id={160539} items={items} onItemsChange={setItems} editing />
}
```

种地、养动物、养鱼：

```tsx
import { Crop, Livestock } from 'clover-manor-ui/farm'
import { House, Room, roomInfo, Shoal, Spot } from 'clover-manor-ui/home'
import 'clover-manor-ui/farm.css'
import 'clover-manor-ui/home.css'

export function Yard() {
  return (
    <Room id={1220138}>
      {roomInfo(1220138)!.spots.plot!.map((at, i) => (
        <Spot key={i} at={at} ground><Crop id={1230004} stage={i < 4 ? 'ripe' : 'bloom'} /></Spot>
      ))}
      <Spot at={[196, 288]}><House id={160652} /></Spot>
      <Spot at={[560, 270]}><Livestock id={1270012} walk /></Spot>
    </Room>
  )
}

export function Sea() {
  return (
    <Room id={1633044}>
      <Shoal fish={[1623001, 1623005, 1623015].map((id) => ({ key: String(id), id }))} />
    </Room>
  )
}
```

角色对话。同一段代码，四版各照自己的游戏来：页游整句直出，手游逐字打，勇士是木牌加翻页：

```tsx
import { Dialogue } from 'clover-manor-ui'

export function Greeting() {
  return (
    <Dialogue
      npc="meme"
      lines={['地里的南瓜熟啦！', { text: '要不要一起去收？', mood: 'happy' }]}
      options={[{ key: 'go', label: '帮你收菜' }, { key: 'bye', label: '下次吧' }]}
      onChoose={(key) => console.log(key)}
    />
  )
}
```

声音。放一个 `UiSounds`，按键、对话框和提示就会出声：

```tsx
import { Button, MusicPlayer } from 'clover-manor-ui'
import { playSound, UiSounds } from 'clover-manor-ui/sounds'
import 'clover-manor-ui/sounds.css'
import lake from 'clover-manor-ui/assets/music/page/BGM_005.mp3'

export function Sounds() {
  return (
    <>
      <UiSounds volume={0.5} />
      <Button onClick={() => playSound('success')}>领取</Button>
      <MusicPlayer tracks={[{ src: lake, title: '神秘湖' }]} />
    </>
  )
}
```

改颜色和尺寸，覆盖变量就行，全部变量见文档站「设计规范」：

```css
.my-manor {
  --mk-ink: #4a1d00;
  --mk-h-md: 48px;
}
```

```tsx
<ManorKit className="my-manor">…</ManorKit>
```

## 开发

```bash
npm install
npm run dev
```

改 `src/` 或 `playground/`，页面自动刷新。

| 命令 | 做什么 |
|---|---|
| `npm run dev` | 开文档站，<http://127.0.0.1:5197/> |
| `npm run typecheck` | 类型检查 |
| `npm run props` | 从类型和注释重新生成属性表，改了属性就要跑 |
| `npm run build` | 打包到 `dist/` |
| `npm run build:demo` | 文档站打包成静态网页，在 `dist-demo/` |
| `npm test` | 全部测试 |

### 目录

| 位置 | 内容 |
|---|---|
| `src/*.tsx` | 组件。通用 `general`、导航 `nav`、录入 `input`、展示 `display`、反馈 `feedback`、庄园 `game` `play` `wheel` `book`、动画 `motion`；`items`、`home` 等是单独的入口 |
| `src/core.tsx` | 底层：版本切换、贴图、图标、角色、场景 |
| `src/styles/` | 样式。`base.css` 是颜色、字号这些变量，`parts.*.css` 由脚本生成 |
| `src/assets/`、`src/parts.ts`、`src/*-data.ts` | 脚本生成的素材和名单，不要手改 |
| `playground/` | 文档站。`demos/` 一个组件一个文件，页面上展示的代码就是它；`catalog.ts` 是目录 |
| `tests/` | 测试 |
| `tools/` | 打包脚本，和从原始存档取素材的脚本 |
| `docs/` | 素材清单、改素材的办法、每张图的出处、年代考证 |

### 加一个组件

1. 在 `src/` 对应的文件里写组件，每个属性写一行 `/** 说明 */`。`nav` 和 `feedback` 里的还要在 `src/index.ts` 里写上导出名。
2. 样式写进 `src/styles/` 里同类的文件。
3. 新建 `playground/demos/组件代号.tsx`，一段演示一个函数，函数上面写 `/** 标题 */`。
4. 在 `playground/catalog.ts` 里登记。
5. 跑 `npm run props`，再跑 `npm test`。

### 几条规矩

- 三个游戏的素材分开用。这一版没有原件，就在 `catalog.ts` 的 `only` 里写明哪几版有，不拿别的游戏的图顶替。
- 类名以 `mk-` 开头；单独入口的类名不能和已有组件重复，否则一引入就会弄坏别人。
- 动画名必须以字母开头。以数字开头的，浏览器整条忽略，也不报错。
- 能点的东西至少 20×20 像素，并且要有名字；390 像素宽的屏幕上不能横向溢出。

加图、换图要从原始存档里取，见[改素材](docs/pipeline.md)。没有那些存档也能开发组件，成品图都在 `src/assets/` 里。

## 测试

需要 Python 3.12 以上，第一次先装好环境：

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r tests/requirements.txt
python3 -m playwright install chromium webkit
```

```bash
npm test
```

全套约五分钟。文档站没开会自己开一个，跑完关掉。只跑一部分，把名字写在后面：

```bash
npm test -- static
```

| 名字 | 查什么 |
|---|---|
| `static` | 类型、属性表、目录和演示是否一致，图和样式是否缺漏，文字对比度 |
| `pages` | 四版每一页：报错、缺图、没名字的按键、可点区域太小、横向溢出 |
| `keys` | 每个可操作的组件用键盘和鼠标走一遍 |
| `motion` | 动画真的在动，关掉动画后真的全停 |
| `package` | 打成安装包装进空项目，用 Vite 构建后在 Chromium 和 WebKit 里打开，再做服务端渲染 |
| `demo` | 文档站打包成静态网页后能不能用 |

`npm test -- --list` 列出全部 30 部分。提交之前至少跑 `static`，发版之前跑全套。

## 发新版

1. 改版本号：`npm version 1.1.0 --no-git-tag-version`，再把两份说明里的旧版本号换掉（`static` 会核对）。
2. 跑 `npm test`，全部通过再提交、推送。
3. 打包并发布：

   ```bash
   npm pack
   gh release create v1.1.0 clover-manor-ui-1.1.0.tgz --title v1.1.0 --notes "改了什么"
   ```

`package.json` 里的 `"private": true` 不要删，它能防止误发到公开的 npm。

## 出问题时

| 现象 | 原因 |
|---|---|
| 组件有字没有图 | 没引样式表，或者 `edition` 和引的那份样式表对不上 |
| 报错 `useToast 要在 ManorKit 里面使用` | 用到它的那个组件不在 `ManorKit` 里面 |
| 某个组件什么都不显示 | 这一版的游戏里没有这个东西。文档站上会写明哪几版有，代码里用 `useKit().has(部件名)` 查 |
| 打包报错 `failed to resolve`，说找不到 `clover-manor-ui` | 是用 git 地址装的，那样装不到打包好的文件；改装发布页的安装包 |
| 报错 `Invalid hook call` | 闪一下、页面自己刷新就好了的，是 Vite 在处理刚引进来的入口，不用管。一直报的，是项目里有两份 React，多半用了本机路径软链安装；换成安装包 |
| `npm run dev` 说端口被占 | `npx vite playground --config vite.config.ts --port 6001` |

实测过的环境：macOS，React 19，Vite 7 和 8，Chromium 和 WebKit（Safari 的内核）。React 18 做了兼容写法但没有实测；Firefox、Next.js、Windows 和 Linux 都没有试过。
