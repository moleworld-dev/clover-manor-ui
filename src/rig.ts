/** 手游角色的骨骼动画。零件、骨骼、动作曲线都是原件（tools/rigs.py 导出），这里每帧算出顶点，用一张共用的 WebGL 画布画好，再抄到各自的 canvas 上。 */

import { unzip } from './core'

interface Part {
  /** 挂在哪个节点上 */
  n: number
  /** 颜色和透明度 */
  c?: number[]
  /** 单张贴片：左、下、右、上 */
  q?: number[]
  u?: number[]
  /** 网格：顶点、贴图坐标、三角形、每个顶点的骨头和权重、骨头和绑定矩阵 */
  v?: number[]
  t?: number[]
  f?: number[]
  w?: number[]
  b?: number[][]
}
interface Data {
  size: [number, number]
  k: number
  at: [number, number]
  box: [number, number, number, number]
  tex: [number, number]
  /** 上级、位置、欧拉角、缩放、开着没有 */
  nodes: number[][]
  parts: Part[]
  acts: Record<string, { t: number; c: number[][] }>
}
interface Model extends Data {
  verts: number
  index: Uint16Array
  /** 每个顶点：贴图 x、y、红绿蓝透明 */
  still: Float32Array
  rest: Float32Array
}
export interface RigPlayer {
  /** 换动作；没有这个动作时退回同一情绪不说话的，再没有就待机 */
  play: (action: string) => void
  stop: () => void
}

const STRIDE = 10 // 每个节点的通道数：位置 3、欧拉角 3、缩放 3、显隐 1
const FADE = 180 // 两个动作之间过渡多少毫秒

const models = new Map<string, Promise<Model>>()
function load(url: string): Promise<Model> {
  let got = models.get(url)
  if (!got) {
    got = fetch(url).then(unzip).then((t) => compile(JSON.parse(t) as Data))
    got.catch(() => models.delete(url))
    models.set(url, got)
  }
  return got
}

function compile(d: Data): Model {
  const index: number[] = []
  const still: number[] = []
  let verts = 0
  for (const p of d.parts) {
    const c = p.c ?? [1, 1, 1, 1]
    const tone = [c[0] * c[3], c[1] * c[3], c[2] * c[3], c[3]]
    if (p.q && p.u) {
      const [x0, y0, x1, y1] = p.u
      for (const [x, y] of [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]) still.push(x / d.tex[0], y / d.tex[1], ...tone)
      index.push(verts, verts + 1, verts + 2, verts, verts + 2, verts + 3)
      verts += 4
    } else if (p.t && p.f) {
      for (let i = 0; i < p.t.length; i += 2) still.push(p.t[i] / d.tex[0], p.t[i + 1] / d.tex[1], ...tone)
      for (const i of p.f) index.push(verts + i)
      verts += p.t.length / 2
    }
  }
  const rest = new Float32Array(d.nodes.length * STRIDE)
  d.nodes.forEach((n, i) => rest.set(n.slice(1, 11), i * STRIDE))
  return { ...d, verts, index: new Uint16Array(index), still: new Float32Array(still), rest }
}

/** 某个动作在某一刻，各节点各通道的值。 */
function pose(m: Model, name: string, t: number, out: Float32Array) {
  out.set(m.rest)
  for (const c of m.acts[name].c) {
    const at = c[0] * STRIDE + c[1]
    if (c.length === 3) { out[at] = c[2]; continue }
    const step = c[1] === 9 ? 2 : 5
    let i = 2
    while (i + step < c.length && c[i + step] <= t) i += step
    if (step === 2) { out[at] = c[i + 1]; continue }
    const x = Math.max(0, t - c[i])
    out[at] = ((c[i + 1] * x + c[i + 2]) * x + c[i + 3]) * x + c[i + 4]
  }
}

