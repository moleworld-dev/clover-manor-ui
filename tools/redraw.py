"""原件只有低清小位图、别处又找不到矢量的，照像素坐标重画成矢量。每张都和原图逐像素比过。

两种用法：
· DRAW：单张图，写法 draw:名字:原件，后面的原件只用来标出处。
· BITS：动画里的小位图。时间轴、位移、缩放、透明度全用原件的，只把位图换成同样大小的矢量。
  键是（文件别名，位图号），值是画好的内容；@ 会换成不重复的前缀。
"""
from math import cos, radians, sin


def n(v):
    return f'{v:.2f}'.rstrip('0').rstrip('.')


def grad(name, stops, x1=0, y1=0, x2=0, y2=0):
    body = ''.join(f'<stop offset="{n(o)}" stop-color="{c}"' + (f' stop-opacity="{n(a[0])}"' if a else '') + '/>' for o, c, *a in stops)
    return f'<linearGradient id="@{name}" x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}" gradientUnits="userSpaceOnUse">{body}</linearGradient>'


def glow(name, stops, cx, cy, r, squash=1):
    body = ''.join(f'<stop offset="{n(o)}" stop-color="{c}" stop-opacity="{n(a)}"/>' for o, c, a in stops)
    flat = f' gradientTransform="matrix(1 0 0 {n(squash)} 0 {n(cy - cy * squash)})"' if squash != 1 else ''
    return f'<radialGradient id="@{name}" cx="{n(cx)}" cy="{n(cy)}" r="{n(r)}" gradientUnits="userSpaceOnUse"{flat}>{body}</radialGradient>'


# ----- 说话、等一等：白气泡 -----
def bubble(wide, dots=0):
    """说话（27 宽，嘴是原件里的矢量，另外画在上面）和等一等（28 宽，一到三个点）。"""
    if not dots:
        return ('<path d="M9.4 .55H17.6A8.85 8.85 0 0 1 26.45 9.4V13.6A8.85 8.85 0 0 1 17.6 22.4H12.1L10.9 27.2L9.4 22.4A8.85 8.85 0 0 1 .55 13.6V9.4A8.85 8.85 0 0 1 9.4 .55Z" fill="#fff" stroke="#4a2121" stroke-width="1.15" stroke-linejoin="round"/>'
                '<circle cx="7" cy="11.6" r="2.45" fill="#f36b6b"/><circle cx="19.6" cy="11.6" r="2.45" fill="#f36b6b"/>'
                '<path d="M10.2 5.8V10.4M16.5 5.8V10.4" stroke="#111" stroke-width="1.7" stroke-linecap="round"/>')
    return ('<path d="M9.6 .7H18.4A8.9 8.9 0 0 1 27.3 9.6V13.8A8.9 8.9 0 0 1 18.4 22.65H12.7L11.2 27L9.6 22.65A8.9 8.9 0 0 1 .7 13.8V9.6A8.9 8.9 0 0 1 9.6 .7Z" fill="#fff" stroke="#4a2121" stroke-width="1.45" stroke-linejoin="round"/>'
            + ''.join(f'<circle cx="{x}" cy="12.45" r="1.95" fill="#0a0a0a"/>' for x in (7.95, 13.4, 18.75)[:dots]))


# ----- 感叹号：左右摇，后面一圈黄光放大再淡出 -----
SHAKE = ((-.1, 0, 0), (-.2, 0, 0), (-.8, 0, 0), (-2.7, 0, -1.1), (-4.5, -.2, -2), (-6.7, -.2, -2.7), (-9.3, -.3, -3.9), (-5.2, -.2, -2.7), (-.8, .1, -1.2), (2, -.2, .1), (5.7, -.2, 1.3), (4.1, -.2, .8), (1.2, 0, .5))


def alert(k):
    tilt, dx, dy = SHAKE[k]
    out = ''
    if k:
        ring, dim = 13 - 1.22 * max(0, 6 - k), (k if k < 7 else 13 - k) / 7 + (1 / 7 if k < 7 else 0)
        out += f'<circle cx="16.6" cy="16.8" r="{n(ring)}" fill="none" stroke="#fcea38" stroke-width="{n(1.1 + .2 * min(k, 6))}" stroke-opacity="{n(min(1, dim))}"/>'
    out += grad('a', ((0, '#f6e45c'), (.14, '#fbd744'), (.3, '#f7b93a'), (.52, '#f28f2d'), (.75, '#ea5a20'), (1, '#e4301a')), y1=7, y2=18.6)
    return out + (f'<g transform="translate({n(dx)} {n(dy)}) rotate({n(tilt)} 16.8 16.6)" stroke-linejoin="round">'
                  '<rect x="14.4" y="6.6" width="5.2" height="12.2" rx="2.1" fill="url(#@a)" stroke="#5c0000" stroke-width="1.25"/>'
                  '<ellipse cx="16.1" cy="8.6" rx="1.15" ry=".8" fill="#fff"/><path d="M18.6 15.8Q18.5 17.6 17 18" stroke="#eda32e" stroke-width=".9" stroke-linecap="round" fill="none"/>'
                  '<rect x="13.8" y="20.4" width="6" height="6" rx="2.5" fill="#e41313" stroke="#5c0000" stroke-width="1.25"/>'
                  '<ellipse cx="15.8" cy="22.2" rx="1.05" ry=".85" fill="#ffd9d9"/><path d="M18.8 23.9Q18.6 25.4 17.2 25.6" stroke="#f0701f" stroke-width=".8" stroke-linecap="round" fill="none"/></g>')


# ----- 交战：两把剑相碰，溅出白光 -----
def sword(x, y, turn, flip=1):
    """圆头朝下，(x,y) 是红圆头的中心，剑身朝上。"""
    return (f'<g transform="translate({n(x)} {n(y)}) rotate({n(turn)}) scale({flip} 1)" stroke="#511a00" stroke-width="1.25" stroke-linejoin="round">'
            '<path d="M-4.1 -8.6V-19.8Q-3.9 -25.2 0 -26Q3.9 -25.2 4.1 -19.8V-8.6Z" fill="#fff"/><path d="M-.9 -8.9V-20Q-.2 -22.4 1.1 -22.4V-8.9Z" fill="#acddfc" stroke="none"/>'
            '<path d="M-4.4 -9.4H4.4Q6.1 -9.4 6.1 -7.6T4.4 -5.8H3.4Q1.8 -5.4 1.7 -3.6V-1.6H-1.7V-3.6Q-1.8 -5.4 -3.4 -5.8H-4.4Q-6.1 -5.8 -6.1 -7.6T-4.4 -9.4Z" fill="#ffbf00"/>'
            '<path d="M-5.3 -8.5H5.3" stroke="#f39800" stroke-width="1.1"/><circle r="2.75" fill="#cb2b1a"/><path d="M2 .7A2.1 2.1 0 0 1 -.9 1.9" stroke="#9c1f12" stroke-width=".9" fill="none" stroke-linecap="round"/>'
            '<circle cx="-.7" cy="-.4" r=".75" fill="#fbf1f0" stroke="none"/></g>')


