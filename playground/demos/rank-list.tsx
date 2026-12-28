import { RankList, type RankItem } from 'clover-manor-ui'

const items: RankItem[] = [
  { key: 'a', name: '瑞琪', score: '9,860', avatar: { npc: 'ruiqi' } },
  { key: 'b', name: '么么公主', score: '8,420', avatar: { npc: 'meme' } },
  { key: 'c', name: '凯文', score: '7,315', avatar: { npc: 'kaiwen' } },
  { key: 'd', name: '青团', score: '6,908', me: true },
]

/** 排行榜 */
export function Basic() {
  return <RankList items={items} />
}

/** 带榜名 */
export function Titled() {
  return <RankList title="钓鱼大赛排行榜" items={items} />
}
