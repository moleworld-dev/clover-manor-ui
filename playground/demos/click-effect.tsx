import { useRef } from 'react'
import { Card, ClickEffect } from 'clover-manor-ui'

/** 在这块区域里点一点 */
export function Area() {
  const box = useRef<HTMLDivElement>(null)
  return <div ref={box}><Card style={{ height: 220 }} /><ClickEffect within={box} /></div>
}
