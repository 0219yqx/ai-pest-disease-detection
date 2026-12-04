<template>
  <Teleport to="body">
    <div v-if="explainerPlayer.open" class="ev-modal" @click.self="closeExplainerPlayer" @keydown.esc="closeExplainerPlayer">
      <div class="ev-dialog" role="dialog" aria-modal="true" :aria-label="explainerPlayer.title">
        <div class="ev-dialog-bar">
          <h2>{{ explainerPlayer.title }}</h2>
          <button type="button" class="ev-dialog-close" @click="closeExplainerPlayer">关闭</button>
        </div>
        <div class="ev-frame">
          <iframe
            :src="playerSrc"
            :title="explainerPlayer.title"
            scrolling="no"
            frameborder="0"
            allowfullscreen
          ></iframe>
        </div>
        <a class="ev-open-site" :href="explainerPlayer.pageUrl" target="_blank" rel="noopener noreferrer">B站打开</a>
      </div>
    </div>
  </Teleport>
</template>

<script setup>
import { computed, onMounted, onBeforeUnmount } from 'vue'
import { closeExplainerPlayer, explainerPlayer } from '../explainerPlayer.js'

const playerSrc = computed(() => {
  if (!explainerPlayer.open || !explainerPlayer.bvid) return ''
  return `https://player.bilibili.com/player.html?bvid=${explainerPlayer.bvid}&page=1&high_quality=1&autoplay=0`
})

function onKey(event) {
  if (event.key === 'Escape') closeExplainerPlayer()
}

onMounted(() => window.addEventListener('keydown', onKey))
onBeforeUnmount(() => window.removeEventListener('keydown', onKey))
</script>

<style>
.ev-modal {
  position: fixed;
  inset: 0;
  z-index: 2000;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 16px;
  background: rgba(36, 25, 16, 0.62);
}
.ev-dialog {
  width: min(960px, 100%);
  background: #F7F3EB;
  border-radius: 12px;
  padding: 14px 14px 16px;
  box-shadow: 0 18px 50px rgba(0, 0, 0, 0.28);
}
.ev-dialog-bar {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 10px;
}
.ev-dialog-bar h2 {
  flex: 1;
  margin: 0;
  font-size: 16px;
  line-height: 1.45;
  color: #2A2118;
}
.ev-dialog-close {
  flex: none;
  min-width: 44px;
  min-height: 44px;
  border: 1px solid #E0D6C8;
  border-radius: 8px;
  background: #fff;
  color: #1F4A34;
  font-weight: 700;
}
.ev-frame {
  position: relative;
  width: 100%;
  padding-top: 56.25%;
  background: #1C1612;
  border-radius: 8px;
  overflow: hidden;
}
.ev-frame iframe {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  border: 0;
}
.ev-open-site {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  margin-top: 8px;
  color: #1F4A34;
  font-weight: 700;
  text-decoration: underline;
  text-underline-offset: 3px;
}
</style>
