import { useEffect, useState } from 'react'
import { Button, Dialogue, ManorKit, Space, Switch, useKit, useToast } from 'clover-manor-ui'
import { findMusic } from 'clover-manor-ui/music'
import { listSounds, UiSounds, useSound } from 'clover-manor-ui/sounds'
import 'clover-manor-ui/sounds.css'

function Buttons() {
  const toast = useToast()
  return <Space gap={12}><Button>按钮</Button><Button tone="success" onClick={() => toast({ body: '已保存', mood: 'success' })}>成功提示</Button><Button tone="danger" onClick={() => toast({ body: '没有保存', mood: 'danger' })}>失败提示</Button></Space>
}
/** 界面音效 */
export function Ui() {
  const { edition } = useKit()
  const [on, setOn] = useState(true)
  return (
    <ManorKit edition={edition}>
      <UiSounds muted={!on} />
      <Space vertical gap={16}><Switch checked={on} onChange={setOn}>音效</Switch><Buttons /></Space>
    </ManorKit>
  )
}

/** 全部音效 */
export function All() {
  const { edition } = useKit()
  const play = useSound()
  const all = listSounds(edition === 'boxy' || edition === 'round' ? 'page' : edition)
  return (
    <Space vertical gap={18}>
      {[...new Set(all.map((x) => x.group))].map((g) => <div key={g}><h3 className="sub">{g}</h3><Space gap={10}>{all.filter((x) => x.group === g).map((x) => <Button key={x.name} size="sm" tone="cream" onClick={() => play(x.name)} title={x.name}>{x.label}</Button>)}</Space></div>)}
    </Space>
  )
}

/** 背景音乐：点一首就放，再点停 @hero */
export function Tracks() {
  const [now, setNow] = useState<string>()
  const [files, setFiles] = useState<Record<string, string>>()
  useEffect(() => { void import('../music-files').then((m) => setFiles(m.files)) }, [])
  return (
    <Space gap={10}>
      {findMusic('', { edition: 'hero' }).map((x) => <Button key={x.file} size="sm" tone={now === x.file ? 'success' : 'cream'} aria-pressed={now === x.file} title={x.note || undefined} onClick={() => setNow(now === x.file ? undefined : x.file)}>{x.title}</Button>)}
      {now && files && <audio key={now} src={files[`../src/assets/music/${now}`]} autoPlay loop />}
    </Space>
  )
}

/** 换人说话先打招呼 @hero */
export function Greet() {
  const { edition } = useKit()
  const [round, setRound] = useState(0)
  return (
    <ManorKit edition={edition}>
      <UiSounds />
      <Space vertical gap={14}>
        <Dialogue key={round} npc="1" lines={['潘妮，你也在这儿呀！', { text: '我来找奇普力爷爷。', npc: '39', mood: 'happy' }, { text: '是谁在叫我？', npc: '5' }]} />
        <Button size="sm" tone="cream" onClick={() => setRound(round + 1)}>从头再说</Button>
      </Space>
    </ManorKit>
  )
}
