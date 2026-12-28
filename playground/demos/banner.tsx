import { artLabel, Banner, Carousel, partList, useKit, type BannerName } from 'clover-manor-ui'

/** 放进走马灯 */
export function Slides() {
  const { edition } = useKit()
  const names: BannerName[] = edition === 'mobile' ? ['firefly', 'summer-elf', 'starfall', 'frost'] : ['manor', 'song', 'summer', 'cup']
  return <Carousel label="活动">{names.map((n) => <Banner key={n} name={n} ratio={edition === 'mobile' ? 2.58 : 1.9} />)}</Carousel>
}

/** 全部横幅 */
export function All() {
  const { edition } = useKit()
  const names = partList(edition, 'banner-').map((n) => n.slice(7)) as BannerName[]
  return <ul className="wall banners">{names.map((n) => <li key={n}><Banner name={n} /><b>{artLabel(edition, `banner-${n}`)}</b><code>{n}</code></li>)}</ul>
}
