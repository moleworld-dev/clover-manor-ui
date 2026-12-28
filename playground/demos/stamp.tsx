import { useState } from 'react'
import { Button, Card, Space, Stamp } from 'clover-manor-ui'

/** 盖章 */
export function Kinds() {
  const [done, setDone] = useState(true)
  return (
    <Space vertical>
      <Stamp show={done}><Card title="浇水 3 次">奖励：摩尔豆 × 50</Card></Stamp>
      <Stamp kind="sold"><Card title="南瓜伞">200 摩尔豆</Card></Stamp>
      <Stamp kind="claimed"><Card title="新手礼包">胡萝卜种子 × 5</Card></Stamp>
      <Stamp kind="owned"><Card title="小红帽">装扮</Card></Stamp>
      <Space><Button size="sm" tone="cream" onClick={() => setDone(!done)}>{done ? '撤掉印章' : '完成任务'}</Button></Space>
    </Space>
  )
}

/** 学技能的四种斜签 @hero */
export function Skills() {
  return (
    <Space vertical>
      <Stamp kind="learned" size={90}><Card title="连射">弓箭手</Card></Stamp>
      <Stamp kind="low-level" size={100}><Card title="多重箭">20 级</Card></Stamp>
      <Stamp kind="wrong-job" size={100}><Card title="陨石术">魔法师</Card></Stamp>
      <Stamp kind="cannot" size={100}><Card title="狂击">宠物技能</Card></Stamp>
    </Space>
  )
}