CROSS = {0: ((20.3, 34, -29.2), (32.1, 34, 21)), 1: ((19.1, 34.8, 30), (36.8, 35, -29.2)), 2: ((12.3, 34.9, 30), (38.5, 35.1, -28.8)), 3: ((12.3, 34.9, 30), (38.5, 35.1, -28.8))}


def fight(k):
    (x, y, a), (X, Y, b) = CROSS[k]
    if k == 0:
        return sword(x, y, a, -1) + sword(X, Y, b)
    left, right = sword(x, y, a), sword(X, Y, b, -1)
    if k == 1:
        burst = 'M19.4 27.6L16.4 28.4L18 25.6L13.6 21.4L18 20.2L15 14.2L20.4 14.6L20.2 9L24.6 12L26.4 8.4L28.6 10.6L32 8.2L32.2 12.4L36 13L36 16.4L40.4 16.4L37.6 20.4L39.6 24.2L37.2 25L36 29L31 31.6L24 30Z'
        return right + f'<path d="{burst}" fill="#fff"/>' + left
    chips = ('M20.6 6.2L16.2 10.4L14.2 15.6L13.2 13.6L13.6 9.6L17.6 6ZM29.4 4.4L32.6 6.4L29 6.2ZM36 8.4L38.4 8L41 11.4L42.4 15.4L39.4 12ZM42 21L44 20.8L43.4 25.6L42 25.6ZM41.2 27.6L42 30L40.6 29.2ZM10.8 24L12.8 22.4L13.4 24.2Z', 'M15 6L12.4 9.6L11.2 9.4L12.8 6.6ZM31.8 3.6L33.6 4.6L32 4.8ZM38.6 7.4L41 10.4L39.4 9.2ZM43 13.4L44.4 16.4L43.4 16ZM44.6 22.4L45.4 25.4L44.2 25.4ZM8.6 16.4L9.4 19.4L8.2 19ZM8.6 26.4L10.4 25.4L9.8 29L8.8 28.4Z')[k - 2]
    return f'<path d="{chips}" fill="#fff" stroke="#fff" stroke-width=".5" stroke-linejoin="round"/>' + right + left


# ----- 前进箭头：渐变往右流，星星闪 -----
FLOW = (((7, '#e0702c'), (11, '#f18a25'), (15, '#f7a423'), (20, '#f9b50c'), (25, '#fbd11e'), (29, '#fbe862'), (33, '#fefc92'), (53, '#ffffa0')),
        ((7, '#f4bb29'), (10, '#f6ab0c'), (14, '#f28d22'), (17, '#ee6a28'), (23, '#ee6a28'), (28, '#f08e20'), (31, '#f5a912'), (35, '#fac80f'), (40, '#fddc38'), (45, '#fbef70'), (50, '#ffffa0')),
        ((7, '#fffa9e'), (10, '#ffe861'), (13, '#fdd418'), (17, '#fab80b'), (22, '#f49a0e'), (28, '#ec7828'), (32, '#ed6a2c'), (37, '#ed6a2c'), (40, '#f28024'), (44, '#f6a81a'), (49, '#f8cc14'), (53, '#fada30')),
        ((7, '#ffff98'), (20, '#ffff98'), (23, '#ffe95a'), (27, '#fecc05'), (31, '#fab409'), (35, '#f69c15'), (41, '#f07e20'), (46, '#ed6b2a'), (53, '#ed6a2c')),
        ((7, '#f9b00b'), (10, '#feca00'), (15, '#ffdc33'), (19, '#ffeb5e'), (24, '#ffff98'), (33, '#ffff98'), (37, '#ffe752'), (41, '#ffcf0a'), (46, '#fab70f'), (53, '#f48c1a')))
TWINKLE = (((13, 25.8, 6), (32.8, 23.8, 2.6), (24.8, 36.2, 3.4), (42.6, 35, 2.2)), ((25.4, 26.2, 7.4), (35.2, 35.6, 3.6), (44, 24.4, 2.4), (49.8, 29.2, 2.6)), ((31, 26.6, 6.2), (11.4, 37.6, 3.6), (41.6, 36.6, 3.4), (45.6, 26.4, 2.8)),
           ((13.2, 26, 3.4), (21.7, 37, 3.7), (40.7, 27.6, 5.2), (49, 30, 2.7)), ((27.5, 24.2, 4.4), (17, 37.6, 3.8), (46.5, 28.7, 2.8)))


def star(x, y, r):
    q = r * .2
    return f'M{n(x)} {n(y - r)}Q{n(x + q)} {n(y - q)} {n(x + r)} {n(y)}Q{n(x + q)} {n(y + q)} {n(x)} {n(y + r)}Q{n(x - q)} {n(y + q)} {n(x - r)} {n(y)}Q{n(x - q)} {n(y - q)} {n(x)} {n(y - r)}Z'


def arrow(k):
    lo, hi = FLOW[k][0][0], FLOW[k][-1][0]
    outer = 'M22.7 13.6H8.2Q1.6 13.6 1.6 20.2V41.8Q1.6 48.4 8.2 48.4H22.7V51.2Q22.7 58.4 29.8 58.4Q33.2 58.4 36.2 55.6L56 36.4Q58.5 34 58.5 30.6T56 24.8L36.8 4.6Q33.6 1.5 29.8 1.5Q22.7 1.5 22.7 8.8Z'
    inner = 'M26.5 17.5H9.8Q5.5 17.5 5.5 21.8V40.2Q5.5 44.5 9.8 44.5H25.5V49.4Q25.5 53.5 29.6 53.5Q33 53.5 35.6 51L52.2 34.4Q53.8 32.7 53.8 30.6T52.2 26.8L36.4 9.6Q34 7.5 30.8 7.5Q26.5 7.5 26.5 11.8Z'
    return (grad('a', [((x - lo) / (hi - lo), c) for x, c in FLOW[k]], x1=lo, x2=hi) + glow('b', ((0, '#fffbb0', 1), (.45, '#ffee3c', .85), (1, '#ffe600', 0)), 0, 0, 1)
            + f'<path d="{outer}" fill="#d9cca6" stroke="#5b352b" stroke-width="1.5" stroke-linejoin="round"/><path d="M22.7 14.9H8.4Q2.9 14.9 2.9 20.4V41.6Q2.9 47.1 8.4 47.1H24V51Q24 57.1 29.8 57.1Q32.6 57.1 35.4 54.6L55 35.5Q57.2 33.4 57.2 30.6T55 25.6L35.8 5.4Q33 2.8 29.8 2.8Q24 2.8 24 8.8V14.9Z" fill="none" stroke="#9c866c" stroke-width="1.1"/>'
            f'<path d="{inner}" fill="none" stroke="#ffffda" stroke-width="3.6" stroke-linejoin="round"/><path d="M8 45.7H24.3" stroke="#d9cca6" stroke-width="1.4"/>'
            f'<path d="{inner}" fill="url(#@a)" stroke="#5b352b" stroke-width="1.2" stroke-linejoin="round"/>'
            + ''.join(f'<circle r="1" fill="url(#@b)" transform="translate({n(x)} {n(y)}) scale({n(r * 1.12)})"/><path d="{star(x, y, r)}" fill="#fff"/><circle cx="{n(x)}" cy="{n(y)}" r="{n(r * .42)}" fill="#fff"/>' for x, y, r in TWINKLE[k]))


