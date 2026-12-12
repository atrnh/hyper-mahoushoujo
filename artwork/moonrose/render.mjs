// Petal Rewind. Run with Node.js and FFmpeg from any directory.
import { execFileSync, spawn } from 'node:child_process'
import { mkdirSync, readFileSync, renameSync, rmSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { pipeline } from 'node:stream/promises'

const W = 1920,
  H = 1200,
  fps = 60,
  duration = 4
// Petal shadow, petal rim, crescent and its surrounding light.
const themes = {
  'starlit-indigo': ['magenta', 'cursor', 'bright_blue', 'blue'],
  'midnight-plum': ['accent', 'bright_red', 'bright_yellow', 'yellow'],
  'neon-transformation': ['red', 'bright_red', 'bright_green', 'green'],
}
const clamp = (x) => Math.min(1, Math.max(0, x))
const smooth = (x) => clamp(x) ** 2 * (3 - 2 * clamp(x))
const { sin, cos, PI } = Math
// A stream of petals swept in by the same gust, each at a different depth.
const petals = Array.from({ length: 17 }, (_, i) => ({
  i,
  end: 1.22 + i * 0.171,
  length: 1.9 + 0.19 * cos(i * 3.2) + 0.22 * sin(i * 7.7),
  angle: i === 16 ? -2.03 : i * 2.4,
  size: 38 + 37 * (1 + sin(i * 4.2)) + (i === 3 || i === 12 ? 95 : 0),
}))

// A cupped surface, wider at the lip, with a curled and slightly notched edge.
const mesh = [],
  faces = []
const rows = 42,
  cols = 32
for (let j = 0; j <= rows; j++)
  for (let i = 0; i <= cols; i++) {
    const v = j / rows,
      u = (i / cols) * 2 - 1
    const w = sin(PI * v) ** 0.53 * (0.37 + v * 0.92)
    const x = u * w,
      y = 1 - 1.91 * v + 0.14 * Math.exp(-x * x * 29) * v ** 5
    const z = 0.49 * x * x + 0.27 * y * y - 0.39 * v ** 6 + 0.11 * x * y + 0.057 * sin(8 * x) * v ** 4
    const a = mesh.push([x, y, z, v, u]) - 1
    if (i && j) faces.push([a - cols - 2, a - cols - 1, a], [a - cols - 2, a, a - 1])
  }

// The original painted petals take over as each curled petal lands.
const bloom = []
for (let y = 707; y < 789; y++)
  for (let x = 1345; x < 1464; x++) {
    const dx = x - 1402,
      dy = (y - 728) * 1.1,
      r = Math.hypot(dx, dy)
    const angle = Math.atan2(dy, dx)
    const shell = Math.min(16, Math.floor(r / 3.7 + 0.65 * sin(4 * angle + r * 0.12)))
    const start = 1.09 + 0.171 * shell
    bloom.push([3 * (y * W + x), start])
  }
// Bend the crossing paths gently above or below the illuminated crescent.
const clearance = new Map([
  [6, 32],
  [7, 14],
  [9, 38],
  [12, -97],
  [14, 47],
  [15, 32],
])

// The lighting was painted for Starlit Indigo. Scale the channel intensities
// relative to that palette so the same shading follows each theme's colors.
function animate(still, [petalTint, rimTint, light, glowTint]) {
  const out = new Uint8ClampedArray(still.length)
  const scale = (color, reference, intensity) =>
    color.map((value, c) => Math.round((value / reference[c]) * intensity[c]))
  const petalLight = scale(petalTint, [153, 153, 219], [151, 163, 224])
  const stemLight = scale(petalTint, [153, 153, 219], [48, 51, 77])
  const rimLight = scale(rimTint, [171, 200, 255], [23, 30, 0])
  const coreLight = scale(light, [194, 238, 255], [220, 247, 255])
  const halo = scale(glowTint, [147, 224, 255], [72, 163, 255])
  // Rasterize the turning surface at double resolution, with a depth buffer.
  function petal(cx, cy, r, pitch, yaw, roll, alpha) {
    const extent = Math.ceil(r * 1.45) + 1,
      n = 4 * extent,
      scale = 2 * r
    const x0 = Math.round(cx) - extent,
      y0 = Math.round(cy) - extent
    if (x0 >= W || x0 + n / 2 < 0 || y0 >= H || y0 + n / 2 < 0 || alpha <= 0) return
    const depth = new Float32Array(n * n).fill(-Infinity),
      ink = new Float32Array(n * n)
    const points = mesh.map(([x, y, z, v, u]) => {
      const a = y * cos(pitch) - z * sin(pitch),
        b = y * sin(pitch) + z * cos(pitch)
      const c = x * cos(yaw) - b * sin(yaw),
        d = x * sin(yaw) + b * cos(yaw)
      return [
        2 * (cx - x0) + scale * (c * cos(roll) - a * sin(roll)),
        2 * (cy - y0) + scale * (a * cos(roll) + c * sin(roll)),
        d,
        v,
        u,
      ]
    })
    for (const [ia, ib, ic] of faces) {
      const A = points[ia],
        B = points[ib],
        C = points[ic]
      const [x, y, z] = A,
        ax = B[0] - x,
        ay = B[1] - y,
        az = (B[2] - z) * scale
      const bx = C[0] - x,
        by = C[1] - y,
        bz = (C[2] - z) * scale
      const nx = ay * bz - az * by,
        ny = az * bx - ax * bz,
        nz = ax * by - ay * bx
      if (Math.abs(nz) < 0.00001) continue
      const light = ((nx * -0.32 - ny * 0.84 + nz * 0.39) * Math.sign(nz)) / Math.hypot(nx, ny, nz)
      const tone =
        0.12 +
        0.22 * clamp(light + 0.2) +
        0.18 * smooth((light - 0.31) * 6) +
        0.28 * smooth((light - 0.76) * 12)
      const right = Math.ceil(Math.max(x, B[0], C[0])),
        bottom = Math.ceil(Math.max(y, B[1], C[1]))
      const left = Math.floor(Math.min(x, B[0], C[0]))
      for (let q = Math.floor(Math.min(y, B[1], C[1])); q < bottom; q++)
        for (let p = left; p < right; p++) {
          const s = ((p + 0.5 - x) * by - (q + 0.5 - y) * bx) / nz,
            t = (ax * (q + 0.5 - y) - ay * (p + 0.5 - x)) / nz
          if (s < 0 || t < 0 || s + t > 1) continue
          const k = q * n + p,
            h = z + (s * az + t * bz) / scale
          if (h <= depth[k]) continue
          depth[k] = h
          const v = A[3] * (1 - s - t) + B[3] * s + C[3] * t,
            u = A[4] * (1 - s - t) + B[4] * s + C[4] * t
          const rim = smooth((Math.abs(u) - 0.91) * 12) * v + 0.25 * smooth((v - 0.93) * 15)
          ink[k] = clamp(tone * (0.5 + 0.6 * v) + 0.35 * rim)
        }
    }
    for (let y = 0; y < n; y += 2)
      for (let x = 0; x < n; x += 2) {
        const X = x0 + x / 2,
          Y = y0 + y / 2,
          k = y * n + x
        if (X < 0 || Y < 0 || X >= W || Y >= H) continue
        const coverage = ((ink[k] > 0) + (ink[k + 1] > 0) + (ink[k + n] > 0) + (ink[k + n + 1] > 0)) / 4
        if (!coverage) continue
        const tone = (ink[k] + ink[k + 1] + ink[k + n] + ink[k + n + 1]) / (4 * coverage)
        const offset = (Y * W + X) * 3
        for (let c = 0; c < 3; c++) {
          const value = still[c] + petalLight[c] * tone + rimLight[c] * tone ** 4
          out[offset + c] += (value - out[offset + c]) * coverage * alpha
        }
      }
  }

  // Sweep through the painted crescent from its left horn, via the bottom, to the right.
  // Measure angles from the downward vertical because screen Y increases downwards.
  function drawFuse(time) {
    // Use playback seconds so petal speed doesn't shift the crescent cues.
    const start = duration / 3,
      end = 2.9,
      cooldown = 0.25
    if (time >= end + cooldown) return
    const u = clamp((time - start) / (end - start))
    const angle = 4.88 * (u - 0.5)
    const radius = 11.25 - 1.25 * cos(angle)
    const cx = 1398.5,
      cy = 579.5
    const tipX = cx + radius * sin(angle),
      tipY = cy + radius * cos(angle)
    const heat = smooth((time - start + 1 / fps) / 0.08) * smooth((end + cooldown - time) / cooldown)
    const burn = heat * (1 + 0.055 * sin(39 * time) + 0.035 * sin(67 * time))
    for (let y = 546; y <= 615; y++)
      for (let x = 1362; x <= 1435; x++) {
        const k = 3 * (y * W + x)
        if (x >= 1380 && x <= 1418 && y >= 567 && y <= 598) {
          const position = clamp(0.5 + Math.atan2(x - cx, y - cy) / 4.88)
          const edge = 0.08
          const age = time - (start + position * (end - start - edge))
          const fill = smooth(age / edge)
          const hot = fill * burn * Math.exp(-Math.max(0, age) / 0.14)
          for (let c = 0; c < 3; c++) {
            const ink = still[k + c] - still[c]
            out[k + c] = still[c] + ink * (fill + 0.68 * hot)
          }
        }
        // A white-hot leading edge with a soft pool of light, confined to the forehead.
        if (!heat) continue
        const d2 = (x - tipX) ** 2 + (y - tipY) ** 2
        const core = burn * Math.exp(-d2 / 6)
        const glow = burn * (0.66 * Math.exp(-d2 / 37) + 0.23 * Math.exp(-d2 / 157))
        for (let c = 0; c < 3; c++) out[k + c] += coreLight[c] * core + halo[c] * glow
      }
  }
  return function frame(seconds) {
    if (seconds >= duration - 0.1) return still
    const time = seconds * 1.1
    out.set(still)
    drawFuse(seconds)
    for (const [idx, start] of bloom) {
      const amount = smooth((time - start) / 0.24)
      for (let c = 0; c < 3; c++) out[idx + c] = still[c] + amount * (still[idx + c] - still[c])
    }
    // Shorten the exposed stem as the flower fills in.
    for (let y = 744; y < 815; y++) {
      const v = smooth((y - 744) / 24) * smooth((815 - y) / 12) * (1 - smooth((time - 2.65) / 1.3))
      const x = 1403 - Math.round((815 - y) * 0.032)
      for (let c = 0; c < 3; c++) out[(y * W + x) * 3 + c] += v * stemLight[c]
    }
    const queue = []
    for (const p of petals) {
      const u = 1 + (time - p.end) / p.length
      if (u <= 0 || u >= 1) continue
      const { i, angle } = p
      const coast = 1 - smooth(u / 0.76),
        orbit = smooth((u - 0.32) / 0.68)
      const theta = angle + orbit * 4.6
      const reach = 1 - orbit
      const x = 1402 - 1890 * coast + cos(theta) * (reach * (215 + 105 * sin(i * 2.7)) + i * 2.7)
      const offset = (clearance.get(i) ?? 0) * smooth(u / 0.5) * smooth((1 - u) / 0.32)
      const y =
        740 +
        offset +
        (-112 + 340 * cos(2.27 * i) - 215 * sin(5 * u + angle)) * coast +
        sin(theta) * (reach * (185 + 50 * cos(i * 3)) + i * 2.05) +
        135 * sin(2 * PI * u) * reach
      const r = 15 + p.size * (0.22 * reach + 0.78 * coast) + 12 * reach
      queue.push({
        x,
        y,
        r,
        pitch: angle + u * 6.2,
        yaw: sin(4 * u + i) * 1.35 + u * 2.8,
        roll: angle + u * 4.7 + orbit * 2.9,
        alpha: smooth((1 - u) / 0.055),
      })
    }
    for (const p of queue.sort((a, b) => a.r - b.r))
      petal(p.x, p.y, p.r, p.pitch, p.yaw, p.roll, p.alpha)
    return out
  }
}

async function render(theme) {
  const dir = fileURLToPath(
    new URL('../../omarchy/mahoushoujo-' + theme + '/backgrounds/', import.meta.url),
  )
  const still = execFileSync(
    'ffmpeg',
    ['-v', 'error', '-i', dir + '3-moonrose.png', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
    { maxBuffer: 8e6 },
  )
  if (still.length !== W * H * 3) throw Error('Expected a 1920×1200 RGB still')
  const colors = readFileSync(dir + '../colors.toml', 'utf8')
  const accents = themes[theme].map((key) => {
    const hex = colors.match(new RegExp('^' + key + ' = "#([0-9a-f]{6})"', 'mi'))?.[1]
    if (!hex) throw Error('Missing color ' + key + ' for ' + theme)
    return [...Buffer.from(hex, 'hex')]
  })
  const frame = animate(still, accents)
  const dest = dir + 'intros/3-moonrose.mp4'
  const temp = dest + '.' + process.pid + '.mp4'
  mkdirSync(dir + 'intros', { recursive: true })
  const encoder = spawn(
    'ffmpeg',
    [
      '-v',
      'error',
      '-f',
      'rawvideo',
      '-pix_fmt',
      'rgb24',
      '-s',
      W + 'x' + H,
      '-r',
      String(fps),
      '-i',
      '-',
      '-an',
      '-vf',
      'format=gbrp,zscale=matrix=709:range=limited,format=yuv420p',
      '-c:v',
      'libx264',
      '-crf',
      '13',
      '-preset',
      'fast',
      '-threads',
      '5',
      '-colorspace',
      'bt709',
      '-color_trc',
      'bt709',
      '-color_primaries',
      'bt709',
      '-movflags',
      '+faststart',
      temp,
    ],
    { stdio: ['pipe', 'ignore', 'inherit'] },
  )
  const exit = new Promise((resolve, reject) => {
    encoder.on('error', reject)
    encoder.on('close', (code) => (code === 0 ? resolve() : reject(Error('FFmpeg exit ' + code))))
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
