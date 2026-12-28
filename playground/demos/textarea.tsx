import { Textarea } from 'clover-manor-ui'

/** 自动长高 */
export function Grow() {
  return <Textarea aria-label="签名" defaultValue="欢迎来我的庄园做客！" maxLength={60} showCount />
}
