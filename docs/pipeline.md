# 改素材

**中文** | [English](pipeline.en.md) · [回到说明](../README.md)

`src/assets/` 里的图都不是手工放进去的，是脚本从游戏的 Flash 文件和手游安装包里取出来、加工好的。要加一张图、换一张图，改的是清单，然后重新生成。

只开发组件、调样式不需要看这份文档，也不需要下面这些存档。

## 准备

### 原始存档

存档不在这个仓库里。把它们放在同一个目录下，默认是本仓库的上一级目录：

| 目录 | 里面是 | 从哪里拿 |
|---|---|---|
| `moleworld-archive-parallelmole` | 页游国服的资源、面板和小游戏，用得最多 | GitHub 私有仓库 `Shad0w23333/moleworld-archive-parallelmole` |
| `moleworld-archive-tw-live` | 页游台服 | GitHub 私有仓库 `moleworld-dev/moleworld-archive-tw-live` |
| `moleworld-archive-52mole` | 页游 2014 年的客户端缓存 | GitHub 私有仓库 `moleworld-dev/moleworld-archive-52mole` |
| `moleworld-wayback-archive` | 页游台服 2011 年的首页 | GitHub 私有仓库 `moleworld-dev/moleworld-wayback-archive` |
| `MoleRosetta` | 官方物品表、地图表，页游客户端界面 | GitHub 私有仓库 `moleworld-dev/MoleRosetta`，但其中的 `client/PARALLEL` 没有上传，只在所有者的电脑上 |
| `moleworld-archive-official-2026` | 页游国服现存的面板 | 只在所有者的电脑上 |
| `moleworld-spider/data_hero` | 摩尔勇士客户端 | 只在所有者的电脑上 |
| 手游安装包 | 小米渠道 2.9.24091002S | 只在所有者的电脑上 |

所以目前只有所有者的电脑能把全部素材重新生成一遍。

### 工具

- Python 3.12 以上，`python3 -m pip install -r tools/requirements.txt`，再 `python3 -m playwright install chromium`
- ffmpeg 和 Java：`brew install ffmpeg openjdk`
- [FFDec](https://github.com/jindrapetrik/jpexs-decompiler) 26.3.0，默认在 `~/tools/ffdec-26.3.0/`

放在别处的，用环境变量指过去：

| 环境变量 | 指向 | 默认 |
|---|---|---|
| `MANOR_ARCHIVES` | 放各个存档的目录 | 本仓库的上一级目录 |
| `MANOR_APK` | 手游安装包 | `~/Downloads/01_摩尔庄园/摩尔庄园_小米渠道_2.9.24091002S.apk` |
| `MANOR_FFDEC` | `ffdec-cli.jar` | `~/tools/ffdec-26.3.0/ffdec-cli.jar` |
| `MANOR_JAVA` | `java` 命令 | Homebrew 装的那个，没有就用系统的 |

## 三步

**1. 改清单。** 大多数部件写在 `tools/kit_spec.py`：每个部件用哪张原件、怎么切边、怎么加工，选项写在文件开头。动画片段写在 `tools/clips.txt`，一行一段。

**2. 跑对应的取件脚本。** 只改切边、倍率这类选项的，跳过这一步。

| 改什么 | 跑什么 |
|---|---|
| 图标、表情、插画、页游角色、贴纸、勋章 | `python3 tools/measure_trims.py` |
| 页游明信片、书封、塔罗牌 | `python3 tools/page_art.py` |
| 动画片段 | 不用跑，在 `tools/clips.txt` 加一行就行 |
| 会动的场景 | `python3 tools/live_scenes.py` |
| 家具、小屋外观、菜、海底生物 | `python3 tools/home.py` |
| 小屋内景、庄园地皮、餐厅、海底 | `python3 tools/rooms.py` |
| 时报的版面和头版 | `python3 tools/newspaper.py` |
| 作物、牧场动物、鱼 | `python3 tools/farm.py` |
| 乐园天使 | `python3 tools/angels.py` |
| 摩灵和骑宠的静止图 | `python3 tools/creature_art.py` |
| 摩尔、拉姆、地图角色、骑宠、精灵的动作 | `python3 tools/actors.py` |
| 手游角色 | `python3 tools/puppets.py`、`python3 tools/rigs.py` |
| 手游的界面动作 | `python3 tools/mobile_motion.py` |
| 页游和勇士的物品 | `python3 tools/item_sheets.py page`、`python3 tools/item_sheets.py hero` |
| 手游的物品 | `python3 tools/mobile_items.py` |
| 勇士的精灵、角色立绘 | `python3 tools/hero_art.py`，官方名字在 `tools/hero_names.txt` |
| 音乐音效 | `python3 tools/sounds.py` |

**3. 重新生成。**

```bash
python3 tools/build_kit.py
npm test -- static
```

有任何一件失败就不写盘。会动的原件转过一次就存在 `.cache/kit/`，没改的不重做，有缓存时约二十秒；没有缓存要从头转，会久得多。

## 来源怎么写

| 写法 | 取什么 |
|---|---|
| `s:文件:形状号` | Flash 里的一个形状 |
| `b:文件:按钮号:态` | 一个按钮，态是 `up`、`over`、`down` |
| `F:文件:元件@帧:去掉的元件号` | 整个面板，去掉按钮和文字，只留边框 |
| `K:文件:元件@帧:要哪几层:形状号=去掉的色块` | 只要其中几层，还能剔掉画死在底板上的字 |
| `a:图集/精灵` | 手游安装包里的图 |
| `draw:名字:原件` | 原件太糊，照着重画的，画法在 `tools/redraw.py` |

文件名的写法：`mod/` 开头是页游的面板和小游戏；带点的（如 `newTask.task559.movie.xxx`）是页游资源目录；`hero/m/` 是勇士的功能模块；`hero/i/` 是勇士的物品图标。完整的写法在 `tools/kit_sources.py` 开头。

## 这些文件是生成的

不要手改，下次生成会被覆盖：

- `src/assets/`
- `src/parts.ts`、`src/*-data.ts`
- `src/styles/` 里第一行写着「勿手改」的
- `playground/manifest.json`、`docs/PROVENANCE.md`

## 踩过的坑

- 动画名、类名不能以数字开头，浏览器会整条忽略，也不报错。原件编号要放进名字时，前面加个字母。
- 把 `1.0` 压成 `1` 时要防着 `1.05` 被削成 `1.5`，否则图会碎一地。
- Flash 的混合模式是 `alpha` 或 `erase`、而上级不是 `layer` 时，整个元件要忽略，那是原作者拿来藏点击区的。
- 用 `@property` 注册过的变量名全库共用，别的地方再用同名变量放图片会失效。
- 素材上万个，开发服务不盯着 `src/assets/` 的变化，换了图要自己刷新页面。
