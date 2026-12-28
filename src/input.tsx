import {
  forwardRef, useEffect, useId, useImperativeHandle, useMemo, useRef, useState,
  type ChangeEvent, type CSSProperties, type DragEvent, type HTMLAttributes, type InputHTMLAttributes, type KeyboardEvent, type PointerEvent, type ReactNode, type TextareaHTMLAttributes,
} from 'react'
import { Art, clamp, cx, FieldContext, Float, Icon, renderIcon, Skin, stepIndex, useField, useKit, useValue, type IconLike, type Size } from './core'
import { Button, CloseButton } from './general'

// ---------- 表单项 ----------

export interface FieldProps extends Omit<HTMLAttributes<HTMLDivElement>, 'title'> {
  /** 名称 */
  label: ReactNode
  /** 填写要求，比如格式或字数 */
  hint?: ReactNode
  /** 报错文字；有值时控件变红 */
  error?: ReactNode
  /** 必填 @default false */
  required?: boolean
  /** 禁用里面的控件 */
  disabled?: boolean
  /** 名称放在左边 @default false */
  inline?: boolean
}
/** 表单项：把名称、说明、报错和里面的控件关联起来。 */
export function Field({ label, hint, error, required = false, disabled, inline = false, className, children, ...rest }: FieldProps) {
  const id = useId()
  const note = error ?? hint
  const ctx = useMemo(() => ({ id, labelId: `${id}-l`, describedBy: note ? `${id}-n` : undefined, invalid: Boolean(error) || undefined, required: required || undefined, disabled }), [id, note, error, required, disabled])
  return (
    <div className={cx('mk-field', className)} data-inline={inline || undefined} {...rest}>
      <label id={`${id}-l`} htmlFor={id}>{label}{required && <i title="必填">*</i>}</label>
      <div>
        <FieldContext.Provider value={ctx}>{children}</FieldContext.Provider>
        {note && <p id={`${id}-n`} role={error ? 'alert' : undefined} data-error={error ? '' : undefined}>{note}</p>}
      </div>
    </div>
  )
}

// ---------- 文本 ----------

type Native<E, K extends string = never> = Omit<E, 'onChange' | 'value' | 'defaultValue' | 'size' | 'prefix' | K>
export interface InputProps extends Native<InputHTMLAttributes<HTMLInputElement>> {
  /** 内容（受控） */
  value?: string
  /** 初始内容 */
  defaultValue?: string
  /** 内容变化时触发 */
  onChange?: (value: string, e?: ChangeEvent<HTMLInputElement>) => void
  /** 高度：34 / 44 / 54 像素 @default 'md' */
  size?: Size
  /** 前面的图标或文字 */
  prefix?: IconLike
  /** 后面的图标或文字 */
  suffix?: ReactNode
  /** 有内容时显示清空键 @default false */
  clearable?: boolean
  /** 显示字数，配合 maxLength 使用 @default false */
  showCount?: boolean
  /** 报错外观 */
  invalid?: boolean
}
/** 单行输入。 */
export const Input = forwardRef<HTMLInputElement, InputProps & { skin?: string }>(function Input(
  { value, defaultValue = '', onChange, size = 'md', prefix, suffix, clearable = false, showCount = false, invalid, disabled, id, required, className, style, skin = 'field', ...rest }, ref,
) {
  const f = useField({ id, invalid, disabled, required })
  const el = useRef<HTMLInputElement>(null)
  useImperativeHandle(ref, () => el.current as HTMLInputElement)
  const [v, set] = useValue(value, defaultValue)
  const change = (next: string, e?: ChangeEvent<HTMLInputElement>) => { set(next); onChange?.(next, e) }
  return (
    <span className={cx('mk-input mk-on', className)} style={style} data-size={size} data-invalid={f.invalid || undefined} data-disabled={f.disabled || undefined}>
      <Skin part={skin} />
      {renderIcon(prefix, size === 'sm' ? 18 : 22)}
      <input ref={el} id={f.id} value={v} disabled={f.disabled} required={f.required} {...f.aria} {...rest} onChange={(e) => change(e.target.value, e)} />
      {clearable && v !== '' && !f.disabled && <button type="button" className="mk-clear mk-press" aria-label="清空" onClick={() => { change(''); el.current?.focus() }}><Art part="search-clear" size={20} /></button>}
      {showCount && <small className="mk-count">{v.length}{rest.maxLength ? ` / ${rest.maxLength}` : ''}</small>}
      {suffix}
    </span>
  )
})

export interface SearchProps extends Omit<InputProps, 'prefix' | 'clearable' | 'type'> {
  /** 按回车时触发 */
  onSearch?: (value: string) => void
}
/** 搜索框。 */
export const Search = forwardRef<HTMLInputElement, SearchProps>(function Search({ onSearch, onKeyDown, placeholder = '搜索', ...rest }, ref) {
  return (
    <Input ref={ref} type="search" skin="search" clearable placeholder={placeholder} aria-label={placeholder} prefix={<Art part="search-icon" size={24} />}
      {...rest} onKeyDown={(e) => { if (e.key === 'Enter' && !e.nativeEvent.isComposing) onSearch?.(e.currentTarget.value); onKeyDown?.(e) }} />
  )
})

