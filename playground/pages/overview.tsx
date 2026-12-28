import { memo, useEffect, useRef, useState } from 'react'
import { editions, ManorKit, Title, type Edition } from 'clover-manor-ui'
import { fits, groups, type Entry } from '../catalog'
import { demosOf } from '../demos'

/** 滚到附近才真正渲染，四版几百格也不卡。 */
const Cell = memo(function Cell({ entry, edition }: { entry: Entry; edition: Edition }) {
  const box = useRef<HTMLDivElement>(null)
  const [on, setOn] = useState(() => new URLSearchParams(location.search).has('all'))
  useEffect(() => {
    if (on || !box.current) return
    const io = new IntersectionObserver((e) => { if (e.some((x) => x.isIntersecting)) setOn(true) }, { rootMargin: '600px' })
    io.observe(box.current)
    return () => io.disconnect()
  }, [on])
  const demo = demosOf(entry.id)[0]
  return <ManorKit ref={box} edition={edition} ground className="cell3" data-edition={edition}>{!fits(entry, edition) ? <p className="none">没有原件</p> : on && demo ? <demo.View /> : null}</ManorKit>
})

export function Overview() {
  return (
    <article className="page wide-page">
      <header className="head"><Title level={1} size="lg">四版对照</Title></header>
      {groups.map((g) => (
        <section key={g.title}>
          <h2>{g.title}</h2>
          <div className="grid3">
            <div className="names" aria-hidden="true">{editions.map((e) => <b key={e.id}>{e.name}</b>)}</div>
            {g.items.map((x) => (
              <div key={x.id} className="row3" id={`o-${x.id}`}>
                <h3><a href={`#/${x.id}`}>{x.zh}</a></h3>
                {editions.map((e) => <Cell key={e.id} entry={x} edition={e.id} />)}
              </div>
            ))}
          </div>
        </section>
      ))}
    </article>
  )
}
