/**
 * 病情地图图表的示例数据。
 * 按「地区 + 作物」取数：getChartSlice(region, crop)。
 * 全省小麦 / 玉米 / 水稻的月度、周度曲线与后端 history 接口里的手写曲线一致，
 * 接口可用时页面改用接口数字。其余地区、其余作物，以及病种占比，都是示例。
 * 要改某个地市的高低，改 REGION_WEIGHT；要改病种名单，改 DISEASES。
 */

export const REGIONS = [
  '全省',
  '郑州市', '开封市', '洛阳市', '平顶山市', '安阳市', '鹤壁市', '新乡市',
  '焦作市', '濮阳市', '许昌市', '漯河市', '三门峡市', '南阳市', '商丘市',
  '信阳市', '周口市', '驻马店市', '济源示范区',
]

/** 小麦在知识库和地图里使用；其余为当前模型覆盖的作物。 */
export const CHART_CROPS = [
  '小麦', '水稻', '玉米', '番茄', '葡萄', '苹果', '柑橘', '草莓', '黄瓜', '樱桃', '马铃薯',
]

export const PROVINCE_MONTHLY = {
  小麦: [2, 3, 18, 42, 65, 30, 8, 2, 1, 1, 1, 1],
  玉米: [1, 1, 2, 5, 12, 38, 72, 68, 35, 8, 2, 1],
  水稻: [1, 1, 2, 3, 8, 22, 55, 65, 42, 12, 2, 1],
  番茄: [8, 10, 16, 28, 36, 32, 30, 34, 26, 18, 12, 9],
  葡萄: [1, 1, 4, 12, 28, 46, 52, 40, 22, 8, 2, 1],
  苹果: [1, 1, 3, 8, 18, 36, 48, 42, 24, 10, 3, 1],
  柑橘: [2, 2, 4, 8, 14, 22, 30, 36, 28, 16, 8, 4],
  草莓: [22, 18, 12, 6, 3, 2, 2, 4, 10, 18, 26, 24],
  黄瓜: [10, 12, 20, 32, 28, 18, 16, 22, 30, 24, 14, 10],
  樱桃: [1, 2, 8, 24, 36, 18, 6, 2, 1, 1, 1, 1],
  马铃薯: [4, 8, 18, 32, 28, 14, 8, 10, 22, 30, 16, 6],
}

export const PROVINCE_WEEKLY = {
  小麦: [5, 12, 28, 35, 22, 10, 5, 3, 2, 1],
  玉米: [3, 4, 6, 12, 28, 40, 48, 42, 25, 10],
  水稻: [10, 14, 22, 35, 48, 52, 44, 32, 22, 15],
}

/** 未写明的作物按 0.8。数字是相对全省曲线的倍数。 */
export const REGION_WEIGHT = {
  郑州市: { 小麦: 0.72, 水稻: 0.28, 玉米: 0.66, 番茄: 1.35, 草莓: 1.4, 黄瓜: 1.25, 葡萄: 0.7 },
  开封市: { 小麦: 0.95, 玉米: 0.9, 水稻: 0.35, 花生: 1 },
  洛阳市: { 小麦: 0.7, 玉米: 0.62, 苹果: 1.3, 樱桃: 1.15 },
  平顶山市: { 小麦: 0.88, 玉米: 0.92, 番茄: 0.9 },
  安阳市: { 小麦: 1.05, 玉米: 0.84, 棉花: 1 },
  鹤壁市: { 小麦: 0.9, 玉米: 0.7, 黄瓜: 0.85 },
  新乡市: { 小麦: 1.18, 玉米: 1.05, 水稻: 0.4 },
  焦作市: { 小麦: 1.02, 玉米: 0.8, 葡萄: 0.75 },
  濮阳市: { 小麦: 0.92, 玉米: 1.0, 棉花: 1.1 },
  许昌市: { 小麦: 0.96, 玉米: 0.88, 番茄: 1.05 },
  漯河市: { 小麦: 1.12, 玉米: 0.95, 水稻: 0.45 },
  三门峡市: { 小麦: 0.58, 玉米: 0.5, 苹果: 1.45, 樱桃: 1.2 },
  南阳市: { 小麦: 1.08, 水稻: 1.22, 玉米: 0.9, 柑橘: 0.7 },
  商丘市: { 小麦: 1.0, 玉米: 1.18, 大豆: 1 },
  信阳市: { 小麦: 1.16, 水稻: 1.65, 玉米: 0.48, 柑橘: 0.55 },
  周口市: { 小麦: 1.28, 玉米: 1.32, 水稻: 0.42 },
  驻马店市: { 小麦: 1.22, 水稻: 0.95, 玉米: 1.05 },
  济源示范区: { 小麦: 0.55, 玉米: 0.48, 苹果: 0.9, 樱桃: 0.85 },
}