export interface TextareaProps extends Native<TextareaHTMLAttributes<HTMLTextAreaElement>> {
  /** 内容（受控） */
  value?: string
  /** 初始内容 */
  defaultValue?: string
  /** 内容变化时触发 */
  onChange?: (value: string, e?: ChangeEvent<HTMLTextAreaElement>) => void
  /** 随内容自动长高 @default true */
  autoGrow?: boolean
  /** 显示字数 @default false */
  showCount?: boolean
  /** 报错外观 */
  invalid?: boolean
}
/** 多行输入。 */
export const Textarea = forwardRef<HTMLTextAreaElement, TextareaProps>(function Textarea(
  { value, defaultValue = '', onChange, autoGrow = true, showCount = false, invalid, disabled, id, required, rows = 3, className, style, ...rest }, ref,
) {
  const f = useField({ id, invalid, disabled, required })
  const [v, set] = useValue(value, defaultValue)
  return (
    <span className={cx('mk-area mk-on', className)} style={style} data-invalid={f.invalid || undefined} data-disabled={f.disabled || undefined} data-grow={autoGrow || undefined}>
      <Skin part="area" />
      <textarea ref={ref} id={f.id} rows={rows} value={v} disabled={f.disabled} required={f.required} {...f.aria} {...rest} onChange={(e) => { set(e.target.value); onChange?.(e.target.value, e) }} />
      {showCount && <small className="mk-count">{v.length}{rest.maxLength ? ` / ${rest.maxLength}` : ''}</small>}
    </span>
  )
})

// ---------- 数字 ----------

export interface NumberInputProps extends Native<InputHTMLAttributes<HTMLInputElement>, 'min' | 'max' | 'step'> {
  /** 数值（受控） */
  value?: number
  /** 初始数值 @default 0 */
  defaultValue?: number
  /** 数值变化时触发 */
  onChange?: (value: number) => void
  /** 最小值 @default -Infinity */
  min?: number
  /** 最大值 @default Infinity */
  max?: number
  /** 每次加减多少 @default 1 */
  step?: number
  /** 高度 @default 'md' */
  size?: Size
  /** 报错外观 */
  invalid?: boolean
}
/** 数字输入：可以直接键入，按住加减键连续变化。 */
export const NumberInput = forwardRef<HTMLInputElement, NumberInputProps>(function NumberInput(
  { value, defaultValue = 0, onChange, min = -Infinity, max = Infinity, step = 1, size = 'md', invalid, disabled, id, required, className, style, onBlur, onKeyDown, ...rest }, ref,
) {
  const { edition, has } = useKit()
  const own = has('num') // 勇士：加减键和数字在同一个框里
  const f = useField({ id, invalid, disabled, required })
  const [v, set] = useValue(value, defaultValue, onChange)
  const [text, setText] = useState<string | null>(null)
  const now = useRef(v)
  now.current = v
  const timer = useRef<ReturnType<typeof setTimeout>>(undefined)
  const digits = Math.max(0, ...[step, v].map((n) => (String(n).split('.')[1] ?? '').length))
  const put = (n: number) => { const next = clamp(Number(n.toFixed(digits)), min, max); now.current = next; set(next) }
  const commit = () => {
    if (text !== null && text.trim() !== '' && Number.isFinite(Number(text))) set(clamp(Number(text), min, max))
    setText(null)
  }
  const stop = () => clearTimeout(timer.current)
  useEffect(() => stop, [])
  const hold = (d: number) => (e: PointerEvent) => {
    if (e.button) return
    setText(null)
    put(now.current + d)
    const again = (wait: number) => { timer.current = setTimeout(() => { put(now.current + d); again(70) }, wait) }
    again(400)
  }
  const key = (d: 1 | -1) => {
    const part = edition === 'boxy' ? (d > 0 ? 'step-up' : 'step-down') : edition === 'round' ? 'step-side' : d > 0 ? 'step-plus' : 'step-minus'
    return (
      <button type="button" tabIndex={-1} className="mk-num-k mk-press" data-d={d} aria-label={d > 0 ? '增加' : '减少'} disabled={f.disabled || (d > 0 ? v >= max : v <= min)}
        onPointerDown={hold(d * step)} onPointerUp={stop} onPointerLeave={stop} onPointerCancel={stop}
        onClick={(e) => { if (e.detail === 0) put(v + d * step) }}><Art part={part} size={edition === 'mobile' ? 30 : own ? 25 : 20} /></button>
    )
  }
  return (
    <span className={cx('mk-num', own && 'mk-on', `k-${edition}`, className)} style={style} data-size={size} data-invalid={f.invalid || undefined} data-disabled={f.disabled || undefined}>
      {own && <Skin part="num" />}
      {edition !== 'boxy' && key(-1)}
      <span className={own ? 'mk-num-v' : 'mk-input mk-on'} data-size={size}>
        {!own && <Skin part="field" />}
        <input ref={ref} id={f.id} type="text" inputMode="decimal" role="spinbutton" autoComplete="off" value={text ?? String(v)} disabled={f.disabled} required={f.required}
          aria-valuenow={v} aria-valuemin={Number.isFinite(min) ? min : undefined} aria-valuemax={Number.isFinite(max) ? max : undefined} {...f.aria} {...rest}
          onChange={(e) => setText(e.target.value)} onBlur={(e) => { commit(); onBlur?.(e) }}
          onKeyDown={(e) => {
            onKeyDown?.(e)
            const d = { ArrowUp: step, ArrowDown: -step, PageUp: step * 10, PageDown: -step * 10 }[e.key]
            if (d) { e.preventDefault(); setText(null); put(v + d) } else if (e.key === 'Enter') commit()
          }} />
        {edition === 'boxy' && <span className="mk-num-col">{key(1)}{key(-1)}</span>}
      </span>
      {edition !== 'boxy' && key(1)}
    </span>
  )
})

