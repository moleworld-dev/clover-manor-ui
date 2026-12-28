import { useState } from 'react'
import { Input, Space } from 'clover-manor-ui'

/** 图标、清空与字数 */
export function Extras() {
  const [v, setV] = useState('青团')
  return (
    <Space vertical>
      <Input aria-label="昵称" value={v} onChange={setV} clearable maxLength={8} showCount />
      <Input aria-label="信箱" prefix="mail" placeholder="收件人" />
      <Input aria-label="出价" defaultValue="200" suffix="摩尔豆" inputMode="numeric" />
    </Space>
  )
}

/** 尺寸与状态 */
export function States() {
  return (
    <Space vertical>
      <Input aria-label="小号" size="sm" placeholder="小号" />
      <Input aria-label="大号" size="lg" placeholder="大号" />
      <Input aria-label="报错" invalid defaultValue="重复的名字" />
      <Input aria-label="禁用" disabled defaultValue="不能改" />
    </Space>
  )
}
