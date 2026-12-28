import { Breadcrumb } from 'clover-manor-ui'

/** 面包屑 */
export function Basic() {
  return <Breadcrumb items={[{ label: '摩尔庄园', icon: 'home', href: '#/' }, { label: '我的家园', href: '#/breadcrumb' }, '仓库']} />
}
