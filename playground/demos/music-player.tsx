import { useDeferredValue, useEffect, useMemo, useState } from 'react'
import { Loading, MusicPlayer, Search, useKit, type MusicTrack } from 'clover-manor-ui'
import { findMusic } from 'clover-manor-ui/music'
import castle from 'clover-manor-ui/assets/music/mobile/castle.mp3'
import farm from 'clover-manor-ui/assets/music/mobile/farm.mp3'
import townlet from 'clover-manor-ui/assets/music/mobile/townlet.mp3'
import lake from 'clover-manor-ui/assets/music/page/BGM_005.mp3'
import ranch from 'clover-manor-ui/assets/music/page/BGM_006a.mp3'
import street from 'clover-manor-ui/assets/music/page/BGM_001e.mp3'

/** 播放 */
export function Basic() {
  const { edition } = useKit()
  const page: MusicTrack[] = [{ src: street, title: '淘淘乐街' }, { src: lake, title: '神秘湖' }, { src: ranch, title: '阳光牧场' }]
  const mobile: MusicTrack[] = [{ src: castle, title: '城堡' }, { src: farm, title: '家园' }, { src: townlet, title: '小镇' }]
  return <MusicPlayer key={edition} tracks={edition === 'mobile' ? mobile : page} />
}

/** 全部原声 */
export function Library() {
  const { edition } = useKit()
  const [q, setQ] = useState('')
  const slow = useDeferredValue(q)
  const [files, setFiles] = useState<Record<string, string>>()
  useEffect(() => { void import('../music-files').then((m) => setFiles(m.files)) }, [])
  const tracks = useMemo(() => findMusic(slow, { edition: edition === 'mobile' ? 'mobile' : 'page' }).map((x) => ({ src: files?.[`../src/assets/music/${x.file}`] ?? '', title: x.title, note: x.note })), [slow, edition, files])
  return (
    <div className="library">
      <Search value={q} onChange={setQ} placeholder="曲名或地图" />
      <output aria-live="polite">{tracks.length} 首</output>
      {!files && <Loading />}
      {files && tracks.length > 0 && <MusicPlayer key={edition + slow} tracks={tracks} list />}
    </div>
  )
}