# ----- 点击落点：椭圆光斑加两圈水波，每六帧起一圈 -----
WAVE = ((2.7, 4.9, 1), (5.6, 7.4, .95), (8.1, 10.1, .8), (11.2, 13.3, .66), (13.2, 16.3, .54), (16.2, 19.3, .42), (18.4, 21.9, .32), (21.1, 24.9, .24), (23.3, 27.9, .16), (26, 30.8, .1))
SPOT = ((18.5, .34, '#ffffff', '#5cf3f3'), (20, .47, '#fbfbd2', '#96f0c6'), (21, .6, '#fbfbaa', '#d8f6a6'), (22.4, .7, '#fcfc7e', '#f4f67a'), (23.5, .8, '#fcfc57', '#f6f653'), (23.5, .8, '#fcfc6a', '#f8f866'), (23.5, .8, '#fcfc7e', '#f9f97e'), (23.5, .8, '#fcfc95', '#f6f692'),
        (23.5, .8, '#fce2a9', '#f6dda7'), (23.5, .8, '#fce4bf', '#f6ddbc'), (23.5, .8, '#fce8d8', '#f6e1d5'), (23.5, .8, '#fcecee', '#f8e2ea'), (23.5, .8, '#fceefc', '#f9ecf9'), (23.5, .6, '#fbf1fb', '#f3e2f3'), (23.5, .4, '#faf5fa', '#d8ebf0'), (23.5, .2, '#f5f5f5', '#8edede'))


def click(k):
    size, dim, core, edge = SPOT[k]
    out = glow('a', ((0, core, dim), (.28, core, dim), (.5, core, dim * .64), (.76, edge, dim * .32), (1, edge, 0)), 35.5, 22.5, size, .62) + f'<ellipse cx="35.5" cy="22.5" rx="{n(size)}" ry="{n(size * .62)}" fill="url(#@a)"/>'
    for r0, r1, a in (WAVE[q] for q in (k, k - 6) if 0 <= q < len(WAVE)):
        if r1 - r0 < 2.4 and a > .9:  # 刚起来的一圈是实心线
            out += f'<ellipse cx="35.5" cy="22.5" rx="{n((r0 + r1) / 2)}" ry="{n((r0 + r1) * .31)}" fill="none" stroke="#fff" stroke-width="{n((r1 - r0) * .85)}" stroke-opacity="{n(a)}"/>'
            continue
        out += f'<ellipse cx="35.5" cy="22.5" rx="{n((r0 + r1) / 2)}" ry="{n((r0 + r1) * .31)}" fill="none" stroke="#fff" stroke-width="{n(r1 - r0)}" stroke-opacity="{n(a * .45)}"/>'
        out += f'<g fill="none" stroke="#fff" stroke-width=".9" stroke-opacity="{n(a * .75)}"><ellipse cx="35.5" cy="22.5" rx="{n(r0)}" ry="{n(r0 * .62)}"/><ellipse cx="35.5" cy="22.5" rx="{n(r1)}" ry="{n(r1 * .62)}"/></g>'
    return out


# ----- 牛角号：以左下角为中心放大，边从白变黄，喷出三道白光 -----
HORN = ('M4.6 45.5C4.9 43.4 8.4 40.3 10.6 36.7C13.2 32.4 14.3 28.8 15 24.6C14.9 20.8 15 17.7 16.7 15.2C18.5 12.6 21.2 12 24.3 12.1C29.4 12.5 33.4 16.4 36.8 19.9C39.7 22.9 40.6 26.6 39.9 30.2C39 33.6 36.4 37.2 33 40.3C27.6 44.9 20.8 47.7 14 47.8C10.4 47.9 3.9 48.3 4.6 45.5Z')
RAYS = {831: ((25.3, 11.4, 25.8, 5), (34.2, 14.2, 38.6, 9.6), (40.8, 23, 46, 21.2)), 833: ((28, 8.8, 28.5, 2.4), (36.6, 11.9, 41.2, 7.3), (43, 20.8, 48.4, 18.8))}
BLOW = {829: ('#fff', ((23.6, 17.8, 23.4, 21), (29.9, 20.4, 28.1, 22.2), (34.2, 26.6, 31.8, 27.4)), .85), 831: ('#ff3', RAYS[831], 1), 833: ('#fff', RAYS[833], 1), 835: ('#ff3', RAYS[833], .55)}
# 横竖各放大多少、转几度、移到哪（以左下角 (4.2, 47.6) 为中心）
HOLD = {822: (.87, .89, .8, -1.25, -13.7), 829: (.875, .883, .4, .7, -.75), 831: (.925, .94, 1, .6, -1.2), 833: (.96, .98, .6, .7, -.7), 835: (.925, .94, 1, .6, -1.2), 837: (.96, .98, .6, .7, -.7), 839: (.925, .94, 1, .6, -1.2), 842: (.938, .963, 1.2, .65, -.75), 844: (.888, .903, .75, .8, -.6), 846: (.875, .883, .4, .7, -.75)}


