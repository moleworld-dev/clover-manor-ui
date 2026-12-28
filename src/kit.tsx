import { forwardRef, type HTMLAttributes } from 'react'
import { cx, KitContext, useKitInfo, type Edition } from './core'
import { Host } from './feedback'

export interface ManorKitProps extends HTMLAttributes<HTMLDivElement> {
  /** 用哪一版外观 @default 'boxy' */
  edition?: Edition
  /** 铺上这一版的页面底色 @default false */
  ground?: boolean
  /** 播放原版动画；关掉后全部停在静止画面。系统开了「减弱动态效果」时自动关 @default true */
  motion?: boolean
}
/** 组件库根节点：决定里面用哪一版外观，并提供提示和确认框。 */
export const ManorKit = forwardRef<HTMLDivElement, ManorKitProps>(function ManorKit({ edition = 'boxy', ground = false, motion = true, className, children, ...rest }, ref) {
  return (
    <KitContext.Provider value={useKitInfo(edition, motion)}>
      <div ref={ref} className={cx('mk-root', className)} data-kit={edition} data-ground={ground || undefined} {...rest}><Host>{children}</Host></div>
    </KitContext.Provider>
  )
})
