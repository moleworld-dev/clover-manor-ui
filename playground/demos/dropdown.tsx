import { useState } from 'react'
import { Dropdown, IconButton, Space } from 'clover-manor-ui'

/** 下拉菜单 */
export function Basic() {
  const [last, setLast] = useState('')
  return (
    <Space gap={18}>
      <Dropdown onSelect={setLast} items={[
        { key: '使用', label: '使用', icon: 'star' },
        { key: '赠送', label: '送给好友', icon: 'gift' },
        { key: '出售', label: '出售', icon: 'purse', disabled: true },
        'line',
        { key: '丢弃', label: '丢弃', icon: 'trash', danger: true },
      ]}>物品操作</Dropdown>
      <Dropdown align="end" onSelect={setLast} items={[{ key: '改名', label: '改名', icon: 'pencil' }, { key: '回家园', label: '回家园', icon: 'home', extra: 'H' }]}>
        <IconButton label="更多" icon="book" />
      </Dropdown>
      {last && <span>选了：{last}</span>}
    </Space>
  )
}
