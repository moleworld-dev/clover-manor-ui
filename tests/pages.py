"""逐页巡检：报错、原件是否都有图、名字、重复编号、可点区域、横向溢出。用法：pages.py 版本 [浏览器]"""
import re
import sys
from pathlib import Path

from common import Check, go, page

edition, browser = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else 'chromium')
ROOT = Path(__file__).resolve().parent.parent
catalog = (ROOT / 'playground/catalog.ts').read_text()
ids = re.findall(r"id: '([\w-]+)'", catalog)
only = dict(re.findall(r"id: '([\w-]+)'[^\n]*only: '([\w ]+)'", catalog))  # 只有部分版本有原件的


def here(route, edition):
    """这一版有没有这个组件的原件。"""
    sets = {v for x in only.get(route, '').split() for v in (('boxy', 'round') if x == 'page' else (x,))}
    return not sets or edition in sets
AUDIT = r'''() => {
  const out = [], seen = new Set()
  const stage = [...document.querySelectorAll('.stage')]
  if (!stage.length) out.push('没有演示')
  for (const s of stage) {
    for (const e of s.querySelectorAll('.mk-skin, .mk-art')) {
      const c = getComputedStyle(e)
      if (e.dataset.live !== undefined || e.querySelector(':scope > :is(.mk-felt, .mk-rig, .mk-motion)')) continue // 静止图让给了叠在上面的动画或表情
      if (c.borderImageSource === 'none' && c.backgroundImage === 'none') out.push('没有图：' + e.className)
    }
    if (!s.textContent.trim() && !s.querySelector('.mk-art, .mk-skin, img, [aria-label]')) out.push('演示是空的')
    for (const e of s.querySelectorAll('button, a[href], input:not([type=hidden]), textarea, [role=slider], [tabindex="0"]')) {
      if (e.closest('[inert], [aria-hidden=true]') || !e.checkVisibility()) continue
      const by = (e.getAttribute('aria-labelledby') || '').split(' ').map((i) => document.getElementById(i)?.textContent || '').join('')
      const name = (e.getAttribute('aria-label') || by || [...(e.labels || [])].map((l) => l.textContent).join('') || e.textContent || e.placeholder || '').trim()
      if (!name) out.push('没有名字：' + e.outerHTML.slice(0, 90))
      const r = e.getBoundingClientRect()
      if (/BUTTON|INPUT/.test(e.tagName) && !e.closest('[aria-hidden]') && e.type !== 'file' && (r.width < 20 || r.height < 20)) out.push('可点区域太小 ' + Math.round(r.width) + 'x' + Math.round(r.height) + '：' + name)
    }
  }
  for (const e of document.querySelectorAll('[id]')) { if (seen.has(e.id)) out.push('重复编号：' + e.id); seen.add(e.id) }
  return out
}'''
c = Check(f'页面巡检 {edition} {browser}')
with page(browser) as p:
    go(p, '', edition)
    for route in ['', 'start', 'tokens', 'assets', *ids]:
        p.errors.clear()
        p.evaluate('(h) => { location.hash = "#/" + h }', route)
        p.wait_for_timeout(110)
        if route in ids:  # 机器忙的时候 110 毫秒不够画完
            want = p.locator('.stage').first if here(route, edition) else p.get_by_role('button', name='换成').first
            try:
                want.wait_for(timeout=9000)
            except Exception:  # noqa: BLE001
                pass
        if not here(route, edition):
            c.that(p.get_by_role('button', name='换成').count() == 1 and p.locator('.stage').count() == 0, f'{route}：没有说明这一版缺原件')
        elif route in ids:
            for x in p.evaluate(AUDIT):
                c.that(False, f'{route}：{x}')
        for w in (1280, 390):
            p.set_viewport_size({'width': w, 'height': 900})
            over = p.evaluate('document.documentElement.scrollWidth - innerWidth')
            c.that(over <= 0, f'{route or "首页"} {w} 宽时横向溢出 {over}')
        c.that(not p.errors, f'{route or "首页"} 报错：{p.errors[:2]}')
c.done()
