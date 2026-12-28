"""键盘与交互：每个可操作组件走一遍真实流程。用法：keys.py 版本 [浏览器] [第几段 1|2|3]"""
import sys
import tempfile
from pathlib import Path

from common import Check, go, page

edition, browser, part = (sys.argv[1:] + ['chromium', ''][len(sys.argv) - 2:])[:3]
c = Check(f'键盘与交互 {edition} {browser}' + (f' 第 {part} 段' if part else ''))
with page(browser, reduced_motion='reduce') as p:
    def open_(route):
        go(p, route, edition)
        p.wait_for_timeout(120)
        return p.locator('.stage')

    def key(*ks):
        for k in ks:
            p.keyboard.press(k)
        p.wait_for_timeout(60)

    focus = lambda: p.evaluate('document.activeElement?.getAttribute("aria-label") || document.activeElement?.textContent || document.activeElement?.tagName')

    if part in ('', '1'):
        s = open_('tabs').first
        s.get_by_role('tab', name='装扮').focus(); key('ArrowRight')
        c.that(s.get_by_role('tab', name='道具').get_attribute('aria-selected') == 'true', '页签：右方向键切换')
        key('ArrowRight', 'ArrowRight')
        c.that(s.get_by_role('tab', name='装扮').get_attribute('aria-selected') == 'true', '页签：跳过禁用项并循环')
        key('End'); c.that('礼物' in focus(), '页签：End 到最后一个可用')

        s = open_('dropdown').first
        btn = s.get_by_role('button', name='物品操作'); btn.focus(); key('ArrowDown')
        c.that(p.get_by_role('menu').is_visible() and '使用' in focus(), '下拉菜单：下方向键打开并聚焦第一项')
        key('ArrowDown', 'ArrowDown'); c.that('丢弃' in focus(), '下拉菜单：跳过禁用项')
        key('Escape'); c.that(p.get_by_role('menu').count() == 0 and '物品操作' in focus(), '下拉菜单：Esc 关闭并还回焦点')
        btn.click(); p.get_by_role('menuitem', name='送给好友').click(); c.that('选了：赠送' in s.inner_text(), '下拉菜单：点选')

        s = open_('select').first
        box = s.get_by_role('combobox').nth(1); box.focus(); key('ArrowDown', 'ArrowDown', 'Enter')
        c.that('胡萝卜' in box.inner_text(), '选择框：方向键加回车选中')
        p.keyboard.type('n'); p.wait_for_timeout(60); c.that('南瓜' in box.inner_text(), '选择框：拼音首字母定位'); p.wait_for_timeout(650)
        p.keyboard.type('hl'); p.wait_for_timeout(60); c.that('胡萝卜' in box.inner_text(), '选择框：连按两个首字母'); p.wait_for_timeout(650); p.keyboard.type('n')
        key('Enter', 'Escape'); c.that(p.get_by_role('listbox').count() == 0 and '南瓜' in box.inner_text(), '选择框：Esc 放弃')
        box.click(); p.mouse.click(5, 500); p.wait_for_timeout(60); c.that(p.get_by_role('listbox').count() == 0, '选择框：点外面关闭')

        s = open_('number-input').first
        n = s.get_by_role('spinbutton').first; n.focus(); key('ArrowUp'); c.that(n.input_value() == '4', '数字：上方向键加一')
        n.fill('99'); key('Enter'); c.that(n.input_value() == '12', '数字：超过最大值收回')
        n.fill('abc'); key('Tab'); c.that(n.input_value() == '12', '数字：乱输还原')
        half = s.get_by_role('spinbutton').nth(1); half.focus(); key('ArrowUp'); c.that(half.input_value() == '3', '数字：小数步长不产生误差')
        s.get_by_role('button', name='减少').first.click(); c.that(n.input_value() == '11', '数字：点减号')

        s = open_('radio-group').first
        s.get_by_label('每天两次').focus(); key('ArrowUp'); c.that(s.get_by_label('每天一次').is_checked(), '单选：方向键切换')
        s = open_('checkbox').nth(1)
        s.get_by_label('全选').check(); c.that(all(s.get_by_label(x).is_checked() for x in ('浇水', '除虫', '收获')), '复选组：全选')
        s.get_by_label('除虫').focus(); key('Space')
        c.that(s.get_by_label('全选').evaluate('e => e.indeterminate'), '复选组：部分选中状态')
        s = open_('switch').first
        s.get_by_role('switch').nth(1).focus(); key('Space'); c.that(s.get_by_role('switch').nth(1).is_checked(), '开关：空格打开')
        s = open_('slider').first
        r = s.get_by_role('slider').first; r.focus(); key('ArrowRight', 'ArrowRight'); c.that(r.input_value() == '42', '滑动条：方向键')
        key('End'); c.that(r.get_attribute('aria-valuetext') == '100%', '滑动条：End 到最大，读数带单位')
        s = open_('rate').first
        r = s.get_by_role('slider').first; r.focus(); key('ArrowRight'); c.that(r.get_attribute('aria-valuenow') == '4', '评分：方向键')
        key('2'); c.that(r.get_attribute('aria-valuenow') == '2', '评分：数字键直接打分')
        h = s.get_by_role('slider').nth(1); h.focus(); key('ArrowLeft'); c.that(h.get_attribute('aria-valuenow') == '2', '评分：半颗步进')

        s = open_('date-picker').first
        b = s.locator('button').first; b.focus(); key('ArrowDown'); p.wait_for_timeout(80); c.that('12 月 27 日' in focus(), '日期：打开后聚焦当天')
        key('ArrowRight', 'ArrowRight', 'ArrowRight', 'ArrowRight', 'ArrowRight'); c.that('2027 年 1 月 1 日 周五' in focus(), '日期：方向键跨月跨年且星期正确')
        key('PageUp', 'Enter'); c.that('2026 年 12 月 1 日 周二' in b.inner_text() and p.evaluate('document.activeElement?.getAttribute("aria-haspopup")') == 'dialog', '日期：选中后关闭并还回焦点')
        s.locator('button').nth(1).click(); c.that(p.get_by_role('gridcell', name='12 月 31 日').is_enabled(), '日期：范围内可选')
        p.get_by_role('button', name='下个月').click(); c.that(p.get_by_role('gridcell', name='1 月 5 日').is_disabled(), '日期：超出范围不可选')

    if part in ('', '2'):
        s = open_('collapse').first
        h = s.get_by_role('button', name='忘记浇水'); h.focus(); key('Enter'); c.that(h.get_attribute('aria-expanded') == 'true', '折叠：回车展开')
        c.that(s.get_by_role('button', name='种子怎么来').get_attribute('aria-expanded') == 'true', '折叠：可以同时展开多个')
        s = open_('table').first
        s.get_by_role('button', name='作物').click(); c.that(s.get_by_role('columnheader', name='作物').get_attribute('aria-sort') == 'ascending', '表格：点表头排序')
        s.get_by_label('全选').check(); c.that(s.locator('tbody tr[data-on]').count() == 3, '表格：全选')
        s = open_('pagination').first
        s.get_by_role('button', name='下一页').click(); c.that(s.get_by_role('button', name='第 5 页').get_attribute('aria-current') == 'page', '翻页：下一页')
        s = open_('carousel').first
        s.get_by_role('button', name='下一页').click(); c.that(s.get_by_role('button', name='第 2 页').get_attribute('aria-current') == 'true', '走马灯：下一页'); s.get_by_role('button', name='下一页').focus(); key('ArrowLeft')
        c.that(s.get_by_role('button', name='第 1 页').get_attribute('aria-current') == 'true', '走马灯：方向键')

        s = open_('tooltip').first
        tab = 'Alt+Tab' if browser == 'webkit' else 'Tab'  # Safari 要按住 Option 才会停在按钮上
        s.locator('button').first.focus(); p.keyboard.press('Shift+' + tab); key(tab); c.that(p.get_by_role('tooltip').count() == 1, '提示：键盘聚焦时出现')
        key('Escape'); c.that(p.get_by_role('tooltip').count() == 0, '提示：Esc 收起')
        s = open_('popover').first
        s.locator('button').first.focus(); key('Enter'); c.that('加好友' in focus(), '气泡卡片：打开后聚焦里面'); key('Escape'); c.that('查看名片' in focus(), '气泡卡片：Esc 还回焦点')

        s = open_('modal')
        t = s.first.get_by_role('button', name='领取见面礼'); t.focus(); key('Enter'); p.wait_for_timeout(150)
        c.that(p.locator('dialog[open]').count() == 1, '对话框：打开')
        key('Tab', 'Tab', 'Tab', 'Tab', 'Tab')
        c.that(p.evaluate('!!document.activeElement.closest("dialog") || document.activeElement === document.body'), '对话框：焦点不跑出去')
        key('Escape'); p.wait_for_timeout(120); c.that(p.locator('dialog[open]').count() == 0 and '领取见面礼' in focus(), '对话框：Esc 关闭并还回焦点')
        t.click(); p.wait_for_timeout(120); p.mouse.click(8, 8); p.wait_for_timeout(120); c.that(p.locator('dialog[open]').count() == 0, '对话框：点遮罩关闭')
        s.nth(1).get_by_role('button', name='改名').click(); p.wait_for_timeout(120); p.locator('dialog[open]').get_by_role('combobox').click(); p.wait_for_timeout(60); key('Escape')
        c.that(p.locator('dialog[open]').count() == 1 and p.get_by_role('listbox').count() == 0, '对话框里的选择框：Esc 只关最上面一层')
        p.locator('dialog[open]').get_by_role('button', name='关闭').click(); p.wait_for_timeout(330)
        s.nth(2).get_by_role('button', name='丢弃物品').click(); p.wait_for_timeout(120); p.locator('dialog[open]').get_by_role('button', name='丢掉').click(); p.wait_for_timeout(120)
        c.that(p.get_by_text('已丢掉').is_visible(), '确认框：返回结果并弹出提示')

        s = open_('toast')
        s.first.get_by_role('button', name='普通').click(); c.that(p.get_by_text('已保存').is_visible(), '提示：弹出')
        p.wait_for_timeout(3800); c.that(p.get_by_text('已保存').count() == 0, '提示：到时间自动消失')
        s.first.get_by_role('button', name='带操作').click(); p.get_by_role('button', name='撤销').click(); c.that(p.get_by_text('南瓜回来了').is_visible(), '提示：附带操作')

        s = open_('upload').first
        with tempfile.TemporaryDirectory() as d:
            good, bad, big = Path(d) / '合影.png', Path(d) / '说明.txt', Path(d) / '太大.png'
            good.write_bytes(bytes.fromhex('89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000d49444154789c6360f8cfc0f01f0005000201a5f645400000000049454e44ae426082'))
            bad.write_text('x'); big.write_bytes(b'0' * 2_200_000)
            s.locator('input[type=file]').set_input_files([str(good), str(bad), str(big)]); p.wait_for_timeout(200)
            text = s.inner_text()
            c.that('上传中' in text, '上传：显示进度'); c.that('文件类型不支持' in text, '上传：拦住错误类型'); c.that('超过 2.0 MB' in text, '上传：拦住过大文件')
            p.wait_for_timeout(1400); c.that('已上传' in s.inner_text(), '上传：完成')
            s.get_by_role('button', name='移除 合影.png').click(); c.that('合影.png' not in s.inner_text(), '上传：移除')

        s = open_('field').nth(1)
        s.get_by_role('button', name='提交').click(); p.wait_for_timeout(100); c.that(p.get_by_text('青团，园丁，种菜').is_visible(), '表单：原生提交能拿到全部控件的值')
        s = open_('backpack').first
        s.get_by_role('button', name='橙色果实' if edition == 'hero' else '南瓜').first.focus(); key('ArrowDown'); c.that(any(w in focus() for w in ('铃铛', '魔法书', '白宝书', '摇铃兔精灵蛋')), '背包：下方向键到下一行'); key('Enter')
        c.that(p.evaluate('document.activeElement.getAttribute("aria-pressed")') == 'true', '背包：回车选中')
        s = open_('npc').nth(1)
        box = s.get_by_role('searchbox')
        if edition == 'hero':  # 勇士是另一拨角色
            box.fill('琪琪'); p.wait_for_timeout(80)
            c.that(s.locator('li').count() and all('琪琪' in t for t in s.locator('li b').all_text_contents()), '角色：按名字找')
        else:
            box.fill('PuTi'); p.wait_for_timeout(80)
            c.that(s.locator('li').count() and all('菩提' in t for t in s.locator('li b').all_text_contents()), '角色：按拼音找')
            box.fill('么么'); p.wait_for_timeout(80); c.that(s.locator('li').count() and all('么么' in t for t in s.locator('li b').all_text_contents()), '角色：按名字找')
        box.fill('没有这个人'); p.wait_for_timeout(80); c.that(s.locator('li').count() == 0 and '0 位' in s.inner_text(), '角色：找不到')
    if part in ('', '2'):
        s = open_('item').nth(1)
        box = s.get_by_role('searchbox'); word = '宝石' if edition == 'hero' else '南瓜'; box.fill(word); p.wait_for_timeout(120)
        c.that(s.locator('li b').count() and all(word in t for t in s.locator('li b').all_text_contents()), '物品图鉴：按名字找')
        s.locator('li button').first.click(); p.wait_for_timeout(120); c.that(p.get_by_text('已复制 <Item').count() > 0, '物品图鉴：点一下复制')
        box.fill(''); p.wait_for_timeout(120); s.get_by_role('combobox').click(); p.get_by_role('option').nth(1).click(); p.wait_for_timeout(120)
        c.that(0 < int(s.locator('output').inner_text().split()[0]) < 8000, '物品图鉴：按分类筛')
        if edition != 'hero':  # 勇士没有名片原件
            s = open_('name-card').first
            before = s.locator('.mk-idcard').inner_html(); s.get_by_role('combobox').focus(); key('ArrowDown', 'ArrowDown', 'Enter')
            c.that(s.locator('.mk-idcard').inner_html() != before, '名片：换主题')
        s = open_('dialogue').first
        for _ in range(2):
            s.get_by_role('button', name='下一句').click(); p.wait_for_timeout(60)
        c.that(s.get_by_role('group', name='选择').get_by_role('button').count() == 3 and s.get_by_role('button', name='下一句').count() == 0, '角色对话：说完给出选择')
        if edition == 'hero':
            s.get_by_role('button', name='上一句').click(); p.wait_for_timeout(60)
            c.that('草帽' in s.inner_text() and s.get_by_role('group', name='选择').count() == 0, '角色对话：能翻回上一句'); s.get_by_role('button', name='下一句').click(); p.wait_for_timeout(60)
        s.get_by_role('button', name='买点种子').click(); p.wait_for_timeout(60); c.that('南瓜' in s.inner_text(), '角色对话：选了以后回调')
        s = open_('sign-in').first
        done = (lambda: s.get_by_role('img', name='已领奖').count()) if edition == 'hero' else (lambda: s.get_by_label('已领取').count())
        s.locator('button:enabled').first.click(); p.wait_for_timeout(60); c.that(done() == 4, f'签到：盖章（{done()}）')
        s = open_('wheel').first
        s.get_by_role('button', name='抽奖').click(); p.wait_for_timeout(400); c.that('抽中' in s.get_by_role('status').inner_text(), '转盘：转完报出奖品')
        s = open_('countdown').first
        s.get_by_role('button').click(); p.wait_for_timeout(5400); c.that('00:00:00' in s.inner_text() and p.get_by_text('作物熟了').is_visible(), '倒计时：归零触发')
    if part in ('', '2'):
        s = open_('tour').first
        s.get_by_role('button', name='开始引导').click(); p.wait_for_timeout(120)
        for _ in range(2):
            p.get_by_role('button', name='下一步').click()
        p.get_by_role('button', name='完成').click(); p.wait_for_timeout(120); c.that(p.locator('dialog[open]').count() == 0, '新手引导：走完关闭')
    if part in ('', '3') and edition == 'hero':
        # 勇士没有卡牌、数字、播放器那套，它有自己的精灵图鉴
        s = open_('spirit').filter(has=p.get_by_role('searchbox')).first
        s.get_by_role('searchbox').fill('植物'); p.wait_for_timeout(250)
        c.that(0 < s.locator('li').count() < 60 and '植物' in s.locator('li').first.inner_text(), '精灵：按种族找')
        s.get_by_role('searchbox').fill('吉普豆叶'); p.wait_for_timeout(250)
        c.that(s.locator('li').count() == 1, '精灵：按名字找')
        s.get_by_role('searchbox').fill('没有这个东西'); p.wait_for_timeout(250)
        c.that(s.locator('li').count() == 0 and p.get_by_text('没找到').count() == 1, '精灵：找不到时说一声')
        s = open_('npc').first
        s.get_by_role('combobox').click(); p.get_by_role('option').nth(3).click(); p.wait_for_timeout(200)
        c.that(s.locator('.mk-art').count() >= 1, '勇士角色：换人换图')
    elif part in ('', '3'):
        p.add_init_script("window.__played = []; const go = HTMLMediaElement.prototype.play; HTMLMediaElement.prototype.play = function () { window.__played.push(this.currentSrc || this.src); return go.call(this) }")
        p.reload()
        mobile = edition == 'mobile'
        s = open_('flip-card')
        card = s.first.locator('.mk-flip-card').first; card.focus(); key('Enter')
        c.that(card.get_attribute('aria-pressed') == 'true' and card.get_attribute('aria-label') == '一颗星星', '翻牌：回车翻开并报出牌面')
        key('Space'); c.that(card.get_attribute('aria-label') == '没翻开的牌', '翻牌：再按盖回去')
        pairs = s.nth(2).locator('.mk-flip-card')
        for a, b in ((0, 2), (1, 5), (3, 6), (4, 7)):
            pairs.nth(a).click(); pairs.nth(b).click(); p.wait_for_timeout(900)
        c.that(p.get_by_text('全部配对').is_visible(), '翻牌：配对玩法走得通')
        if mobile:
            s = open_('crystal-ball').first
            s.get_by_role('button', name='占卜').click(); p.wait_for_timeout(150); c.that('正在占卜' in s.get_by_role('status').inner_text(), '水晶球：占卜时有提示')
            p.wait_for_timeout(1700); c.that(len(s.get_by_role('status').inner_text()) > 4 and s.locator('.mk-crystal-b [aria-label*="符文"]').count() == 1, '水晶球：给出符文和预言')
        else:
            s = open_('dice'); one = s.nth(2).locator('.mk-dice'); one.focus(); key('Enter'); p.wait_for_timeout(200)
            c.that(one.get_attribute('aria-busy') == 'true', '骰子：回车掷出去'); key('Enter'); p.wait_for_timeout(2700)
            c.that(one.get_attribute('aria-label') == '掷骰子（6 点）' and s.nth(2).get_by_role('status').inner_text() == '6 点', f"骰子：停在定好的点数（{one.get_attribute('aria-label')}）")
            pair = s.nth(1); pair.locator('.mk-dice').first.click(); pair.locator('.mk-dice').nth(1).click(); p.wait_for_timeout(2900)
            got = [int(x.split('（')[1].split()[0]) for x in pair.locator('.mk-dice').evaluate_all('a => a.map((e) => e.ariaLabel)')]; c.that(f'{sum(got)} 点' == pair.locator('output').inner_text(), f'骰子：两颗加起来（{got}）')
            s = open_('crop').nth(2); s.get_by_role('searchbox').fill('浆果'); p.wait_for_timeout(300); got = s.locator('li b').all_inner_texts(); c.that(len(got) >= 6 and all('浆果' in x for x in got), f'作物：按名字找（{len(got)}）')
            s.locator('li button').first.click(); p.wait_for_timeout(100); c.that(p.get_by_text('已复制 <Crop').count() > 0, '作物：点一下复制')
            s = open_('livestock').nth(2); s.get_by_role('combobox').click(); p.get_by_role('option', name='池塘').click(); p.wait_for_timeout(300); c.that(s.locator('li').count() == 17 and '收' in s.locator('li').first.inner_text(), f"牧场动物：只看池塘（{s.locator('li').count()}）")
            s = open_('angel').nth(2); s.get_by_role('searchbox').fill('怪气球'); p.wait_for_timeout(300); c.that(s.locator('li').count() == 7, f"乐园天使：按名字找（{s.locator('li').count()}）")
            s.get_by_role('searchbox').fill(''); s.get_by_role('combobox').click(); p.get_by_role('option', name='种子').click(); p.wait_for_timeout(300); c.that(s.locator('li').count() == 127 and '50% 爱莲娜' in s.locator('li').first.inner_text(), '乐园天使：种子写明会长成谁')
            s = open_('room').first; bed = s.get_by_role('button', name='宫廷爱心床'); bed.focus(); key('ArrowRight', 'Shift+ArrowDown')
            c.that('左 245，上 373' in bed.get_attribute('aria-label'), f"布置小屋：方向键挪（{bed.get_attribute('aria-label')}）")
            was = bed.locator('img').get_attribute('src'); key('r'); p.wait_for_timeout(400); c.that(bed.locator('img').get_attribute('src') != was, '布置小屋：R 转向'); n = s.locator('.mk-spot').count(); key('Delete'); c.that(s.locator('.mk-spot').count() == n - 1, '布置小屋：删除键收走')
            stool = s.get_by_role('button', name='宫廷爱心凳'); b = stool.bounding_box(); r = s.locator('.mk-room').bounding_box(); x, y = b['x'] + b['width'] / 2, b['y'] + b['height'] / 2
            p.mouse.move(x, y); p.mouse.down(); p.mouse.move(x + 70, y - 35, steps=4); c.that(s.locator('.mk-spot[data-drag]').count() == 1, '布置小屋：拖起来'); p.mouse.up(); k = 960 / r['width']
            c.that(f'左 {round(560 + 70 * k)}，上 {round(500 - 35 * k)}' in stool.get_attribute('aria-label'), f"布置小屋：拖到哪儿算哪儿（{stool.get_attribute('aria-label')}）")
            lamp = s.get_by_role('button', name='皇冠台灯'); b = lamp.bounding_box(); x, y = b['x'] + b['width'] / 2, b['y'] + b['height'] / 2; was = lamp.locator('img').get_attribute('src')
            p.mouse.move(x, y); p.mouse.down(); p.mouse.move(x + 20, y, steps=2); key('ArrowUp'); p.wait_for_timeout(400); c.that(lamp.locator('img').get_attribute('src') != was, '布置小屋：拖着按 ↑ 开灯'); p.mouse.move(r['x'] + r['width'] + 40, y, steps=3); n = s.locator('.mk-spot').count(); p.mouse.up(); c.that(s.locator('.mk-spot').count() == n - 1, '布置小屋：拖出去就收走')
            s.get_by_role('button', name='拿出猫咪电视机').click(); c.that(s.locator('.mk-spot').count() == n, '布置小屋：从仓库拿出来'); s.get_by_role('switch', name='布置').click(); tv = s.get_by_role('button', name='猫咪电视机（第'); tv.click(); c.that('第 2 种样子' in tv.get_attribute('aria-label'), '布置小屋：平时点一下打开')
            s = open_('furniture').nth(1); s.get_by_role('searchbox').fill('沙发'); p.wait_for_timeout(300); c.that(s.locator('li').count() > 20 and all('沙发' in x for x in s.locator('li b').all_inner_texts()), f"家具：按名字找（{s.locator('li').count()}）"); s.get_by_role('searchbox').fill(''); s.get_by_role('combobox', name='摆在哪儿').click(); p.get_by_role('option', name='海底').click(); p.wait_for_timeout(300); c.that('39 件' == s.locator('output').inner_text(), f"家具：只看海底（{s.locator('output').inner_text()}）")
            s = open_('dish').nth(1); dish = s.locator('.mk-actor'); s.get_by_role('slider').focus(); key('End'); c.that('烧糊' in dish.get_attribute('aria-label'), '菜：烧太久就糊'); key('Home'); c.that('烧着' in dish.get_attribute('aria-label'), '菜：刚下锅')
            s = open_('newspaper').first; tab = lambda n: s.get_by_role('tab', name=n); tab('头版').focus(); key('ArrowRight'); c.that(tab('活动').get_attribute('aria-selected') == 'true' and focus() == '活动' and '看鱼' in s.get_by_role('tabpanel').inner_text(), '时报：方向键换页签')
            key('End'); c.that(s.get_by_role('button', name='下一版').is_disabled() and tab('天气').get_attribute('aria-selected') == 'true', '时报：到最后一版不能再翻'); s.get_by_role('button', name='上一版').click(); c.that(tab('招工').get_attribute('aria-selected') == 'true', '时报：点上一版')
            s.get_by_role('combobox').click(); p.get_by_role('option', name='单张旧报').click(); old = s.locator('.mk-news'); w = old.bounding_box()['width']; s.get_by_role('button', name='下一版').click(); p.wait_for_timeout(100); c.that(old.bounding_box()['width'] > w * 1.8 and s.get_by_role('region').get_attribute('aria-label') == '活动，第 2 版，共 6 版', '时报：旧报纸翻开成两页宽')
            s = open_('tarot')
            s.first.get_by_role('button', name='翻牌', exact=True).click(); p.wait_for_timeout(120)
            title = s.first.locator('.mk-flip-card').get_attribute('aria-label')
            c.that(title[-2:] in ('正位', '逆位') and title in s.first.locator('p').inner_text(), '塔罗：翻开后牌名与解读一致')
            before = s.first.locator('p').inner_text(); s.first.get_by_role('tab', name='健康').click(); c.that(s.first.locator('p').inner_text() != before, '塔罗：换一方面看')
            s.nth(1).get_by_role('button', name='洗牌').click(); p.wait_for_timeout(80); c.that(s.nth(1).locator('.mk-flip-card[data-open]').count() == 0, '塔罗：洗牌后都是盖着的')
        s = open_('collect-card').nth(1)
        s.get_by_role('button').first.focus(); key('Enter'); c.that('已装备' in focus() and s.get_by_role('button', name='已装备').count() == 1, '收集卡：回车装备，且只有一张')
        c.that(p.locator('.stage').nth(2).get_by_role('img', name='还没得到').count() == 2, '收集卡：没得到的不透露名字')
        s = open_('digits').nth(1)
        s.get_by_role('button', name='得分').click(); c.that(s.get_by_role('img', name='000145').count() == 1, '图字数字：补零并跟着变')
        s = open_('ready-go').first
        go_ = s.get_by_role('button', name='READY GO')
        go_.click(); p.wait_for_timeout(100); c.that(s.get_by_role('status').inner_text() == ('三' if mobile else '准备，开始'), '倒数开场：读屏念出第一拍')
        p.wait_for_timeout(3700 if mobile else 1900); c.that(go_.is_visible() and s.locator('.mk-ready').count() == 0, '倒数开场：数完收起')

        s = open_('music-player')
        box = s.first.locator('.mk-pl'); box.locator('button[data-main]:not([disabled])').wait_for(); p.wait_for_timeout(500)
        name = lambda: box.locator('.mk-pl-t b').inner_text()
        first = name(); play = box.get_by_role('button', name='播放'); play.focus(); key('Enter'); p.wait_for_timeout(700)
        c.that(box.get_by_role('button', name='暂停').count() == 1 and box.locator('audio').evaluate('a => !a.paused && a.currentTime > 0'), '播放器：回车开始放')
        box.get_by_role('button', name='下一首').click(); p.wait_for_timeout(700); c.that(name() != first and box.locator('audio').evaluate('a => !a.paused'), '播放器：下一首接着放')
        box.get_by_role('button', name='暂停').click(); p.wait_for_timeout(60); c.that(box.locator('audio').evaluate('a => a.paused'), '播放器：暂停')
        seek = box.get_by_role('slider', name='播放进度'); seek.evaluate('e => { e.focus() }'); key('Home', 'ArrowRight', 'ArrowRight', 'ArrowRight')
        c.that('3 秒' in seek.get_attribute('aria-valuetext') and abs(box.locator('audio').evaluate('a => a.currentTime') - 3) < 1, '播放器：方向键快进')
        box.get_by_role('button', name='静音').click(); c.that(box.locator('audio').evaluate('a => a.muted') and box.get_by_role('slider', name='音量').input_value() == '0', '播放器：静音')
        box.get_by_role('button', name='取消静音').click(); c.that(not box.locator('audio').evaluate('a => a.muted'), '播放器：取消静音')
        lib = s.nth(1); lib.locator('.mk-pl').wait_for(); word = '城堡'; lib.get_by_role('searchbox').fill(word); p.wait_for_timeout(300)
        rows = lib.locator('.mk-pl-list button'); c.that(0 < rows.count() < 40 and all(word in t for t in rows.all_text_contents()), '播放器：按曲名地名找')
        rows.nth(1).click(); p.wait_for_timeout(500); c.that(rows.nth(1).get_attribute('aria-current') == 'true' and lib.locator('audio').evaluate('a => !a.paused'), '播放器：点曲目表直接放')

        s = open_('sound'); played = lambda: p.evaluate('window.__played.splice(0).map((u) => decodeURI(u).split("/").pop().split(/[.?-]/)[0])')
        played(); s.first.get_by_role('button', name='按钮', exact=True).click(); p.wait_for_timeout(80); c.that(played() == ['click'], '音效：按键出声')
        s.first.get_by_role('button', name='失败提示').click(); p.wait_for_timeout(200); got = played(); c.that(got[0] == 'click' and got[1:] == (['notice'] if mobile else ['fail']), f'音效：失败提示出声 {got}')
        s.first.get_by_role('switch').click(); p.wait_for_timeout(60); played(); s.first.get_by_role('button', name='按钮', exact=True).click(); p.wait_for_timeout(80); c.that(played() == [], '音效：关掉就安静')
        s.nth(1).get_by_role('button').nth(2).click(); p.wait_for_timeout(80); c.that(played() == ['close'], '音效：单独试听')
        if not mobile:  # 摩灵只有页游有
            s = open_('creature').filter(has=p.get_by_role('searchbox')).first
            s.get_by_role('searchbox').fill('普蓝'); p.wait_for_timeout(200); c.that(s.locator('li').count() == 3, '摩灵：按名字找')
            s.locator('li button').first.click(); p.wait_for_timeout(100); c.that(p.get_by_text('已复制 <Creature').count() > 0, '摩灵：点一下复制')
            s.get_by_role('searchbox').fill(''); s.get_by_role('combobox').click(); p.get_by_role('option', name='骑宠').click(); p.wait_for_timeout(250); c.that(100 < s.locator('li').count() < 200 and '幼年' in s.locator('li').first.inner_text(), '摩灵：按种类筛')
    if part in ('', '3') and edition == 'hero':  # 勇士的按键经过一声、按下一声
        p.add_init_script("window.__played = []; const go = HTMLMediaElement.prototype.play; HTMLMediaElement.prototype.play = function () { window.__played.push(this.currentSrc || this.src); return go.call(this) }")
        p.reload(); s = open_('sound'); played = lambda: p.evaluate('window.__played.splice(0).map((u) => decodeURI(u).split("/").pop().split(/[.?]/)[0].replace(/-[A-Za-z0-9_]{8}$/, ""))')
        one = s.first.get_by_role('button', name='按钮', exact=True); played(); one.hover(); p.wait_for_timeout(80); c.that(played() == ['hover'], '音效：经过出声')
        one.click(); p.wait_for_timeout(80); got = played(); c.that(got == ['click'], f'音效：按下出声 {got}')
        one.focus(); played(); key('Enter'); p.wait_for_timeout(80); got = played(); c.that(got == ['click'], f'音效：键盘按也出声 {got}')
        s.first.get_by_role('button', name='成功提示').click(); p.wait_for_timeout(200); got = played(); c.that(got[-1:] == ['success'], f'音效：完成任务的提示音 {got}')
        talk = s.nth(3); talk.get_by_role('button', name='从头再说').click(); p.wait_for_timeout(120); got = played(); c.that(got == ['hover', 'click', 'boy'], f'音效：对话一开口先打招呼 {got}')
        talk.get_by_role('button', name='下一句').click(); p.wait_for_timeout(120); got = played(); c.that(got == ['hover', 'click', 'girl-1'], f'音效：换人说话换个声音 {got}')
        song = s.nth(2); one = song.get_by_role('button', name='吉普豆村'); one.click(); tune = song.locator('audio')
        try: song.locator('audio[src*="BGM-001"]').wait_for(state='attached', timeout=9000)
        except Exception: pass  # noqa: BLE001
        c.that(tune.count() == 1 and tune.evaluate('a => a.autoplay && a.loop && a.src.includes("BGM-001")') and one.get_attribute('aria-pressed') == 'true', '背景音乐：点一首就放')
        one.click(); c.that(tune.count() == 0, '背景音乐：再点就停')
    c.that(not p.errors, f'控制台报错：{p.errors[:3]}')
c.done()
