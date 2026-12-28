import { Picture, Space } from 'clover-manor-ui'
import { useThings } from '../things'

/** 正常与加载失败 */
export function Basic() {
  const basket = useThings()('basket')
  return (
    <Space gap={18}>
      <Picture src={basket.image} alt={basket.name} width={160} height={160} />
      <Picture src="items/not-here.png" alt="湖边的合影" ratio="1" style={{ width: 160 }} />
    </Space>
  )
}
