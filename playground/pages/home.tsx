import { useState } from 'react'
import {
  Avatar, Backpack, Badge, Bubble, Button, Card, Coin, Countdown, Dialogue, Dropdown, editions, Emote, EmotePicker, Falling, Icon, Input, Level, List, Modal, MusicPlayer, Npc, NumberInput, partList, Progress, RankList, Rate, Scene, SignIn, Space, Stamp, Statistic, Tabs, Tag, Title, useConfirm, useToast,
  type EmoteName, type Quality,
} from 'clover-manor-ui'
import { Spirit, spirits } from 'clover-manor-ui/hero'
import townlet from 'clover-manor-ui/assets/music/mobile/townlet.mp3'
import outpost from 'clover-manor-ui/assets/music/mobile/outpostbgm.mp3'
import street from 'clover-manor-ui/assets/music/page/BGM_001e.mp3'
import ranch from 'clover-manor-ui/assets/music/page/BGM_006a.mp3'
import { entries, fits, groups } from '../catalog'
import { useEdition } from '../site'
import { useThings } from '../things'

interface Item { key: string; name: string; count: number; quality: Quality; price: number; isNew?: boolean }
const start: Item[] = [
  { key: 'pumpkin', name: '南瓜', count: 3, quality: 1, price: 120 }, { key: 'seed', name: '毛毛豆种子', count: 24, quality: 0, price: 5 }, { key: 'can', name: '金色小水壶', count: 1, quality: 3, price: 900 },
  { key: 'apple', name: '大红苹果', count: 12, quality: 0, price: 20 }, { key: 'goldfish', name: '冰泉金鱼', count: 1, quality: 2, price: 480, isNew: true }, { key: 'cookie', name: '云朵饼干', count: 6, quality: 1, price: 35 },
  { key: 'guitar', name: '古典木吉他', count: 1, quality: 2, price: 660 }, { key: 'lollipop', name: '彩色棒棒糖', count: 4, quality: 0, price: 15 }, { key: 'spellbook', name: '古老魔法书', count: 1, quality: 4, price: 2000 },
  { key: 'tomato', name: '番茄', count: 9, quality: 0, price: 18 }, { key: 'camera', name: '相机', count: 1, quality: 1, price: 300 }, { key: 'kite', name: '胡萝卜风筝', count: 1, quality: 1, price: 240 },
  { key: 'ruby', name: '红宝石徽章', count: 1, quality: 3, price: 1200 }, { key: 'orange', name: '黄金秘橘', count: 7, quality: 1, price: 45 },
]
const pic = (k: string) => `items/${k}.png`
// 勇士是 RPG，背包里换成它自己的精灵，不混庄园的东西
const heroStart: Item[] = spirits().slice(0, 14).map((p, i) => ({ key: p[0], name: p[1], count: [3, 24, 1, 12, 1, 6, 1, 4, 1, 9, 1, 1, 1, 7][i], quality: ([1, 0, 3, 0, 2, 1, 2, 0, 4, 0, 1, 1, 3, 1] as Quality[])[i], price: [120, 5, 900, 20, 480, 35, 660, 15, 2000, 18, 300, 240, 1200, 45][i], isNew: i === 4 }))
const gifts = [['bean', 100], ['seed', 5], ['cookie', 2], ['bean', 200], ['kite', 1], ['candy', 1], ['present', 1]] as const