def horn(no):
    edge, rays, dim = BLOW.get(no, ('#ff3' if no == 839 else '#fff', None, 0))
    wide, high, turn, dx, dy = HOLD[no]
    out = grad('a', ((0, '#b97747'), (.55, '#b67343'), (1, '#a96535')), y1=30, y2=48) + f'<clipPath id="@c"><path d="{HORN}"/></clipPath>'
    move = f'translate({n(4.2 + dx)} {n(47.6 + dy)}) rotate({n(turn)}) scale({wide:.3f} {high:.3f}) translate(-4.2 -47.6)'
    out += (f'<g transform="{move}" stroke-linejoin="round"><path d="{HORN}" fill="{edge}" stroke="{edge}" stroke-width="6.4"/><g clip-path="url(#@c)"><path d="{HORN}" fill="url(#@a)"/>'
            '<path d="M15.6 27.5C14 33.4 10.4 38.6 5.6 43.6" stroke="#cd9d59" stroke-width="3" fill="none"/>'
            '<path d="M15 27.8L17.9 29.2L18.2 31.7L16.6 35.2L14.1 34.9L12.4 34Z" fill="#f7d763"/><path d="M15 27.4L18 28.8L18.1 31.9L13.4 32.2Z" fill="#ffe6b4"/>'
            '<path d="M18 29L20.3 29.4L20.7 33.9L25.6 32.8L29.6 34.4V35.8L24.6 36L20.9 37.7L19 37.5L18 33.6Z" fill="#f7d763"/><path d="M28.4 34.2L30.6 36.6L33.4 35.8L37 33.2L38 35L31.4 43H28.8L27.9 36.6Z" fill="#efbe42"/><path d="M25.2 37.6L26.2 39L25.4 40.2L23.9 39.8L24 38.2Z" fill="#efc94d"/>'
            '<path d="M22 32.4C26 34.7 31.8 35 36.4 34.2" stroke="#8f5131" stroke-width="1.6" fill="none"/></g>'
            '<path d="M15.7 23.6C15.5 19.6 15.8 16.8 17.4 14.9C19 13 21.4 12.7 24.2 12.8C28.8 13.2 32.8 16.9 36.2 20.4C38.9 23.4 39.8 26.8 39.2 30C38.4 32.8 35.6 33.6 32.4 33.7C27.8 33.7 23.8 32.4 20.8 29.8C18.4 27.8 16.6 25.8 15.7 23.6Z" fill="#c8874c"/><path d="M15.6 23.4C16.6 25.8 18.4 27.8 20.8 29.8C23.8 32.4 27.8 33.7 32.4 33.7C35.6 33.6 38.4 32.8 39.4 30" fill="none" stroke="#5a3029" stroke-width="1.1"/>'
            '<path d="M18.5 26.4C16.6 23.4 16.6 18.4 18.6 15.6M21 13.9C23.4 13.6 25.4 13.8 27 14.6M38.6 28.4C38.4 30.2 37.6 31.2 36.2 31.8M19.4 27.6L20.6 28.8" stroke="#f0bf7a" stroke-width="1.35" stroke-linecap="round" fill="none"/>'
            '<path d="M19.5 20C19.4 16.4 21.6 15.4 25 15.5C29.2 15.9 33 19.2 35.6 22.4C37.6 25 38 27.4 37.2 29C36.4 30.5 33 30.7 29.8 30.4C25.6 29.8 22.4 27 20.6 24.4C19.8 23 19.5 21.6 19.5 20Z" fill="#6b4129" stroke="#5c2e28" stroke-width=".95"/>'
            '<path d="M21.4 16.8C27.4 15.6 33.6 20.6 36 26.4C36.4 28 36 29.2 35.4 29.6C36 24 29.6 17.6 21.4 16.8Z" fill="#845139"/>'
            f'<path d="{HORN}" fill="none" stroke="#5a3029" stroke-width="1.25"/></g>')
    if rays:
        out += f'<path d="{"".join(f"M{x} {y}L{X} {Y}" for x, y, X, Y in rays)}" stroke="#fff" stroke-opacity="{dim}" stroke-width="{1.7 if no == 829 else 2.3}" stroke-linecap="round"/>'
    return out


# ----- 日晷：彩虹圈里一长一短两根针，长针转得快一倍 -----
def dial(k):
    ray = lambda r, a: f'{n(19 + r * cos(radians(a)))} {n(19 + r * sin(radians(a)))}'  # noqa: E731
    rings = ''.join(f'<circle cx="19" cy="19" r="{r}" fill="none" stroke="{c}" stroke-width="{w}"{f""" stroke-opacity="{o}" """ if o < 1 else ""}/>' for r, c, w, o in (
        (17.5, '#fff6ec', 1.7, .92), (15.5, '#ffdfa8', 1.2, 1), (14.45, '#d9c747', 1.1, 1), (13.45, '#f1eb70', 1.1, .95), (12.45, '#c8e070', 1, .42), (11.45, '#def9dc', 1.1, .4), (10.4, '#cdf2f0', 1.1, .24), (9.4, '#b8e6ff', 1, .1), (16.45, '#63401e', 1.2, 1)))
    shine = f'<path d="M{ray(11, 66)}A11 11 0 0 0 {ray(11, 16)}" stroke="#fff" stroke-width="1.5" stroke-linecap="round" fill="none"/><circle cx="20.6" cy="30.2" r="1.05" fill="#fff"/>'
    long = ('<g transform="rotate({} 19 19)"><path d="M18.4 17.7H30.2V17H34.8V21H30.2V20.3H18.4Z" fill="#dfae90" stroke="#63321f" stroke-width="1" stroke-linejoin="round"/><path d="M31.2 18H33.8V20H31.2Z" fill="#efc9cf"/></g>').format(n(-90 + 57.6 * k))
    short = ('<g transform="rotate({} 19 19)"><path d="M25 16.9H31.6Q33.7 17 33.7 19T31.6 21.1H25Z" fill="#fbcfa6" stroke="#5c3a16" stroke-width="1.1" stroke-linejoin="round"/><path d="M26 20.2H32.4" stroke="#e2ac84" stroke-width=".9"/>'
             '<path d="M21.6 21.4H17.2Q15.6 21.2 15.6 19.4T17.2 17.2H21.6Z" fill="#8f5a45" stroke="#5a2a20" stroke-width="1"/><path d="M17 18.4V20.2" stroke="#f0cdb4" stroke-width="1.3" stroke-linecap="round"/>'
             '<path d="M22.6 14.4H25.2Q26 14.4 26 15.2V23.8Q26 24.6 25.2 24.6H22.6Q21.8 24.6 21.8 23.8V15.2Q21.8 14.4 22.6 14.4Z" fill="#987a60" stroke="#5a3a22" stroke-width="1.1"/></g>').format(n(28.8 * k))
    return rings + shine + short + long


# ----- 带翅膀的号角 -----
NOD = [5.84, 2.79, 8.25, 1]  # 广播两帧之间差多少：移动、转、缩放


