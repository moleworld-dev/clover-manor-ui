import { rows } from './music-data'

/** 一首原声。 */
export interface MusicInfo {
  /** 文件位置，接在 clover-manor-ui/assets/music/ 后面，比如 page/BGM_005.mp3 */
  file: string
  /** 曲名：页游和勇士按地图叫，手游取自官方声音表 */
  title: string
  /** 还用在哪些地图 */
  note: string
  /** 出自哪个游戏 */
  edition: 'page' | 'mobile' | 'hero'
  /** 音乐，或者环境音 */
  group: string
  /** 时长，秒 */
  seconds: number
  /** 建议的播放倍率，照它放各首响度差不多 */
  gain: number
}
const all: readonly MusicInfo[] = rows.map(([edition, file, title, note, group, seconds, gain]) => ({ file: `${edition}/${file}`, title, note, edition, group, seconds, gain }))
/** 按名字或地图找原声；不给关键字就列出全部。 */
export function findMusic(keyword = '', { edition, group }: { edition?: 'page' | 'mobile' | 'hero'; group?: '音乐' | '环境音' } = {}): MusicInfo[] {
  const key = keyword.trim().toLowerCase()
  return all.filter((x) => (!edition || x.edition === edition) && (!group || x.group === group) && (!key || `${x.title}${x.note}${x.file}`.toLowerCase().includes(key)))
}
