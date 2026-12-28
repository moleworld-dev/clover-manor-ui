import { Divider } from 'clover-manor-ui'

/** 分割线 */
export function Basic() {
  return (
    <div>
      <p>清晨去菜地浇水。</p>
      <Divider />
      <p>傍晚去集市卖菜。</p>
      <Divider>以上是今天</Divider>
      <p>明天去湖边钓鱼。</p>
    </div>
  )
}