// ---------- 下拉选择 ----------

export interface Option<T extends string = string> {
  /** 值 */
  value: T
  /** 显示文字 */
  label: string
  /** 图标 */
  icon?: IconLike
  /** 禁用 */
  disabled?: boolean
}
const letters = 'abcdefghjklmnopqrstwxyz'
const marks = '阿八嚓哒妸发旮哈讥咔垃痳拏噢妑七呥扨它穵夕丫帀' // 每个声母在拼音排序里的第一个字
/** 取拼音首字母，用来按键定位中文选项。 */
const initials = (s: string) => [...s].map((c) => {
  if (!/[\u4e00-\u9fff]/.test(c)) return c.toLowerCase()
  for (let i = marks.length - 1; i >= 0; i--) if (marks[i].localeCompare(c, 'zh-Hans-CN-u-co-pinyin') <= 0) return letters[i]
  return c
}).join('')
const toOptions = <T extends string>(o: readonly (T | Option<T>)[]): Option<T>[] => o.map((x) => (typeof x === 'string' ? { value: x, label: x } : x))

export interface SelectProps<T extends string = string> {
  /** 选项，纯文字可以直接写字符串 */
  options: readonly (T | Option<T>)[]
  /** 选中的值（受控） */
  value?: T
  /** 初始值 */
  defaultValue?: T
  /** 选中时触发 */
  onChange?: (value: T) => void
  /** 没选时显示的文字 @default '请选择' */
  placeholder?: string
  /** 高度 @default 'md' */
  size?: Size
  /** 禁用 */
  disabled?: boolean
  /** 报错外观 */
  invalid?: boolean
  /** 表单字段名 */
  name?: string
  /** 控件编号 */
  id?: string
  className?: string
  style?: CSSProperties
  /** 没有外层表单项时，给读屏软件的名字 */
  'aria-label'?: string
}
/** 下拉选择。 */
export function Select<T extends string = string>({ options, value, defaultValue, onChange, placeholder = '请选择', size = 'md', disabled, invalid, name, id, className, style, ...aria }: SelectProps<T>) {
  const f = useField({ id, invalid, disabled })
  const list = toOptions(options)
  const [v, set] = useValue<T | undefined>(value, defaultValue, onChange as (v: T | undefined) => void)
  const [open, setOpen] = useState(false)
  const [at, setAt] = useState(-1)
  const uid = useId()
  const box = useRef<HTMLButtonElement>(null)
  const pop = useRef<HTMLUListElement>(null)
  const typed = useRef({ text: '', time: 0 })
  const chosen = list.findIndex((o) => o.value === v)
  const show = (i = chosen) => { setAt(i >= 0 ? i : list.findIndex((o) => !o.disabled)); setOpen(true) }
  const pick = (i: number) => { if (list[i] && !list[i].disabled) set(list[i].value); setOpen(false) }
  useEffect(() => { if (open) pop.current?.children[at]?.scrollIntoView({ block: 'nearest' }) }, [open, at])
  const onKey = (e: KeyboardEvent) => {
    const j = stepIndex(e, open ? at : chosen, list.length, 'y', (i) => Boolean(list[i].disabled))
    if (j !== undefined) { e.preventDefault(); if (open) setAt(j); else show(e.key === 'ArrowDown' || e.key === 'ArrowUp' ? undefined : j) }
    else if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); if (open) pick(at); else show() }
    else if (e.key === 'Tab' && open) pick(at)
    else if (e.key.length === 1 && !e.metaKey && !e.ctrlKey && !e.altKey) {
      const t = typed.current
      t.text = (e.timeStamp - t.time < 600 ? t.text : '') + e.key.toLowerCase()
      t.time = e.timeStamp
      const hit = list.findIndex((o) => !o.disabled && (o.label.toLowerCase().startsWith(t.text) || initials(o.label).startsWith(t.text)))
      if (hit >= 0) { if (open) setAt(hit); else set(list[hit].value) }
    }
  }
  return (
    <span className={cx('mk-select', className)} style={style}>
      <button ref={box} type="button" id={f.id} role="combobox" aria-haspopup="listbox" aria-expanded={open} aria-controls={`${uid}-l`} disabled={f.disabled}
        aria-activedescendant={open && at >= 0 ? `${uid}-${at}` : undefined} aria-labelledby={f.labelId && !aria['aria-label'] ? `${f.labelId} ${uid}-v` : undefined} {...aria} {...f.aria}
        className="mk-input mk-on" data-size={size} data-invalid={f.invalid || undefined} data-disabled={f.disabled || undefined}
        onClick={() => (open ? setOpen(false) : show())} onKeyDown={onKey}>
        <Skin part="field" />
        <span id={`${uid}-v`} className="mk-select-v" data-empty={chosen < 0 || undefined}>{chosen >= 0 ? <>{renderIcon(list[chosen].icon, 22)}{list[chosen].label}</> : placeholder}</span>
        <Art part="select-arrow" size={size === 'sm' ? 20 : 24} />
      </button>
      {name && <input type="hidden" name={name} value={v ?? ''} />}
      {open && (
        <Float anchor={box} match gap={4} onDismiss={() => setOpen(false)} className="mk-pop mk-on">
          <Skin part="panel" />
          <ul ref={pop} id={`${uid}-l`} role="listbox" className="mk-menu" aria-label={aria['aria-label']}>
            {list.map((o, i) => (
              <li key={o.value} id={`${uid}-${i}`} role="option" aria-selected={i === chosen} aria-disabled={o.disabled || undefined} data-at={i === at || undefined} className="mk-item mk-on"
                onPointerMove={() => { if (!o.disabled && at !== i) setAt(i) }} onPointerDown={(e) => e.preventDefault()} onClick={() => { if (!o.disabled) pick(i) }}>
                {renderIcon(o.icon, 22)}<span>{o.label}</span>{i === chosen && <Tick />}
              </li>
            ))}
          </ul>
        </Float>
      )}
    </span>
  )
}
const Tick = () => <svg className="mk-tick" viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="M2.5 8.6 6.3 12.4 13.6 3.8" fill="none" stroke="currentColor" strokeWidth="2.6" strokeLinecap="round" strokeLinejoin="round" /></svg>