function Showcase() {
  const thing = useThings()
  const edition = useEdition().edition
  const mobile = edition === 'mobile'
  const hero = edition === 'hero'
  const toast = useToast()
  const confirm = useConfirm()
  const [beans, setBeans] = useState(12860)
  const [items, setItems] = useState(start)
  const [pick, setPick] = useState('pumpkin')
  const shown = hero ? heroStart : items
  const shot = (x: Item) => (hero ? { icon: <Spirit id={x.key} size={46} label="" /> } : { image: pic(x.key) })
  const [selling, setSelling] = useState(false)
  const [amount, setAmount] = useState(1)
  const [water, setWater] = useState(2)
  const [signed, setSigned] = useState(3)
  const [ripe] = useState(() => Date.now() + 5400_000)
  const [chat, setChat] = useState<{ me: boolean; text?: string; emote?: EmoteName }[]>([{ me: false, text: '你的南瓜长得真好，能分我一个吗？' }, { me: true, emote: 'cool' }])
  const [draft, setDraft] = useState('')
  const item = (hero ? heroStart : items).find((x) => x.key === pick) ?? (hero ? heroStart : items)[0]
  const change = (key: string, by: number) => setItems((all) => all.map((x) => (x.key === key ? { ...x, count: x.count + by, isNew: false } : x)).filter((x) => x.count > 0))
  const sell = () => {
    change(item.key, -amount)
    setBeans(beans + amount * item.price)
    setSelling(false)
    toast({ body: `卖出${item.name} ×${amount}，得到 ${amount * item.price} 摩尔豆`, mood: 'success' })
  }
  const drop = async () => { if (await confirm({ title: `丢掉${item.name}？`, body: '丢掉后找不回来。', okText: '丢掉', danger: true })) { change(item.key, -item.count); toast('已丢掉') } }
  const say = (m: { text?: string; emote?: EmoteName }) => { setChat((c) => [...c, { me: true, ...m }].slice(-4)); setDraft('') }
  return (
    <section className="manor" aria-label="示例：我的庄园">
      <div className="col">
        <Card title="青团" extra={<Tag color="green">在线</Tag>}>
          <Space vertical gap={14}>
            <Space gap={12}><Avatar size={96} frame="lamu" name="青团" /><Level level={3} name="园丁" size={38} /></Space>
            <Progress label="经验" value={680} max={1000} text="680 / 1000" />
            <Coin value={beans} onAdd={() => { setBeans(beans + 100); toast('领到 100 摩尔豆') }} />
            <Coin kind="gold" value={320} />
          </Space>
        </Card>
        <Stamp show={water >= 3}>
          <Card title="今日任务">
            <Space vertical gap={12}>
              <Progress label="给菜地浇水" value={water} max={3} text={`${water} / 3`} color="blue" />
              <Button size="sm" disabled={water >= 3} onClick={() => setWater(water + 1)}>浇水</Button>
            </Space>
          </Card>
        </Stamp>
      </div>
      <div className="col">
        <Tabs label="庄园" items={[
          { key: 'bag', label: '背包', icon: 'bag', children: (
            <div className="bagview">
              <Backpack items={shown.map((x) => ({ ...x, ...shot(x) }))} columns={4} rows={4} size={56} value={pick} onChange={setPick} />
              {item && (
                <div className="detail">
                  {hero ? <Spirit id={item.key} size={92} label="" /> : <img src={pic(item.key)} alt="" />}
                  <Title plain level={3}>{item.name}</Title>
                  <span>拥有 {item.count} · 单价 {item.price}</span>
                  <Rate aria-label="品质" readOnly value={item.quality + 1} size={22} />
                  <Space gap={14} justify="center">
                    <Button size="sm" onClick={() => { setAmount(1); setSelling(true) }}>出售</Button>
                    <Dropdown align="end" onSelect={(k) => (k === 'drop' ? void drop() : toast(`把${item.name}送给了凯文`))} items={[{ key: 'gift', label: '送给凯文', icon: 'gift' }, 'line', { key: 'drop', label: '丢弃', icon: 'trash', danger: true }]}><Button size="sm" tone="cream">更多</Button></Dropdown>
                  </Space>
                </div>
              )}
            </div>
          ) },
          { key: 'sign', label: '签到', icon: 'gift', badge: signed < 7 ? true : undefined, children: <SignIn signed={signed} days={gifts.map(([k, count]) => ({ ...thing(k), count }))} onSign={() => { toast({ body: `领到${thing(gifts[signed][0]).name} ×${gifts[signed][1]}`, mood: 'success' }); setSigned(signed + 1) }} /> },
          { key: 'chat', label: '聊天', icon: 'mail', badge: 1, children: (
            <Space vertical gap={12}>
              {chat.map((m, i) => <Bubble key={i} side={m.me ? 'right' : 'left'} name={m.me ? undefined : '凯文'} avatar={m.me ? {} : { npc: 'kaiwen' }}>{m.emote ? <Emote name={m.emote} size={36} /> : m.text}</Bubble>)}
              <form className="say" onSubmit={(e) => { e.preventDefault(); if (draft.trim()) say({ text: draft }) }}><EmotePicker onPick={(emote) => say({ emote })} /><Input aria-label="说点什么" placeholder="说点什么" value={draft} onChange={setDraft} /><Button type="submit" tone="success">发送</Button></form>
            </Space>
          ) },
        ]} />
        {!hero && <MusicPlayer key={mobile ? 'm' : 'p'} tracks={mobile ? [{ src: townlet, title: '小镇' }, { src: outpost, title: '前哨站' }] : [{ src: ranch, title: '阳光牧场' }, { src: street, title: '淘淘乐街' }]} />}
        <Scene name={hero ? '11401' : mobile ? 'windmill' : 'ranch'} height="auto" className="talk">
          <Dialogue npc={hero ? '6' : 'puti'} size={170} lines={hero ? ['这片地下的精灵最近可活跃了。', { text: '要不要我陪你走一趟？', mood: 'happy' }] : ['哟，今天的南瓜长得真好！', { text: '我想想……这一筐能换几包新种子？', mood: 'doubt' }]} />
        </Scene>
      </div>
      <div className="col">
        <Card title="成熟倒计时"><Countdown to={ripe} /></Card>
        <Card title="好友排行">
          <RankList items={[{ key: 'a', name: '瑞琪', score: '9,860', avatar: { npc: 'ruiqi' } }, { key: 'b', name: '么么公主', score: '8,420', avatar: { npc: 'meme' } }, { key: 'c', name: '青团', score: '6,908', me: true }]} />
        </Card>
        <Card title="来访"><List items={[{ key: 'x', media: <Badge dot label="在线"><Avatar size={40} npc={hero ? '7' : 'huashen'} /></Badge>, title: '花婶', desc: '帮你浇了 2 次水' }, { key: 'y', media: 'mail', title: '艾米', desc: '留了一封信' }]} /></Card>
      </div>
      <Modal open={selling} onClose={() => setSelling(false)} title={`出售${item?.name ?? ''}`} size="sm" footer={<><Button tone="secondary" onClick={() => setSelling(false)}>取消</Button><Button onClick={sell}>卖出</Button></>}>
        <Space justify="center" gap={18}>{hero && item ? <Spirit id={item.key} size={72} label="" /> : <img src={pic(item?.key ?? 'bean')} alt="" width="72" height="72" style={{ objectFit: 'contain' }} />}<NumberInput aria-label="数量" min={1} max={item?.count ?? 1} value={amount} onChange={setAmount} /><b>共 {amount * (item?.price ?? 0)} 摩尔豆</b></Space>
      </Modal>
    </section>
  )
}

