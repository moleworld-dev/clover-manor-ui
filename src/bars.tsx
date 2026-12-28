import { Fragment, type CSSProperties } from 'react'
import { Art, Skin, type Hue } from './core'

/** 原版会动的进度条，各有各的画法。位置写在 content.css 里，用的都是原件坐标。 */
export type BarLook = 'snow' | 'beads' | 'cells' | 'stone' | 'forge' | 'brew'

/** 雪地上七棵小芽的位置（占条宽的几成），以及拉姆走到哪儿时冒出来。 */
const SPROUTS = [[0.031, 0], [0.153, 0.04], [0.29, 0.2], [0.44, 0.37], [0.592, 0.55], [0.759, 0.74], [0.897, 0.9]] as const
/** 能量格只有四种颜色的原件。 */
const CELL: Record<Hue, string> = { main: 'orange', orange: 'orange', pink: 'red', green: 'green', blue: 'blue', violet: 'blue' }
const CELLS = 20
/** 珠子之间的连接处在条宽的几成。第一颗小，所以不是平均分的。 */
const BEADS = [0, 0.13, 0.341, 0.567, 0.793, 1]

/** 把「走了几成」换成这一条上画到哪里：能量格一格一格跳，珠串每五分之一正好满一颗。 */
export function barAt(look: BarLook, p: number) {
  if (look === 'cells') return Math.round(p * CELLS) / CELLS
  if (look !== 'beads') return p
  const i = Math.min(4, Math.floor(p * 5 + 1e-6))
  return BEADS[i] + (BEADS[i + 1] - BEADS[i]) * (p * 5 - i)
}

/** 一条里除了轨道以外的东西；p 是走了几成，进度未知时不给。 */
export function BarParts({ look, color, p }: { look: BarLook; color: Hue; p?: number }) {
  switch (look) {
    case 'snow':
      return (
        <>
          {SPROUTS.map(([x, at], i) => <Art key={i} part="snow-sprout" className="mk-sprout" style={{ left: `${x * 100}%`, '--at': at } as CSSProperties} />)}
          <Skin part="snow-in" className="mk-snow-in" />
          <span className="mk-seg mk-on"><Skin part="snow-bar" /></span>
          <Skin part="snow" />
          <Skin part="snow-cap" className="mk-snow" />
          <span className="mk-head"><Art part="snow-lamu" /></span>
        </>
      )
    case 'beads':
      return <><Art part="beads" /><Art part="beads-full" /></>
    case 'cells':
      return <><Skin part="cells" /><Art part="cell-off" /><Art part={`cell-${CELL[color]}`} /></>
    case 'stone':
      return <><Skin part="stone" /><span className="mk-seg mk-on"><Skin part="stone-bar" /></span></>
    case 'forge':
      return (
        <>
          <Skin part="forge" />
          <span className="mk-seg mk-on"><Skin part="forge-rest" /></span>
          <span className="mk-head"><Fragment key={p}><Art part="forge-hammer" /><Art part="forge-spark" /></Fragment></span>
        </>
      )
    case 'brew':
      return (
        <>
          {['l', 'r'].map((side) => <Fragment key={side}><Art part="brew-scroll" className="mk-vine" data-side={side} /><Art part="brew-curl" className="mk-curl" data-side={side} /></Fragment>)}
          <Skin part="brew" />
          <span className="mk-seg mk-on"><Skin part="brew-done" /></span>
          <span className="mk-head"><Art part="brew-mark" /></span>
        </>
      )
  }
}