// ---------- 勾选 ----------

export interface CheckboxProps extends Omit<InputHTMLAttributes<HTMLInputElement>, 'onChange' | 'type' | 'size'> {
  /** 是否勾选（受控） */
  checked?: boolean
  /** 初始是否勾选 @default false */
  defaultChecked?: boolean
  /** 勾选变化时触发 */
  onChange?: (checked: boolean) => void
  /** 部分选中（用在全选上） @default false */
  partial?: boolean
  /** 文字 */
  children?: ReactNode
}
/** 复选框。 */
export const Checkbox = forwardRef<HTMLInputElement, CheckboxProps>(function Checkbox({ checked, defaultChecked = false, onChange, partial = false, disabled, className, style, children, ...rest }, ref) {
  const [on, set] = useValue(checked, defaultChecked, onChange)
  const el = useRef<HTMLInputElement>(null)
  useImperativeHandle(ref, () => el.current as HTMLInputElement)
  useEffect(() => { if (el.current) el.current.indeterminate = partial })
  return (
    <label className={cx('mk-check', className)} style={style} data-disabled={disabled || undefined}>
      <input ref={el} type="checkbox" checked={on} disabled={disabled} {...rest} onChange={(e) => set(e.target.checked)} />
      <span className="mk-mark" data-partial={partial || undefined}><Art part={on && !partial ? 'check-on' : 'check-off'} size={26} /></span>
      {children && <span>{children}</span>}
    </label>
  )
})

export interface CheckboxGroupProps<T extends string = string> extends Omit<HTMLAttributes<HTMLDivElement>, 'onChange' | 'defaultValue'> {
  /** 选项 */
  options: readonly (T | Option<T>)[]
  /** 已选的值（受控） */
  value?: readonly T[]
  /** 初始已选 @default [] */
  defaultValue?: readonly T[]
  /** 变化时触发 */
  onChange?: (value: T[]) => void
  /** 最前面加一个「全选」 @default false */
  selectAll?: boolean
  /** 禁用 */
  disabled?: boolean
  /** 表单字段名 */
  name?: string
}
/** 复选框组。 */
export function CheckboxGroup<T extends string = string>({ options, value, defaultValue = [], onChange, selectAll = false, disabled, name, className, ...rest }: CheckboxGroupProps<T>) {
  const f = useField({ disabled })
  const list = toOptions(options)
  const [v, set] = useValue<readonly T[]>(value, defaultValue, onChange as (v: readonly T[]) => void)
  const free = list.filter((o) => !o.disabled).map((o) => o.value)
  const all = free.every((x) => v.includes(x))
  return (
    <div role="group" aria-labelledby={f.labelId} aria-describedby={f.aria['aria-describedby']} className={cx('mk-choices', className)} {...rest}>
      {selectAll && <Checkbox checked={all} partial={!all && free.some((x) => v.includes(x))} disabled={f.disabled} onChange={(on) => set(on ? list.filter((o) => v.includes(o.value) || !o.disabled).map((o) => o.value) : v.filter((x) => !free.includes(x)))}>全选</Checkbox>}
      {list.map((o) => (
        <Checkbox key={o.value} name={name} value={o.value} checked={v.includes(o.value)} disabled={f.disabled || o.disabled}
          onChange={(on) => set(on ? list.map((x) => x.value).filter((x) => x === o.value || v.includes(x)) : v.filter((x) => x !== o.value))}>{o.label}</Checkbox>
      ))}
    </div>
  )
}

