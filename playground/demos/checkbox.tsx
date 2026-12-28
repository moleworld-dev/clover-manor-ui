import { useState } from 'react'
import { Checkbox, CheckboxGroup, Space } from 'clover-manor-ui'

/** 单个 */
export function Single() {
  const [on, setOn] = useState(true)
  return (
    <Space gap={22}>
      <Checkbox checked={on} onChange={setOn}>浇水提醒</Checkbox>
      <Checkbox>自动收获</Checkbox>
      <Checkbox defaultChecked disabled>已锁定</Checkbox>
    </Space>
  )
}

/** 一组与全选 */
export function Group() {
  return <CheckboxGroup selectAll aria-label="今日任务" defaultValue={['浇水', '施肥']} options={['浇水', '施肥', '除虫', '收获']} />
}
