import { Board, boardKinds, Space, useKit, type BoardKind } from 'clover-manor-ui'

const says: Record<BoardKind, string> = {
  wood: '集市今天营业', black: '今日菜单：南瓜汤', paper: '周六湖边见，记得带鱼竿', scroll: '拉姆在菜地里发现了一张藏宝图', gold: '最佳园丁', cloud: '想去云上看看',
  note: '我去湖边啦，晚饭前回来', order: '牛奶两瓶，南瓜一个', stone: '斗技场正式开启', tablet: '阳光，快乐，永远', kingdom: '本周王国活动', signpost: '往前走就是湖边', flag: '召集老朋友', shield: '守护森林', news: '三号桥修好了',
}
/** 全部材质 */
export function Kinds() {
  const kinds = boardKinds(useKit().edition)
  return <Space gap={24} align="center">{kinds.map((k) => <Board key={k} kind={k}>{says[k]}</Board>)}</Space>
}