// 首屏：每一版自己的场景、自己的角色
const fronts = {
  page: { scene: 'meadow', focus: '50% 36%', fall: 'note', who: [['puti', 176], ['meme', 172], ['molele', 178, 'happy'], ['yali', 164]] },
  mobile: { scene: 'flowers', focus: '50% 80%', fall: 'petal', who: [['puti', 176], ['meme', 172], ['meisen', 178], ['aimi', 164]] },
  hero: { scene: '11102', focus: '46% 60%', fall: undefined, who: [['1', 170, 'laugh'], ['6', 166], ['26', 170], ['27', 172, 'laugh']] },
} as const

export function Home() {
  const { edition } = useEdition()
  const front = fronts[edition === 'mobile' || edition === 'hero' ? edition : 'page']
  return (
    <article className="page home">
      <Scene name={front.scene} height={400} focus={front.focus} className="hero">
        {front.fall && <Falling kind={front.fall} count={12} seconds={12} size={24} />}
        <Title level={1} size="lg">摩尔庄园组件库</Title>
        <Space gap={18} justify="center"><Button size="lg" href="#/start">快速上手</Button><Button size="lg" tone="secondary" href="#/overview">四版对照</Button></Space>
        {front.who.map(([n, size, mood], i) => <Npc key={n} name={n} mood={mood} size={size} className={`npc p${i}`} />)}
      </Scene>
      <Space gap={48} justify="center" className="nums">
        <Statistic label="组件" value={entries.filter((x) => fits(x, edition)).length} />
        <Statistic label="外观" value={editions.length} />
        <Statistic label="这一版的原件" value={partList(edition).length} />
      </Space>
      <Showcase />
      <div className="index">
        {groups.filter((g) => g.items.some((x) => fits(x, edition))).map((g) => (
          <section key={g.title}><h2><Icon name={g.icon as 'home'} size={30} />{g.title}</h2><ul>{g.items.filter((x) => fits(x, edition)).map((x) => <li key={x.id}><a href={`#/${x.id}`}>{x.zh}</a></li>)}</ul></section>
        ))}
      </div>
    </article>
  )
}
