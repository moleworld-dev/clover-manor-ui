import { useState } from 'react'
import { Pagination } from 'clover-manor-ui'

/** 页码 */
export function Numbers() {
  const [page, setPage] = useState(4)
  return <Pagination pages={12} page={page} onChange={setPage} />
}

/** 简洁 */
export function Simple() {
  return <Pagination simple pages={6} defaultPage={2} />
}