def trumpet():
    """广播用的号角，坐标照 40×35 那张（ui2.swf 位图 526）。"""
    ink = 'stroke="#663300" stroke-width="1.3" stroke-linejoin="round"'
    return (grad('m', ((0, '#b34a2a'), (.5, '#8c3b22'), (1, '#7a3218')), x1=24, y1=5, x2=30, y2=16) + glow('g', ((0, '#fff2c8', 1), (.45, '#ffd566', 1), (1, '#c87414', 1)), 14, 20.2, 3.6)
            + '<clipPath id="@c"><path d="M16.4 8.4L20 5L36.6 15L34 18.6V23.2L30 24.6L25.6 29.4Q20.6 32.8 13 32.7Q5 32.4 4.6 28.8Q4.8 26.4 7.4 26.4Q12 27 15.6 24.4Q18.8 21.4 16.4 8.4Z"/></clipPath>'
            '<path d="M16.4 8.4L20 5L36.6 15L34 18.6V23.2L30 24.6L25.6 29.4Q20.6 32.8 13 32.7Q5 32.4 4.6 28.8Q4.8 26.4 7.4 26.4Q12 27 15.6 24.4Q18.8 21.4 16.4 8.4Z" fill="#eeb14d"/><g clip-path="url(#@c)">'
            '<path d="M15.6 10L19 12.4Q24 17.4 35 17.2V19.4Q26 20.4 19.6 15.4Z" fill="#f2df57"/><path d="M24 17.2Q29 18.8 35 18.4V16.6L25 16Z" fill="#eeb14d"/>'
            '<path d="M17 13.6Q22.4 20 34.6 19.8V22Q23 22.6 17.8 16.6Z" fill="#d05a3a"/><path d="M25 19.8Q29.6 20.8 34.6 20.2V22Q29 22.2 24.4 21Z" fill="#b8322c"/>'
            '<path d="M19 19.4L21 20.4Q21.6 23 20.6 24.6L18.6 23.6Z" fill="#f2df57"/><path d="M17.6 24.4Q22 27.4 28.4 25.4L26.4 28.8Q21 28.8 16 25.8Z" fill="#d66143"/>'
            '<path d="M9.6 26.6L12.8 26.4L18 32.8H13.4Z" fill="#d66143"/><path d="M9.4 26.8L11.4 26.6L13 29L11.4 29.4Z" fill="#dd8a74"/><path d="M4.6 27L9 27L8.6 29.6L5 30Z" fill="#f2df57"/><path d="M6 26.8H8.4V28H6Z" fill="#fff"/>'
            f'<g fill="none" {ink}><path d="M17 12.6Q23.4 19.4 34.6 19M18.4 16.8Q24 22.8 33.6 22.4M20.4 24.9Q25 26 29.6 24.8M16.4 26Q20.6 29.4 25.8 29.2M9 26.4L12.6 32.6M13 26L18.2 32.4"/></g></g>'
            f'<path d="M30.4 23.4L33.6 23.6L34.2 19" fill="none" {ink}/><path d="M16.4 9L19 14M34.6 17.4L34 23.2L30.4 24.4L25.8 29.2Q20.8 32.7 13 32.7Q5 32.4 4.6 28.8Q4.8 26.4 7.4 26.4H9" fill="none" stroke="#4a2400" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"/>'
            '<path d="M15.8 5.8Q15.8 3.4 19 3.4Q25.6 4.2 31.4 8Q37.2 11.8 37.2 14.8Q37 16.8 32.4 16.6Q25.6 16 20.4 12.2Q15.8 8.6 15.8 5.8Z" fill="#f3dc86" stroke="#4a2400" stroke-width="1.4"/><path d="M17.6 7.6Q17 5.6 18.6 4.8" stroke="#fff6b8" stroke-width="1.3" fill="none" stroke-linecap="round"/><path d="M26 15Q32 16.2 35 15.4Q36.2 14.6 35.2 12.8" stroke="#fbf1a4" stroke-width="1.2" fill="none" stroke-linecap="round"/>'
            '<path d="M19.4 7.2Q20 5.8 22.6 6.2Q27.8 7.4 32 10.6Q34.8 13 34 14.2Q32.6 15.2 28.4 13.8Q22.8 11.6 20.2 9Q19.2 8 19.4 7.2Z" fill="url(#@m)" stroke="#663300" stroke-width="1.2"/>'
            # 翅膀和宝石
            '<path d="M4.4 11.4Q4.6 7.8 8.4 7.7Q12.6 8 16 11.8Q19 15.2 19.2 19.4Q18.8 23.4 16.6 25.4Q13.6 26.8 9.6 26Q5 24.4 4.8 20.8Q5 18.2 7.6 17.6Q4.4 15 4.4 11.4Z" fill="#acd0dd" stroke="#4a2400" stroke-width="1.4" stroke-linejoin="round"/>'
            '<path d="M5.8 10.8Q6.4 8.8 9 8.8Q12.6 9.2 15.6 12.8Q18 15.8 18.2 18.8Q16.6 20 13.6 17.6Q8.2 14.2 5.8 10.8ZM6 20.4Q6.4 18.8 8.4 19Q9.6 20.6 8.8 23Q6.4 23 6 20.4Z" fill="#e5efd7"/><path d="M8.6 10.4Q8.8 9.4 10.4 9.6Q13 11 14.2 13.2Q13.8 14.4 12.4 14Q9.6 12.6 8.6 10.4Z" fill="#fff"/>'
            '<circle cx="13.2" cy="21" r="2.9" fill="url(#@g)" stroke="#8a5216" stroke-width="1.3"/>')


# ----- 盾牌闪电和锤子 -----
# 盾牌移动，锤子移动、转、缩放
STRIKE = {0: (.1, -4.5, -7.5, 3.45, -14.5, .98), 1: (-.3, .2, 0, 0, 0, .988)}


