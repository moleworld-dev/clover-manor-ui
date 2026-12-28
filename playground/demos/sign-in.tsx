import { useState } from 'react'
import { SignIn, useToast } from 'clover-manor-ui'
import { useThings } from '../things'

const plan = [['bean', 100], ['seed', 5], ['cookie', 2], ['bean', 200], ['kite', 1], ['candy', 1], ['present', 1]] as const

/** 七天签到 */
export function Basic() {
  const toast = useToast()
  const thing = useThings()
  const [n, setN] = useState(3)
  const days = plan.map(([k, count]) => ({ ...thing(k), count }))
  return <SignIn signed={n} days={days} onSign={() => { toast({ body: `领到${days[n].name} ×${days[n].count}`, mood: 'success' }); setN(n + 1) }} />
}