const RAD = Math.PI / 180
/** 由各节点的位置、旋转、缩放算出世界矩阵（三行四列）；顺带把显隐从上级传下来。 */
function place(m: Model, p: Float32Array, world: Float32Array, shown: Uint8Array) {
  for (let i = 0; i < m.nodes.length; i++) {
    const o = i * STRIDE
    const w = i * 12
    const up = m.nodes[i][0]
    const [cx, sx, cy, sy, cz, sz] = [Math.cos(p[o + 3] * RAD), Math.sin(p[o + 3] * RAD), Math.cos(p[o + 4] * RAD), Math.sin(p[o + 4] * RAD), Math.cos(p[o + 5] * RAD), Math.sin(p[o + 5] * RAD)]
    const [kx, ky, kz] = [p[o + 6], p[o + 7], p[o + 8]]
    // 先绕 z、再绕 x、最后绕 y，和引擎的顺序一致
    const a = [
      (cy * cz + sy * sx * sz) * kx, (sy * sx * cz - cy * sz) * ky, sy * cx * kz, p[o],
      cx * sz * kx, cx * cz * ky, -sx * kz, p[o + 1],
      (cy * sx * sz - sy * cz) * kx, (sy * sz + cy * sx * cz) * ky, cy * cx * kz, p[o + 2],
    ]
    shown[i] = p[o + 9] > 0.5 && (up < 0 || shown[up]) ? 1 : 0
    if (up < 0) { world.set(a, w); continue }
    const u = up * 12
    for (let r = 0; r < 3; r++) {
      const [x, y, z, d] = [world[u + r * 4], world[u + r * 4 + 1], world[u + r * 4 + 2], world[u + r * 4 + 3]]
      for (let c = 0; c < 4; c++) world[w + r * 4 + c] = x * a[c] + y * a[4 + c] + z * a[8 + c] + (c === 3 ? d : 0)
    }
  }
}

/** 算出全部顶点在画面上的位置（静止图的像素为单位）。藏起来的部件缩成一点。 */
function bend(m: Model, world: Float32Array, shown: Uint8Array, out: Float32Array) {
  const [x0, y0] = m.at
  let at = 0
  const put = (x: number, y: number) => { out[at++] = (x - x0) * m.k; out[at++] = (y0 - y) * m.k }
  for (const p of m.parts) {
    const n = p.q ? 4 : (p.t as number[]).length / 2
    if (!shown[p.n]) { out.fill(0, at, at + n * 2); at += n * 2; continue }
    if (p.q) {
      const w = p.n * 12
      const [l, b, r, t] = p.q
      for (const [x, y] of [[l, t], [r, t], [r, b], [l, b]]) put(world[w] * x + world[w + 1] * y + world[w + 3], world[w + 4] * x + world[w + 5] * y + world[w + 7])
      continue
    }
    const bones = (p.b as number[][]).map((b) => {
      const w = b[0] * 12
      const row = (r: number, c: number) => world[w + r * 4] * b[1 + c] + world[w + r * 4 + 1] * b[5 + c] + world[w + r * 4 + 2] * b[9 + c] + (c === 3 ? world[w + r * 4 + 3] : 0)
      return [row(0, 0), row(0, 1), row(0, 3), row(1, 0), row(1, 1), row(1, 3)]
    })
    const v = p.v as number[]
    const q = p.w as number[]
    let i = 0
    for (let k = 0; k < n; k++) {
      const [x, y] = [v[k * 2], v[k * 2 + 1]]
      let [sx, sy] = [0, 0]
      for (let c = q[i++]; c > 0; c--) {
        const b = bones[q[i++]]
        const f = q[i++]
        sx += (b[0] * x + b[1] * y + b[2]) * f
        sy += (b[3] * x + b[4] * y + b[5]) * f
      }
      put(sx, sy)
    }
  }
}

// ---------- 画 ----------

