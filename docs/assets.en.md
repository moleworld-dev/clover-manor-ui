# Asset list

[中文](assets.md) | **English** · [Back to the README](../README.en.md)

How many originals each component has, and how to look them up. IDs are the games' own item IDs. Names come mostly from the official game data and are in Chinese. The source of every image is in [PROVENANCE.md](PROVENANCE.md), and notes on dating the browser-game artwork are in [ERA_EVIDENCE.md](ERA_EVIDENCE.md) (both in Chinese).

## What's there and how to find it

| Component | Browser game | Mobile game | Hero | Lookup |
|---|---|---|---|---|
| `Npc` characters | 296 | 180, with over 1,200 expressions; they breathe and talk | 359 | `npcNames(edition)`, `npcMoods(edition, name)` |
| `Scene` | 315 | 35 | 263 | Search by place name on the docs site's 场景 page; most browser and Hero scenes are animated |
| `Clip` animations | 1,147 in 12 groups | None | 128 in 8 groups | `clipGroups(edition)`, `clipNames(edition, 'once' \| 'loop', group)`, `clipLabel(edition, name)` |
| `Digits` drawn numerals | 30 sets | 3 | 11 | `digitFonts(edition)` |
| `Item` | 10,769 | 11,835 | 1,550 | `findItems('南瓜', { edition: 'mobile' })` |
| `Emote` | 29 | 80 | 30 | Docs site, 表情 page |
| `ArtButton` buttons with drawn lettering | 41 in Round, 22 in Boxy | 3 | 130 | `letterings(edition)` |
| `Banner` | 10 official posters | 53 event banners | None | Docs site, 横幅 page |
| `Postcard` | 117 | 33, mostly story photos | None | Docs site, 明信片 page |
| `Sticker` | 51 | 175 | None | Docs site, 贴纸 page |
| `Cover` | 14 | 93 | 7 | Docs site, 封面 page |
| `NameCard` | 26 backgrounds | 19 colour schemes | None | `nameCardThemes(edition)` |
| `Medal` | 47 | 29 | 15 | `medals(edition)` |
| `PhotoFrame` | 1 | 16 | None | `photoFrames(edition)` |
| `TarotCard` | 22, with the official readings | None | None | `tarotNames`, `drawTarot()`, `tarotMeaning(name)` |
| `ThrowField` things to throw | 24 | None | None | `throwNames(edition)` |
| `Mole` dress-up | 522 garments, 127 outfits, 8 directions, 6 actions | None | None | `findClothes('帽')`, `suit('圣诞老人')` |
| `Lamu` pets | 5 levels; they walk, bathe, eat and dance | None | None | `lamuLevels`, `lamuFood(level)` |
| `MapNpc` | 137 | None | None | `mapNpcs('菩提')` |
| `Creature` spirits and mounts | 466 | None | None | `findCreatures('普蓝')`, `evolution(1720016)` |
| `Angel` | 384: 127 seeds (bud, young, asleep) and 257 grown | None | None | `findAngels('怪气球')`, `angelInfo(1353224)?.grows` |
| `Crop` | 151, in 7 stages from seed to harvested; the first 4 can also have pests or need water | None | None | `findCrops('浆果')`, `cropAt(id, growth)` |
| `Livestock` | 117: 98 farm animals, 17 jumping pond fish, 2 eggs | None | None | `findLivestock('兔')`, `ageAt(id, growth)` |
| `Room` places to furnish | 176 places, 209 pictures: 104 house interiors, 51 farm plots, 15 restaurants, 3 classrooms, 3 undersea | None | None | `findRooms('城堡', { kind: 'house' })`, `roomInfo(id)?.spots` |
| `Furniture` | 1,711; most can be turned, and 501 change when clicked | None | None | `findFurniture('沙发', { group, place })` |
| `House` exteriors | 112: 104 houses, 7 restaurants with a sign you can write on, 1 "to let" board | None | None | `findHouses('蘑菇')` |
| `Dish` | 73, in 7 steps from empty pan to leftovers, with cooking times and servings | None | None | `findDishes('南瓜')`, `dishAt(id, secondsCooked)` |
| `Fish` sea creatures | 45; they swim, turn, eat and faint from hunger. `Shoal` lets them swim on their own | None | None | `findFish('菠萝')` |
| `Newspaper` | 14 layouts to fill with your own content; `NewsCover` shows 323 original front pages | None | None | `newsLooks`, `newsIssues()` |
| `Spirit` | None | None | 176, with four elements and official descriptions | `findSpirits('植物')`, `topElement(row)` |
| Sound effects | 59 | 27 | 23 | `listSounds('page' \| 'mobile' \| 'hero')` |
| Music | 165 | 119 | 33 | `findMusic('神秘湖')` |