export interface RadioGroupProps<T extends string = string> extends Omit<HTMLAttributes<HTMLDivElement>, 'onChange' | 'defaultValue'> {
  /** 选项 */
  options: readonly (T | Option<T>)[]
  /** 选中的值（受控） */
  value?: T
  /** 初始值 */
  defaultValue?: T
  /** 选中时触发 */
  onChange?: (value: T) => void
  /** 禁用 */
  disabled?: boolean
  /** 表单字段名 */
  name?: string
}
/** 单选组。 */
export function RadioGroup<T extends string = string>({ options, value, defaultValue, onChange, disabled, name, className, ...rest }: RadioGroupProps<T>) {
  const f = useField({ disabled })
  const uid = useId()
  const [v, set] = useValue<T | undefined>(value, defaultValue, onChange as (v: T | undefined) => void)
  return (
    <div role="radiogroup" aria-labelledby={f.labelId} aria-describedby={f.aria['aria-describedby']} className={cx('mk-choices', className)} {...rest}>
      {toOptions(options).map((o) => (
        <label key={o.value} className="mk-check" data-disabled={f.disabled || o.disabled || undefined}>
          <input type="radio" name={name ?? uid} value={o.value} checked={o.value === v} disabled={f.disabled || o.disabled} onChange={() => set(o.value)} />
          <span className="mk-mark"><Art part={o.value === v ? 'radio-on' : 'radio-off'} size={24} /></span>
          {renderIcon(o.icon, 24)}<span>{o.label}</span>
        </label>
      ))}
    </div>
  )
}

export interface SwitchProps extends Omit<InputHTMLAttributes<HTMLInputElement>, 'onChange' | 'type' | 'size'> {
  /** 是否打开（受控） */
  checked?: boolean
  /** 初始是否打开 @default false */
  defaultChecked?: boolean
  /** 变化时触发 */
  onChange?: (checked: boolean) => void
  /** 文字 */
  children?: ReactNode
}
/** 开关。 */
export const Switch = forwardRef<HTMLInputElement, SwitchProps>(function Switch({ checked, defaultChecked = false, onChange, disabled, id, className, style, children, ...rest }, ref) {
  const { edition } = useKit()
  const f = useField({ id, disabled })
  const [on, set] = useValue(checked, defaultChecked, onChange)
  return (
    <label className={cx('mk-check mk-switch', `k-${edition}`, className)} style={style} data-disabled={f.disabled || undefined}>
      <input ref={ref} id={f.id} type="checkbox" role="switch" checked={on} disabled={f.disabled} {...rest} onChange={(e) => set(e.target.checked)} />
      <span className="mk-rail mk-on" data-on={on || undefined}>
        <Skin part={on ? 'switch-on' : 'switch-off'} />
        <Art part={on ? 'knob-on' : 'knob-off'} className="mk-knob" />
        {edition === 'hero' && <span className="mk-rail-t" aria-hidden="true"><b>关闭</b><b>开启</b></span>}
      </span>
      {children && <span>{children}</span>}
    </label>
  )
})

// ---------- 滑动条与评分 ----------

export interface SliderProps extends Omit<InputHTMLAttributes<HTMLInputElement>, 'onChange' | 'value' | 'defaultValue' | 'type' | 'size' | 'min' | 'max' | 'step'> {
  /** 数值（受控） */
  value?: number
  /** 初始数值 @default 0 */
  defaultValue?: number
  /** 拖动时触发 */
  onChange?: (value: number) => void
  /** 最小值 @default 0 */
  min?: number
  /** 最大值 @default 100 */
  max?: number
  /** 步长 @default 1 */
  step?: number
  /** 拖动时滑块上方显示的文字 @default 数值本身 */
  format?: (value: number) => string
  /** 刻度文字，平均分布 */
  marks?: readonly string[]
}
/** 滑动条。 */
export const Slider = forwardRef<HTMLInputElement, SliderProps>(function Slider({ value, defaultValue = 0, onChange, min = 0, max = 100, step = 1, format = String, marks, disabled, id, className, style, ...rest }, ref) {
  const { edition, has } = useKit()
  const own = has('slider') // 勇士的音量条：金属箭头的框，黄条填到哪儿就是多少，数值写在正中
  const f = useField({ id, disabled })
  const [v, set] = useValue(value, defaultValue, onChange)
  const p = max > min ? (clamp(v, min, max) - min) / (max - min) : 0
  return (
    <span className={cx('mk-slider', `k-${edition}`, className)} data-own={own || undefined} data-disabled={f.disabled || undefined} style={{ '--p': p, ...style } as CSSProperties}>
      <span className="mk-slot-line">
        <span className="mk-track mk-on"><Skin part={own ? 'slider' : 'track'} /><span className="mk-fill mk-on" data-zero={(own && !p) || undefined}><Skin part={own ? 'slider-fill' : 'bar-main'} /></span></span>
        <span className="mk-thumb">{!own && <Art part="thumb" />}<output className="mk-hint mk-on">{!own && <Skin part="tip" />}{format(v)}</output></span>
        <input ref={ref} id={f.id} type="range" min={min} max={max} step={step} value={v} disabled={f.disabled} aria-valuetext={format(v)} {...f.aria} {...rest} onChange={(e) => set(Number(e.target.value))} />
      </span>
      {marks && <span className="mk-marks" aria-hidden="true">{marks.map((m) => <small key={m}>{m}</small>)}</span>}
    </span>
  )
})