def repair(k):
    """两帧：盾牌基本不动，锤子一起一落。"""
    ink = '#4a3418'
    shield = 'M25.2 7.6Q14 13.8 3.2 22.6Q2.4 31.4 7.4 40.2Q13.4 49.6 25.6 52.4Q37 49.2 42.6 40.2Q47.6 31.4 47 22.6Q36.4 13.8 25.2 7.6Z'
    head = 'M28 8.6Q31.4 4.6 36.4 3.2Q44.4 1.8 51.4 3.4Q57.6 6 58.6 13.8Q53 12.6 47.8 13.8V17.2L31.4 20.9Q28.4 15.4 28 8.6Z'
    grip = 'M39.8 18.4L47.4 16.6L49.4 28.4L51.4 38.4Q51.8 42 48.4 42.5Q45.2 42.8 44.4 39.6L42.6 28.4Z'
    bolt = 'M24.2 20.4L15.6 30.8L26.6 32.8L23.4 45L36 29.4L23.8 27.8Z'
    if k == 0:  # 锤子往左下落，盾牌往左上一点点
        plate = ('#ffee76', '#ffdf62'), ('#fcb740', '#fba63c')
    else:
        plate = ('#f0c668', '#eec070'), ('#d8913f', '#cc8a34')
    sx, sy, hx, hy, turn, size = STRIKE[k]
    move, swing = f'translate({n(sx)} {n(sy)})', f'translate({n(38 + hx)} {n(14 + hy)}) rotate({n(turn)}) scale({size:.3f}) translate(-38 -14)'
    edge = 'fill="#fffdf6" stroke="#fffdf6" stroke-width="4.8" stroke-linejoin="round"'
    return (grad('a', ((0, plate[0][0]), (1, plate[0][1])), y1=12, y2=50) + grad('b', ((0, plate[1][0]), (1, plate[1][1])), y1=12, y2=50) + grad('h', ((0, '#b9acac'), (.5, '#968787'), (1, '#a79a9c')), y1=3, y2=20) + grad('w', ((0, '#8f5a30'), (.35, '#c98f52'), (1, '#c07a3c')), y1=17, y2=40)
            + f'<g transform="{move}"><path d="{shield}" {edge}/></g><g transform="{swing}"><path d="{head}" {edge}/><path d="{grip}" {edge}/></g>'
            f'<g transform="{move}"><clipPath id="@s"><path d="{shield}"/></clipPath><g clip-path="url(#@s)"><path d="M0 0H26V56H0Z" fill="url(#@a)"/><path d="M25.4 0H50V56H25.4Z" fill="url(#@b)"/>'
            f'<path d="{shield}" fill="none" stroke="#fff3b0" stroke-width="5" stroke-opacity=".55"/></g>'
            f'<path d="M25.2 13.2Q16.4 17.6 7.8 24.8Q7.6 32 11.4 38.6Q16.4 46 25.6 48.6Q34 46 38.8 38.6Q42.6 32 42.4 24.8Q34 17.6 25.2 13.2Z" fill="none" stroke="#8a5a14" stroke-width="1.3" stroke-linejoin="round"/>'
            f'<path d="{shield}" fill="none" stroke="{ink}" stroke-width="1.6" stroke-linejoin="round"/><path d="{bolt}" fill="#ffff1e" stroke="#6a5400" stroke-width="1.4" stroke-linejoin="round"/></g>'
            f'<g transform="{swing}" stroke-linejoin="round"><path d="{grip}" fill="url(#@w)" stroke="#54301a" stroke-width="1.5"/><path d="M43.8 35.8L51 34.6L51.4 38.4Q51.8 42 48.4 42.5Q45.2 42.8 44.4 39.6Z" fill="#9b8c8a" stroke="#4a3430" stroke-width="1.3"/>'
            f'<path d="{head}" fill="url(#@h)" stroke="#4c4040" stroke-width="1.6"/><path d="M35.4 5L36.6 18.4M45.8 3.8L46.6 15.6" stroke="#6e5e5e" stroke-width="1.2" fill="none"/><path d="M31.4 8.2Q38 4.6 44.6 5M47.4 5.4Q53.4 6 56 9.8" stroke="#eadede" stroke-width="1.3" stroke-linecap="round" fill="none"/></g>')


# ----- 队长徽章：剑、星星、六片金叶，一道光从左上扫到右下 -----
SWEEP = {1: (19.4, -1, 4, 20, 3.6), 2: (25, 7, 3, 21, 3.8), 3: (30, 12.6, 4, 22.4, 3.4), 4: (31, 17.6, 4, 27, 3.6), 5: (31, 20.4, 13, 31, 3.8)}


