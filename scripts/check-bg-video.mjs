import { readFileSync } from 'node:fs'

const component = readFileSync(new URL('../src/components/BgVideo.vue', import.meta.url), 'utf8')

if (!component.includes('<source :src="videoSrc" type="video/mp4">')) {
  throw new Error('BgVideo must bind the video source to the resolved videoSrc asset URL.')
}

if (component.includes('<source :src="src" type="video/mp4">')) {
  throw new Error('BgVideo must not bind the video source to the raw src prop string.')
}
