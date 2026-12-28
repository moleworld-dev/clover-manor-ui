import { Art, Descriptions, Rate, Space, useKit } from 'clover-manor-ui'

/** 属性 */
export function Basic() {
  const { edition } = useKit()
  return (
    <Descriptions title="飘摇水母" icon={edition === 'mobile' ? undefined : <Art part="orb-water" size={34} label="水属性" />} items={[
      { label: '等级', value: 24 }, { label: '战斗力', value: 1860 }, { label: '生命', value: 620 }, { label: '攻击', value: 418 },
      { label: '星级', value: <Rate value={3} size={22} readOnly />, wide: true }, { label: '主动技能', value: '把一排珠子变成水珠', wide: true },
    ]} />
  )
}

/** 一列 */
export function Single() {
  return <Space><Descriptions title="订单" columns={1} style={{ width: 320 }} items={[{ label: '编号', value: 'M2024-0815' }, { label: '收件人', value: '菩提大伯' }, { label: '地址', value: '阳光牧场 3 号草舍' }]} /></Space>
}
