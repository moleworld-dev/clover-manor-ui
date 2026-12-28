import { useState } from 'react'
import { Button, Input, Modal, Select, Space, useConfirm, useToast } from 'clover-manor-ui'
import { useThings } from '../things'

/** 对话框 */
export function Basic() {
  const [open, setOpen] = useState(false)
  const close = () => setOpen(false)
  const thing = useThings()
  return (
    <>
      <Button onClick={() => setOpen(true)}>领取见面礼</Button>
      <Modal open={open} onClose={close} title="见面礼" footer={<><Button tone="secondary" onClick={close}>以后再说</Button><Button onClick={close}>收下</Button></>}>
        <div className="gift"><img src={thing('bean').image} alt="" /> × 200 <img src={thing('present').image} alt="" /> × 1</div>
      </Modal>
    </>
  )
}

/** 里面放表单 */
export function WithForm() {
  const [open, setOpen] = useState(false)
  return (
    <>
      <Button tone="secondary" onClick={() => setOpen(true)}>改名</Button>
      <Modal open={open} onClose={() => setOpen(false)} title="改名" size="sm" footer={<Button onClick={() => setOpen(false)}>保存</Button>}>
        <Space vertical><Input aria-label="新名字" defaultValue="青团" autoFocus /><Select aria-label="颜色" defaultValue="橙色" options={['橙色', '蓝色', '紫色']} /></Space>
      </Modal>
    </>
  )
}

/** 命令式确认 */
export function Confirm() {
  const confirm = useConfirm()
  const toast = useToast()
  const drop = async () => {
    if (await confirm({ title: '丢掉南瓜？', body: '丢掉后找不回来。', okText: '丢掉', danger: true })) toast({ body: '已丢掉', mood: 'success' })
  }
  return <Button tone="danger" onClick={drop}>丢弃物品</Button>
}
