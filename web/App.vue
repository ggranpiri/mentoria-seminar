<script setup>
import { ref, shallowRef, onBeforeUnmount } from 'vue'
import { Room, RoomEvent } from 'livekit-client'
import CallMediaTrack from './CallMediaTrack.vue'

const url = ref(''), token = ref(''), error = ref('')
const connected = ref(false), pending = ref(false)
const mic = ref(false), camera = ref(false), tracks = shallowRef([])
let room
function refresh() {
  if (!room) return
  const local = room.localParticipant
  mic.value = local.isMicrophoneEnabled
  camera.value = local.isCameraEnabled
  tracks.value = [local, ...room.remoteParticipants.values()].flatMap(person =>
    [...person.trackPublications.values()]
      .filter(pub => pub.track && !(person === local && pub.kind === 'audio'))
      .map(pub => ({ track: pub.track, id: pub.trackSid, local: person === local,
        label: person.name || person.identity, muted: !person.isMicrophoneEnabled })))
}
function clear() {
  room = undefined
  connected.value = false
  tracks.value = []
  token.value = ''
}
function leave() {
  const active = room
  clear()
  active?.disconnect()
}
async function join() {
  error.value = ''
  if (!/^wss:\/\/[^/]+|^ws:\/\/(localhost|127\.0\.0\.1)(:\d+)?(\/|$)/i.test(url.value)) {
    error.value = 'Укажите защищённый адрес wss:// или локальный сервер.'
    return
  }
  pending.value = true
  const active = new Room()
  room = active
  for (const event of [RoomEvent.TrackSubscribed, RoomEvent.TrackUnsubscribed,
    RoomEvent.LocalTrackPublished, RoomEvent.LocalTrackUnpublished,
    RoomEvent.ParticipantDisconnected, RoomEvent.TrackMuted, RoomEvent.TrackUnmuted,
    RoomEvent.Reconnected]) active.on(event, refresh)
  active.on(RoomEvent.Disconnected, () => { if (room === active) clear() })
  try {
    await active.connect(url.value, token.value)
    connected.value = true
    refresh()
  } catch {
    leave()
    error.value = 'Не удалось войти. Проверьте адрес сервера и срок действия токена.'
  } finally { token.value = ''; pending.value = false }
}
async function toggle(video) {
  error.value = ''
  pending.value = true
  try {
    if (video) await room.localParticipant.setCameraEnabled(!camera.value)
    else await room.localParticipant.setMicrophoneEnabled(!mic.value)
    refresh()
  } catch { error.value = 'Проверьте устройство и разрешения браузера.' }
  finally { pending.value = false }
}
onBeforeUnmount(leave)
</script>
<template>
  <main>
    <strong>Mentoria</strong>
    <h1>Групповой видеозвонок</h1>
    <form v-if="!connected" @submit.prevent="join">
      <label>Сервер LiveKit<input v-model.trim="url" required placeholder="wss://…" :disabled="pending"></label>
      <label>Токен участника<input v-model.trim="token" required type="password" autocomplete="off" :disabled="pending"></label>
      <p>Используйте токен для этой комнаты. Камера и микрофон при входе выключены.</p>
      <button :disabled="pending">{{ pending ? 'Подключение…' : 'Войти в комнату' }}</button>
    </form>
    <section v-else>
      <div class="grid">
        <CallMediaTrack v-for="item in tracks" :key="item.id" :track="item.track"
          :kind="item.track.kind" :label="item.label" :muted="item.local"
          :mirrored="item.local" :microphone-muted="item.muted" />
      </div>
      <p v-if="!tracks.some(t => t.track.kind === 'video')">Вы в комнате. Пока никто не включил камеру.</p>
      <button :disabled="pending" @click="toggle(false)">{{ mic ? 'Выключить' : 'Включить' }} микрофон</button>
      <button :disabled="pending" @click="toggle(true)">{{ camera ? 'Выключить' : 'Включить' }} камеру</button>
      <button class="leave" @click="leave">Выйти</button>
    </section>
    <p role="alert">{{ error }}</p>
  </main>
</template>
<style>
body{background:#f3f5fc;color:#18213d;font:16px/1.5 system-ui}main{max-width:980px;margin:8vh auto;padding:24px}
strong{color:#554aca;font-size:21px}h1{font-size:clamp(26px,5vw,42px);letter-spacing:-.04em}
form{background:white;border-radius:22px;padding:28px;max-width:460px}input{display:block;width:100%;box-sizing:border-box;padding:13px;border:1px solid #bec5dd;border-radius:10px;margin:6px 0 18px;font:inherit}
button{border:0;border-radius:12px;background:#5147cb;color:white;padding:13px 18px;font:inherit;cursor:pointer;margin:6px 8px 0 0}
button:disabled{opacity:.6}.leave{background:#ac304d}p{color:#525e78}[role=alert]{color:#a12743}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:16px;margin-bottom:20px}
.grid .call-media-frame{aspect-ratio:16/9;background:#172035}.grid audio{display:none}
</style>
