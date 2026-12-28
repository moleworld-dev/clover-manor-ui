"""跑全部测试：几部分互不依赖，最多三个一起跑。
用法：python3 tests/run.py            四版 Chromium 全量、WebKit 复测、动画、安装包、静态站
      python3 tests/run.py keys      只跑名字里带 keys 的
      python3 tests/run.py --list    列出有哪几部分
文档站没开会自己开一个，跑完关掉；安装包和静态站的测试会自己打包。
"""
import os
import signal
import subprocess
import sys
import tempfile
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path

try:
    from common import URL
except ModuleNotFoundError as e:
    sys.exit(f'缺 {e.name}，先装：\n  python3 -m pip install -r tests/requirements.txt\n  python3 -m playwright install chromium webkit')

HERE = Path(__file__).resolve().parent
JOBS = [['package.py'], ['demo.py'], ['static.py']] + [['motion.py', e, b] for e, b in (('boxy', 'chromium'), ('mobile', 'chromium'), ('hero', 'chromium'), ('round', 'webkit'), ('mobile', 'webkit'), ('hero', 'webkit'))] + [['pages.py', e, 'chromium'] for e in ('boxy', 'round', 'mobile', 'hero')] \
    + [['keys.py', e, 'chromium', h] for e in ('boxy', 'round', 'mobile', 'hero') for h in '123'] \
    + [['pages.py', 'boxy', 'webkit'], ['pages.py', 'hero', 'webkit'], ['keys.py', 'round', 'webkit', '1'], ['keys.py', 'round', 'webkit', '2'], ['keys.py', 'mobile', 'webkit', '3']]
SITE = ('pages.py', 'keys.py', 'motion.py')  # 这几部分要看文档站


def run(job):
    began = time.time()
    try:
        r = subprocess.run([sys.executable, str(HERE / job[0]), *job[1:]], capture_output=True, text=True, timeout=900)
    except subprocess.TimeoutExpired:
        print(f'失败 {" ".join(job)}：十五分钟没跑完', flush=True)
        return 1
    print(f'{(r.stdout + r.stderr[-1500:]).strip()}  {time.time() - began:.0f} 秒', flush=True)
    return r.returncode


def up():
    try:
        return '摩尔庄园组件库' in urllib.request.urlopen(URL, timeout=20).read().decode('utf-8', 'replace')
    except OSError:
        return False


@contextmanager
def site():
    """文档站开着就直接用；没开就开一个，跑完关掉。"""
    if up():
        yield
        return
    if os.environ.get('MANOR_URL'):
        sys.exit(f'{URL} 打不开')
    with tempfile.TemporaryFile('w+') as log:
        p = subprocess.Popen(['npm', 'run', 'dev'], cwd=HERE.parent, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            for _ in range(120):
                if up():
                    break
                if p.poll() is not None:
                    log.seek(0)
                    sys.exit(f'文档站开不起来：\n{log.read()[-1500:]}')
                time.sleep(.5)
            yield
        finally:
            if p.poll() is None:
                os.killpg(p.pid, signal.SIGTERM)
                p.wait(20)


def warm():
    """先单独开一次文档站：开发服务第一次要现编译上千条样式，几路同时开会一起卡住。"""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        p = b.new_page()
        began = time.time()
        for edition in ('hero', 'mobile'):
            p.goto(f'{URL}?edition={edition}#/', wait_until='load', timeout=180000)
        b.close()
    print(f'预热 {time.time() - began:.0f} 秒', flush=True)


def every(jobs):
    with ThreadPoolExecutor(3) as pool:  # 开发服务要现编译几千条样式，四路同开会把它压垮
        return list(pool.map(run, jobs))


if __name__ == '__main__':
    if '--list' in sys.argv:
        sys.exit(print('\n'.join(' '.join(j) for j in JOBS)))
    jobs = [j for j in JOBS if not sys.argv[1:] or any(a in ' '.join(j) for a in sys.argv[1:])]
    if not jobs:
        sys.exit(f'没有名字里带 {" ".join(sys.argv[1:])} 的测试，--list 看有哪几部分')
    if any(j[0] in SITE for j in jobs):
        with site():
            warm()
            codes = every(jobs)
    else:
        codes = every(jobs)
    print('\n全部通过' if not any(codes) else f'\n{sum(map(bool, codes))} 部分失败')
    sys.exit(1 if any(codes) else 0)
