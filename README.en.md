# Mole Manor UI

[中文](README.md) | **English**

React components built from the original artwork of *Mole Manor* (摩尔庄园), Taomee's children's game. The package is called `clover-manor-ui`. One codebase, four looks, switched with a single prop.

![The same page in four looks: Boxy top left, Round top right, Mobile bottom left, Hero bottom right](docs/images/editions.webp)

| `edition` | Look | Artwork from |
|---|---|---|
| `boxy` | Boxy | The Flash browser game: square panels, glossy red and blue buttons |
| `round` | Round | The Flash browser game: rounded panels, pill-shaped buttons |
| `mobile` | Mobile | The mobile game |
| `hero` | Hero | *Mole Hero* (摩尔勇士), the browser RPG spin-off |

There are 110 components. The everyday ones are here (buttons, forms, dialogs), and so are backpacks, daily sign-in, prize wheels and character dialogue, plus rooms you can furnish, crops that grow and fish that swim on their own.

![A house interior, a farm, a restaurant and an undersea scene from the browser game](docs/images/manor.webp)

> [!IMPORTANT]
> **Copyright notice**
>
> - The artwork, music and characters from *Mole Manor* and *Mole Hero* are copyright Shanghai Taomee. The title font is copyright DynaComware.
> - If anything here infringes your rights, please [open an issue](https://github.com/moleworld-dev/clover-manor-ui/issues) and we will take it down immediately.
> - This is a non-commercial personal open-source project, not affiliated with Taomee. We discourage commercial use.
> - You use it at your own risk and are solely responsible for any copyright issues. This project accepts no liability.

[Try it](#try-it) · [Use it in your project](#use-it-in-your-project) · [Develop](#develop) · [Test](#test) · [Release](#release) · [Troubleshooting](#troubleshooting) · [Asset list](docs/assets.en.md)

## Try it

You need [Node.js](https://nodejs.org) 20.19+ or 22.12+, and Git.

```bash
git clone https://github.com/moleworld-dev/clover-manor-ui.git
cd clover-manor-ui
npm install
npm run dev
```

Open <http://127.0.0.1:5197/>. There is a lot of artwork, so the first clone downloads about 750 MB. The docs site is in Chinese.

- Switch between the four looks at the top right.
- Every component has a page with live demos, code you can copy, a props table and keyboard shortcuts.
- 四版对照 (Compare) lays every component out in all four looks. 素材库 (Assets) shows where each image came from.

## Use it in your project

### 1. Install

In the root of your project, install the package straight from the [Releases page](https://github.com/moleworld-dev/clover-manor-ui/releases):

```bash
npm install https://github.com/moleworld-dev/clover-manor-ui/releases/download/v1.0.1/clover-manor-ui-1.0.1.tgz
```

The package is about 740 MB, or 930 MB once installed.

### 2. Write your first page

```tsx
import { createRoot } from 'react-dom/client'
import { Button, Card, ManorKit, Npc, useToast } from 'clover-manor-ui'
import 'clover-manor-ui/boxy.css'
import 'clover-manor-ui/font.css' // optional: the display font used for titles

function Farm() {
  const toast = useToast()
  return (
    <Card title="My farm">
      <Npc name="puti" mood="happy" size={160} />
      <Button onClick={() => toast('Watered!')}>Water</Button>
    </Card>
  )
}

createRoot(document.getElementById('root')!).render(
  <ManorKit edition="boxy" ground style={{ minHeight: '100dvh', padding: 24 }}>
    <Farm />
  </ManorKit>,
)
```

Every component has to live inside `ManorKit`. Its `edition` decides the look, and it also provides toasts and confirm dialogs. `ground` paints that look's background on `ManorKit` itself; to cover the whole page, give it a `minHeight` as above and remove the default `body` margin. `motion={false}` turns all animation off.

### 3. Pick a stylesheet

Import the one for the look you use. To mix looks on a page or switch at runtime, import `style.css`.

| Stylesheet | Look | CSS (gzipped) | Images added to your build |
|---|---|---|---|
| `boxy.css` | Boxy | 119 KB | 235 MB |
| `round.css` | Round | 129 KB | 235 MB |
| `mobile.css` | Mobile | 74 KB | 61 MB |
| `hero.css` | Hero | 79 KB | 168 MB |
| `style.css` | All four | 257 KB | 465 MB |

Your bundler copies all of those images into the build output, but browsers only download the ones that actually appear on the page.

By default Vite inlines images under 4 KB into the stylesheet, which more than doubles its size. Turn that off:

```ts
// vite.config.ts
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({ plugins: [react()], build: { assetsInlineLimit: 0 } })
```

In production, serve the images with a long cache lifetime, for example `Cache-Control: public, max-age=31536000, immutable`. File names contain a hash, so updated images are still picked up. With `no-cache`, Safari keeps revalidating the images and they may flicker.

### 4. Catalogues and sound have their own entry points

Nothing is bundled until you import it. Except for `hero` and `music`, each entry point needs the stylesheet of the same name, such as `clover-manor-ui/home.css`.

| Entry point | What's in it | Artwork from |
|---|---|---|
| `clover-manor-ui/items` | `Item`: 24,000 item icons | Browser, mobile, Hero |
| `clover-manor-ui/creatures` | `Creature` (spirits and mounts), `Angel` | Browser |
| `clover-manor-ui/actors` | `Mole` (dress-up), `Lamu` (pets), `MapNpc` | Browser |
| `clover-manor-ui/farm` | `Crop`, `Livestock` (animals and pond fish) | Browser |
| `clover-manor-ui/home` | `Room` (houses, farms, restaurants, sea), `Furniture`, `House`, `Dish`, `Fish` | Browser |
| `clover-manor-ui/news` | `Newspaper`, `NewsCover` (past front pages) | Browser |
| `clover-manor-ui/hero` | `Spirit` (its images are in `hero.css`) | Hero |
| `clover-manor-ui/sounds` | `UiSounds`, `playSound` | Browser, mobile, Hero |
| `clover-manor-ui/music` | `findMusic` to look tracks up; import the tracks themselves as files | Browser, mobile, Hero |

Each one comes with lookup functions that turn a name from the game into an ID. Names are in Chinese, as they are in the games: `findItems('南瓜')` finds pumpkins, `findRooms('城堡')` finds castles. The [asset list](docs/assets.en.md) covers all of them.

### 5. Examples

Furnish a house. The stage is 960 wide and 560 high, `x` and `y` are where each piece touches the floor, and the whole room scales with its container:

```tsx
import { useState } from 'react'
import { Room, type RoomItem } from 'clover-manor-ui/home'
import 'clover-manor-ui/home.css'

export function MyHouse() {
  const [items, setItems] = useState<RoomItem[]>([
    { key: 'bed', id: 160525, x: 235, y: 372 },           // palace bed
    { key: 'lamp', id: 160530, x: 100, y: 420, look: 2 }, // crown lamp, switched on
  ])
  return <Room id={160539} items={items} onItemsChange={setItems} editing />
}
```

Grow crops, keep animals and fish:

```tsx
import { Crop, Livestock } from 'clover-manor-ui/farm'
import { House, Room, roomInfo, Shoal, Spot } from 'clover-manor-ui/home'
import 'clover-manor-ui/farm.css'
import 'clover-manor-ui/home.css'

export function Yard() {
  return (
    <Room id={1220138}>
      {roomInfo(1220138)!.spots.plot!.map((at, i) => (
        <Spot key={i} at={at} ground><Crop id={1230004} stage={i < 4 ? 'ripe' : 'bloom'} /></Spot>
      ))}
      <Spot at={[196, 288]}><House id={160652} /></Spot>
      <Spot at={[560, 270]}><Livestock id={1270012} walk /></Spot>
    </Room>
  )
}

export function Sea() {
  return (
    <Room id={1633044}>
      <Shoal fish={[1623001, 1623005, 1623015].map((id) => ({ key: String(id), id }))} />
    </Room>
  )
}
```

Talk to a character. The same code behaves the way each game does: the browser game shows the whole line at once, the mobile game types it out, and Hero uses a wooden board with page arrows:

```tsx
import { Dialogue } from 'clover-manor-ui'

export function Greeting() {
  return (
    <Dialogue
      npc="meme"
      lines={['The pumpkins are ripe!', { text: 'Want to come and pick them?', mood: 'happy' }]}
      options={[{ key: 'go', label: 'Let’s go' }, { key: 'bye', label: 'Maybe later' }]}
      onChoose={(key) => console.log(key)}
    />
  )
}
```

Add sound. One `UiSounds` is enough to give buttons, dialogs and toasts their sounds:

```tsx
import { Button, MusicPlayer } from 'clover-manor-ui'
import { playSound, UiSounds } from 'clover-manor-ui/sounds'
import 'clover-manor-ui/sounds.css'
import lake from 'clover-manor-ui/assets/music/page/BGM_005.mp3'

export function Sounds() {
  return (
    <>
      <UiSounds volume={0.5} />
      <Button onClick={() => playSound('success')}>Claim</Button>
      <MusicPlayer tracks={[{ src: lake, title: 'Mystery Lake' }]} />
    </>
  )
}
```

Change colours and sizes by overriding variables. The docs site lists them all under 设计规范 (Design tokens):

```css
.my-manor {
  --mk-ink: #4a1d00;
  --mk-h-md: 48px;
}
```

```tsx
<ManorKit className="my-manor">…</ManorKit>
```

## Develop

```bash
npm install
npm run dev
```

Edit anything in `src/` or `playground/` and the page refreshes itself.

| Command | What it does |
|---|---|
| `npm run dev` | Starts the docs site at <http://127.0.0.1:5197/> |
| `npm run typecheck` | Checks types |
| `npm run props` | Regenerates the props tables from types and comments; run it whenever you change props |
| `npm run build` | Builds the package into `dist/` |
| `npm run build:demo` | Builds the docs site as static files into `dist-demo/` |
| `npm test` | Runs every test |

### Layout

| Path | Contents |
|---|---|
| `src/*.tsx` | Components: `general`, `nav`, `input`, `display`, `feedback`, game parts in `game` `play` `wheel` `book`, animation in `motion`. `items`, `home` and so on are separate entry points |
| `src/core.tsx` | The base layer: switching looks, skins, icons, characters, scenes |
| `src/styles/` | Styles. `base.css` holds the colour and size variables; `parts.*.css` are generated |
| `src/assets/`, `src/parts.ts`, `src/*-data.ts` | Generated artwork and name lists. Don't edit them by hand |
| `playground/` | The docs site. `demos/` has one file per component, and the code shown on the page is that file; `catalog.ts` is the index |
| `tests/` | Tests |
| `tools/` | Build scripts, and the scripts that extract artwork from the original archives |
| `docs/` | Asset list, how to change artwork, the source of every image, notes on dating |

### Add a component

1. Write it in the matching file in `src/`, with a one-line `/** description */` on every prop. Components in `nav` and `feedback` also need their names added to `src/index.ts`.
2. Put its styles in the matching file in `src/styles/`.
3. Create `playground/demos/<id>.tsx` with one function per demo and a `/** title */` above each.
4. Register it in `playground/catalog.ts`.
5. Run `npm run props`, then `npm test`.

### Ground rules

- Keep the three games' artwork apart. If a look has no original for something, list the looks that do in `only` in `catalog.ts`. Don't fill the gap with art from another game.
- Class names start with `mk-`. Classes in a separate entry point must not reuse a name from an existing component, or importing one breaks the other.
- Animation names must start with a letter. Browsers silently ignore any that start with a digit.
- Anything clickable is at least 20×20 pixels and has an accessible name. Nothing scrolls sideways on a 390-pixel-wide screen.

Adding or replacing artwork means extracting it from the original archives; see [Changing artwork](docs/pipeline.en.md). You don't need the archives to work on components, since the finished images are all in `src/assets/`.

## Test

You need Python 3.12 or later. Set it up once:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r tests/requirements.txt
python3 -m playwright install chromium webkit
```

```bash
npm test
```

The full run takes about five minutes. If the docs site isn't running, the tests start it and stop it again afterwards. To run part of the suite, add a name:

```bash
npm test -- static
```

| Name | What it checks |
|---|---|
| `static` | Types, props tables, that the index matches the demos, missing images or styles, text contrast |
| `pages` | Every page in all four looks: errors, missing images, unnamed buttons, tiny click targets, sideways scrolling |
| `keys` | Every interactive component, by keyboard and mouse |
| `motion` | That animations really move, and really stop when turned off |
| `package` | Packs the library, installs it in an empty project, builds with Vite, opens it in Chromium and WebKit, then renders it on the server |
| `demo` | That the docs site works as static files |

`npm test -- --list` lists all 30 parts. Run at least `static` before you commit, and everything before a release.

## Release

1. Bump the version with `npm version 1.1.0 --no-git-tag-version`, and replace the old version number in both READMEs (`static` checks this).
2. Run `npm test`. Commit and push once everything passes.
3. Pack and publish:

   ```bash
   npm pack
   gh release create v1.1.0 clover-manor-ui-1.1.0.tgz --title v1.1.0 --notes "What changed"
   ```

Leave `"private": true` in `package.json`. It stops the package from being published to the public npm registry by accident.

## Troubleshooting

| Symptom | Cause |
|---|---|
| Text shows up but artwork doesn't | No stylesheet imported, or `edition` doesn't match the one you imported |
| `useToast 要在 ManorKit 里面使用` | The component calling it is outside `ManorKit` |
| A component renders nothing | That game never had one. The docs site says which looks do; in code, check `useKit().has(partName)` |
| The build fails with `failed to resolve` for `clover-manor-ui` | It was installed from a git URL, which doesn't include the built files. Install the package from the Releases page |
| `Invalid hook call` | If it flashes once and the page reloads, Vite was just processing an entry point you added; ignore it. If it stays, your project has two copies of React, usually because the library was linked from a local path. Install the package instead |
| `npm run dev` says the port is taken | `npx vite playground --config vite.config.ts --port 6001` |

Tested on macOS with React 19, Vite 7 and 8, Chromium and WebKit (Safari's engine). React 18 should work but hasn't been tested. Firefox, Next.js, Windows and Linux haven't been tried.
