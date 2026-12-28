import { useState } from 'react'
import { Button, LevelUp } from 'clover-manor-ui'

/** 升级弹窗 */
export function Basic() {
  const [open, setOpen] = useState(false)
  return (
    <>
      <Button onClick={() => setOpen(true)}>升到 5 级</Button>
      <LevelUp open={open} level={5} text="摩尔成长提升" onClose={() => setOpen(false)} />
    </>
  )
}