def badge(k):
    ink = '#541e02'

    def leaf(x, y, rx, ry, a, side):
        return (f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" transform="rotate({a} {x} {y})" fill="url(#@{side})" stroke="{ink}" stroke-width="1.25"/>'
                + (f'<path d="M{n(x + (-1 if side == "l" else 1) * rx * .62)} {n(y + ry * .1)}q{n((.3 if side == "l" else -.3) * rx)} {n(ry * .5)} {n((.75 if side == "l" else -.75) * rx)} {n(ry * .55)}" stroke="#f9f0c4" stroke-width=".9" stroke-linecap="round" fill="none"/>' if ry > 2.5 else ''))

    five = 'M17 10.6L18.8 14.3L23 14.9L20 17.9L20.8 21.8L17 19.9L13.2 21.8L14 17.9L11 14.9L15.2 14.3Z'
    body = ('<path d="M15.5 6H18.5V11H15.5Z" fill="#ffb900" stroke="#541e02" stroke-width="1.2"/>' + leaf(12.8, 12.3, 2.7, 1.9, -20, 'l') + leaf(21.2, 12.3, 2.7, 1.9, 20, 'r') + leaf(9.4, 16.7, 3.6, 3, 8, 'l') + leaf(24.6, 16.7, 3.6, 3, -8, 'r')
            + leaf(10, 23.5, 3.5, 3.9, -8, 'l') + leaf(24, 23.5, 3.5, 3.9, 8, 'r')
            + '<path d="M12.7 22Q14.4 20 17 19.4Q19.6 20 21.3 22V25.6Q20.6 29.6 17 31.1Q13.4 29.6 12.7 25.6Z" fill="#fff" stroke="#541e02" stroke-width="1.3" stroke-linejoin="round"/><path d="M17.1 20.6L20.3 22.6V25.2Q19.4 27.8 17.1 28.8Z" fill="#acddfc"/>'
            f'<path d="{five}" fill="#ffc400" stroke="{ink}" stroke-width="2.9" stroke-linejoin="round"/><path d="{five}" fill="#ffc21c" stroke="#ffc21c" stroke-width=".9" stroke-linejoin="round"/><path d="M17 11.4L18.4 14.8L21.8 15.2L19.4 17.4L19.4 18.6H14.6L14.6 17.4L12.2 15.2L15.6 14.8Z" fill="#ffe14c"/><path d="M16.6 12L15.8 14.7L12.6 15.1" stroke="#fbf3cd" stroke-width=".9" fill="none" stroke-linecap="round"/>'
            '<circle cx="17" cy="4.9" r="2.45" fill="#cb2b1a" stroke="#541e02" stroke-width="1.25"/><circle cx="16.1" cy="4.4" r=".75" fill="#f3cfcb"/>')
    out = ''.join(f'<linearGradient id="@{side}" x1="{x}" x2="{X}"><stop offset="0" stop-color="#ffe14c"/><stop offset=".5" stop-color="#ffd52c"/><stop offset=".82" stop-color="#fbaa08"/><stop offset="1" stop-color="#ffbf06"/></linearGradient>' for side, x, X in (('l', 0, 1), ('r', 1, 0)))
    rim = 'M14.5 4.9A2.5 2.5 0 0 1 19.5 4.9V10.4L23.6 11.2L25 13.6Q28.4 14.6 28 17.6L27 20.4L27.6 24.6Q26.4 27.6 22.4 27L20.4 29.4L17 31L13.6 29.4L11.6 27Q7.6 27.6 6.4 24.6L7 20.4L6 17.6Q5.6 14.6 9 13.6L10.4 11.2L14.5 10.4Z'
    if 0 < k < 5:  # 外面一圈柔光越来越大、越来越淡
        out += f'<g fill="none" stroke-linejoin="round" stroke-opacity="{n((.2, .15, .11, .06)[k - 1])}">' + ''.join(f'<path d="{rim}" stroke="{c}" stroke-width="{n(w * (1 + .5 * k))}"/>' for w, c in ((5, '#cfe09a'), (4.2, '#d8e6a8'), (3.4, '#e2ebbc'), (2.6, '#eef2d0'), (1.8, '#f8f6de'), (1, '#fffbe6'))) + '</g>'
    out += body
    if k:  # 扫过的亮带，只落在徽章上
        x, y, X, Y, w = SWEEP[k]
        out += f'<clipPath id="@c"><path d="{rim}"/></clipPath><path d="M{x} {y}L{X} {Y}" stroke="#fffdf2" stroke-width="{w}" stroke-opacity=".86" clip-path="url(#@c)"/>'
    return out


# ----- 格挡、闪避：字体库里没有这种粗黑体，笔画照像素描 -----
WORDS = {
    1: ('M10 3.6H13.8L12.9 12L11.2 29H7.5L8.8 14Z|M6.2 8.9H15.3L14.7 12H5.8Z|M8.5 14L11.6 15.6L7 21.9L4.7 19.8Z|M12.3 14.4L15.7 16.6L14.2 19.4L11.6 18Z|'
        'M19.6 3.2L23.9 3.8L21.2 9L17.6 13.9L14.9 12.4L18 8Z|M20.6 6.3H29.7L28.6 10.6L24.6 15.3Q20.6 18.7 15.8 19.5L14.9 16.4Q19.4 15.2 22.3 12.6L24.9 9.5H19.6Z|M19.2 10.6L23.4 13.3L30.1 16.1L28.8 19.1L22 16.9L17.4 13.4Z|'
        'M16.3 18.9H28L27.4 29H23.5V27.5H19.3L19.2 29H15.2ZM19.8 22.1L19.6 25H23.7L23.9 22.1Z|'
        'M35.9 8.8H45.3L44.9 11.9H35.5Z|M39 3.6H43.3L41.9 14L41 25.4Q40.6 29 37 29H35.3L35.9 25.9Q37.8 26 38 24.3L38.4 13Z|M34.9 17.6L44.5 14.5L44.3 17.9L35.1 21.1Z|'
        'M50.1 3.6H54.3L53.5 14H49.9Z|M45.3 7L48.7 5.9L49.5 11.7L46.4 12.3Z|M56.9 5.5L60.1 7.2L57.7 12.1L55 11.7Z|M45.1 13.4H58.9L57.4 29H53.7L53.9 27.4H43.5L43.9 24.6H54.1L54.4 21.2H44.9L45.1 18.4H54.6L54.8 16H44.9Z',
        ((0, '#5ddcf0'), (.1, '#25dcf8'), (.2, '#18c4fb'), (.28, '#0ba9fb'), (.42, '#0a90fb'), (.58, '#0b79f6'), (.74, '#1279f0'), (.86, '#1da2ee'), (.94, '#22b4f0'), (1, '#55bfe4')), ((0, '#002c3a'), (.45, '#00206c'), (.7, '#001c5c'), (1, '#00242e'))),
    5: ('M6.4 6.3H10.3L8.7 28H4.5Z|M11.4 2.9H14.3L14.1 9.1H10.7L10.3 5Z|M16.4 4.7H28.9L27 25.6Q26.6 28.7 23 28.7H20.9L20.3 25H23.1L24.3 8.4H15.9Z|M15.3 9H19.3L17.7 16.6L12.4 24.5L9.5 22L14.1 15Z|M16 16.2L18.9 14.6L24.1 20.6L21.6 23.8Z|'
        'M36.2 3.3H39.9L39.7 10.1H36.5L35.3 6Z|M33.1 11.7H40.1L39.5 22.4L42.4 24.5H57.7L57.1 28.1H42Q38.6 27.9 37 25.7L33.4 27.7L31.5 24.8L35.5 22L35.9 15.1H32.9Z|'
        'M42 3.7H49.7L49.3 12.3H44.5L44.1 15L42.5 23.5L40 22.4Q41.6 18 41.5 13ZM44.9 6.9V9.9H46.4V6.9Z|M43.8 14.1H48.9L48.5 23.1H41.6ZM44.9 16.9V20.1H46.2V16.9Z|'
        'M53 2.9H56.3L56.7 6H52.3Z|M50 5.7H59.3V8.3H50Z|M50.7 8.2H53.3L53.1 11.9H50.9Z|M55.6 8.2H58.3L57.1 11.9H55Z|M49.8 11.9H58.1L57.9 15.1H49.6Z|M49 18.1H57.7V20.7H49Z|M52 14H55.5L54.5 24H50.9Z',
        ((0, '#93ee78'), (.1, '#78e64c'), (.2, '#5cd636'), (.36, '#3ec626'), (.52, '#2dbf10'), (.64, '#34c418'), (.76, '#55d42c'), (.86, '#6ee63c'), (.95, '#82f058'), (1, '#74d455')), ((0, '#0c3a04'), (.4, '#005a00'), (.75, '#004800'), (1, '#062c02'))),
}


def shout(no):
    strokes, fill, ink = WORDS[no]
    d = strokes.replace('|', '')
    shade = ''.join(f'<path d="{d}" stroke-width="{w}" stroke-opacity="{a}"/>' for w, a in ((1.6, .3), (3.8, .16), (6.2, .1)))
    return (grad('a', fill, y1=3, y2=29) + grad('b', ink, y1=3, y2=30) + f'<g fill="none" stroke="#101018" stroke-linejoin="round" transform="translate(2.2 3)">{shade}</g>'
            f'<path d="{d}" fill="url(#@b)" stroke="url(#@b)" stroke-width="3.5" stroke-linejoin="round"/>'  # 一笔一条，交叠的地方才不会挖空
            '<g fill="url(#@a)" fill-rule="evenodd">' + ''.join(f'<path d="{x}"/>' for x in strokes.split('|')) + '</g>')


# ----- 页游新消息角标：字一张，白边一张 -----
NEW = 'M5.6 .7H13.4L14.5 17.2L17.8 .7H22.7L18.1 25.2H10.6L9 8L5.8 25.4H.7ZM25.5 .7H37.6L36.6 6.4H28.4L27.9 9.6H36.1L35 15.7H26.6L25.9 20.3H34.6L33.4 25.4H20.7ZM39.6 .7H44L43.7 15.8L49.8 .7H55L54.8 15.8L60.2 .7H65.3L56.4 25.4H50.6L50.5 9.4L44.6 25.4H39.6Z'


def fresh():
    return (grad('a', ((0, '#ffb000'), (.16, '#ffff00'), (.45, '#ffe000'), (.75, '#ff9a00', .8), (1, '#ff6600', 0)), y1=1, y2=22) + grad('b', ((0, '#ff6600', 0), (.4, '#ffb000'), (.7, '#ffff00'), (1, '#ffee00')), y1=8, y2=24.6)
            + f'<path d="{NEW}" fill="#ff6600"/><path d="M6.2 1.4L2.8 17.6M26 1.4L21.8 21" stroke="url(#@a)" stroke-width="1.7" fill="none"/><path d="M18.4 2L16 13" stroke="#ffa800" stroke-width="1.1" fill="none"/>'
            f'<path d="M10.4 14L12 24.6M40.8 8L40.8 24.8M51.6 13L51.7 24.8" stroke="url(#@b)" stroke-width="1.7" fill="none"/><path d="{NEW}" fill="none" stroke="#330000" stroke-width="1.35" stroke-linejoin="miter"/>')


def scroll_key():
    """滚动条两头的灰箭头（ui.swf 位图 89，30×21，下边接着滑道，所以没有底线）。"""
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="30" height="21" viewBox="0 0 30 21"><path d="M.5 21V7Q.6 .5 7.4 .5H22.6Q29.4 .5 29.5 7V21Z" fill="#a39a95"/><path d="M1.6 21V7.2Q1.7 1.6 7.6 1.6H22.4Q28.3 1.6 28.4 7.2V21" fill="none" stroke="#97979d" stroke-width="1.2"/>'
            '<path d="M2.6 21V7.4Q2.8 2.6 7.8 2.6H22.2Q27.2 2.6 27.4 7.4V21" fill="none" stroke="#c0b7b4" stroke-width=".9"/><path d="M3 5.6Q3.4 3.4 5.6 2.8M24.8 2.6Q26.6 3.2 27.2 5" stroke="#fff" stroke-width="1.9" stroke-linecap="round" fill="none"/>'
            '<path d="M.5 21V7Q.6 .5 7.4 .5H22.6Q29.4 .5 29.5 7V21" fill="none" stroke="#28323c" stroke-width="1.15"/><path d="M8.4 14.6H22.6" stroke="#6b6764" stroke-width=".9"/>'
            '<path d="M14.8 3.6L21.9 13.5H7.9Z" fill="#8a8480" stroke="#28323c" stroke-width="1.35" stroke-linejoin="round"/><path d="M14.3 6.4L11 11.6" stroke="#f2eeec" stroke-width="1" stroke-linecap="round"/></svg>'), 30, 21