export const DISEASES = {
  小麦: [
    { name: '小麦条锈病', value: 32 },
    { name: '小麦赤霉病', value: 28 },
    { name: '小麦白粉病', value: 18 },
    { name: '小麦纹枯病', value: 12 },
    { name: '小麦根腐病', value: 10 },
  ],
  水稻: [
    { name: '水稻稻瘟病', value: 30 },
    { name: '稻飞虱', value: 22 },
    { name: '纹枯病', value: 18 },
    { name: '水稻褐斑病', value: 12 },
    { name: '水稻叶枯病', value: 10 },
    { name: '稻曲病', value: 8 },
  ],
  玉米: [
    { name: '玉米螟', value: 26 },
    { name: '玉米叶斑病', value: 22 },
    { name: '玉米锈病', value: 18 },
    { name: '玉米灰斑病', value: 16 },
    { name: '玉米茎腐病', value: 10 },
    { name: '玉米大斑病', value: 8 },
  ],
  番茄: [
    { name: '番茄晚疫病', value: 34 },
    { name: '番茄早疫病', value: 22 },
    { name: '番茄黄化曲叶病毒病', value: 16 },
    { name: '番茄白粉病', value: 16 },
    { name: '番茄细菌病', value: 12 },
  ],
  葡萄: [
    { name: '葡萄霜霉病', value: 60 },
    { name: '葡萄黑痘病', value: 40 },
  ],
  苹果: [
    { name: '苹果赤霉病', value: 100 },
  ],
  柑橘: [
    { name: '柑橘黄龙病', value: 55 },
    { name: '柑橘疮痂病', value: 45 },
  ],
  草莓: [
    { name: '草莓晚疫病', value: 52 },
    { name: '草莓早疫病', value: 48 },
  ],
  黄瓜: [
    { name: '黄瓜白粉病', value: 58 },
    { name: '黄瓜细菌性叶斑病', value: 42 },
  ],
  樱桃: [
    { name: '樱桃白粉病', value: 100 },
  ],
  马铃薯: [
    { name: '马铃薯晚疫病', value: 62 },
    { name: '马铃薯早疫病', value: 38 },
  ],
}

const REGION_CITY = {
  济源示范区: '济源市',
}

export function regionCityName(region) {
  if (!region || region === '全省') return ''
  return REGION_CITY[region] || region
}

function weightOf(region, crop) {
  if (region === '全省') return 1
  const row = REGION_WEIGHT[region] || {}
  const value = row[crop]
  return typeof value === 'number' ? value : 0.8
}

function scaleSeries(values, factor) {
  return values.map((value) => Math.max(1, Math.min(95, Math.round(Number(value) * factor))))
}

function stretchWeekly(monthly, factor) {
  const points = []
  for (let i = 0; i < 10; i += 1) {
    const pos = 3 + (i / 9) * 4.5
    const left = Math.floor(pos)
    const right = Math.min(11, left + 1)
    const t = pos - left
    const value = monthly[left] * (1 - t) + monthly[right] * t
    points.push(Math.max(1, Math.min(95, Math.round(value * factor))))
  }
  return points
}

function diseasesFor(crop, region) {
  const base = (DISEASES[crop] || []).map((item) => ({ name: item.name, value: item.value }))
  if (base.length < 2) return base
  const shift = (REGIONS.indexOf(region) % 5) - 2
  base[0].value = Math.max(8, base[0].value + shift * 3)
  base[1].value = Math.max(8, base[1].value - shift * 3)
  const sum = base.reduce((total, item) => total + item.value, 0) || 1
  const raw = base.map((item) => (item.value / sum) * 100)
  const floors = raw.map((value) => Math.floor(value))
  let leftover = 100 - floors.reduce((total, value) => total + value, 0)
  const order = raw
    .map((value, index) => ({ index, frac: value - floors[index] }))
    .sort((a, b) => b.frac - a.frac)
  for (let step = 0; step < leftover; step += 1) {
    floors[order[step % order.length].index] += 1
  }
  return base.map((item, index) => ({ name: item.name, value: floors[index] }))
}

export function getChartSlice(region, crop) {
  const safeRegion = REGIONS.includes(region) ? region : '全省'
  const safeCrop = CHART_CROPS.includes(crop) ? crop : '小麦'
  const factor = weightOf(safeRegion, safeCrop)
  const monthlyBase = PROVINCE_MONTHLY[safeCrop] || PROVINCE_MONTHLY['小麦']
  const weeklyBase = PROVINCE_WEEKLY[safeCrop]
  return {
    region: safeRegion,
    crop: safeCrop,
    monthly: scaleSeries(monthlyBase, factor),
    weekly: weeklyBase && safeRegion === '全省'
      ? weeklyBase.slice()
      : (weeklyBase ? scaleSeries(weeklyBase, factor) : stretchWeekly(monthlyBase, factor)),
    diseases: diseasesFor(safeCrop, safeRegion),
    demo: true,
  }
}
