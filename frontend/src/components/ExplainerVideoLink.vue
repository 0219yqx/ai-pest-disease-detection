<template>
  <button
    v-if="video && video.bvid"
    type="button"
    class="ev-link"
    :class="'ev-' + variant"
    :title="video.title"
    :aria-label="variant === 'name' ? name + '，' + label : label"
    @click.stop="openExplainerPlayer(video)"
  >
    <slot v-if="variant === 'name'">{{ name }}</slot>
    <template v-else>{{ label }}</template>
  </button>
  <a
    v-else-if="video"
    class="ev-link"
    :class="'ev-' + variant"
    :href="video.url"
    target="_blank"
    rel="noopener noreferrer"
    :title="video.title"
    :aria-label="variant === 'name' ? name + '，' + label : label"
    @click.stop
  >
    <slot v-if="variant === 'name'">{{ name }}</slot>
    <template v-else>{{ label }}</template>
  </a>
  <span v-else-if="variant === 'name'" class="ev-plain"><slot>{{ name }}</slot></span>
</template>

<script setup>
import { computed } from 'vue'
import { explainerLinkLabel, getExplainerVideo } from '../data/explainerVideos.js'
import { openExplainerPlayer } from '../explainerPlayer.js'

const props = defineProps({
  name: { type: String, default: '' },
  /** name：病名本身是链接；caption：整行「观看讲解视频」；inline：名称旁边的短链接 */
  variant: { type: String, default: 'caption' },
})

const video = computed(() => getExplainerVideo(props.name))
const label = computed(() => {
  if (props.variant === 'inline') return '观看讲解视频'
  return explainerLinkLabel(video.value)
})
</script>

<style scoped>
.ev-link {
  color: #1F4A34;
  font-weight: 700;
  text-decoration: underline;
  text-decoration-thickness: 1.5px;
  text-underline-offset: 3px;
  -webkit-tap-highlight-color: rgba(31, 74, 52, 0.18);
}
button.ev-link {
  border: 0;
  padding: 0;
  font: inherit;
  font-weight: 700;
  text-align: inherit;
  cursor: pointer;
  background: transparent;
}
button.ev-caption {
  width: 100%;
  padding: 10px 14px;
  background: #E7F0E8;
}
button.ev-inline { padding: 8px 2px; }
.ev-link:hover { color: #183C2A; }
.ev-link:focus-visible {
  outline: 2px solid #1F4A34;
  outline-offset: 3px;
}
.ev-link:active { color: #10281C; }

.ev-name {
  font: inherit;
  font-weight: inherit;
  letter-spacing: inherit;
}

.ev-caption {
  display: flex;
  align-items: center;
  box-sizing: border-box;
  width: 100%;
  margin-top: 12px;
  min-height: 44px;
  padding: 10px 14px;
  border-radius: 10px;
  border: 1px solid #B7D0BC;
  background: #E7F0E8;
  font-size: 15px;
  line-height: 1.45;
  text-align: left;
}
.ev-caption:active { background: #D5E6D8; }

.ev-inline {
  display: inline-flex;
  align-items: center;
  box-sizing: border-box;
  min-height: 44px;
  padding: 8px 2px;
  font-size: 13px;
  line-height: 1.3;
  white-space: nowrap;
}

.ev-plain {
  font: inherit;
  font-weight: inherit;
  color: inherit;
  letter-spacing: inherit;
}
</style>
