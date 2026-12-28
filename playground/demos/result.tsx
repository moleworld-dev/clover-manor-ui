import { Button, Result } from 'clover-manor-ui'

/** 成功 */
export function Success() {
  return <Result title="领取成功" desc="奖励已放进背包"><Button>去看看</Button><Button tone="cream">继续逛</Button></Result>
}

/** 失败 */
export function Fail() {
  return <Result mood="danger" title="背包已满" desc="腾出一格再来领"><Button>整理背包</Button></Result>
}

/** 会动的 @page */
export function Moving() {
  return <Result clip="doctor-cheer" title="毕业啦" desc="拉姆学会了三门课"><Button>领证书</Button></Result>
}

/** 会动的 @hero */
export function MovingHero() {
  return <Result clip="smith" title="打造完成" desc="得到一把铁剑"><Button>去看看</Button></Result>
}
