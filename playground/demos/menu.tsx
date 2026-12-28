import { Menu } from 'clover-manor-ui'

/** 侧边菜单 */
export function Basic() {
  return (
    <div style={{ width: 230 }}>
      <Menu label="家园" defaultValue="farm" items={[
        { title: '家园', items: [{ key: 'home', label: '小屋', icon: 'home' }, { key: 'farm', label: '菜地', icon: 'farm', extra: '3 块可收' }, { key: 'cow', label: '牧场', icon: 'cow' }] },
        { title: '外出', items: [{ key: 'shop', label: '集市', icon: 'shop' }, { key: 'rank', label: '排行榜', icon: 'podium' }] },
      ]} />
    </div>
  )
}
