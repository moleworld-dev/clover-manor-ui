import { useState } from 'react'
import { Button, CheckboxGroup, DatePicker, Field, Input, RadioGroup, Select, Space, useToast } from 'clover-manor-ui'

/** 报错与说明 */
export function Errors() {
  const [name, setName] = useState('')
  return (
    <Space vertical gap={18}>
      <Field label="昵称" required hint="2 到 8 个字" error={name.length === 1 ? '至少 2 个字' : undefined}>
        <Input value={name} onChange={setName} maxLength={8} showCount placeholder="给摩尔起个名字" />
      </Field>
      <Field label="庄园编号" inline><Input defaultValue="100861" disabled /></Field>
    </Space>
  )
}

/** 完整表单 */
export function FullForm() {
  const toast = useToast()
  return (
    <form className="stack" onSubmit={(e) => {
      e.preventDefault()
      const data = new FormData(e.currentTarget)
      toast({ mood: 'success', title: '已提交', body: `${data.get('name')}，${data.get('job')}，${data.getAll('like').join('、') || '没选爱好'}` })
    }}>
      <Field label="昵称" required><Input name="name" defaultValue="青团" required /></Field>
      <Field label="职业"><Select name="job" defaultValue="园丁" options={['园丁', '厨师', '向导', '骑士']} /></Field>
      <Field label="入园日期"><DatePicker name="date" defaultValue="2026-12-27" /></Field>
      <Field label="颜色"><RadioGroup name="color" defaultValue="橙色" options={['橙色', '蓝色', '紫色']} /></Field>
      <Field label="爱好"><CheckboxGroup name="like" defaultValue={['种菜']} options={['种菜', '钓鱼', '做饭', '滑雪']} /></Field>
      <Space justify="end"><Button type="submit">提交</Button></Space>
    </form>
  )
}
