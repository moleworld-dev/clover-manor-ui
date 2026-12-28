"""手游界面动画：把安装包里界面动画机的曲线原样转成 CSS 关键帧。
产物：src/styles/mobile-motion.css。
用法：<能用 UnityPy 的 Python> tools/mobile_motion.py
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import puppets as P  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
POS_Y, SCALE, EULER = P._crc('m_AnchoredPosition.y'), 3, 4
# 样式名: (预制件, 动画机所在节点, 片段, 节点路径, 要哪几条曲线, 注释)；升级动画后六秒是静止的，只取前 1.4 秒
JOBS = {
    **{f'load-{k}': ('loadingpanel', 'LoadingPanel', 'LoadingPanel', f'Loading/{k}', 'y scale', '加载：字母波浪') for k in ('L', 'o', 'a', 'd', 'i', 'n', 'g', '01', '02', '03')},
    'lvup-ribbon': ('lvupdialogpanel', 'ImageRoot', 'molelevelup_uidonghua', 'shengjitiaodai', 'scale', '升级：飘带'),
    'lvup-badge': ('lvupdialogpanel', 'ImageRoot', 'molelevelup_uidonghua', 'dengji', 'scale', '升级：等级牌'),
    'lvup-title': ('lvupdialogpanel', 'ImageRoot', 'molelevelup_uidonghua', 0x22df6259, 'y scale', '升级：标题'),
    'cast-horn': ('rollnoticeview', 'effect_paomache_tianqi', 'ui_paomache_laba', 0x7c2f0378, 'scale', '广播：图标一鼓一鼓'),
}


def index():
    """资源包内部名 → 包名；界面预制件引用的包不在小索引里，这里扫一遍全部包头。"""
    p = P.CACHE / 'cab-all.json'
    if not p.exists():
        z, names = P._entries()
        out = {}
        for n, i in names.items():
            if n.endswith('.ab'):
                with z.open(i) as f:
                    head = f.read(1 << 16)
                try:
                    inner = P._inner_names(head)
                except Exception:
                    inner = P._inner_names(z.read(i))
                out.update({c.split('/')[-1].lower(): n for c in inner})
        p.write_text(json.dumps(out))
    return json.loads(p.read_text())


def clips(prefab):
    """{动画机节点名: {片段名: 片段}}"""
    import UnityPy

    cab, top = index(), P.bundle(f'assets$res$prefabs$ui${prefab}$prefab.ab')

    def needs(env):
        return {c for f in env.files.values() for i in getattr(f, 'files', {}).values() for e in getattr(i, 'externals', None) or [] for c in re.findall(r'cab-[0-9a-f]+', e.path.lower()) if c in cab}
    files = {top}
    for _ in range(2):
        files |= {P.bundle(cab[c]) for c in needs(UnityPy.load(*files))}
    env, out = UnityPy.load(*files), {}
    for o in env.objects:
        if o.type.name == 'Animator':
            a = o.read()
            try:
                out[a.m_GameObject.read().m_Name] = {c.read().m_Name: c.read() for c in a.m_Controller.read().m_AnimationClips if c.m_PathID}
            except Exception:
                continue
    return out


def curve(clip, path, want, n=60, stop=None):
    """密采样，再去掉落在直线上的点。返回 [(时刻, {属性: 值})]。"""
    end, key, rows = clip.m_MuscleClip.m_StopTime, path if isinstance(path, int) else P._crc(path), []  # 节点后来改过名的只剩哈希
    end = min(end, stop or end)
    for k in range(n + 1):
        t, now = end * k / n, {}
        for ty, at, v in P.sample(clip, t).get(key, ()):
            if ty == 4 and at == SCALE and 'scale' in want:
                now['sx'], now['sy'] = v[0], v[1]
            elif ty == 4 and at == EULER and 'turn' in want:
                now['r'] = v[2]
            elif at == POS_Y and 'y' in want:
                now['y'] = v[0]
        rows.append((k / n, now))
    tol = dict(sx=.006, sy=.006, r=.35, y=.5)

    def thin(a, b):
        if b - a < 2:
            return []
        worst, at = 0, None
        for i in range(a + 1, b):
            f = (rows[i][0] - rows[a][0]) / (rows[b][0] - rows[a][0])
            d = max(abs(rows[a][1][q] + (rows[b][1][q] - rows[a][1][q]) * f - v) / tol[q] for q, v in rows[i][1].items())
            if d > worst:
                worst, at = d, i
        return thin(a, at) + [at] + thin(at, b) if worst > 1 else []
    keep = [0, *thin(0, n), n]
    return end, [rows[i] for i in keep]


def main():
    num = lambda v, n=3: f'{v:.{n}f}'.rstrip('0').rstrip('.') or '0'
    out, seen = ['/* 由 tools/mobile_motion.py 生成，勿手改。手游界面动画的原始曲线；位移以原件单位计，一单位多少像素写在 --z */'], {}
    for name, (prefab, node, clip, path, want, note) in JOBS.items():
        if prefab not in seen:
            seen[prefab] = clips(prefab)
        end, rows = curve(seen[prefab][node][clip], path, want, stop=1.4 if 'lvup' in name else None)
        if not rows[0][1]:
            sys.exit(f'{name} 没取到曲线')
        rest = rows[-1][1].get('y', 0) if 'lvup' in name else sum(r[1].get('y', 0) for r in rows) / len(rows)
        body = ''
        for t, v in rows:
            css = []
            if 'y' in v:
                css.append(f'translate:0 calc({num(rest - v["y"], 1)} * var(--z))')
            if 'sx' in v:
                css.append(f'scale:{num(v["sx"])} {num(v["sy"])}')
            if 'r' in v:
                css.append(f'rotate:{num(-v["r"], 2)}deg')
            body += f'{num(t * 100, 2)}%{{{";".join(css)}}}'
        out.append(f'/* {note} {num(end, 2)} 秒 */\n@keyframes mk-{name}{{{body}}}')
    (ROOT / 'src/styles/mobile-motion.css').write_text('\n'.join(out) + '\n')
    print(len(JOBS), '条曲线', (ROOT / 'src/styles/mobile-motion.css').stat().st_size, '字节')


if __name__ == '__main__':
    main()
