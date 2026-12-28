import { Signal, Space } from 'clover-manor-ui'

/** 信号强度 */
export function All() {
  return <Space gap={24}>{[0, 25, 60, 100].map((n) => <Signal key={n} value={n} />)}</Space>
}
