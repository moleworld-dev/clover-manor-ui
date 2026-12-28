import { Upload } from 'clover-manor-ui'

/** 图片，带进度 */
export function Pictures() {
  // 演示用：真实项目里换成自己的上传请求
  const fake = (file: File, onProgress: (n: number) => void) => new Promise<void>((done, fail) => {
    let n = 0
    const t = setInterval(() => {
      onProgress((n += 12))
      if (n < 100) return
      clearInterval(t)
      if (file.name.includes('坏')) fail(new Error('服务器没收到'))
      else done()
    }, 120)
  })
  return <Upload label="上传照片" accept="image/*" multiple maxCount={4} maxSize={2 * 1024 * 1024} upload={fake} />
}