The same icon, emote or clip name can be a different picture in each look. `artLabel(edition, name)` returns what it shows.

## Components that only some looks have

| Looks | Components |
|---|---|
| Boxy and Round (browser game) | `Mole` `Lamu` `MapNpc` `Creature` `Angel` `Crop` `Livestock` `Room` `Furniture` `House` `Dish` `Fish` `Newspaper` `TarotCard` `ThrowField` `Dice` |
| Mobile | `Battery` `CrystalBall` |
| Hero | `Spirit` `Book` |
| Boxy, Round and Mobile | `Grade` `Signal` `NameCard` `Sticker` `Postcard` `Banner` `PhotoFrame` `Illus` `Falling` `MusicPlayer` |
| Boxy, Round and Hero | `Clip` `ClickEffect` |

Everything else exists in all four. On the docs site, a page with no originals for the current look offers to switch; in code, check `useKit().has(partName)`.

## Each look follows its own game

A component isn't just reskinned between looks. Its structure and motion follow the game it came from:

```tsx
import { Clip, Dialogue, Dice, Empty, Loading, Progress, ReadyGo, Stamp } from 'clover-manor-ui'

export function Extras({ open, start, times }: { open: boolean; start: () => void; times: number }) {
  return (
    <>
      {/* Dialogue: whole lines with options inside the box (browser), typed out with silent speakers dimmed (mobile), a wooden board with pages and options at the top right (Hero) */}
      <Dialogue npc="meme" lines={[{ text: 'The pumpkins are ripe!', mood: 'happy' }]} options={[{ key: 'go', label: 'I’ll help', kind: 'task' }]} />

      {/* Progress: snow, beads, cells and stone in the browser game, forge and brew in Hero; other looks fall back to the plain bar */}
      <Progress look="snow" label="Loading" value={40} />

      {/* Stamps: Hero adds four diagonal ones, for skills already learned, level too low, wrong class, and not learnable */}
      <Stamp kind="low-level" />

      {/* Countdown: classic is in all four looks, cheer and start are from the browser game, count is 3-2-1 */}
      <ReadyGo look="count" open={open} onDone={start} />

      {/* Clips: looping ones just play; one-shot clips stop on the last frame and play again when run changes */}
      <Clip name="sand-timer" size={96} />
      <Clip name="gift-open" size={140} run={times} />

      {/* Loading and empty states can use a clip; looks without that clip keep their usual art */}
      <Loading clip="busy-quill" label="Writing" />
      <Empty clip="cat-yarn" title="No new messages today" />

      {/* Dice: the server can decide the roll. If pick returns a Promise, the dice wait for it */}
      <Dice pick={() => fetch('/roll').then((r) => r.json())} />
    </>
  )
}
```

## Sharpness

Anything that was vector art in Flash is exported as SVG and stays sharp at any size: controls, furniture, crops and animals from the browser game, and characters and spirits from Hero. Large pictures with too many paths (maps, scenes) are webp, re-rendered from the vectors at 1600 pixels wide, not enlarged from small images. The mobile game uses Unity textures, which are bitmaps to begin with, so those are kept at their original resolution.

## What isn't original

Drawn in code from the original palettes, because the games had no such thing: skeletons, table lines, the connecting lines in timelines and steps, calendar cells, the dashed upload box, the "sold out" stamp, bubble tails, the mobile scrollbar, the fill of the browser game's music progress bar, the inner frame of `Descriptions`, the white face of a mobile flip card with no content, and the Hero switch track. Originals that were recoloured are marked 换色 in the provenance list.

Redrawn as vectors because only a small bitmap exists: Hero's horn, winged horn, exclamation mark, wait, talk, battle, captain's badge, repair, sundial, forward arrow, click marker, block, dodge, scrollbar arrow and dialogue page arrow, and the browser game's NEW badge. Each was scaled back down and compared with the original pixel by pixel. The drawings are in `tools/redraw.py`.

Other differences from the originals:

- Three newspaper layouts (cream, Halloween, Christmas cabin) had a full illustration in the middle instead of blank paper. They get a light backing sampled from the same artwork. Body and date sizes are fitted to each layout.
- The height of a restaurant's name on its sign was adjusted by eye, because the original only records the top-left corner.
- Some action names for dishes and sea creatures (raw, cook, weak and so on) are descriptions of the picture, not official names.
- Pond fish originally jumped at random intervals. Here they rest for a little over a second between jumps.
- The Hero spinner leaves out one frame, a gold one that only flashed for 40 milliseconds.

Left out: items and layouts showing other companies' characters or brands, pictures that reveal players' names or numbers, and newspaper issues 334, 336 and 337, whose original files are corrupt. Character IDs that were skipped are listed above the character table in `tools/kit_spec.py`, and skipped tracks at the top of `tools/sounds.py`.
