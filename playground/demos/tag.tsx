import { useState } from 'react'
import { Space, Tag } from 'clover-manor-ui'

/** 颜色与关闭 */
export function Colors() {
  const [tags, setTags] = useState(['种菜', '钓鱼', '做饭'])
  return (
    <Space vertical align="start" gap={16}>
      <Space><Tag>附近</Tag><Tag color="green">本服</Tag><Tag color="blue">私聊</Tag><Tag color="pink">综合</Tag><Tag color="violet">派对</Tag><Tag color="orange">小镇</Tag></Space>
      <Space>{tags.map((t) => <Tag key={t} color="green" onClose={() => setTags(tags.filter((x) => x !== t))}>{t}</Tag>)}</Space>
    </Space>
  )
}