export interface RateProps extends Omit<HTMLAttributes<HTMLSpanElement>, 'onChange' | 'defaultValue'> {
  /** 分数（受控） */
  value?: number
  /** 初始分数 @default 0 */
  defaultValue?: number
  /** 打分时触发 */
  onChange?: (value: number) => void
  /** 总数 @default 5 */
  count?: number
  /** 图案：星星或爱心 @default 'star' */
  shape?: 'star' | 'heart'
  /** 允许半颗 @default false */
  half?: boolean
  /** 只读，可以显示任意小数 @default false */
  readOnly?: boolean
  /** 禁用 */
  disabled?: boolean
  /** 每颗的像素尺寸 @default 32 */
  size?: number
  /** 表单字段名 */
  name?: string
}
/** 评分。 */
export function Rate({ value, defaultValue = 0, onChange, count = 5, shape = 'star', half = false, readOnly = false, disabled, size = 32, name, className, ...rest }: RateProps) {
  const f = useField({ disabled })
  const [v, set] = useValue(value, defaultValue, onChange)
  const [over, setOver] = useState<number | null>(null)
  const kind = shape === 'star' ? 'rate' : 'heart'
  const live = !readOnly && !f.disabled
  const unit = half ? 0.5 : 1
  const shown = over ?? v
  const at = (e: PointerEvent<HTMLElement>, i: number) => {
    const r = e.currentTarget.getBoundingClientRect()
    return i + (half && e.clientX - r.left < r.width / 2 ? 0.5 : 1)
  }
  const name1 = shape === 'star' ? '颗星' : '颗心'
  const text = `${v} ${name1}，共 ${count} ${name1}`
  return (
    <span className={cx('mk-rate', className)} data-disabled={f.disabled || undefined} aria-labelledby={f.labelId} {...f.aria}
      {...(live ? {
        role: 'slider', tabIndex: 0, id: f.id, 'aria-valuemin': 0, 'aria-valuemax': count, 'aria-valuenow': v, 'aria-valuetext': text,
        onPointerLeave: () => setOver(null),
        onKeyDown: (e: KeyboardEvent) => {
          const next = { ArrowRight: v + unit, ArrowUp: v + unit, ArrowLeft: v - unit, ArrowDown: v - unit, Home: 0, End: count }[e.key] ?? (/^[0-9]$/.test(e.key) ? Number(e.key) : undefined)
          if (next !== undefined) { e.preventDefault(); set(clamp(next, 0, count)) }
        },
      } : { role: 'img', 'aria-label': rest['aria-label'] ? `${rest['aria-label']}：${text}` : text })} {...rest}>
      {Array.from({ length: count }, (_, i) => (
        <span key={i} className="mk-rate-i" style={{ '--s': `${size}px`, '--f': clamp(shown - i, 0, 1) } as CSSProperties}
          onPointerMove={live ? (e) => { if (e.pointerType === 'mouse') setOver(at(e, i)) } : undefined}
          onPointerUp={live ? (e) => { const n = at(e, i); setOver(null); set(n === v ? 0 : n) } : undefined}>
          <Art part={`${kind}-off`} size={size} /><Art part={`${kind}-on`} size={size} />
        </span>
      ))}
      {name && <input type="hidden" name={name} value={v} />}
    </span>
  )
}

// ---------- 日期 ----------

const pad = (n: number) => String(n).padStart(2, '0')
/** 日期统一用「年-月-日」字符串，避开时区换算。 */
export const isoDate = (y: number, m: number, d: number) => { const t = new Date(y, m - 1, d); return `${t.getFullYear()}-${pad(t.getMonth() + 1)}-${pad(t.getDate())}` }
const parts = (s: string) => s.split('-').map(Number) as [number, number, number]
const today = () => { const t = new Date(); return isoDate(t.getFullYear(), t.getMonth() + 1, t.getDate()) }
const weekNames = ['一', '二', '三', '四', '五', '六', '日']
const weekOf = (s: string) => { const [y, m, d] = parts(s); return (new Date(y, m - 1, d).getDay() + 6) % 7 }
export const formatDate = (s: string) => { const [y, m, d] = parts(s); return `${y} 年 ${m} 月 ${d} 日 周${weekNames[weekOf(s)]}` }

export interface CalendarProps extends Omit<HTMLAttributes<HTMLDivElement>, 'onChange' | 'defaultValue'> {
  /** 选中的日期，写成 2026-12-27 这样（受控） */
  value?: string
  /** 初始日期 */
  defaultValue?: string
  /** 选中时触发 */
  onChange?: (date: string) => void
  /** 最早可选 */
  min?: string
  /** 最晚可选 */
  max?: string
  /** 某天下方的小标记，返回图标或文字 */
  mark?: (date: string) => ReactNode
}
/** 日历。 */
export function Calendar({ value, defaultValue = '', onChange, min, max, mark, className, ...rest }: CalendarProps) {
  const [v, set] = useValue(value, defaultValue, onChange)
  const [at, setAt] = useState(() => v || today())
  const grid = useRef<HTMLDivElement>(null)
  const follow = useRef(false)
  const [y, m] = parts(at)
  const now = today()
  const lead = weekOf(isoDate(y, m, 1))
  const total = new Date(y, m, 0).getDate()
  const rows = Math.ceil((lead + total) / 7)
  const out = (d: string) => Boolean((min && d < min) || (max && d > max))
  const shift = (d: number, months = 0) => {
    const [yy, mm, dd] = parts(at)
    const last = new Date(yy, mm + months, 0).getDate()
    setAt(isoDate(yy, mm + months, months ? Math.min(dd, last) : dd + d))
  }
  useEffect(() => { if (follow.current) { follow.current = false; grid.current?.querySelector<HTMLElement>('[tabindex="0"]')?.focus() } }, [at])
  const nav = (d: -1 | 1, label: string) => <button type="button" className="mk-arrow mk-press" data-flip={d > 0 || undefined} aria-label={label} onClick={() => shift(0, d)}><Art part="arrow" size={22} /></button>
  return (
    <div className={cx('mk-cal', className)} {...rest}>
      <div className="mk-cal-h">{nav(-1, '上个月')}<b aria-live="polite">{y} 年 {m} 月</b>{nav(1, '下个月')}</div>
      <div ref={grid} role="grid" aria-label={`${y} 年 ${m} 月`} className="mk-cal-g" onKeyDown={(e) => {
        const go: Record<string, [number, number?]> = { ArrowLeft: [-1], ArrowRight: [1], ArrowUp: [-7], ArrowDown: [7], PageUp: [0, -1], PageDown: [0, 1], Home: [-weekOf(at)], End: [6 - weekOf(at)] }
        const g = go[e.key]
        if (g) { e.preventDefault(); follow.current = true; shift(...g) }
      }}>
        <div role="row">{weekNames.map((w) => <span key={w} role="columnheader" aria-label={`周${w}`}>{w}</span>)}</div>
        {Array.from({ length: rows }, (_, r) => (
          <div role="row" key={r}>
            {Array.from({ length: 7 }, (_, c) => {
              const d = r * 7 + c - lead + 1
              if (d < 1 || d > total) return <span key={c} role="gridcell" />
              const s = isoDate(y, m, d)
              return (
                <button key={c} type="button" role="gridcell" className="mk-day mk-on" tabIndex={s === at ? 0 : -1} aria-selected={s === v} aria-current={s === now ? 'date' : undefined} disabled={out(s)}
                  aria-label={formatDate(s)} onClick={() => { setAt(s); set(s) }}>
                  {s === v && <Skin part="btn-primary" />}<b>{d}</b>{mark?.(s)}
                </button>
              )
            })}
          </div>
        ))}
      </div>
    </div>
  )
}

