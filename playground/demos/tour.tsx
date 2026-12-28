import { useRef, useState } from 'react'
import { Button, IconButton, Space, Tour } from 'clover-manor-ui'

/** 新手引导 */
export function Basic() {
  const bag = useRef<HTMLSpanElement>(null)
  const shop = useRef<HTMLSpanElement>(null)
  const [open, setOpen] = useState(false)
  return (
    <Space gap={24}>
      <span ref={bag}><IconButton label="背包" icon="bag" /></span>
      <span ref={shop}><IconButton label="商店" icon="shop" /></span>
      <Button onClick={() => setOpen(true)}>开始引导</Button>
      <Tour open={open} onClose={() => setOpen(false)} steps={[
        { title: '欢迎来到庄园', body: '跟我认认路吧。' },
        { target: bag, title: '背包', body: '收获的东西都在这里。' },
        { target: shop, title: '商店', body: '用摩尔豆换种子。' },
      ]} />
    </Space>
  )
}
