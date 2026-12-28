import { Title } from 'clover-manor-ui'
import { version } from '../../package.json'
import { Code } from '../code'
import { PropTable } from './component'

const blocks: [string, string][] = [
  ['安装', `# 私有包：在你的项目根目录里，从 GitHub 发布页下载安装包，再装它
gh release download v${version} -R Shad0w23333/clover-manor-ui -p "*.tgz"
npm install ./clover-manor-ui-${version}.tgz`],
  ['引入', `import { ManorKit, Button, useToast } from 'clover-manor-ui'
import 'clover-manor-ui/style.css'

function Water() {
  const toast = useToast()
  return <Button onClick={() => toast('浇好水了')}>浇水</Button>
}

export default function App() {
  return (
    <ManorKit edition="boxy" ground style={{ minHeight: '100dvh' }}>
      <Water />
    </ManorKit>
  )
}`],
  ['换一版外观', `// 'boxy' 方正版，'round' 圆润版，'mobile' 手游版，'hero' 摩尔勇士版。可以随时切换，也可以在一页里混用。
<ManorKit edition="round">…</ManorKit>
<ManorKit edition="hero">…</ManorKit>`],
  ['只打包一版', `// 四选一，体积更小
import 'clover-manor-ui/boxy.css'
import 'clover-manor-ui/round.css'
import 'clover-manor-ui/mobile.css'
import 'clover-manor-ui/hero.css'

// vite.config.ts：别把小图塞进样式表，样式能小一半
export default defineConfig({ plugins: [react()], build: { assetsInlineLimit: 0 } })`],
  ['标题字体', `// 可选：华康海报体，不引入时用系统圆体
import 'clover-manor-ui/font.css'`],
  ['改颜色和尺寸', `.my-manor {
  --mk-ink: #4a1d00;
  --mk-h-md: 48px;
  --mk-display: 'My Font', sans-serif;
}

<ManorKit className="my-manor">…</ManorKit>`],
  ['单独用一张原件', `import { Art, Icon, Npc, Scene } from 'clover-manor-ui'

<Icon name="gift" size={32} label="礼物" />
<Npc name="meme" mood="happy" size={180} />
<Art part="medal-gold" size={96} />
<Scene name="theater" height={320} />`],
  ['图鉴', `// 物品、摩灵骑宠天使、作物和牧场动物、家具和小屋、摩尔时报、勇士的精灵，各走一个入口，不引入就不会打包
import { findItems, Item } from 'clover-manor-ui/items'
import 'clover-manor-ui/items.css'
import { Angel, Creature, findCreatures } from 'clover-manor-ui/creatures'
import 'clover-manor-ui/creatures.css'
import { Crop, Livestock } from 'clover-manor-ui/farm'
import 'clover-manor-ui/farm.css'
import { Dish, Furniture, Room, Shoal } from 'clover-manor-ui/home'
import 'clover-manor-ui/home.css'
import { NewsCover, Newspaper } from 'clover-manor-ui/news'
import 'clover-manor-ui/news.css'
import { findSpirits, Spirit } from 'clover-manor-ui/hero'

<Item id={190022} size={64} />
<Creature id={1720019} size={200} />
<Angel id={1353224} bud />
<Crop id={1230004} stage="bloom" dry />
<Livestock id={1270012} walk dir="left" />
<Room id={160539} items={[{ key: 'bed', id: 160525, x: 235, y: 372 }]} />
<Room id={1633044}><Shoal fish={[{ key: 'a', id: 1623000 }]} /></Room>
<Dish id={1340030} stage="cook" />
<Newspaper look="vine" pages={[{ title: '头版', content: '…' }]} />
<NewsCover no={250} />
<Spirit id="1" size={120} />  // 精灵图只在勇士版的样式表里`],
  ['声音', `import { UiSounds, playSound } from 'clover-manor-ui/sounds'
import 'clover-manor-ui/sounds.css'
import lake from 'clover-manor-ui/assets/music/page/BGM_005.mp3'

<ManorKit>
  <UiSounds />
  <MusicPlayer tracks={[{ src: lake, title: '神秘湖' }]} />
</ManorKit>

playSound('success')`],
]
export function Start() {
  return (
    <article className="page">
      <header className="head"><Title level={1} size="lg">快速上手</Title></header>
      {blocks.map(([t, c]) => <section key={t}><h2>{t}</h2><Code label={t}>{c}</Code></section>)}
      <section><h2>根节点属性</h2><PropTable type="ManorKitProps" /></section>
    </article>
  )
}
