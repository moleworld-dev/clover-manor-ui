/** 全部原声的地址。单独一个文件，进到曲库那一页才加载，免得每开一页都多几百个请求。 */
export const files = import.meta.glob<string>('../src/assets/music/**/*.mp3', { eager: true, query: '?url', import: 'default' })
