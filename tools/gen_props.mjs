/** 从源码类型和注释里提取属性表，写进 playground/props.json。用法：node tools/gen_props.mjs [--check] */
import { readFileSync, writeFileSync } from 'node:fs'
import ts from 'typescript'

const root = new URL('..', import.meta.url)
const at = (p) => new URL(p, root).pathname.replaceAll('%20', ' ')
const entries = ['src/index.ts', 'src/items.tsx', 'src/creatures.tsx', 'src/actors.tsx', 'src/farm.tsx', 'src/home.tsx', 'src/news.tsx', 'src/hero.tsx', 'src/sounds.tsx', 'src/music.ts']
const program = ts.createProgram(entries.map(at), { jsx: ts.JsxEmit.ReactJSX, strict: true, target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.ESNext, moduleResolution: ts.ModuleResolutionKind.Bundler, lib: ['lib.es2022.d.ts', 'lib.dom.d.ts', 'lib.dom.iterable.d.ts'], types: [] })
const checker = program.getTypeChecker()
const out = {}
const exported = entries.flatMap((f) => checker.getExportsOfModule(checker.getSymbolAtLocation(program.getSourceFile(at(f)))))
const missing = []
for (const sym of exported) {
  const real = sym.flags & ts.SymbolFlags.Alias ? checker.getAliasedSymbol(sym) : sym
  const decl = real.declarations?.find((d) => ts.isInterfaceDeclaration(d))
  if (!decl || !decl.getSourceFile().fileName.includes('/src/')) continue
  const seen = new Map()
  const read = (d) => {
    for (const h of d.heritageClauses ?? []) for (const t of h.types) {
      const base = checker.getTypeAtLocation(t).symbol?.declarations?.find((x) => ts.isInterfaceDeclaration(x) && x.getSourceFile().fileName.includes('/src/'))
      if (base) read(base)
      else if (/^(Omit|Pick)$/.test(t.expression.getText())) {
        // 从自己的类型里剔除或挑选几项
        const from = t.typeArguments?.[0]
        const src = from && checker.getTypeAtLocation(from).symbol?.declarations?.find((x) => ts.isInterfaceDeclaration(x) && x.getSourceFile().fileName.includes('/src/'))
        if (src) {
          const keep = new Map(seen)
          read(src)
          const names = [...t.typeArguments[1].getText().matchAll(/'([^']+)'/g)].map((m) => m[1])
          for (const k of [...seen.keys()]) if (!keep.has(k) && (t.expression.getText() === 'Omit' ? names.includes(k) : !names.includes(k))) seen.delete(k)
        }
      }
    }
    for (const m of d.members) {
      if (!ts.isPropertySignature(m)) continue
      const s = checker.getSymbolAtLocation(m.name)
      const desc = ts.displayPartsToString(s.getDocumentationComment(checker))
      const def = s.getJsDocTags(checker).find((t) => t.name === 'default')
      const name = m.name.getText().replace(/^'|'$/g, '')
      if (!desc) { if (!['className', 'style', 'id', 'aria-label'].includes(name)) missing.push(`${d.name.text}.${name}`); continue }
      seen.set(name, { name, type: m.type.getText().replace(/\s+/g, ' '), required: !m.questionToken, default: def ? ts.displayPartsToString(def.text) : '', desc })
    }
  }
  read(decl)
  out[sym.name] = [...seen.values()]
}
const text = JSON.stringify(out, null, 1) + '\n'
if (missing.length) { console.error('缺说明：' + missing.join('、')); process.exitCode = 1 }
if (process.argv.includes('--check')) {
  if (readFileSync(at('playground/props.json'), 'utf8') !== text) { console.error('属性表过期，请运行 node tools/gen_props.mjs'); process.exitCode = 1 } else console.log('属性表与源码一致')
} else { writeFileSync(at('playground/props.json'), text); console.log(`属性表：${Object.keys(out).length} 个类型，${Object.values(out).flat().length} 项`) }
