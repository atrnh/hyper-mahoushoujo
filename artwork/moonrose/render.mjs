// Moonlight Awakening. Run with Node.js and FFmpeg from any directory.
import { execFileSync, spawn } from 'node:child_process'
import { mkdirSync, readFileSync, renameSync, rmSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { pipeline } from 'node:stream/promises'

const width = 1920, height = 1200, fps = 60, duration = 4.5
const cx = 1399, cy = 583 // forehead crescent, in the approved 16:10 composition
const clamp = x => Math.max(0, Math.min(1, x))
const smooth = x => clamp(x) ** 2 * (3 - 2 * clamp(x))
const pulse = x => Math.max(0, 1 - x * x) ** 3
const themes = {
  'starlit-indigo': ['magenta', 'bright_blue'],
  'midnight-plum': ['bright_red', 'bright_yellow'],
  'neon-transformation': ['red', 'bright_green'],
}

// Give each painted pixel a reveal time. The moon lights from its lower arc
// inwards. The second wave follows the hair, rose petals, fingers and stem.
function separate(still) {
  const moon = [], figure = [], crescent = [], stars = new Map()
  for (let i = 0; i < still.length; i += 3) {
    if (still[i] === still[0] && still[i+1] === still[1] && still[i+2] === still[2]) continue
    const x = (i / 3) % width, y = Math.floor(i / 3 / width)
    const dx = x - cx, side = Math.abs(dx)
    const radius = Math.hypot(x - 1402, y - 18)
    if (radius < 236) {
      moon.push({ i, time: .84 + .44 * (side / 226) ** 1.6 + .004 * (225 - radius) })
    } else if (side < 18 && Math.abs(y - cy) < 17) {
      crescent.push(i)
    } else if (y >= 384 && side < 201 + Math.max(0, Math.min(120, (y - 680) * .52))) {
      let time = 1.82 + (y - 400) * .00174 + .00061 * side
      if (side < 80 && y > 700 && y < 790) {
        time = 2.39 + .002 * Math.hypot(dx, y - 729) + .0009 * (y - 730)
      }
      figure.push({ i, time })
    } else {
      // Stars are isolated pinpoints. Group adjoining pixels for a single twinkle.
      const adjacent = stars.get(i-3) ?? stars.get(i-3*width) ?? stars.get(i-3*width-3)
      const star = adjacent ?? { x, y, pixels: [] }
      star.pixels.push(i)
      stars.set(i, star)
    }
  }
  return { moon, figure, crescent, stars: [...new Set(stars.values())] }
}

function animate(still, [tint, light]) {
  const { moon, figure, crescent, stars } = separate(still)
  const background = Buffer.alloc(still.length, still.subarray(0, 3))
  const out = new Uint8ClampedArray(still.length)
  let seed = 1978
  const random = () => (seed = seed * 16807 % 2147483647) / 2147483647
  for (const s of stars) {
    s.start = .04 + random() ** 1.65 * 1.79
    s.echo = 3.29 + Math.hypot(s.x-cx, s.y-cy) / 1700
    s.bright = s.pixels.length > 14 && random() < .46
  }
  const sparks = Array.from({ length: 44 }, (_, j) => ({
    angle: j * 2.4, distance: 108 + 355 * random(), spin: .5 * (random() - .42),
    delay: random() * .085, life: .51 + random() * .48,
    size: j % 5 ? 1.6 + random() * 2 : 7 + random() * 10,
    color: j % 3 ? light : tint,
  }))
  const dust = Array.from({ length: 24 }, () => ({
    start: 1.48 + .47 * random(), spread: 290 * (random() - .5),
    size: 1.4 + 3.5 * random(), life: .34 + .4 * random(),
  }))

  // Light is additive. Compact falloff keeps the glow local in the dark sky.
  function glow(x, y, rx, ry, color, gain) {
    if (gain < .003) return
    const left = Math.max(0, Math.floor(x - rx)), right = Math.min(width, Math.ceil(x + rx))
    const top = Math.max(0, Math.floor(y - ry)), bottom = Math.min(height, Math.ceil(y + ry))
    for (let v = top; v < bottom; v++) {
      const sy = 1 - ((v - y) / ry) ** 2
      for (let u = left, i = 3 * (v * width + left); u < right; u++, i += 3) {
        const a = sy - ((u - x) / rx) ** 2
        if (a <= 0) continue
        const scale = gain * a * a * a * a
        out[i] += color[0] * scale
        out[i+1] += color[1] * scale
        out[i+2] += color[2] * scale
      }
    }
  }

  function glint(x, y, size, color, strength) {
    if (strength < .01) return
    glow(x, y, size * 1.7, size * 1.7, color, strength * .12)
    glow(x, y, size * .33, size * .33, color, strength * .78)
    glow(x, y, size, 1.2 + size * .044, color, strength * .68)
    glow(x, y, 1.2 + size * .044, size * 1.32, color, strength * .78)
  }

  function paint(i, strength) {
    for (let c = 0; c < 3; c++) out[i+c] = still[c] + strength * (still[i+c] - still[c])
  }

  // A falling point of light carries the reflection across the gap to the hair.
  function moonfall(t) {
    const u = clamp((t - 1.44) / .66)
    const energy = smooth((t - 1.27) / .27) * smooth((2.14 - t) / .16)
    const x = 1402 - 15 * Math.sin(Math.PI * u)
    const y = 240 + 235 * u * u
    for (let j = 1; j <= 24; j++) {
      const v = Math.max(0, u - j * .009)
      glow(1402 - 15 * Math.sin(Math.PI * v), 240 + 235 * v * v,
        3.5, 7, light, .11 * (1 - j / 25) * energy * u)
    }
    glow(x, y, 70, 90, tint, .18 * energy)
    glint(x, y, 18 + 12 * u, light, energy)
    for (const p of dust) {
      const f = (t - p.start) / p.life
      if (f <= 0 || f >= 1) continue
      const px = cx + p.spread * (.36 + f * .64)
      const py = 236 + 220 * f ** 1.45
      glow(px, py, p.size, p.size * 1.4, light, .85 * Math.sin(Math.PI * f))
    }
  }

  function burst(t) {
    const age = t - 3.28
    const flash = pulse(age / (age < 0 ? .14 : .42))
    const halo = pulse(age / (age < 0 ? .32 : .71))
    glow(cx, cy, 325, 280, tint, .23 * halo)
    glow(cx, cy, 102, 94, light, .52 * flash)
    glow(cx, cy, 370, 4, light, .49 * flash)
    glint(cx, cy + 2, 102 * flash + 9, light, flash)
    for (const p of sparks) {
      const u = (age - p.delay) / p.life
      if (u <= 0 || u >= 1) continue
      const travel = 1 - (1 - u) ** 3
      const r = p.distance * travel
      const theta = p.angle + p.spin * travel
      const x = cx + r * Math.cos(theta)
      const y = cy + .8 * r * Math.sin(theta) + 55 * u * u
      const brightness = smooth(u / .13) * smooth((1 - u) / .66)
      if (p.size >= 7) {
        glint(x, y, p.size * (.6 + .4 * brightness), p.color, brightness)
      } else {
        glow(x, y, p.size, p.size, p.color, brightness)
        glow(x, y, p.size * 4, p.size * 4, p.color, brightness * .17)
      }
    }
  }

  return function frame(t) {
    if (t >= 4.36) return still
    out.set(background)
    for (const s of stars) {
      const rise = t - s.start
      const twinkle = pulse((rise - .29) / .28) + .68 * pulse((t - s.echo) / .28)
      for (const i of s.pixels) paint(i, smooth(rise / .36) + .84 * twinkle)
      if (s.bright) glint(s.x + 1, s.y + 1, 13, light, .82 * twinkle)
    }
    if (t > .75) {
      for (const p of moon) {
        const age = t - p.time
        paint(p.i, smooth(age / .34) + 1.15 * pulse((age - .24) / .31))
      }
      const rim = pulse((t - 1.38) / .66)
      glow(1402, 212, 365, 210, tint, .18 * rim)
      glow(1402, 240, 118, 48, light, .32 * pulse((t - 1.10) / .36))
      glint(1402, 239, 48, light, pulse((t - 1.1) / .3))
    }
    if (t > 1.27 && t < 2.7) moonfall(t)
    if (t > 1.75) {
      for (const p of figure) {
        const age = t - p.time
        paint(p.i, smooth(age / .24) + .87 * pulse((age - .19) / .29))
      }
      glow(cx, 475, 280, 134, tint, .14 * pulse((t - 2.19) / .4))
      glow(cx, 740, 130, 120, tint, .24 * pulse((t - 2.62) / .39))
      glint(1379, 722, 23, light, .87 * pulse((t - 2.58) / .21))
      glint(1398, 893, 14, light, .73 * pulse((t - 2.91) / .17))
      const mark = smooth((t - 3.01) / .26) + pulse((t - 3.31) / .43)
      for (const i of crescent) paint(i, mark)
      if (t > 2.95) burst(t)
    }
    return out
  }
}

async function render(theme) {
  const dir = fileURLToPath(new URL('../../omarchy/mahoushoujo-' + theme + '/backgrounds/', import.meta.url))
  const still = execFileSync('ffmpeg', ['-v', 'error', '-i', dir + '3-moonrose.png',
    '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], { maxBuffer: 8e6 })
  if (still.length !== width * height * 3) throw Error('Expected a 1920×1200 RGB still')
  const colors = readFileSync(dir + '../colors.toml', 'utf8')
  const accents = themes[theme].map(key => {
    const hex = colors.match(new RegExp('^' + key + ' = "#([0-9a-f]{6})"', 'mi'))[1]
    return [...Buffer.from(hex, 'hex')]
  })
  const frame = animate(still, accents)
  const dest = dir + 'intros/3-moonrose.mp4'
  const temp = dest + '.' + process.pid + '.mp4'
  mkdirSync(dir + 'intros', { recursive: true })
  const encoder = spawn('ffmpeg', ['-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
    '-s', width + 'x' + height, '-r', String(fps), '-i', '-', '-an',
    '-vf', 'format=gbrp,zscale=matrix=709:range=limited,format=yuv420p',
    '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-threads', '5',
    '-colorspace', 'bt709', '-color_trc', 'bt709', '-color_primaries', 'bt709',
    '-movflags', '+faststart', temp], { stdio: ['pipe', 'ignore', 'inherit'] })
  const exit = new Promise((resolve, reject) => {
    encoder.on('error', reject)
    encoder.on('close', code => code === 0 ? resolve() : reject(Error('FFmpeg exit ' + code)))
  })
  function* frames() {
    for (let n = 0; n < duration * fps; n++) yield Buffer.from(frame(n / fps))
  }
  try {
    await Promise.all([pipeline(frames(), encoder.stdin), exit])
    renameSync(temp, dest)
    console.log(dest)
  } finally {
    rmSync(temp, { force: true })
  }
}

const selected = process.argv.slice(2)
for (const theme of selected.length ? selected : Object.keys(themes)) {
  if (!Object.hasOwn(themes, theme)) throw Error('Unknown palette: ' + theme)
  await render(theme)
}
