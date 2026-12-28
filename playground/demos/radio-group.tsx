import { useState } from 'react'
import { RadioGroup } from 'clover-manor-ui'

/** 单选组 */
export function Basic() {
  const [v, setV] = useState('two')
  return <RadioGroup aria-label="浇水频率" value={v} onChange={setV} options={[{ value: 'one', label: '每天一次' }, { value: 'two', label: '每天两次' }, { value: 'auto', label: '自动浇水', disabled: true }]} />
}
