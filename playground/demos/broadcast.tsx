import { useState } from 'react'
import { Broadcast, Button, Space } from 'clover-manor-ui'

/** 轮流播几条 */
export function Basic() {
  return <Broadcast messages={['神秘湖码头的钓鱼大赛开始了', '摩尔拍卖行今天有黄金葵花', '七点在城堡大厅集合']} />
}

/** 带前往键 */
export function Go() {
  const [went, setWent] = useState(0)
  return <><Broadcast messages="骑士训练营开始招人，前五名送徽章" mode="stay" onGo={() => setWent(went + 1)} /><p role="status">点了 {went} 次</p></>
}

/** 滚一遍就收起 */
export function Once() {
  const [on, setOn] = useState(true)
  return (
    <Space vertical>
      <div style={{ height: 40 }}>{on && <Broadcast messages="今晚八点停服维护，大约半小时" mode="scroll" speed={120} rounds={1} onEnd={() => setOn(false)} />}</div>
      <Space><Button size="sm" disabled={on} onClick={() => setOn(true)}>再播一遍</Button></Space>
    </Space>
  )
}
