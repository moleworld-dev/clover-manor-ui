import { Button, Empty } from 'clover-manor-ui'

/** 空状态 */
export function Basic() {
  return <Empty title="仓库是空的"><Button size="sm">去种点什么</Button></Empty>
}

/** 会动的 @page */
export function Moving() {
  return <Empty clip="cat-yarn" size="lg" title="今天没有新消息" />
}

/** 会动的 @hero */
export function MovingHero() {
  return <Empty clip="potato-nap" size="lg" title="没有正在做的任务" />
}
