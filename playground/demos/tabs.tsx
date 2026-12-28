import { useState } from 'react'
import { Tabs } from 'clover-manor-ui'

/** 带内容 */
export function WithPanel() {
  return (
    <Tabs label="背包分类" items={[
      { key: 'wear', label: '装扮', icon: 'crown', children: '红宝石徽章、草莓书包、向日葵头花' },
      { key: 'tool', label: '道具', icon: 'bag', badge: 5, children: '金色小水壶、望远镜、捕鱼叉' },
      { key: 'gift', label: '礼物', icon: 'gift', badge: true, children: '圣诞节的礼物、如意信封' },
      { key: 'lock', label: '未开放', disabled: true, children: null },
    ]} />
  )
}

/** 书签与胶囊 */
export function Variants() {
  const [v, setV] = useState('本服')
  const items = ['本服', '附近', '私聊']
  return (
    <div className="stack">
      <Tabs variant="book" label="频道" items={items} value={v} onChange={setV} />
      <Tabs variant="pill" label="频道" items={items} value={v} onChange={setV} />
    </div>
  )
}