BITS = {
    ('hero/ui', 2338): lambda: bubble(27), **{('hero/ui', no): (lambda k=k: bubble(28, k)) for k, no in enumerate((1900, 1902, 1904), 1)},
    **{('hero/ui', no): (lambda k=k: alert(k)) for k, no in enumerate((1616, *range(1619, 1642, 2)))},
    **{('hero/ui', no): (lambda k=k: fight(k)) for k, no in enumerate((427, 429, 431, 433))},
    **{('hero/ui2', no): (lambda k=k: arrow(k)) for k, no in enumerate((64, 66, 68, 70, 72))},
    **{('hero/ui', no): (lambda k=k: click(k)) for k, no in enumerate(range(2253, 2284, 2))},
    **{('hero/ui', no): (lambda no=no: horn(no)) for no in HOLD},
    **{('hero/battle', no): (lambda k=k: dial(k)) for k, no in enumerate(range(119, 144, 2))},
    **{('hero/battle', no): (lambda no=no: shout(no)) for no in WORDS},
    ('top', 98): fresh, ('top', 99): lambda: f'<path d="{NEW}" transform="translate(3 3)" fill="#fff" stroke="#fff" stroke-width="6.4" stroke-linejoin="miter"/>',
    ('hero/ui2', 526): trumpet, ('hero/ui2', 524): lambda: '<g transform="translate({} {}) rotate({}) scale({})">'.format(*map(n, NOD)) + trumpet() + '</g>',
    ('hero/ui', 2195): lambda: repair(0), ('hero/ui', 2197): lambda: repair(1),
    **{('hero/ui', no): (lambda k=k: badge(k)) for k, no in enumerate(range(2104, 2115, 2))},
}


def turn_key():
    """勇士对话框右边翻页用的小箭头（ui.swf 位图 2375，28×27）。"""
    top = 'M3 14.9C3 11.6 7.5 6.6 10.6 3.7Q13.4 1.9 16.6 3.5C20.4 5.8 25 10.3 25.1 14.4Q25 16.3 22.8 16.2C20 15.6 18 12.1 14 12.1S8.2 15.6 5.3 16.2Q3 16.4 3 14.9Z'
    stops = ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in ((0, '#fce74a'), (.18, '#fad33f'), (.38, '#f6bb3b'), (.6, '#f39f35'), (.82, '#ee7f2e'), (1, '#d5622b')))
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="28" height="27" viewBox="0 0 28 27">'
            f'<defs><linearGradient id="a" x1="0" y1="3.4" x2="0" y2="16.2" gradientUnits="userSpaceOnUse">{stops}</linearGradient></defs>'
            f'<g fill="#e8d382" stroke="#e8d382" stroke-width="4.5" stroke-linejoin="round"><path d="{top}"/><circle cx="14" cy="20.4" r="4.1"/></g>'
            f'<path d="{top}" fill="url(#a)" stroke="#422c29" stroke-width="1.35" stroke-linejoin="round"/>'
            '<path d="M6.5 10.4L10.7 6.4" stroke="#fffbd6" stroke-width="1.15" stroke-linecap="round" fill="none"/>'
            '<circle cx="14" cy="20.4" r="4.15" fill="#ee7628" stroke="#422c29" stroke-width="1.35"/>'
            '<path d="M17.2 20.6A3.3 3.3 0 0 1 14.6 23.6" stroke="#f3ab36" stroke-width=".9" stroke-linecap="round" fill="none"/>'
            '<path d="M12.9 23.5A3.3 3.3 0 0 1 11 21.8" stroke="#d1482a" stroke-width=".8" stroke-linecap="round" fill="none"/>'
            '<ellipse cx="13" cy="18.5" rx="1.55" ry="1.15" fill="#fff" fill-opacity=".92"/></svg>'), 28, 27


DRAW = {'turn-key': turn_key, 'scroll-key': scroll_key}
