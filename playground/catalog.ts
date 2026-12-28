/** 组件目录：文档站的侧栏、总览和组件页都从这里生成。 */
export interface Entry {
  /** 演示文件名，也是地址 */
  id: string
  /** 导出的组件名 */
  name: string
  zh: string
  /** 属性表取哪些类型 */
  props?: string[]
  /** 键盘操作 */
  keys?: [string, string][]
  /** 用到的部件（前缀匹配） */
  parts?: string[]
  /** 总览里放宽一格 */
  wide?: boolean
  /** 哪几版有原件，空格分隔；page 是页游两版的简写。不写表示四版都有 */
  only?: string
}
export interface Group { title: string; icon: string; items: Entry[] }

const move: [string, string] = ['← →', '在选项间移动']
export const groups: Group[] = [
  { title: '通用', icon: 'star', items: [
    { id: 'button', name: 'Button', zh: '按钮', props: ['ButtonProps'], keys: [['Enter、空格', '触发']], parts: ['btn-'] },
    { id: 'art-button', name: 'ArtButton', zh: '图字按钮', props: ['ArtButtonProps'], keys: [['Enter、空格', '触发']], parts: ['text-'] },
    { id: 'icon-button', name: 'IconButton', zh: '图标按钮', props: ['IconButtonProps', 'CloseButtonProps'], keys: [['Enter、空格', '触发']], parts: ['ibtn', 'close', 'modal-close'] },
    { id: 'icon', name: 'Icon', zh: '图标', props: ['IconProps'] },
    { id: 'title', name: 'Title', zh: '标题', props: ['TitleProps'], parts: ['title'] },
    { id: 'divider', name: 'Divider', zh: '分割线', props: ['DividerProps'], parts: ['divider'] },
    { id: 'space', name: 'Space', zh: '间距', props: ['SpaceProps'] },
  ] },
  { title: '导航', icon: 'map', items: [
    { id: 'tabs', name: 'Tabs', zh: '页签', props: ['TabsProps', 'TabItem'], keys: [['← →', '切换页签'], ['Home、End', '第一个、最后一个']], parts: ['tab-', 'panel'] },
    { id: 'pagination', name: 'Pagination', zh: '翻页', props: ['PaginationProps'], parts: ['arrow', 'page-'] },
    { id: 'breadcrumb', name: 'Breadcrumb', zh: '面包屑', props: ['BreadcrumbProps', 'CrumbItem'], parts: ['arrow'] },
    { id: 'steps', name: 'Steps', zh: '步骤条', props: ['StepsProps', 'StepItem'], parts: ['step-done', 'step-now', 'step-todo'] },
    { id: 'dropdown', name: 'Dropdown', zh: '下拉菜单', props: ['DropdownProps', 'MenuItem'], keys: [['↓ ↑', '打开并移动'], ['Enter', '选中'], ['Esc', '关闭，焦点回到按钮']], parts: ['panel', 'chevron'] },
    { id: 'menu', name: 'Menu', zh: '侧边菜单', props: ['MenuProps', 'MenuItem'], parts: ['tag'] },
  ] },
  { title: '数据录入', icon: 'pencil', items: [
    { id: 'field', name: 'Field', zh: '表单', props: ['FieldProps'], wide: true },
    { id: 'input', name: 'Input', zh: '输入框', props: ['InputProps'], parts: ['field'] },
    { id: 'search', name: 'Search', zh: '搜索框', props: ['SearchProps'], keys: [['Enter', '搜索']], parts: ['search'] },
    { id: 'textarea', name: 'Textarea', zh: '多行输入', props: ['TextareaProps'], parts: ['area'] },
    { id: 'number-input', name: 'NumberInput', zh: '数字输入', props: ['NumberInputProps'], keys: [['↑ ↓', '加减一步'], ['PageUp、PageDown', '加减十步'], ['Enter', '确认键入的数字']], parts: ['step-up', 'step-down', 'step-side', 'step-plus', 'step-minus', 'field'] },
    { id: 'select', name: 'Select', zh: '下拉选择', props: ['SelectProps', 'Option'], keys: [['↓ ↑', '打开并移动'], ['Enter、空格', '选中'], ['拼音首字母', '跳到对应的选项'], ['Esc', '关闭']], parts: ['field', 'panel', 'select-arrow'] },
    { id: 'checkbox', name: 'Checkbox', zh: '复选框', props: ['CheckboxProps', 'CheckboxGroupProps'], keys: [['空格', '勾选、取消']], parts: ['check-'] },
    { id: 'radio-group', name: 'RadioGroup', zh: '单选', props: ['RadioGroupProps'], keys: [['← → ↑ ↓', '切换选项']], parts: ['radio-'] },
    { id: 'switch', name: 'Switch', zh: '开关', props: ['SwitchProps'], keys: [['空格', '打开、关闭']], parts: ['switch-', 'knob-'] },
    { id: 'slider', name: 'Slider', zh: '滑动条', props: ['SliderProps'], keys: [['← →', '调一步'], ['Home、End', '最小、最大']], parts: ['track', 'bar-main', 'thumb'] },
    { id: 'rate', name: 'Rate', zh: '评分', props: ['RateProps'], keys: [['← →', '加减一颗'], ['0–9', '直接打分'], ['Home、End', '零分、满分']], parts: ['rate-', 'heart-'] },
    { id: 'calendar', name: 'Calendar', zh: '日历', props: ['CalendarProps'], keys: [['← → ↑ ↓', '移动一天、一周'], ['PageUp、PageDown', '上个月、下个月'], ['Enter', '选中']], parts: ['arrow'] },
    { id: 'date-picker', name: 'DatePicker', zh: '日期选择', props: ['DatePickerProps'], keys: [['↓', '打开日历'], ['Esc', '关闭']], parts: ['field', 'panel'] },
    { id: 'upload', name: 'Upload', zh: '上传', props: ['UploadProps', 'UploadFile'] },
  ] },
  { title: '数据展示', icon: 'book', items: [
    { id: 'card', name: 'Card', zh: '卡片', props: ['CardProps'], parts: ['card', 'panel'] },
    { id: 'collapse', name: 'Collapse', zh: '折叠面板', props: ['CollapseProps', 'CollapseItem'], keys: [['Enter、空格', '展开、收起']], parts: ['bar-head', 'chevron'] },
    { id: 'avatar', name: 'Avatar', zh: '头像', props: ['AvatarProps', 'AvatarGroupProps'], parts: ['avatar'] },
    { id: 'badge', name: 'Badge', zh: '角标', props: ['BadgeProps'], parts: ['badge-'] },
    { id: 'tag', name: 'Tag', zh: '标签', props: ['TagProps'], parts: ['tag'] },
    { id: 'list', name: 'List', zh: '列表', props: ['ListProps', 'ListItem'], parts: ['row'] },
    { id: 'table', name: 'Table', zh: '表格', props: ['TableProps', 'Column'], parts: ['thead'], wide: true },
    { id: 'timeline', name: 'Timeline', zh: '时间轴', props: ['TimelineProps', 'TimelineItem'], parts: ['step-done', 'step-now', 'step-todo'] },
    { id: 'carousel', name: 'Carousel', zh: '走马灯', props: ['CarouselProps'], keys: [['← →', '上一页、下一页']], parts: ['arrow'] },
    { id: 'statistic', name: 'Statistic', zh: '统计数字', props: ['StatisticProps'] },
    { id: 'descriptions', name: 'Descriptions', zh: '属性牌', props: ['DescriptionsProps', 'DescriptionItem'], parts: ['sheet'] },
    { id: 'picture', name: 'Picture', zh: '图片', props: ['PictureProps'] },
    { id: 'skeleton', name: 'Skeleton', zh: '骨架屏', props: ['SkeletonProps'] },
    { id: 'empty', name: 'Empty', zh: '空状态', props: ['EmptyProps'], parts: ['empty'] },
    { id: 'tooltip', name: 'Tooltip', zh: '文字提示', props: ['TooltipProps'], keys: [['Tab', '聚焦时出现'], ['Esc', '收起']], parts: ['tip'] },
    { id: 'popover', name: 'Popover', zh: '气泡卡片', props: ['PopoverProps'], keys: [['Enter、空格', '打开'], ['Esc', '关闭，焦点回到触发元素']], parts: ['panel'] },
    { id: 'scroll-area', name: 'ScrollArea', zh: '滚动区', props: ['ScrollAreaProps'], keys: [['↑ ↓、PageUp、PageDown', '滚动']], parts: ['scroll-'] },
  ] },
  { title: '反馈', icon: 'horn', items: [
    { id: 'modal', name: 'Modal', zh: '对话框', props: ['ModalProps', 'ConfirmOptions'], keys: [['Tab', '焦点只在框内循环'], ['Esc', '关闭']], parts: ['modal', 'title', 'modal-close'] },
    { id: 'drawer', name: 'Drawer', zh: '抽屉', props: ['DrawerProps'], keys: [['Esc', '关闭']] },
    { id: 'toast', name: 'useToast', zh: '提示', props: ['ToastOptions'], parts: ['toast', 'card'] },
    { id: 'broadcast', name: 'Broadcast', zh: '公告条', props: ['BroadcastProps'], parts: ['broadcast'], wide: true },
    { id: 'alert', name: 'Alert', zh: '警告条', props: ['AlertProps'], parts: ['panel', 'result-'] },
    { id: 'popconfirm', name: 'Popconfirm', zh: '气泡确认', props: ['PopconfirmProps', 'ConfirmOptions'], keys: [['Enter', '确认'], ['Esc', '取消']], parts: ['panel'] },
    { id: 'progress', name: 'Progress', zh: '进度', props: ['ProgressProps', 'RingProps'], parts: ['track', 'bar-', 'icon-frame'] },
    { id: 'loading', name: 'Loading', zh: '加载', props: ['LoadingProps', 'SpinProps'], parts: ['loading', 'walk'] },
    { id: 'result', name: 'Result', zh: '结果', props: ['ResultProps'] },
    { id: 'level-up', name: 'LevelUp', zh: '升级弹窗', props: ['LevelUpProps'], keys: [['Esc、Enter', '关闭']], parts: ['lvup-'] },
    { id: 'tour', name: 'Tour', zh: '新手引导', props: ['TourProps', 'TourStep'], keys: [['Esc', '退出引导']], parts: ['panel'] },
  ] },
  { title: '庄园', icon: 'home', items: [
    { id: 'item-slot', name: 'ItemSlot', zh: '物品格', props: ['ItemSlotProps'], parts: ['slot'] },
    { id: 'item', name: 'Item', zh: '物品图', props: ['ItemProps'], wide: true },
    { id: 'backpack', name: 'Backpack', zh: '背包', props: ['BackpackProps', 'BackpackItem'], keys: [['← → ↑ ↓', '在格子间移动'], ['Enter、空格', '选中']], parts: ['slot'], wide: true },
    { id: 'coin', name: 'Coin', zh: '货币', props: ['CoinProps'], parts: ['coin-'] },
    { id: 'digits', name: 'Digits', zh: '图字数字', props: ['DigitsProps'], parts: ['digit-', 'led-'] },
    { id: 'level', name: 'Level', zh: '等级', props: ['LevelProps'], parts: ['level-'] },
    { id: 'medal', name: 'Medal', zh: '勋章', props: ['MedalProps'], parts: ['medal-'] },
    { id: 'grade', name: 'Grade', zh: '评级', props: ['GradeProps'], parts: ['grade-'], only: 'page mobile' },
    { id: 'signal', name: 'Signal', zh: '信号', props: ['SignalProps'], parts: ['signal'], only: 'page mobile' },
    { id: 'battery', name: 'Battery', zh: '电量', props: ['BatteryProps'], parts: ['battery-'], only: 'mobile' },
    { id: 'bubble', name: 'Bubble', zh: '聊天气泡', props: ['BubbleProps'], parts: ['bubble'] },
    { id: 'dialogue', name: 'Dialogue', zh: '角色对话', props: ['DialogueProps'], keys: [['Enter、空格', '跳到句尾、下一句']], parts: ['card', 'title'], wide: true },
    { id: 'emote', name: 'Emote', zh: '表情', props: ['EmoteProps', 'EmotePickerProps'], keys: [move, ['Enter', '选中']] },
    { id: 'npc', name: 'Npc', zh: '角色', props: ['NpcProps'], wide: true },
    { id: 'creature', name: 'Creature', zh: '摩灵骑宠', props: ['CreatureProps', 'CreatureInfo'], wide: true, only: 'page' },
    { id: 'crop', name: 'Crop', zh: '作物', props: ['CropProps', 'CropInfo'], wide: true, only: 'page' },
    { id: 'livestock', name: 'Livestock', zh: '牧场动物', props: ['LivestockProps', 'LivestockInfo'], wide: true, only: 'page' },
    { id: 'room', name: 'Room', zh: '小屋布置', props: ['RoomProps', 'RoomItem', 'SpotProps', 'ShoalProps', 'RoomInfo'], keys: [['拖着时 ← →', '转向'], ['拖着时 ↑ ↓', '换样子'], ['Tab 选中后方向键', '挪 10，按住 Shift 挪 1'], ['R', '转向'], ['Enter、空格', '换样子'], ['Delete、退格', '收走']], wide: true, only: 'page' },
    { id: 'furniture', name: 'Furniture', zh: '家具摆设', props: ['FurnitureProps', 'FurnitureInfo'], keys: [['Enter、空格', '换样子']], wide: true, only: 'page' },
    { id: 'house', name: 'House', zh: '小屋外观', props: ['HouseProps', 'HouseInfo'], wide: true, only: 'page' },
    { id: 'dish', name: 'Dish', zh: '餐厅的菜', props: ['DishProps', 'DishInfo'], wide: true, only: 'page' },
    { id: 'fish', name: 'Fish', zh: '海底生物', props: ['FishProps', 'FishInfo'], wide: true, only: 'page' },
    { id: 'newspaper', name: 'Newspaper', zh: '摩尔时报', props: ['NewspaperProps', 'NewsPage', 'NewsCoverProps', 'NewsLookInfo', 'NewsIssue'], keys: [['← →', '换页签'], ['Home、End', '第一个、最后一个']], wide: true, only: 'page' },
    { id: 'angel', name: 'Angel', zh: '乐园天使', props: ['AngelProps', 'AngelInfo'], wide: true, only: 'page' },
    { id: 'spirit', name: 'Spirit', zh: '勇士精灵', props: ['SpiritProps'], wide: true, only: 'hero' },
    { id: 'collect-card', name: 'CollectCard', zh: '收集卡', props: ['CollectCardProps'], keys: [['Enter、空格', '选中']], parts: ['collect', 'orb-', 'quality-'], wide: true },
    { id: 'name-card', name: 'NameCard', zh: '名片', props: ['NameCardProps'], parts: ['idcard-'], wide: true, only: 'page mobile' },
    { id: 'sticker', name: 'Sticker', zh: '贴纸', props: ['StickerProps'], only: 'page mobile' },
    { id: 'postcard', name: 'Postcard', zh: '明信片', props: ['PostcardProps'], wide: true, only: 'page mobile' },
    { id: 'book', name: 'Book', zh: '翻页书', props: ['BookProps'], parts: ['spread-', 'leaf-'], only: 'hero' },
    { id: 'cover', name: 'Cover', zh: '封面', props: ['CoverProps'] },
    { id: 'banner', name: 'Banner', zh: '横幅', props: ['BannerProps'], wide: true, only: 'page mobile' },
    { id: 'photo-frame', name: 'PhotoFrame', zh: '相框', props: ['PhotoFrameProps'], parts: ['photo-gold'], wide: true, only: 'page mobile' },
    { id: 'illus', name: 'Illus', zh: '插画', props: ['IllusProps'], only: 'page mobile' },
    { id: 'scene', name: 'Scene', zh: '场景', props: ['SceneProps'] },
    { id: 'falling', name: 'Falling', zh: '飘落', props: ['FallingProps'], parts: ['fall-'], only: 'page mobile' },
    { id: 'stamp', name: 'Stamp', zh: '印章', props: ['StampProps'], parts: ['stamp', 'sold'] },
    { id: 'board', name: 'Board', zh: '板子', props: ['BoardProps'], parts: ['board-'], wide: true },
    { id: 'rank-list', name: 'RankList', zh: '排行榜', props: ['RankListProps', 'RankItem'], parts: ['rank-'] },
    { id: 'sign-in', name: 'SignIn', zh: '签到', props: ['SignInProps', 'SignDay'], parts: ['day-', 'stamp'], wide: true },
    { id: 'wheel', name: 'Wheel', zh: '转盘', props: ['WheelProps', 'Prize'], parts: ['wheel'] },
    { id: 'flip-card', name: 'FlipCard', zh: '翻牌', props: ['FlipCardProps'], keys: [['Enter、空格', '翻面']], parts: ['back-', 'face-', 'card-blank'], wide: true },
    { id: 'tarot', name: 'TarotCard', zh: '塔罗牌', props: ['TarotCardProps', 'TarotMeaning', 'TarotDraw'], keys: [['Enter、空格', '翻牌']], parts: ['back-sun', 'divine-'], wide: true, only: 'page' },
    { id: 'crystal-ball', name: 'CrystalBall', zh: '水晶球', props: ['CrystalBallProps'], parts: ['crystal', 'rune-'], only: 'mobile' },
    { id: 'dice', name: 'Dice', zh: '骰子', props: ['DiceProps'], keys: [['Enter、空格', '掷一次']], only: 'page' },
    { id: 'countdown', name: 'Countdown', zh: '倒计时', props: ['CountdownProps'], },
    { id: 'ready-go', name: 'ReadyGo', zh: '倒数开场', props: ['ReadyGoProps'], parts: ['ready-'] },
  ] },
  { title: '动画', icon: 'star', items: [
    { id: 'mole', name: 'Mole', zh: '摩尔换装', props: ['MoleProps', 'Cloth'], wide: true, only: 'page' },
    { id: 'lamu', name: 'Lamu', zh: '拉姆', props: ['LamuProps'], wide: true, only: 'page' },
    { id: 'map-npc', name: 'MapNpc', zh: '地图角色', props: ['MapNpcProps', 'MapNpcInfo'], wide: true, only: 'page' },
    { id: 'clip', name: 'Clip', zh: '动画片段', props: ['ClipProps'], wide: true, only: 'page hero' },
    { id: 'throw', name: 'ThrowField', zh: '投掷', props: ['ThrowFieldProps'], keys: [['Enter、空格', '往场地中间扔一个']], wide: true, only: 'page' },
    { id: 'click-effect', name: 'ClickEffect', zh: '点击特效', props: ['ClickEffectProps'], only: 'page hero' },
  ] },
  { title: '声音', icon: 'music', items: [
    { id: 'music-player', name: 'MusicPlayer', zh: '音乐播放器', props: ['MusicPlayerProps', 'MusicTrack', 'MusicInfo'], keys: [['Tab', '在按键、进度和音量间移动'], ['← →', '进度快退快进，或者调音量']], parts: ['player', 'sound-'], wide: true, only: 'page mobile' },
    { id: 'sound', name: 'UiSounds', zh: '音效', props: ['UiSoundsProps', 'PlayOptions', 'SoundInfo'] },
  ] },
]
export const entries = groups.flatMap((g) => g.items.map((x) => ({ ...x, group: g.title })))
/** 这一版有没有这个组件的原件。 */
export const fits = (x: { only?: string }, edition: string) => !x.only || editionsOf(x).includes(edition)
/** only 展开成版本列表。 */
export const editionsOf = (x: { only?: string }) => (x.only ?? '').split(' ').flatMap((v) => (v === 'page' ? ['boxy', 'round'] : v ? [v] : []))
