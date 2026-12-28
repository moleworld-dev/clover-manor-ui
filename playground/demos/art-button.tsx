import { ArtButton, letterings, Space, useKit, type Lettering } from 'clover-manor-ui'

/** 这一版的全部图字 */
export function All() {
  const { edition } = useKit()
  return (
    <Space gap={16}>
      {letterings(edition).map((kind) => <ArtButton key={kind} kind={kind} />)}
    </Space>
  )
}

/** 尺寸与禁用 */
export function Sizes() {
  const kind: Lettering = 'ok'
  return (
    <Space gap={16}>
      <ArtButton kind={kind} size="sm" />
      <ArtButton kind={kind} />
      <ArtButton kind={kind} size="lg" />
      <ArtButton kind={kind} disabled />
    </Space>
  )
}
