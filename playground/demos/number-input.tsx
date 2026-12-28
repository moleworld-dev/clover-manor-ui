import { NumberInput, Space } from 'clover-manor-ui'

/** 范围与步长 */
export function Range() {
  return (
    <Space gap={24}>
      <NumberInput aria-label="数量" defaultValue={3} min={1} max={12} />
      <NumberInput aria-label="价格" defaultValue={2.5} min={0} step={0.5} />
      <NumberInput aria-label="禁用" defaultValue={1} disabled />
    </Space>
  )
}
