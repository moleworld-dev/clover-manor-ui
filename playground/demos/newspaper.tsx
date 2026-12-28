import { useMemo, useState } from 'react'
import { Icon, Pagination, Scene, Select, Space, useToast } from 'clover-manor-ui'
import { NewsCover, newsIssues, newsLooks, Newspaper, type NewsLook, type NewsPage } from 'clover-manor-ui/news'
import 'clover-manor-ui/news.css'

const pages: NewsPage[] = [
  { title: '头版', icon: 'star', content: <><h3>餐厅街今天开张</h3><Scene name="banquet-hall" height={190} focus="50% 22%" /><p>一条大街上新开了六家餐厅。每家门口都挂着招牌，锅里冒着热气，排队的摩尔从街头站到了街尾。</p><p>厨师说，火候最要紧：早一分钟没熟，晚一会儿就糊了。</p></> },
  { title: '活动', icon: 'gift', content: <><h3>周末去海底看鱼</h3><p>菠萝鱼和番茄茄都长大了。带上鱼食，它们会自己游过来。</p><p>潜水艇从码头出发，每半小时一班。</p></> },
  { title: '种植', icon: 'farm', content: <><h3>地里该浇水了</h3><p>这几天太阳大，缺水的作物叶子会打卷。早晚各浇一次，长得最快。</p></> },
  { title: '信箱', icon: 'mail', content: <><h3>读者来信</h3><p>「我家的小鸡今天会走路了，可是它总往水井边跑，怎么办？」</p><p>编辑：在井边围一圈栅栏就好。</p></> },
  { title: '招工', icon: 'cow', content: <><h3>农场找帮手</h3><p>会喂牛、会修篱笆、起得早。报酬是一篮新鲜鸡蛋。</p></> },
  { title: '天气', icon: 'sun', content: <><h3>明天晴</h3><p>雪山顶上有雾，滑雪请等到中午以后。</p></> },
]

/** 换一种版面看看 */
export function Looks() {
  const [look, setLook] = useState<NewsLook>('clip')
  return (
    <Space vertical align="center" gap={18} style={{ width: '100%' }}>
      <Select aria-label="版面" value={look} onChange={setLook} options={newsLooks.map((x) => ({ value: x.look, label: x.name }))} style={{ width: 200 }} />
      <Newspaper key={look} look={look} pages={pages} date="12月28日　第 338 期" extra={<><Icon name="mail" size={28} /><Icon name="star" size={28} /></>} width={look === 'sheet' ? 430 : 780} onClose={() => {}} />
    </Space>
  )
}

/** 各期头版，点一下复制 */
export function Covers() {
  const toast = useToast()
  const [year, setYear] = useState('all')
  const [page, setPage] = useState(1)
  const all = newsIssues()
  const years = [...new Set(all.flatMap((x) => x.date?.slice(0, 4) ?? []))]
  const list = useMemo(() => all.filter((x) => year === 'all' || (year === 'old' ? !x.date : x.date?.startsWith(year))), [all, year])
  return (
    <div className="library">
      <Select aria-label="哪一年" value={year} onChange={(v) => { setYear(v); setPage(1) }} options={[{ value: 'all', label: '全部' }, { value: 'old', label: '没印日期' }, ...years.map((y) => ({ value: y, label: `${y} 年` }))]} style={{ width: 160 }} />
      <output aria-live="polite">{list.length} 期</output>
      <ul className="wall banners">
        {list.slice((page - 1) * 12, page * 12).map((x) => (
          <li key={x.no}><button type="button" className="pick" onClick={() => navigator.clipboard.writeText(`<NewsCover no={${x.no}} />`).then(() => toast(`已复制 <NewsCover no={${x.no}} />`), () => toast({ body: '浏览器不让复制', mood: 'danger' }))}><NewsCover no={x.no} width={x.ratio < 1 ? 170 : 290} label="" /><b>第 {x.no} 期</b>{x.date && <small>{x.date}</small>}</button></li>
        ))}
      </ul>
      {list.length > 12 && <Pagination pages={Math.ceil(list.length / 12)} page={page} onChange={setPage} />}
    </div>
  )
}