export interface DatePickerProps extends Pick<CalendarProps, 'value' | 'defaultValue' | 'onChange' | 'min' | 'max' | 'mark'> {
  /** 没选时显示的文字 @default '选择日期' */
  placeholder?: string
  /** 高度 @default 'md' */
  size?: Size
  /** 禁用 */
  disabled?: boolean
  /** 报错外观 */
  invalid?: boolean
  /** 表单字段名 */
  name?: string
  id?: string
  className?: string
  style?: CSSProperties
  'aria-label'?: string
}
/** 日期选择。 */
export function DatePicker({ value, defaultValue = '', onChange, min, max, mark, placeholder = '选择日期', size = 'md', disabled, invalid, name, id, className, style, ...aria }: DatePickerProps) {
  const f = useField({ id, disabled, invalid })
  const [v, set] = useValue(value, defaultValue, onChange)
  const [open, setOpen] = useState(false)
  const uid = useId()
  const box = useRef<HTMLButtonElement>(null)
  const pop = useRef<HTMLDivElement>(null)
  const hide = () => { setOpen(false); box.current?.focus() }
  useEffect(() => { if (open) pop.current?.querySelector<HTMLElement>('[role=gridcell][tabindex="0"]')?.focus() }, [open])
  return (
    <span className={cx('mk-select', className)} style={style}>
      <button ref={box} type="button" id={f.id} aria-haspopup="dialog" aria-expanded={open} disabled={f.disabled} className="mk-input mk-on" data-size={size} data-invalid={f.invalid || undefined} data-disabled={f.disabled || undefined}
        aria-labelledby={f.labelId && !aria['aria-label'] ? `${f.labelId} ${uid}-v` : undefined} {...aria} {...f.aria}
        onClick={() => setOpen(!open)} onKeyDown={(e) => { if (e.key === 'ArrowDown') { e.preventDefault(); setOpen(true) } }}>
        <Skin part="field" />
        <span id={`${uid}-v`} className="mk-select-v" data-empty={!v || undefined}>{v ? formatDate(v) : placeholder}</span>
        <Art part="i-clock" size={24} />
      </button>
      {name && <input type="hidden" name={name} value={v} />}
      {open && (
        <Float ref={pop} anchor={box} onDismiss={(why) => (why === 'escape' ? hide() : setOpen(false))} role="dialog" aria-label={placeholder} className="mk-pop mk-on">
          <Skin part="panel" />
          <Calendar value={v} min={min} max={max} mark={mark} onChange={(d) => { set(d); hide() }} />
        </Float>
      )}
    </span>
  )
}

// ---------- 上传 ----------

export interface UploadFile {
  /** 编号 */
  id: string
  /** 文件名 */
  name: string
  /** 字节数 */
  size: number
  /** 原始文件 */
  file?: File
  /** 图片地址，用来显示缩略图 */
  url?: string
  /** 状态 */
  status: 'ready' | 'doing' | 'done' | 'error'
  /** 上传进度 0–100 */
  progress?: number
  /** 失败原因 */
  error?: string
}
export interface UploadProps extends Omit<HTMLAttributes<HTMLDivElement>, 'onChange' | 'defaultValue'> {
  /** 文件列表（受控） */
  value?: readonly UploadFile[]
  /** 初始文件列表 @default [] */
  defaultValue?: readonly UploadFile[]
  /** 列表变化时触发 */
  onChange?: (files: UploadFile[]) => void
  /** 真正的上传动作：返回地址，过程中回报进度；不给就只选不传 */
  upload?: (file: File, onProgress: (percent: number) => void) => Promise<string | void>
  /** 接受的类型，写法同原生 accept */
  accept?: string
  /** 可以多选 @default false */
  multiple?: boolean
  /** 最多几个 */
  maxCount?: number
  /** 单个文件最大字节数 */
  maxSize?: number
  /** 按钮文字 @default '上传文件' */
  label?: string
  /** 禁用 */
  disabled?: boolean
}
const sizeText = (n: number) => (n < 1024 ? `${n} B` : n < 1048576 ? `${(n / 1024).toFixed(0)} KB` : `${(n / 1048576).toFixed(1)} MB`)
const accepts = (f: File, accept?: string) => !accept || accept.split(',').map((x) => x.trim().toLowerCase()).some((a) => (a.startsWith('.') ? f.name.toLowerCase().endsWith(a) : a.endsWith('/*') ? f.type.startsWith(a.slice(0, -1)) : f.type === a))
let serial = 0