interface Brush { gl: WebGL2RenderingContext; canvas: HTMLCanvasElement; box: WebGLUniformLocation; pos: WebGLBuffer; still: WebGLBuffer; index: WebGLBuffer; holds?: Model; skins: Map<string, Promise<WebGLTexture>> }
let brush: Brush | null | undefined
function getBrush(): Brush | null {
  if (brush !== undefined && !(brush && brush.gl.isContextLost())) return brush
  const canvas = document.createElement('canvas')
  const gl = canvas.getContext('webgl2', { alpha: true, antialias: false, depth: false })
  if (!gl) return (brush = null)
  const make = (type: number, text: string) => { const s = gl.createShader(type) as WebGLShader; gl.shaderSource(s, text); gl.compileShader(s); return s }
  const pen = gl.createProgram() as WebGLProgram
  gl.attachShader(pen, make(gl.VERTEX_SHADER, '#version 300 es\nlayout(location=0) in vec2 p;layout(location=1) in vec2 t;layout(location=2) in vec4 c;uniform vec4 box;out vec2 uv;out vec4 tone;void main(){uv=t;tone=c;gl_Position=vec4((p-box.xy)/box.zw*vec2(2,-2)+vec2(-1,1),0,1);}'))
  gl.attachShader(pen, make(gl.FRAGMENT_SHADER, '#version 300 es\nprecision mediump float;in vec2 uv;in vec4 tone;uniform sampler2D skin;out vec4 o;void main(){o=texture(skin,uv)*tone;}'))
  gl.linkProgram(pen)
  gl.useProgram(pen)
  gl.enable(gl.BLEND)
  gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA)
  gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true)
  const [pos, still, index] = [0, 1, 2].map(() => gl.createBuffer() as WebGLBuffer)
  gl.bindBuffer(gl.ARRAY_BUFFER, pos)
  gl.enableVertexAttribArray(0)
  gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0)
  gl.bindBuffer(gl.ARRAY_BUFFER, still)
  gl.enableVertexAttribArray(1)
  gl.vertexAttribPointer(1, 2, gl.FLOAT, false, 24, 0)
  gl.enableVertexAttribArray(2)
  gl.vertexAttribPointer(2, 4, gl.FLOAT, false, 24, 8)
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, index)
  return (brush = { gl, canvas, box: gl.getUniformLocation(pen, 'box') as WebGLUniformLocation, pos, still, index, skins: new Map() })
}

/** 贴图；同一张只传一次，最多留四十张。 */
function skin(b: Brush, url: string): Promise<WebGLTexture> {
  let got = b.skins.get(url)
  if (!got) {
    const img = new Image()
    img.src = url
    got = img.decode().then(() => {
      const t = b.gl.createTexture() as WebGLTexture
      b.gl.bindTexture(b.gl.TEXTURE_2D, t)
      b.gl.texImage2D(b.gl.TEXTURE_2D, 0, b.gl.RGBA, b.gl.RGBA, b.gl.UNSIGNED_BYTE, img)
      b.gl.generateMipmap(b.gl.TEXTURE_2D)
      b.gl.texParameteri(b.gl.TEXTURE_2D, b.gl.TEXTURE_MIN_FILTER, b.gl.LINEAR_MIPMAP_LINEAR)
      b.gl.texParameteri(b.gl.TEXTURE_2D, b.gl.TEXTURE_WRAP_S, b.gl.CLAMP_TO_EDGE)
      b.gl.texParameteri(b.gl.TEXTURE_2D, b.gl.TEXTURE_WRAP_T, b.gl.CLAMP_TO_EDGE)
      return t
    })
    got.catch(() => b.skins.delete(url))
    b.skins.set(url, got)
    if (b.skins.size > 40) {
      const [old, t] = b.skins.entries().next().value as [string, Promise<WebGLTexture>]
      b.skins.delete(old)
      void t.then((x) => b.gl.deleteTexture(x), () => {})
    }
  }
  return got
}

const running = new Set<(now: number) => void>()
let clock = 0
const tick = (now: number) => {
  clock = 0
  for (const go of [...running]) go(now)
  if (running.size) clock = requestAnimationFrame(tick)
}
const start = (go: (now: number) => void) => { running.add(go); if (!clock) clock = requestAnimationFrame(tick) }

