import { reactive } from 'vue'

export const explainerPlayer = reactive({
  open: false,
  bvid: '',
  title: '',
  pageUrl: '',
})

export function openExplainerPlayer(video) {
  if (!video?.bvid) return
  explainerPlayer.bvid = video.bvid
  explainerPlayer.title = video.title || video.bvid
  explainerPlayer.pageUrl = `https://www.bilibili.com/video/${video.bvid}`
  explainerPlayer.open = true
}

export function closeExplainerPlayer() {
  explainerPlayer.open = false
}