/** 上传：点击或拖入文件，带缩略图、进度和校验。 */
export function Upload({ value, defaultValue = [], onChange, upload, accept, multiple = false, maxCount = multiple ? Infinity : 1, maxSize = Infinity, label = '上传文件', disabled, className, ...rest }: UploadProps) {
  const f = useField({ disabled })
  const [files, set] = useValue<readonly UploadFile[]>(value, defaultValue, onChange as (v: readonly UploadFile[]) => void)
  const [over, setOver] = useState(false)
  const now = useRef(files)
  now.current = files
  const urls = useRef(new Map<string, string>())
  const input = useRef<HTMLInputElement>(null)
  useEffect(() => { const m = urls.current; return () => m.forEach((u) => URL.revokeObjectURL(u)) }, [])
  const put = (next: readonly UploadFile[]) => { now.current = next; set(next) }
  const patch = (id: string, p: Partial<UploadFile>) => put(now.current.map((x) => (x.id === id ? { ...x, ...p } : x)))
  const send = (item: UploadFile) => {
    if (!upload || !item.file) return
    patch(item.id, { status: 'doing', progress: 0, error: undefined })
    upload(item.file, (n) => patch(item.id, { progress: clamp(Math.round(n), 0, 100) })).then(
      (url) => patch(item.id, { status: 'done', progress: 100, ...(url ? { url } : {}) }),
      (e: unknown) => patch(item.id, { status: 'error', error: e instanceof Error ? e.message : '上传失败' }))
  }
  const add = (list: FileList | null) => {
    const picked = [...(list ?? [])].map((file): UploadFile => {
      const id = `f${++serial}`
      const bad = !accepts(file, accept) ? '文件类型不支持' : file.size > maxSize ? `超过 ${sizeText(maxSize)}` : undefined
      let url: string | undefined
      if (!bad && file.type.startsWith('image/')) { url = URL.createObjectURL(file); urls.current.set(id, url) }
      return { id, name: file.name, size: file.size, file, url, status: bad ? 'error' : 'ready', error: bad }
    })
    if (!picked.length) return
    const keep = maxCount === 1 ? picked.slice(-1) : [...now.current, ...picked].slice(0, maxCount)
    put(keep)
    keep.filter((x) => x.status === 'ready' && picked.includes(x)).forEach(send)
  }
  const drop = (id: string) => { const u = urls.current.get(id); if (u) { URL.revokeObjectURL(u); urls.current.delete(id) } put(now.current.filter((x) => x.id !== id)) }
  const full = files.length >= maxCount && maxCount > 1
  const drag = (on: boolean) => (e: DragEvent) => { e.preventDefault(); if (!f.disabled) setOver(on) }
  return (
    <div className={cx('mk-upload', className)} data-over={over || undefined} onDragOver={drag(true)} onDragLeave={drag(false)}
      onDrop={(e) => { drag(false)(e); if (!f.disabled && !full) add(e.dataTransfer.files) }} {...rest}>
      <Button tone="cream" icon={accept?.startsWith('image') ? 'camera' : 'bag'} disabled={f.disabled || full} onClick={() => input.current?.click()}>{label}</Button>
      <input ref={input} id={f.id} type="file" className="mk-sr" tabIndex={-1} aria-label={label} accept={accept} multiple={multiple} disabled={f.disabled} onChange={(e) => { add(e.target.files); e.target.value = '' }} />
      {files.length > 0 && (
        <ul>
          {files.map((x) => (
            <li key={x.id} data-status={x.status}>
              {x.url ? <img src={x.url} alt="" /> : <Icon name="scroll" size={34} />}
              <span className="mk-up-t">
                <b>{x.name}</b>
                <small role={x.error ? 'alert' : undefined}>{x.error ?? (x.status === 'doing' ? `上传中 ${x.progress ?? 0}%` : `${sizeText(x.size)}${x.status === 'done' ? ' · 已上传' : ''}`)}</small>
                {x.status === 'doing' && <span className="mk-track mk-on" role="progressbar" aria-valuenow={x.progress ?? 0} aria-label={x.name} style={{ '--p': (x.progress ?? 0) / 100 } as CSSProperties}><Skin part="track" /><span className="mk-fill mk-on"><Skin part="bar-main" /></span></span>}
              </span>
              {x.status === 'error' && x.file && upload && accepts(x.file, accept) && x.size <= maxSize && <Button size="sm" tone="cream" onClick={() => send(x)}>重试</Button>}
              <CloseButton size={24} label={`移除 ${x.name}`} onClick={() => drop(x.id)} />
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
