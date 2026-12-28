import { Grade, Space } from 'clover-manor-ui'

/** 四档 */
export function Basic() {
  return <Space gap={20}><Grade value="S" size={96} /><Grade value="A" size={80} /><Grade value="B" size={80} /><Grade value="C" size={80} /></Space>
}
