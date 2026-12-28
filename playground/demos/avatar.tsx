import { Avatar, AvatarGroup, Space } from 'clover-manor-ui'
import { useThings } from '../things'

/** 尺寸与状态 */
export function Sizes() {
  const thing = useThings()
  return (
    <Space gap={18}>
      <Avatar size={36} />
      <Avatar npc="puti" status="online" />
      <Avatar size={72} npc="meme" status="busy" />
      <Avatar size={72} name="照片" src={thing('camera').image} status="offline" />
    </Space>
  )
}

/** 边框与头像组 */
export function Frames() {
  return (
    <Space gap={26}>
      <Avatar size={96} frame="lamu" npc="huashen" />
      <Avatar size={96} frame="vine" npc="aimi" />
      <AvatarGroup max={4}><Avatar npc="aier" /><Avatar npc="meme" /><Avatar npc="ruiqi" /><Avatar npc="kaiwen" /><Avatar npc="tangmi" /><Avatar npc="youyou" /></AvatarGroup>
    </Space>
  )
}
