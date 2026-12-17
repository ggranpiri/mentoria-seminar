<script setup lang="ts">
import type { LocalTrack, RemoteTrack } from 'livekit-client'
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { MicOff } from '@lucide/vue'

const props = defineProps<{
  track: LocalTrack | RemoteTrack
  kind: 'audio' | 'video'
  muted?: boolean
  label?: string
  mirrored?: boolean
  microphoneMuted?: boolean
}>()
const emit = defineEmits<{
  dimensions: [value: { width: number; height: number }]
}>()

const mediaElement = ref<HTMLMediaElement | null>(null)
let mounted = false

function detach(track: LocalTrack | RemoteTrack) {
  if (mediaElement.value) track.detach(mediaElement.value)
}

function attach() {
  if (!mediaElement.value) return
  props.track.attach(mediaElement.value)
  void mediaElement.value.play().catch(() => undefined)
}

function keepPlaying() {
  if (!mounted || !mediaElement.value || props.track.isMuted) return
  void mediaElement.value.play().catch(() => undefined)
}

function reportVideoDimensions() {
  const video = mediaElement.value
  if (!(video instanceof HTMLVideoElement) || !video.videoWidth || !video.videoHeight) return
  emit('dimensions', { width: video.videoWidth, height: video.videoHeight })
}

watch(() => props.track, (track, previous) => {
  if (previous) detach(previous)
  if (track) attach()
})

onMounted(() => {
  mounted = true
  attach()
})
onBeforeUnmount(() => {
  mounted = false
  detach(props.track)
})
</script>

<template>
  <audio v-if="kind === 'audio'" ref="mediaElement" autoplay @pause="keepPlaying" />
  <div v-else-if="label" class="call-media-frame">
    <div class="call-media-frame__content">
      <video ref="mediaElement" :class="{ 'call-media-video--mirrored': mirrored }" autoplay playsinline webkit-playsinline :controls="false" controlslist="nodownload noplaybackrate noremoteplayback" disablepictureinpicture disableremoteplayback :muted="muted" @loadedmetadata="reportVideoDimensions" @resize="reportVideoDimensions" @pause="keepPlaying" />
      <span class="call-media-frame__label">
        <span>{{ label }}</span>
        <MicOff v-if="microphoneMuted" :size="12" aria-label="Микрофон выключен" />
      </span>
    </div>
  </div>
  <video v-else ref="mediaElement" :class="{ 'call-media-video--mirrored': mirrored }" autoplay playsinline webkit-playsinline :controls="false" controlslist="nodownload noplaybackrate noremoteplayback" disablepictureinpicture disableremoteplayback :muted="muted" @loadedmetadata="reportVideoDimensions" @resize="reportVideoDimensions" @pause="keepPlaying" />
</template>

<style scoped>
.call-media-frame,.call-media-frame__content{width:100%;height:100%}.call-media-frame__content{position:relative;overflow:hidden;border-radius:12px}video{border-radius:12px;pointer-events:none;user-select:none;-webkit-user-drag:none}.call-media-video--mirrored{transform:scaleX(-1)}.call-media-frame__content video{display:block;width:100%;height:100%;object-fit:contain}.call-media-frame__label{position:absolute;right:10px;bottom:9px;left:10px;display:flex;min-width:0;align-items:center;gap:5px;overflow:hidden;color:#fff;font-size:10px;font-weight:700;white-space:nowrap;text-shadow:0 1px 4px rgb(0 0 0/.95),0 0 10px rgb(0 0 0/.65)}.call-media-frame__label>span{min-width:0;overflow:hidden;text-overflow:ellipsis}.call-media-frame__label>svg{flex:none}
video::-webkit-media-controls,video::-webkit-media-controls-panel,video::-webkit-media-controls-overlay-play-button,video::-webkit-media-controls-play-button,video::-webkit-media-controls-start-playback-button{display:none!important;visibility:hidden!important;opacity:0!important;pointer-events:none!important;-webkit-appearance:none!important}
</style>
