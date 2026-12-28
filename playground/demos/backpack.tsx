import { Backpack, type BackpackItem } from 'clover-manor-ui'
import { useThings, type Thing } from '../things'

const keys: Thing[] = ['apple', 'pumpkin', 'can', 'candy', 'camera', 'kite', 'spellbook', 'bell', 'goldfish', 'guitar', 'cookie', 'tomato', 'umbrella', 'sword', 'present', 'orange', 'wand']

/** 背包 */
export function Basic() {
  const thing = useThings()
  const items: BackpackItem[] = keys.map((key, i) => ({ key, ...thing(key), count: (i * 7) % 5 ? undefined : i + 2, quality: ([0, 1, 0, 2, 0, 0, 3, 1, 4] as const)[i % 9], isNew: i === 3 }))
  return <Backpack items={items} columns={5} rows={3} size={64} defaultValue="pumpkin" />
}
