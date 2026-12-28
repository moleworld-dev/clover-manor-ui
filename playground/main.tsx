import { StrictMode, useEffect, useMemo, useRef, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { Button, Drawer, editions, IconButton, ManorKit, Menu, Search, Tabs, type Edition, type MenuGroup } from 'clover-manor-ui'
import '../src/styles/index.css'
import './site.css'
import { entries, fits, groups } from './catalog'
import { addLocalFont } from './local-font'
import { Assets } from './pages/assets'
import { ComponentPage } from './pages/component'
import { Home } from './pages/home'
import { Overview } from './pages/overview'
import { Start } from './pages/start'
import { Tokens } from './pages/tokens'
import { EditionContext, useRoute } from './site'

const guides = [
  { key: '', label: '首页', icon: 'home' as const },
  { key: 'start', label: '快速上手', icon: 'book' as const },
  { key: 'tokens', label: '设计规范', icon: 'pencil' as const },
  { key: 'assets', label: '素材库', icon: 'bag' as const },
  { key: 'overview', label: '四版对照', icon: 'map' as const },
]
const saved = () => new URLSearchParams(location.search).get('edition') ?? localStorage.getItem('manor-edition')

function App() {
  const [edition, setEdition] = useState<Edition>(() => (editions.find((e) => e.id === saved())?.id ?? 'boxy'))
  const route = useRoute()
  const [q, setQ] = useState('')
  const [nav, setNav] = useState(false)
  const main = useRef<HTMLElement>(null)
  const first = useRef(true)
  useEffect(() => { localStorage.setItem('manor-edition', edition) }, [edition])
  const entry = entries.find((x) => x.id === route)
  const title = entry ? `${entry.zh} ${entry.name}` : guides.find((g) => g.key === route)?.label
  useEffect(() => {
    document.title = title && route ? `${title} · 摩尔庄园组件库` : '摩尔庄园组件库'
    setNav(false)
    if (first.current) first.current = false
    else main.current?.focus({ preventScroll: true })
  }, [route, title])
  const items = useMemo(() => {
    const hit = (s: string) => s.toLowerCase().includes(q.trim().toLowerCase())
    const list: MenuGroup[] = [{ title: '指南', items: guides.filter((g) => hit(g.label)).map((g) => ({ ...g, href: `#/${g.key}` })) }]
    for (const g of groups) list.push({ title: g.title, items: g.items.filter((x) => fits(x, edition) && (hit(x.zh) || hit(x.name))).map((x) => ({ key: x.id, label: x.zh, extra: x.name, href: `#/${x.id}` })) })
    return list.filter((g) => g.items.length)
  }, [q, edition])
  const side = (
    <>
      <Search value={q} onChange={setQ} placeholder="搜索组件" size="sm" />
      {items.length ? <Menu label="目录" items={items} value={route} /> : <p className="none">没有找到「{q}」</p>}
    </>
  )
  return (
    <EditionContext.Provider value={useMemo(() => ({ edition, setEdition }), [edition])}>
      <ManorKit edition={edition} ground className="site">
        <a className="skip" href="#main" onClick={(e) => { e.preventDefault(); main.current?.focus() }}>跳到正文</a>
        <header className="top">
          <span className="burger"><IconButton label="目录" icon="book" size="sm" onClick={() => setNav(true)} /></span>
          <a className="logo" href="#/"><img src="items/star.png" alt="" width="40" height="40" /><b>摩尔庄园组件库</b></a>
          <Tabs className="switcher" variant="pill" size="sm" label="外观版本" items={editions.map((e) => ({ key: e.id, label: e.name }))} value={edition} onChange={(k) => setEdition(k as Edition)} />
        </header>
        <aside className="side">{side}</aside>
        <main id="main" ref={main} tabIndex={-1} key={edition}>
          {entry ? <ComponentPage key={entry.id} entry={entry} />
            : route === '' ? <Home /> : route === 'start' ? <Start /> : route === 'tokens' ? <Tokens /> : route === 'assets' ? <Assets /> : route === 'overview' ? <Overview />
              : <div className="lost"><p>没有这一页</p><Button href="#/">回首页</Button></div>}
        </main>
        <Drawer side="left" size="sm" open={nav} onClose={() => setNav(false)} title="目录">{side}</Drawer>
      </ManorKit>
    </EditionContext.Provider>
  )
}

addLocalFont()
createRoot(document.getElementById('app')!).render(<StrictMode><App /></StrictMode>)
