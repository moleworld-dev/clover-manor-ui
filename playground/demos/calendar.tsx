import { Calendar, Icon } from 'clover-manor-ui'

/** 带标记 */
export function Marks() {
  const party = ['2026-12-24', '2026-12-31', '2027-01-01']
  return <Calendar defaultValue="2026-12-27" mark={(d) => (party.includes(d) ? <Icon name="star" size={14} label="有活动" /> : null)} />
}
