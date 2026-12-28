import { Collapse } from 'clover-manor-ui'

/** 折叠面板 */
export function Basic() {
  return (
    <Collapse defaultValue={['seed']} items={[
      { key: 'seed', title: '种子怎么来', icon: 'farm', children: <p>在集市用摩尔豆换，或者收获时有机会掉落。</p> },
      { key: 'water', title: '忘记浇水会怎样', icon: 'clock', children: <p>作物会停止生长，不会枯死。</p> },
      { key: 'lamu', title: '拉姆学院', disabled: true, children: null },
    ]} />
  )
}

/** 只展开一个 */
export function Accordion() {
  return <Collapse accordion defaultValue={['a']} items={[{ key: 'a', title: '第一章', children: <p>初到庄园</p> }, { key: 'b', title: '第二章', children: <p>黑森林的秘密</p> }]} />
}
