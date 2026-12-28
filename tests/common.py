"""测试公用：开浏览器、收集报错、断言计数。文档站地址可用环境变量 MANOR_URL 指定。"""
import os
import sys
from contextlib import contextmanager

from playwright.sync_api import sync_playwright

URL = os.environ.get('MANOR_URL', 'http://127.0.0.1:5197/index.html')


class Check:
    def __init__(self, title):
        self.title, self.ok, self.bad = title, 0, []

    def that(self, cond, what):
        if cond:
            self.ok += 1
        else:
            self.bad.append(what)

    def done(self):
        print(f'{"通过" if not self.bad else "失败"} {self.title}：{self.ok} 项通过' + (f'，{len(self.bad)} 项失败' if self.bad else ''))
        for b in self.bad[:25]:
            print('   ×', b)
        sys.exit(1 if self.bad else 0)


@contextmanager
def page(browser='chromium', width=1280, height=900, channel=None, **kw):
    with sync_playwright() as pw:
        b = getattr(pw, browser).launch(**({'channel': channel} if channel else {}))
        p = b.new_page(viewport={'width': width, 'height': height}, **kw)
        if browser == 'chromium':
            p.context.grant_permissions(['clipboard-read', 'clipboard-write'])  # 文档站点一下就复制
        p.errors = []
        p.on('console', lambda m: p.errors.append(m.text[:240]) if m.type in ('error', 'warning') and not m.text.startswith('[.WebGL') else None)  # 没有显卡时驱动会念叨性能
        p.on('pageerror', lambda e: p.errors.append('异常：' + str(e)[:240]))
        p.on('response', lambda r: p.errors.append(f'{r.status} {r.url[-80:]}') if r.status >= 400 else None)
        try:
            yield p
        finally:
            b.close()


def go(p, route, edition):
    # 开发服务第一次要现编译几百 KB 的样式表，四路同时开会慢，给足时间
    p.goto(f'{URL}?edition={edition}#/{route}', wait_until='load', timeout=150000)
    p.wait_for_selector('main')
