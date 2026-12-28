import { Medal, medals, Space, useKit } from 'clover-manor-ui'

/** 全部勋章 */
export function All() {
  const { edition } = useKit()
  return <Space gap={18} align="end">{medals(edition).map((k, i) => <Medal key={k} kind={k} owned={i % 4 !== 3} />)}</Space>
}
