import { createContext, useContext, useEffect, useState } from 'react'
import type { Edition } from 'clover-manor-ui'

export const EditionContext = createContext<{ edition: Edition; setEdition: (e: Edition) => void }>({ edition: 'boxy', setEdition: () => {} })
export const useEdition = () => useContext(EditionContext)

/** 当前页面：地址里 #/ 后面的部分。 */
export function useRoute() {
  const read = () => decodeURIComponent(location.hash.replace(/^#\/?/, '').split('?')[0])
  const [route, set] = useState(read)
  useEffect(() => {
    const on = () => { set(read()); window.scrollTo(0, 0) }
    window.addEventListener('hashchange', on)
    return () => window.removeEventListener('hashchange', on)
  }, [])
  return route
}