/** 在一张 canvas 上让角色动起来。画布的位置和大小按静止图的框算好，伸出去的动作不会被裁掉。 */
export async function rig(canvas: HTMLCanvasElement, url: string, tex: string, action: string): Promise<RigPlayer> {
  const b = getBrush()
  const page = canvas.getContext('2d')
  if (!b || !page) throw new Error('这个浏览器画不了')
  const m = await load(url)
  await skin(b, tex)
  const [l, t, r, d] = m.box
  canvas.style.cssText = `left:calc(${l} * var(--k));top:calc(${t} * var(--k));width:calc(${r - l} * var(--k));height:calc(${d - t} * var(--k))`
  const pick = (want: string) => [want, want.replace('-talk', ''), want.endsWith('talk') ? 'talk' : 'idle', 'idle'].find((n) => m.acts[n]) as string
  const [cur, was, mixed] = [0, 1, 2].map(() => new Float32Array(m.rest.length))
  const world = new Float32Array(m.nodes.length * 12)
  const shown = new Uint8Array(m.nodes.length)
  const xy = new Float32Array(m.verts * 2)
  let name = pick(action)
  let from = -1 // 这个动作从哪一刻开始
  let fade = -1 // 过渡从哪一刻开始
  let hue: WebGLTexture | undefined

  const paint = (at: number) => {
    const { gl } = b
    const [w, h] = [canvas.width, canvas.height]
    if (from < 0) from = at
    pose(m, name, ((at - from) / 1000) % m.acts[name].t, cur)
    let p = cur
    if (fade >= 0) {
      const f = (at - fade) / FADE
      if (f >= 1) fade = -1
      else {
        const s = f * f * (3 - 2 * f)
        for (let i = 0; i < p.length; i++) {
          const c = i % STRIDE
          const gap = cur[i] - was[i]
          mixed[i] = c === 9 ? cur[i] : was[i] + (c > 2 && c < 6 ? ((((gap + 180) % 360) + 360) % 360) - 180 : gap) * s // 角度走近的那边
        }
        p = mixed
      }
    }
    place(m, p, world, shown)
    bend(m, world, shown, xy)
    if (b.canvas.width < w || b.canvas.height < h) { b.canvas.width = Math.max(b.canvas.width, w); b.canvas.height = Math.max(b.canvas.height, h) }
    gl.viewport(0, b.canvas.height - h, w, h)
    gl.clearColor(0, 0, 0, 0)
    gl.clear(gl.COLOR_BUFFER_BIT)
    if (b.holds !== m) {
      gl.bindBuffer(gl.ARRAY_BUFFER, b.still)
      gl.bufferData(gl.ARRAY_BUFFER, m.still, gl.DYNAMIC_DRAW)
      gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, m.index, gl.DYNAMIC_DRAW)
      b.holds = m
    }
    gl.bindBuffer(gl.ARRAY_BUFFER, b.pos)
    gl.bufferData(gl.ARRAY_BUFFER, xy, gl.DYNAMIC_DRAW)
    gl.bindTexture(gl.TEXTURE_2D, hue as WebGLTexture)
    gl.uniform4f(b.box, l, t, r - l, d - t)
    gl.drawElements(gl.TRIANGLES, m.index.length, gl.UNSIGNED_SHORT, 0)
    page.clearRect(0, 0, w, h)
    page.drawImage(b.canvas, 0, 0, w, h, 0, 0, w, h)
  }
  hue = await skin(b, tex)
  const fit = () => {
    const z = Math.min(window.devicePixelRatio || 1, 2)
    const [w, h] = [Math.max(1, Math.round(canvas.clientWidth * z)), Math.max(1, Math.round(canvas.clientHeight * z))]
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; paint(performance.now()) }
  }
  const size = new ResizeObserver(fit)
  const eye = new IntersectionObserver((all) => { if (all[all.length - 1].isIntersecting) start(paint); else running.delete(paint) })
  fit()
  size.observe(canvas)
  eye.observe(canvas)
  return {
    play(next) {
      const to = pick(next)
      if (to === name) return
      was.set(fade >= 0 ? mixed : cur)
      name = to
      from = -1
      fade = performance.now()
    },
    stop() { running.delete(paint); size.disconnect(); eye.disconnect() },
  }
}
