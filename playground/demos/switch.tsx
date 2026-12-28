import { Space, Switch } from 'clover-manor-ui'

/** 开关 */
export function Basic() {
  return (
    <Space gap={26}>
      <Switch defaultChecked>背景音乐</Switch>
      <Switch>好友申请</Switch>
      <Switch disabled>夜间模式</Switch>
    </Space>
  )
}
