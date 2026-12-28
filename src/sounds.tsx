import { useCallback, useEffect, useRef } from 'react'
import { clamp, useKit, type Edition } from './core'
import { greet, rows } from './sounds-data'

type Row = (typeof rows)[number]
/** 音效名。三个游戏各有一套，同名的意思相近。 */
export type SoundName = Row[1]
export type SoundEdition = 'page' | 'mobile' | 'hero'
const own = (edition: Edition): SoundEdition => (edition === 'boxy' || edition === 'round' ? 'page' : edition)
/** 一个音效。 */
export interface SoundInfo {
  /** 音效名 */
  name: SoundName
  /** 中文名 */
  label: string
  /** 分类：界面、提示、动作、动物，勇士还有角色打招呼 */
  group: string
  /** 出自哪个游戏 */
  edition: SoundEdition
  /** 时长，秒 */
  seconds: number
}
const book = new Map<string, Row>(rows.map((r) => [`${r[0]}-${r[1]}`, r]))
/** 列出某版的全部音效。 */
export const listSounds = (edition: SoundEdition = 'page'): SoundInfo[] => rows.filter((r) => r[0] === edition).map(([, name, label, group, seconds]) => ({ name, label, group, edition, seconds }))

const found = new Map<string, string>()
/** 音效文件的地址。要先引入 clover-manor-ui/sounds.css；没有这个音效或在服务端时返回 undefined。 */
export function soundUrl(name: SoundName, edition: SoundEdition = 'page'): string | undefined {
  const key = `${edition}-${name}`
  if (found.has(key) || !book.has(key) || typeof document === 'undefined') return found.get(key)
  // 地址写在样式表里，由打包器处理；放进不显示的元素里读出来，浏览器不会去下载
  const box = document.createElement('div')
  box.style.display = 'none'
  const probe = box.appendChild(document.createElement('i'))
  probe.className = `mk-snd-${key}`
  document.body.append(box)
  const url = /^url\("?(.*?)"?\)$/.exec(getComputedStyle(probe).backgroundImage)?.[1]
  box.remove()
  if (url) found.set(key, url)
  return url
}
export interface PlayOptions {
  /** 用哪一套 @default 'page' */
  edition?: SoundEdition
  /** 音量 0–1；各个音效的响度已经拉平 @default 1 */
  volume?: number
}
/** 放一个音效。浏览器只在用户点过页面以后才让出声。返回正在放的音频，可以提前停掉。 */
export function playSound(name: SoundName, { edition = 'page', volume = 1 }: PlayOptions = {}): HTMLAudioElement | undefined {
  const url = soundUrl(name, edition)
  if (!url) return undefined
  const audio = new Audio(url)
  audio.volume = clamp(volume * (book.get(`${edition}-${name}`)?.[5] ?? 1), 0, 1)
  audio.play().catch(() => {}) // 还没点过页面时浏览器会拒绝，不算错
  return audio
}
/** 拿到一个跟着当前版本走的播放函数。 */
export function useSound(volume = 1): (name: SoundName) => HTMLAudioElement | undefined {
  const edition = own(useKit().edition)
  return useCallback((name) => playSound(name, { edition, volume }), [edition, volume])
}

export interface UiSoundsProps {
  /** 音量 0–1 @default 0.5 */
  volume?: number
  /** 静音 @default false */
  muted?: boolean
}
/** 界面音效：放进 ManorKit 里，按键、对话框和提示就会出声。勇士照原版，鼠标经过按键一声，按下一声，对话里换了角色先打个招呼；没有原声的地方不出声。 */
export function UiSounds({ volume = 0.5, muted = false }: UiSoundsProps) {
  const edition = own(useKit().edition)
  const at = useRef<HTMLSpanElement>(null)
  useEffect(() => {
    const root = at.current?.closest<HTMLElement>('.mk-root')
    if (!root || muted) return
    const cue = (...names: string[]) => { const n = names.find((x) => book.has(`${edition}-${x}`)); if (n) playSound(n as SoundName, { edition, volume }) }
    const key = (at: EventTarget | null) => (at instanceof Element ? at.closest('button:enabled, a[href], [role="option"], [role="menuitem"], input:is([type="checkbox"], [type="radio"])') : null)
    const press = (e: MouseEvent) => {
      const t = key(e.target)
      if (t && !t.closest('.mk-pl') && (e.type !== 'click' || edition !== 'hero' || e.detail === 0)) cue('click') // 播放器自己会出声，不添乱；勇士是按下就响，键盘按的没有按下这一步
    }
    const over = (e: PointerEvent) => {
      const t = key(e.target)
      if (t && e.pointerType === 'mouse' && key(e.relatedTarget) !== t) cue('hover')
    }
    const hello = (el: HTMLElement) => { const n = edition === 'hero' && greet[el.dataset.npc ?? '']; if (n) cue(n) }
    const tone: Record<string, string[]> = { success: ['success', 'notice'], danger: ['fail', 'notice'], warning: ['warning', 'notice'], info: ['notice', 'select'] }
    const watch = new MutationObserver((list) => {
      for (const r of list) {
        const el = r.target as HTMLElement
        if (r.attributeName === 'data-npc') { hello(el); continue }
        if (r.type === 'attributes') { if (el.matches('dialog')) cue(el.hasAttribute('open') ? 'open' : 'close'); continue }
        for (const n of r.addedNodes) {
          const note = n instanceof HTMLElement && (n.matches('.mk-toast, .mk-notice') ? n : n.querySelector<HTMLElement>('.mk-toast, .mk-notice'))
          if (note) cue(...(tone[note.dataset.mood ?? 'info'] ?? tone.info))
          const talk = n instanceof HTMLElement && (n.matches('.mk-dlg') ? n : n.querySelector<HTMLElement>('.mk-dlg'))
          if (talk) hello(talk)
        }
        for (const n of r.removedNodes) if (n instanceof HTMLElement && n.matches('dialog[open]')) cue('close')
      }
    })
    root.addEventListener('click', press)
    if (edition === 'hero') { root.addEventListener('mousedown', press); root.addEventListener('pointerover', over) }
    watch.observe(root, { subtree: true, childList: true, attributes: true, attributeFilter: ['open', 'data-npc'] })
    return () => { root.removeEventListener('click', press); root.removeEventListener('mousedown', press); root.removeEventListener('pointerover', over); watch.disconnect() }
  }, [edition, volume, muted])
  return <span ref={at} hidden />
}
