/**
 * 病虫害讲解视频。
 *
 * 映射表在 explainerVideos.json：键是类别中文名（与 models/class_names.json 一致，
 * 含轻重后缀；另外收录去掉后缀后的病名，以及即将上线的「水稻稻瘟病」）。
 * 有核对过的视频时写 { title, bvid, url, kind }，页面内用 bvid 播放。
 * 没有核对到具体视频时只保留哔哩哔哩搜索 url。
 * url 为 null 表示不提供链接（未知类别、非植物、无关图片、非农作物、other）。
 *
 * 表里没有的名称会按显示名回退到哔哩哔哩搜索：「名称 发病原因 防治」。
 * 健康类回退为「作物 栽培管理」。不会编造具体视频地址。
 */
import videoMap from './explainerVideos.json' with { type: 'json' }

const SUFFIX = /_(轻|重|严重|中|轻微|早期|后期|中期|rice|[2-5])$/
const NON_PLANT = /非植物|无关图片|非农作物|非作物|^other$|^其他$|^未知类别$|^未知$/i
const CROPS = ['马铃薯', '樱桃', '番茄', '草莓', '黄瓜', '柑橘', '葡萄', '苹果', '玉米', '水稻', '小麦', '棉花', '大豆']

export function stripSeverity(name) {
  let n = String(name ?? '').trim()
  let prev
  do {
    prev = n
    n = n.replace(SUFFIX, '')
  } while (n !== prev)
  return n
}

export function isNonPlantName(name) {
  const raw = String(name ?? '').trim()
  if (!raw) return true
  return NON_PLANT.test(raw)
}

export function isHealthyName(name) {
  const base = stripSeverity(name)
  return base.includes('健康') && !/[病虫]/.test(base)
}

function cropOf(name) {
  return CROPS.find((c) => name.includes(c)) || name.replace(/健康.*/, '') || name
}

export function bilibiliSearchUrl(keyword) {
  return 'https://search.bilibili.com/all?keyword=' + encodeURIComponent(keyword)
}

function lookup(map, key) {
  if (!map || !Object.prototype.hasOwnProperty.call(map, key)) return undefined
  return map[key]
}

function asVideo(entry, fallbackName) {
  if (!entry || typeof entry !== 'object') return null
  const kind = entry.kind === 'healthy' || isHealthyName(fallbackName) ? 'healthy' : 'disease'
  const bvid = typeof entry.bvid === 'string' && /^BV[\w]+$/.test(entry.bvid) ? entry.bvid : ''
  if (bvid) {
    return {
      title: entry.title || fallbackName,
      bvid,
      url: entry.url || `https://www.bilibili.com/video/${bvid}`,
      kind: entry.kind === 'healthy' ? 'healthy' : kind,
    }
  }
  if (!entry.url) return null
  return {
    title: entry.title || fallbackName,
    url: entry.url,
    kind: entry.kind === 'healthy' ? 'healthy' : kind,
  }
}

/**
 * @param {string} name 页面上显示的病虫害名或模型类别名
 * @param {Record<string, {title?: string, url?: string, kind?: string}|null>|undefined} map
 * @returns {{title: string, url: string, kind: 'disease'|'healthy'}|null}
 */
export function resolveExplainerVideo(name, map = videoMap) {
  const raw = String(name ?? '').trim()
  if (!raw || isNonPlantName(raw)) return null

  const direct = lookup(map, raw)
  if (direct === null) return null
  const directVideo = asVideo(direct, raw)
  if (directVideo) return directVideo

  const base = stripSeverity(raw)
  if (base && base !== raw) {
    const viaBase = lookup(map, base)
    if (viaBase === null) return null
    const baseVideo = asVideo(viaBase, base)
    if (baseVideo) return baseVideo
  }

  if (isHealthyName(base || raw)) {
    const crop = cropOf(base || raw)
    return {
      title: `${crop}栽培管理`,
      url: bilibiliSearchUrl(`${crop} 栽培管理`),
      kind: 'healthy',
    }
  }

  const label = base || raw
  return {
    title: `${label}：发病原因与防治方法`,
    url: bilibiliSearchUrl(`${label} 发病原因 防治`),
    kind: 'disease',
  }
}

export function getExplainerVideo(name) {
  return resolveExplainerVideo(name)
}

export function explainerLinkLabel(video) {
  if (!video) return ''
  if (video.kind === 'healthy') return '▶ 观看讲解视频：栽培管理'
  return '▶ 观看讲解视频：发病原因与防治方法'
}

export { videoMap }
