"""动画：动图、角色动作、骨骼、场景、公告条、投掷真的在动，关掉动画后真的全停。用法：motion.py 版本 [浏览器]"""
import hashlib
import sys

from common import Check, go, page

edition, browser = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else 'chromium')
c = Check(f'动画 {edition} {browser}')
page_game = edition in ('boxy', 'round')


def moving(p, box, gap=260, tries=6):
    """隔一会儿截一张，画面有变化就算在动。"""
    clip = box.bounding_box()
    seen = set()
    for _ in range(tries):
        seen.add(hashlib.md5(p.screenshot(clip=clip)).hexdigest())
        if len(seen) > 1:
            return True
        p.wait_for_timeout(gap)
    return False


def live(p, box, limit=8000):
    """动图层取到了、盖上了。"""
    try:
        box.locator('xpath=self::*[@data-live] | .//*[@data-live]').first.wait_for(timeout=limit)
        return True
    except Exception:  # noqa: BLE001
        return False


REAL = 'chrome' if browser == 'chromium' else None  # 自带的精简内核不推进图片里的动画，要用正式的 Chrome
with page(browser, channel=REAL) as p:
    def open_(route):
        go(p, route, edition)
        p.wait_for_timeout(200)
        return p.locator('.stage')

    s = open_('scene')
    look = "e => getComputedStyle(e).backgroundImage.split('url(').length - 1"
    if edition != 'mobile':
        first = s.nth(1).locator('.mk-scene').first
        first.scroll_into_view_if_needed()
        c.that(first.get_attribute('data-live') is not None and first.evaluate(look) >= 2, '场景：会动的叠着好几层')
        c.that(moving(p, first), '场景：真的在动')
        s.nth(1).get_by_role('switch').click()
        c.that(first.get_attribute('data-live') is None and '#s' in first.evaluate('e => getComputedStyle(e).backgroundImage'), '场景：关掉以后换成定住的')
        p.wait_for_timeout(300)
        c.that(not moving(p, first, tries=4), '场景：关掉以后真的不动')

    s = open_('npc').first
    if edition == 'mobile':
        c.that(live(p, s) and s.locator('canvas.mk-rig').evaluate('e => e.width > 50'), '手游角色：骨骼动画取到并盖上')
        c.that(moving(p, s.locator('canvas.mk-rig')), '手游角色：在呼吸')
        mouth = lambda: s.locator('canvas.mk-rig').evaluate("e => { const d = e.getContext('2d').getImageData(0, 0, e.width, e.height).data; let n = 0; for (let i = 3; i < d.length; i += 4) n += d[i] > 0; return n }")
        c.that(mouth() > 2000, '手游角色：画布上有内容')
        s.get_by_role('tab').nth(2).click()
        p.wait_for_timeout(400)
        c.that(s.locator('canvas.mk-rig').count() == 1 and moving(p, s.locator('canvas.mk-rig')), '手游角色：换表情后接着动')
    else:
        width = lambda: s.locator('.mk-art').first.bounding_box()['width']
        before = width()
        s.get_by_role('tab').nth(1).click()
        c.that(s.locator('.mk-felt').count() == 1 and abs(width() - before) < .5, '角色：换表情时布局不跳')

    s = open_('emote')
    c.that(live(p, s.first) or edition == 'mobile', '表情：动图盖上了')

    s = open_('clip')
    if edition != 'mobile':
        s.first.get_by_role('button', name='播放').click()
        c.that(live(p, s.first.locator('.mk-clip').nth(1)), '片段：换个 run 就播')
        wall = s.nth(1)
        shot = wall.locator('ul button').first
        shot.scroll_into_view_if_needed()
        shot.click()
        c.that(live(p, shot), '片段：点一下开播')
        try:
            shot.locator('[data-live]').wait_for(state='detached', timeout=9000)
            c.that(True, '')
        except Exception:  # noqa: BLE001
            c.that(False, '片段：播完没有回到静止')
        tabs = wall.get_by_role('tab')
        was = wall.locator('li').first.inner_text()
        tabs.nth(tabs.count() - 1).click()
        p.wait_for_timeout(400)
        n = int(tabs.nth(tabs.count() - 1).inner_text().split()[-1])
        c.that(wall.locator('li').count() == n and wall.locator('li').first.inner_text() != was, f'片段：换一组（{n} 段）')
        loop = wall.locator('ul').last.locator('li').first
        loop.scroll_into_view_if_needed()
        c.that(live(p, loop), '片段：循环的一直在播')
        word = '沙漏' if page_game else '面包'
        wall.get_by_role('searchbox').fill(word)
        p.wait_for_timeout(400)
        hit = wall.locator('li').all_inner_texts()
        c.that(len(hit) >= (4 if page_game else 1) and all(word in x for x in hit) and wall.get_by_role('tab').count() == 0, f'片段：按名字跨组找（{len(hit)} 段）')

    p.mouse.move(2, 2)  # 指针停在公告条上会让它暂停
    s = open_('broadcast')
    first = s.first.locator('.mk-cast')
    c.that(moving(p, first, gap=500, tries=8), '公告条：在滚')
    c.that(s.nth(2).locator('.mk-cast').count() == 0 or s.nth(2).locator('.mk-cast').first.wait_for(state='detached', timeout=20000) is None, '公告条：滚完一遍收起')

    if page_game:
        s = open_('throw').first
        field = s.locator('.mk-scene')
        r = field.bounding_box()
        p.mouse.click(r['x'] + r['width'] * .7, r['y'] + r['height'] * .6)
        p.wait_for_timeout(2600)
        c.that('砸中 1 次' in s.inner_text(), '投掷：扔出去砸中一次')

        s = open_('mole').first
        act = s.locator('.floor .mk-actor')
        c.that(live(p, act), '换装：摩尔画出来了')
        n = act.locator('img').evaluate('e => fetch(e.src).then((r) => r.text(), () => "").then((t) => t.length)')
        s.get_by_role('button', name='清空').click()
        p.wait_for_timeout(500)
        bare = act.locator('img').get_attribute('src')
        s.get_by_role('button', name='走', exact=True).click()
        p.wait_for_timeout(500)
        c.that(act.locator('img').get_attribute('src') != bare and moving(p, act, gap=120), '换装：走起来了')
        s.get_by_role('button', name='挥手').click()
        p.wait_for_timeout(300)
        c.that(live(p, act), f'换装：换动作（{n}）')

        s = open_('lamu').first
        act = s.locator('.floor .mk-actor')
        c.that(live(p, act), '拉姆：画出来了')
        food = s.locator('.hangers button').first
        food.click()
        c.that(food.get_attribute('aria-pressed') == 'true', '拉姆：开始吃')
        try:
            p.wait_for_function("() => ![...document.querySelectorAll('.stage')][0].querySelector('.hangers [aria-pressed=true]')", timeout=15000)
            c.that(True, '')
        except Exception:  # noqa: BLE001
            c.that(False, '拉姆：吃完没有停下来')

        s = open_('map-npc').first
        c.that(live(p, s.locator('.mk-actor').first), '地图角色：画出来了')

        s = open_('progress').nth(1)
        at = lambda look: s.locator(f'[data-look={look}]').first.evaluate("e => +getComputedStyle(e).getPropertyValue('--done')")
        up = lambda: s.locator('[data-look=snow]').first.evaluate("e => [...e.querySelectorAll('.mk-sprout')].filter((x) => !['0', '0 0'].includes(getComputedStyle(x).scale)).length")
        p.wait_for_timeout(900)
        was, grown = at('snow'), up()
        s.get_by_role('button', name='往前走').click()
        p.wait_for_timeout(160)
        mid = at('snow')
        p.wait_for_timeout(900)
        c.that(was < mid < at('snow') and up() > grown, f'雪地条：拉姆往前走，身后冒出小芽（{was:.2f} → {mid:.2f} → {at("snow"):.2f}，{grown} → {up()} 棵）')
        c.that(abs(at('cells') - .6) < .01 and abs(at('beads') - .567) < .01, f'能量格和珠串：走到整格（{at("cells")}，{at("beads")}）')
        c.that(moving(p, s.locator('[data-run]')), '雪地条：进度未知时来回走')
        s = open_('creature').first
        c.that(live(p, s), '骑宠天使：画出来了')
        s = open_('crop')
        plant = s.first.locator('.floor .mk-actor')
        c.that(live(p, plant) and plant.get_attribute('aria-label') == '苹果（长叶）', f"作物：按成长值定阶段（{plant.get_attribute('aria-label')}）")
        was = plant.locator('img').get_attribute('src')
        s.first.get_by_role('checkbox', name='生虫').check()
        p.wait_for_timeout(500)
        c.that('生虫' in plant.get_attribute('aria-label') and plant.locator('img').get_attribute('src') != was, '作物：生虫换一张画')
        s = open_('livestock')
        cow = s.first.locator('.floor .mk-actor').nth(1)
        c.that(live(p, cow) and moving(p, cow), '牧场动物：在走')
        s.first.get_by_role('switch').click()
        p.wait_for_timeout(600)
        c.that(not moving(p, cow, tries=4), '牧场动物：关掉走路就站住')
        big = cow.locator('img').bounding_box()['height']
        s.first.get_by_role('tab', name='幼年').click()
        p.wait_for_timeout(600)
        c.that(cow.locator('img').bounding_box()['height'] < big, '牧场动物：小时候个头小')
        pond = s.nth(1).locator('.mk-actor').first
        pond.scroll_into_view_if_needed()
        c.that(live(p, pond) and moving(p, pond), '池塘：鱼在跳')
        s = open_('room')
        tank_ = s.nth(3)
        tank_.scroll_into_view_if_needed()
        swim = tank_.locator('.mk-spot button.mk-actor').first
        c.that(live(p, tank_) and tank_.locator('.mk-room-bg[data-live]').count() == 1, '海底：背景会动')
        at_ = lambda: swim.locator('xpath=..').evaluate("(e) => [getComputedStyle(e).getPropertyValue('--px'), getComputedStyle(e).getPropertyValue('--py')].map(Number)")  # noqa: E731
        was = at_()
        p.wait_for_timeout(1500)
        now = at_()
        c.that(was != now and abs(now[0] - was[0]) < 140 and 50 <= now[0] <= 910, f'海底：鱼自己游（{was} → {now}）')
        swim.focus()
        was = at_()
        p.wait_for_timeout(700)
        c.that(at_() == was, '海底：选中的鱼停下来')
        lit = s.nth(2)
        lit.scroll_into_view_if_needed()
        c.that(live(p, lit) and moving(p, lit), '餐厅：灶上在冒光冒烟')
        s = open_('fish').first
        one_ = s.locator('.floor .mk-actor').first
        c.that(live(p, one_) and moving(p, one_), '海底生物：在游')
        s.get_by_role('button', name='转身').click()
        p.wait_for_timeout(250)
        c.that('scaleX(-1)' in one_.locator('img').get_attribute('style'), '海底生物：转到另一边')
        s = open_('angel')
        pet = s.first.locator('.floor .mk-actor')
        c.that(live(p, pet) and '-bud' in pet.get_attribute('class'), '乐园天使：先是花苞')
        water = s.first.get_by_role('button', name='浇水')
        for _ in range(4):
            water.click()
        p.wait_for_timeout(700)
        c.that(live(p, pet) and '勇者灰灰' == pet.get_attribute('aria-label') and moving(p, pet), '乐园天使：长大了会动')
        deer = s.nth(1).locator('.floor .mk-actor').first
        deer.scroll_into_view_if_needed()
        p.wait_for_timeout(900)
        was = deer.locator('img').get_attribute('src')
        s.nth(1).get_by_role('button', name='上', exact=True).click()
        p.wait_for_timeout(900)
        c.that(deer.locator('img').get_attribute('src') != was and moving(p, deer), '乐园天使：换方向走')

    if edition == 'hero':
        s = open_('spirit').first
        act = s.locator('.floor .mk-actor').first
        c.that(live(p, act) and moving(p, act), '精灵：待机在动')
        s.locator('button').nth(1).click()
        p.wait_for_timeout(400)
        now = act.locator('img').get_attribute('src')
        p.wait_for_timeout(4200)
        c.that(act.locator('img').get_attribute('src') != now, '精灵：出完招回到待机')

        s = open_('progress').nth(1)
        at = lambda look: s.locator(f'[data-look={look}] > .mk-head').first.evaluate("e => e.offsetLeft / e.offsetParent.offsetWidth")
        hits = lambda: s.locator('[data-look=forge] > .mk-head > .mk-art').first.evaluate("e => e.getAnimations().length")
        p.wait_for_timeout(900)
        was = at('forge'), at('brew')
        c.that(hits() == 0, '锻造条：数值不变时锤子歇着')
        s.get_by_role('button', name='敲一锤').click()
        p.wait_for_timeout(160)
        mid, busy = at('forge'), hits()
        p.wait_for_timeout(900)
        c.that(busy > 0 and was[0] < mid < at('forge') and hits() == 0, f'锻造条：锤子边敲边走，到了就停（{was[0]:.2f} → {mid:.2f} → {at("forge"):.2f}）')
        c.that(at('brew') > was[1] + .1, '配药条：十字跟着走')
        c.that(moving(p, s.locator('[data-run]')), '锻造条：进度未知时一直在敲')

        s = open_('ready-go').first
        s.get_by_role('button', name='三二一').click()
        p.wait_for_timeout(300)
        c.that(s.locator('[data-look=countdown] [data-live]').count() == 1, '倒数开场：三二一开播')
        s.get_by_role('button', name='三二一').wait_for(timeout=9000)

    s = open_('dialogue').first
    if edition == 'mobile':
        c.that(live(p, s), '对话：说话时角色在动')
    c.that(not p.errors, f'控制台报错：{[e for e in p.errors][:3]}')

with page(browser, channel=REAL, reduced_motion='reduce') as p:  # 系统要求减弱动态效果
    go(p, 'npc' if edition == 'mobile' else 'scene', edition)
    p.wait_for_timeout(900)
    c.that(p.locator('.stage [data-live]').count() == 0 and p.locator('canvas.mk-rig').count() == 0, '减弱动态效果：全部停在静止画面')
c.done()
