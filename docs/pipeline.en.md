# Changing artwork

[中文](pipeline.md) | **English** · [Back to the README](../README.en.md)

Nothing in `src/assets/` was put there by hand. Scripts extract the images from the games' Flash files and the mobile app package, then process them. To add or replace an image, you edit a list and regenerate.

You don't need this page, or any of the archives below, to work on components or styles.

## Before you start

### Original archives

The archives are not in this repository. Keep them together in one directory; by default that is the directory containing this repository:

| Directory | Contents | Where to get it |
|---|---|---|
| `moleworld-archive-parallelmole` | Browser game, mainland China: resources, panels, minigames. Used the most | Private GitHub repo `Shad0w23333/moleworld-archive-parallelmole` |
| `moleworld-archive-tw-live` | Browser game, Taiwan | Private GitHub repo `moleworld-dev/moleworld-archive-tw-live` |
| `moleworld-archive-52mole` | Browser game client caches from 2014 | Private GitHub repo `moleworld-dev/moleworld-archive-52mole` |
| `moleworld-wayback-archive` | Taiwan home page from 2011 | Private GitHub repo `moleworld-dev/moleworld-wayback-archive` |
| `MoleRosetta` | Official item and map tables, browser client UI | Private GitHub repo `moleworld-dev/MoleRosetta`, except `client/PARALLEL`, which was never uploaded and exists only on the owner's computer |
| `moleworld-archive-official-2026` | Panels still online on the mainland site | Owner's computer only |
| `moleworld-spider/data_hero` | *Mole Hero* client | Owner's computer only |
| Mobile app package | Xiaomi channel, version 2.9.24091002S | Owner's computer only |

In practice, only the owner's computer can currently regenerate everything.

### Tools

- Python 3.12 or later, then `python3 -m pip install -r tools/requirements.txt` and `python3 -m playwright install chromium`
- ffmpeg and Java: `brew install ffmpeg openjdk`
- [FFDec](https://github.com/jindrapetrik/jpexs-decompiler) 26.3.0, by default in `~/tools/ffdec-26.3.0/`

If yours are somewhere else, point to them with environment variables:

| Variable | Points to | Default |
|---|---|---|
| `MANOR_ARCHIVES` | The directory holding the archives | The directory containing this repository |
| `MANOR_APK` | The mobile app package | `~/Downloads/01_摩尔庄园/摩尔庄园_小米渠道_2.9.24091002S.apk` |
| `MANOR_FFDEC` | `ffdec-cli.jar` | `~/tools/ffdec-26.3.0/ffdec-cli.jar` |
| `MANOR_JAVA` | The `java` command | Homebrew's if installed, otherwise the system's |

## Three steps

**1. Edit the list.** Most parts are defined in `tools/kit_spec.py`: which original each part uses, how it is sliced and how it is processed. The options are described at the top of the file. Animation clips are in `tools/clips.txt`, one per line.

**2. Run the matching extraction script.** Skip this if you only changed options such as slicing or scale.

| What changed | What to run |
|---|---|
| Icons, emotes, illustrations, browser-game characters, stickers, medals | `python3 tools/measure_trims.py` |
| Browser-game postcards, book covers, tarot cards | `python3 tools/page_art.py` |
| Animation clips | Nothing; add a line to `tools/clips.txt` |
| Animated scenes | `python3 tools/live_scenes.py` |
| Furniture, house exteriors, dishes, sea creatures | `python3 tools/home.py` |
| House interiors, farm plots, restaurants, undersea | `python3 tools/rooms.py` |
| Newspaper layouts and front pages | `python3 tools/newspaper.py` |
| Crops, farm animals, pond fish | `python3 tools/farm.py` |
| Angels | `python3 tools/angels.py` |
| Still images of spirits and mounts | `python3 tools/creature_art.py` |
| Movement for moles, Lamu, map characters, mounts and Hero spirits | `python3 tools/actors.py` |
| Mobile characters | `python3 tools/puppets.py`, `python3 tools/rigs.py` |
| Mobile UI motion | `python3 tools/mobile_motion.py` |
| Browser and Hero items | `python3 tools/item_sheets.py page`, `python3 tools/item_sheets.py hero` |
| Mobile items | `python3 tools/mobile_items.py` |
| Hero spirits and character art | `python3 tools/hero_art.py`; official names are in `tools/hero_names.txt` |
| Music and sound effects | `python3 tools/sounds.py` |

**3. Regenerate.**

```bash
python3 tools/build_kit.py
npm test -- static
```

If any part fails, nothing is written. Animated originals are converted once and kept in `.cache/kit/`, so unchanged ones are skipped. With the cache in place this takes about twenty seconds; from scratch it takes far longer.

## How sources are written

| Form | What it takes |
|---|---|
| `s:file:shape` | One shape from a Flash file |
| `b:file:button:state` | One button; the state is `up`, `over` or `down` |
| `F:file:sprite@frame:removed` | A whole panel with its buttons and text removed, leaving the frame |
| `K:file:sprite@frame:layers:shape=blocks` | Only certain layers, optionally without lettering painted onto the background |
| `a:atlas/sprite` | An image from the mobile app package |
| `draw:name:original` | Redrawn because the original is too blurry; the drawings are in `tools/redraw.py` |

File names: `mod/` means browser-game panels and minigames; names with dots (such as `newTask.task559.movie.xxx`) are paths in the browser game's resource directory; `hero/m/` is a Hero module; `hero/i/` is a Hero item icon. The full syntax is described at the top of `tools/kit_sources.py`.

## Generated files

Don't edit these by hand. The next run overwrites them:

- `src/assets/`
- `src/parts.ts`, `src/*-data.ts`
- Every file in `src/styles/` whose first line says 勿手改 ("do not edit")
- `playground/manifest.json`, `docs/PROVENANCE.md`

## Lessons learned

- Animation and class names can't start with a digit. Browsers drop the whole rule without an error. When a name includes an original's ID, put a letter in front.
- When shortening `1.0` to `1`, make sure `1.05` doesn't become `1.5`, or the image falls apart.
- If a Flash blend mode is `alpha` or `erase` and its parent isn't `layer`, ignore the whole sprite. The original authors used those to hide click areas.
- Variable names registered with `@property` are shared by the entire library. Reusing one for an image elsewhere breaks it.
- With well over ten thousand images, the dev server doesn't watch `src/assets/`. Refresh the page yourself after replacing one.
