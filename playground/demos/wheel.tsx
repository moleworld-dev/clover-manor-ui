import { useToast, Wheel } from 'clover-manor-ui'
import { useThings } from '../things'

/** 转盘抽奖 */
export function Basic() {
  const toast = useToast()
  const thing = useThings()
  const prizes = (['bean', 'seed', 'lollipop', 'ruby'] as const).map(thing)
  return <Wheel title="丰收大转盘" size={300} prizes={prizes} onSpin={() => Math.floor(Math.random() * prizes.length)} onStop={(i) => toast({ body: `抽中${prizes[i].name}`, mood: 'success' })} />
}
