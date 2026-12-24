import { boardCenter, buildingAt, grid, isAvenue, isMainStreet, isRoad, plan } from '../../board/maps'
import type { BoardTile } from '../../board/types'
import type { Noise } from './noise'
import { context, createCanvas, createPatterns, paintScale, reliefInk, type PatternName } from './patterns'
import { paintDesert } from './desertPaint'
import { createRandom, type Random } from './random'
import { theme } from './theme'
import type { SurfaceSheet } from './surfaces'

/** Cases d’abords peintes autour du plateau. */
export const margin = 3
/** Largeur du trottoir de chaque côté d’une rue, en cases. */
export const sidewalk = .155
export const painted = {
  x: boardCenter.x - grid.columns / 2 - margin,
  z: boardCenter.z - grid.rows / 2 - margin,
  width: grid.columns + margin * 2,
  depth: grid.rows + margin * 2,
}

/** Ombre de contact au pied d’un objet, en cases. */
export type Footprint = { x: number; z: number; width: number; depth: number; turn?: number; strength?: number; round?: boolean }
export type Strip = { x: number; z: number; width: number; depth: number }

const first = { x: boardCenter.x - (grid.columns - 1) / 2, z: boardCenter.z - (grid.rows - 1) / 2 }
const last = { x: first.x + grid.columns - 1, z: first.z + grid.rows - 1 }
const inBoard = (x: number, z: number) => x >= first.x && x <= last.x && z >= first.z && z <= last.z

/** Une rue qui touche le bord du plateau continue dans les abords. */
export function isStreet(x: number, z: number) {
  if (inBoard(x, z)) return isRoad(x, z) && !buildingAt(x, z)
  const nearX = Math.min(last.x, Math.max(first.x, x))
  const nearZ = Math.min(last.z, Math.max(first.z, z))
  if (nearX !== x && nearZ !== z) return false
  const along = nearX !== x ? isMainStreet(nearX, nearZ) : isAvenue(nearX, nearZ)
  return along && isRoad(nearX, nearZ) && !buildingAt(nearX, nearZ)
}

function forEachPaintedCell(visit: (x: number, z: number) => void) {
  for (let z = first.z - margin; z <= last.z + margin; z++) {
    for (let x = first.x - margin; x <= last.x + margin; x++) visit(x, z)
  }
}

/** Trottoirs en relief : une bande par côté de rue sans autre rue, et les angles des carrefours. */
export function buildSidewalks() {
  const strips: Strip[] = []
  const reach = .5 - sidewalk / 2
  forEachPaintedCell((x, z) => {
    if (!isStreet(x, z)) return
    for (const side of [-1, 1]) {
      const besideX = isStreet(x + side, z)
      const besideZ = isStreet(x, z + side)
      if (!besideX) strips.push({ x: x + side * reach, z, width: sidewalk, depth: 1 })
      if (!besideZ) strips.push({ x, z: z + side * reach, width: 1, depth: sidewalk })
      if (!besideX) continue
      for (const across of [-1, 1]) {
        if (isStreet(x, z + across) && !isStreet(x + side, z + across)) {
          strips.push({ x: x + side * reach, z: z + across * reach, width: sidewalk, depth: sidewalk })
        }
      }
    }
  })
  return strips
}

const interiorFloor: Record<string, PatternName[]> = {
  residence: ['parquet', 'tomettes', 'tiles'],
  cafe: ['parquet', 'checker', 'parquet'],
  shop: ['tiles', 'checker', 'tiles'],
  workshop: ['concrete', 'concrete', 'concrete'],
}

export const manholes = [[-1.5, -2], [4, .5], [-5.2, 2.12], [7.6, 2], [10, -.4], [13.5, -2], [17, 4.4], [-4, 8.4], [3.4, 6], [9, 9], [1.5, 12], [12.4, 12], [17, 10.6]]
export const puddles = [[-2.2, 2.24, .3], [-4.35, 1.8, .22], [3.8, -1.3, .32], [10.2, .7, .3], [6.4, -2.2, .34], [15.4, 2.2, .3], [17.2, 6.4, .36], [-3.8, 9.6, .34], [.2, 7.4, .28],
  [6.7, 6.15, .34], [3.8, 9.8, .3], [10.8, 12.2, .36], [2.2, 11.8, .28], [12.2, -1.8, .26], [-1.3, 5.8, .3], [17.2, .6, .24], [4.2, 4.3, .3], [-6.2, 6.2, .24], [8.4, 8.85, .3], [19.2, 9.2, .3], [-3.2, -.4, .22], [16.6, 12.3, .26]] as const

type Ink = (color: string, height: number, rough: number, alpha?: number) => string
type Layer = CanvasRenderingContext2D

type Fill = (name: PatternName, x: number, z: number, width: number, depth: number) => void
/** Outils de dessin du sol prêtés au peintre d’une carte. */
export type GroundTools = {
  random: Random
  paint: Layer
  bumps: Layer
  /** Points de l’image par case. */
  scale: number
  painted: { x: number; z: number; width: number; depth: number }
  motifs: ReturnType<typeof createPatterns>
  fillPattern: Fill
  both: (draw: (target: Layer, ink: Ink) => void) => void
  blob: (x: number, z: number, radius: number, stretch?: number, turn?: number) => Path2D
  fillBlob: (target: Layer, outline: Path2D, border?: number) => void
  crack: (x: number, z: number, angle: number, steps: number, width: number, branch?: boolean) => void
  track: (points: [number, number][], width: number, caterpillar?: boolean, tint?: string) => void
  forEachPaintedCell: (visit: (x: number, z: number) => void) => void
  isStreet: (x: number, z: number) => boolean
  inBoard: (x: number, z: number) => boolean
  floorOf: (use: string, room: number) => PatternName
}

/** Peint en une fois tout le sol, abords compris : couleurs, relief, et numéro de la matière de chaque point. */
export function paintGround(tiles: BoardTile[], noise: Noise, sheet: SurfaceSheet, footprints: Footprint[], scorches: { x: number; z: number; size: number }[]) {
  const random = createRandom('sol')
  const scale = paintScale
  const color = createCanvas(painted.width * scale, painted.depth * scale)
  const relief = createCanvas(painted.width * scale / 2, painted.depth * scale / 2)
  const kinds = createCanvas(relief.width, relief.height)
  const paint = context(color)
  const bumps = context(relief)
  const kind = context(kinds)
  const frame = (target: Layer, size: number) => target.setTransform(size, 0, 0, size, -painted.x * size, -painted.z * size)
  frame(paint, scale)
  frame(bumps, scale / 2)
  frame(kind, scale / 2)

  const motifs = createPatterns(sheet)
  const fills = new Map<PatternName, [CanvasPattern, CanvasPattern]>()
  for (const [name, motif] of Object.entries(motifs)) {
    const fill = [motif.color, motif.relief].map(image => {
      const pattern = paint.createPattern(image, 'repeat')!
      pattern.setTransform(new DOMMatrix().scale(motif.cells / image.width))
      return pattern
    }) as [CanvasPattern, CanvasPattern]
    fills.set(name as PatternName, fill)
  }

  /** Répète un dessin sur la couleur puis sur le relief. */
  function both(draw: (target: Layer, ink: Ink) => void) {
    draw(paint, (tint, _height, _rough, alpha = 1) => {
      paint.globalAlpha = alpha
      return tint
    })
    draw(bumps, (_tint, height, rough, alpha = 1) => {
      bumps.globalAlpha = 1
      return reliefInk(height, rough, alpha)
    })
    paint.globalAlpha = bumps.globalAlpha = 1
  }
  function fillPattern(name: PatternName, x: number, z: number, width: number, depth: number) {
    const [tint, bump] = fills.get(name)!
    paint.fillStyle = tint
    bumps.fillStyle = bump
    paint.fillRect(x - width / 2, z - depth / 2, width, depth)
    bumps.fillRect(x - width / 2, z - depth / 2, width, depth)
    kind.fillStyle = `rgb(${motifs[name].layer},0,0)`
    kind.fillRect(x - width / 2, z - depth / 2, width, depth)
  }

  /** Contour irrégulier fermé, en points d’image : à l’échelle des cases, ses courbes sortiraient crénelées. */
  function blob(x: number, z: number, radius: number, stretch = 1, turn = 0) {
    const path = new Path2D()
    const points = Array.from({ length: 11 }, (_, index) => {
      const angle = index / 11 * Math.PI * 2
      const reach = radius * random.range(.66, 1.12)
      const px = Math.cos(angle) * reach * stretch
      const pz = Math.sin(angle) * reach
      return [(x + px * Math.cos(turn) - pz * Math.sin(turn)) * scale, (z + px * Math.sin(turn) + pz * Math.cos(turn)) * scale]
    })
    const middle = (a: number[], b: number[]) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2] as const
    path.moveTo(...middle(points[10], points[0]))
    points.forEach((point, index) => path.quadraticCurveTo(point[0], point[1], ...middle(point, points[(index + 1) % 11])))
    path.closePath()
    return path
  }

  function fillBlob(target: Layer, outline: Path2D, border = 0) {
    target.save()
    target.scale(1 / scale, 1 / scale)
    if (border) {
      target.lineWidth = border * scale
      target.stroke(outline)
    } else target.fill(outline)
    target.restore()
  }

  function crack(x: number, z: number, angle: number, steps: number, width: number, branch = true) {
    const path = new Path2D()
    path.moveTo(x, z)
    for (let step = 0; step < steps; step++) {
      angle += random.range(-.75, .75)
      const length = random.range(.03, .09)
      x += Math.cos(angle) * length
      z += Math.sin(angle) * length
      path.lineTo(x, z)
      if (branch && random.chance(.22)) crack(x, z, angle + random.pick([-1, 1]) * random.range(.6, 1.3), steps >> 1, width * .7, false)
    }
    both((target, ink) => {
      target.lineJoin = 'round'
      target.lineWidth = width * 2.4
      target.strokeStyle = ink('#3a3631', .42, .95, .2)
      target.stroke(path)
      target.lineWidth = width
      target.strokeStyle = ink('#2b2723', .2, .98, .8)
      target.stroke(path)
    })
  }

  /** Trace d’un quart de courbe : pneu, ou chenille si `caterpillar`. */
  function track(points: [number, number][], width: number, caterpillar = false, tint = caterpillar ? 'rgba(24,22,20,.5)' : 'rgba(22,20,19,.34)') {
    const path = new Path2D()
    path.moveTo(...points[0])
    path.quadraticCurveTo(...points[1], ...points[2])
    paint.lineWidth = width
    paint.setLineDash(caterpillar ? [.022, .026] : [])
    paint.strokeStyle = tint
    paint.stroke(path)
    paint.setLineDash([])
  }

  const streets: [number, number][] = []
  forEachPaintedCell((x, z) => { if (isStreet(x, z)) streets.push([x, z]) })

  /** Ville goudronnée ; rend les trottoirs à relever. */
  function paintCity() {
    // --- Matières de base ---
    fillPattern('dirt', painted.x + painted.width / 2, painted.z + painted.depth / 2, painted.width, painted.depth)
    const meadow = new Path2D()
    for (const { x, z, span, surface } of tiles) if (surface === 'garden') meadow.rect(x - span / 2, z - span / 2, span, span)
    forEachPaintedCell((x, z) => { if (!inBoard(x, z) && !isStreet(x, z)) meadow.rect(x - .5, z - .5, 1, 1) })
    both((target) => {
      target.fillStyle = fills.get('grass')![target === paint ? 0 : 1]
      target.fill(meadow)
    })
    kind.fillStyle = `rgb(${motifs.grass.layer},0,0)`
    kind.fill(meadow)
    // La terre affleure là où le bruit creuse la pelouse.
    const cover = createCanvas(noise.size, noise.size)
    const coverPaint = context(cover)
    const holes = coverPaint.createImageData(noise.size, noise.size)
    noise.broad.forEach((value, index) => { holes.data[index * 4 + 3] = Math.min(255, Math.max(0, (.44 - value + (noise.fine[index] - .5) * .12) * 2600)) })
    coverPaint.putImageData(holes, 0, 0)
    const bare = createCanvas(color.width / 2, color.height / 2)
    const barePaint = context(bare)
    barePaint.drawImage(cover, 0, 0, bare.width, bare.width)
    barePaint.globalCompositeOperation = 'source-in'
    const soil = barePaint.createPattern(motifs.dirt.color, 'repeat')!
    soil.setTransform(new DOMMatrix().scale(.5))
    barePaint.fillStyle = soil
    barePaint.fillRect(0, 0, bare.width, bare.height)
    paint.save()
    paint.clip(meadow)
    paint.globalAlpha = .82
    paint.drawImage(bare, painted.x, painted.z, painted.width, painted.depth)
    paint.restore()

    for (const { x, z, span, surface, room } of tiles) {
      if (surface === 'plaza') fillPattern('cobbles', x, z, span, span)
      if (surface === 'interior') fillPattern(interiorFloor[buildingAt(x, z)!.kind][room ?? 0], x, z, 1, 1)
    }

    // --- Chaussées ---
    for (const [x, z] of streets) fillPattern(z > 4 ? 'oldAsphalt' : 'asphalt', x, z, 1, 1)
    const lane = new Path2D()
    for (const [x, z] of streets) lane.rect(x - .5, z - .5, 1, 1)

    both(target => { target.save(); target.clip(lane) })
    for (const [x, z] of streets) {
      const along = isMainStreet(x, z)
      // Passages de roues polis, milieu gras.
      for (const wheel of [-.17, .17]) {
        const [cx, cz, w, d] = along ? [x, z + wheel, 1, .1] : [x + wheel, z, .1, 1]
        const fade = paint.createLinearGradient(...(along ? [0, cz - .08, 0, cz + .08] : [cx - .08, 0, cx + .08, 0]) as [number, number, number, number])
        fade.addColorStop(0, 'rgba(176,168,154,0)')
        fade.addColorStop(.5, 'rgba(176,168,154,.17)')
        fade.addColorStop(1, 'rgba(176,168,154,0)')
        paint.fillStyle = fade
        paint.fillRect(cx - w / 2 - .04, cz - d / 2 - .04, w + .08, d + .08)
      }
      if (random.chance(.42)) {
        const w = random.range(.22, .6)
        const d = random.range(.16, .42)
        const px = x + random.range(-.3, .3)
        const pz = z + random.range(-.3, .3)
        const tone = random.pick(['#4c4a47', '#57544f', '#6d6962', '#44433f'])
        both((target, ink) => {
          target.fillStyle = ink(tone, .56, .78, .74)
          target.fillRect(px - w / 2, pz - d / 2, w, d)
          target.lineWidth = .014
          target.strokeStyle = ink('#272522', .3, .5, .75)
          target.strokeRect(px - w / 2, pz - d / 2, w, d)
        })
      }
      if (random.chance(.55)) {
        const px = x + random.range(-.35, .35)
        const pz = z + random.range(-.35, .35)
        const size = random.range(.06, .2)
        const stain = paint.createRadialGradient(px, pz, 0, px, pz, size)
        stain.addColorStop(0, `rgba(24,21,19,${random.range(.35, .62)})`)
        stain.addColorStop(.6, 'rgba(28,25,22,.22)')
        stain.addColorStop(1, 'rgba(28,25,22,0)')
        paint.fillStyle = stain
        paint.fillRect(px - size, pz - size, size * 2, size * 2)
        bumps.fillStyle = reliefInk(.5, .35, .35)
        fillBlob(bumps, blob(px, pz, size * .5))
      }
    }

    // --- Marquages, écaillés par le bruit ---
    const marks = createCanvas(color.width / 2, color.height / 2)
    const mark = context(marks)
    frame(mark, scale / 2)
    mark.fillStyle = '#d3cdbd'
    for (const [x, z] of streets) {
      const main = isMainStreet(x, z)
      const avenue = isAvenue(x, z)
      if (main && avenue) continue
      const nextToCross = main ? [-1, 1].filter(side => isStreet(x + side, z) && isAvenue(x + side, z) && (isStreet(x + side, z - 1) || isStreet(x + side, z + 1)))
        : [-1, 1].filter(side => isStreet(x, z + side) && isMainStreet(x, z + side))
      const free = .5 - sidewalk
      if (nextToCross.length) {
        for (const side of nextToCross) for (let band = -2; band <= 2; band++) {
          const across = band * free / 2.6
          if (main) mark.fillRect(x + side * .22 - .15, z + across - .036, .3, .072)
          else mark.fillRect(x + across - .036, z + side * .22 - .15, .072, .3)
        }
      } else {
        for (const offset of [-.25, .25]) {
          if (main) mark.fillRect(x + offset - .13, z - .016, .26, .032)
          else mark.fillRect(x - .016, z + offset - .13, .032, .26)
        }
      }
    }
    mark.setTransform(1, 0, 0, 1, 0, 0)
    const flakes = createCanvas(noise.size * 2, noise.size * 2)
    const flakePaint = context(flakes)
    const chips = flakePaint.createImageData(flakes.width, flakes.height)
    for (let y = 0; y < flakes.height; y++) for (let x = 0; x < flakes.width; x++) {
      const near = noise.fine[(y & 255) * 256 + (x & 255)]
      const wide = noise.broad[(y >> 1) * 256 + (x >> 1)]
      chips.data[(y * flakes.width + x) * 4 + 3] = Math.min(255, Math.max(0, (near * .8 + wide * .7 - .84) * 1500))
    }
    flakePaint.putImageData(chips, 0, 0)
    mark.globalCompositeOperation = 'destination-out'
    mark.fillStyle = mark.createPattern(flakes, 'repeat')!
    mark.fillRect(0, 0, marks.width, marks.height)
    paint.globalAlpha = .92
    paint.drawImage(marks, painted.x, painted.z, painted.width, painted.depth)
    paint.globalAlpha = 1

    for (const [x, z] of streets) {
      const count = random.pick([0, 1, 1, 2, 3])
      for (let index = 0; index < count; index++) {
        crack(x + random.range(-.45, .45), z + random.range(-.45, .45), random.range(0, 6.3), Math.floor(random.range(6, 17)), random.range(.005, .011))
      }
      if (random.chance(.1)) {
        const px = x + random.range(-.2, .2)
        const pz = z + random.range(-.2, .2)
        for (let ray = 0; ray < 7; ray++) crack(px, pz, ray * .9 + random(), 5, .009)
      }
    }

    // Freinages près des carrefours et traces de chenilles autour des accès de robots.
    for (const [x, z, turn] of [[-3, -1.2, .4], [-1.6, 2.05, .1], [4.1, 1, 1.5], [10, -1.1, 1.7], [16.4, -2, .1], [17, 3, 1.6], [4, 7.6, 1.5], [12, 12, 0], [6, 2, .05], [0, 6.8, 1.4]]) {
      for (const side of [-.13, .13]) {
        const c = Math.cos(turn)
        const s = Math.sin(turn)
        const at = (along: number, across: number): [number, number] => [x + along * c - across * s, z + along * s + across * c]
        track([at(-.75, side), at(0, side + .02), at(.75, side + .14)], .05)
      }
    }
    for (const { cell } of plan.portals) {
      const tile = tiles.find(({ cell: { id } }) => id === cell)!
      const inward = tile.x < 0 && tile.z < 0 ? [1, 0] : tile.x > 10 ? [-1, 0] : [0, -1]
      for (const side of [-.16, .16]) {
        const at = (along: number): [number, number] => [tile.x + inward[0] * along + Math.abs(inward[1]) * side, tile.z + inward[1] * along + Math.abs(inward[0]) * side]
        track([at(-1.4), at(.4), at(2.3)], .085, true)
      }
    }

    // --- Flaques, caniveaux, plaques ---
    for (const [x, z, size] of puddles) {
      const outline = blob(x, z, size, 1.5, random.range(-.3, .3))
      both((target, ink) => {
        target.strokeStyle = ink('#2f2d29', .45, .5, .3)
        for (const border of [.13, .08, .04]) fillBlob(target, outline, border)
        target.fillStyle = ink('#2c3336', .42, .02, .85)
        fillBlob(target, outline)
      })
      bumps.fillStyle = reliefInk(.42, .02)
      fillBlob(bumps, outline)
    }
    for (const [x, z] of manholes) {
      both((target, ink) => {
        const disc = (radius: number, style: string) => {
          target.fillStyle = style
          target.beginPath()
          target.arc(x, z, radius, 0, 7)
          target.fill()
        }
        disc(.125, ink('#34322e', .3, .9))
        disc(.112, ink('#56544f', .56, .42))
        disc(.096, ink('#474540', .46, .5))
        target.strokeStyle = ink('#6a6760', .62, .38)
        target.lineWidth = .009
        for (let bar = -4; bar <= 4; bar++) {
          const reach = Math.sqrt(Math.max(0, .0078 - (bar * .02) ** 2))
          target.beginPath()
          target.moveTo(x + bar * .02, z - reach)
          target.lineTo(x + bar * .02, z + reach)
          target.moveTo(x - reach, z + bar * .02)
          target.lineTo(x + reach, z + bar * .02)
          target.stroke()
        }
      })
    }

    const strips = buildSidewalks()
    for (const { x, z, width, depth } of strips) {
      const grime = .12
      paint.fillStyle = 'rgba(26,23,20,.2)'
      paint.fillRect(x - width / 2 - grime / 2, z - depth / 2 - grime / 2, width + grime, depth + grime)
      both((target, ink) => {
        target.fillStyle = ink('#3a3732', .36, .7, .62)
        target.fillRect(x - width / 2 - .028, z - depth / 2 - .028, width + .056, depth + .056)
      })
    }
    for (const [x, z] of streets) {
      if (!random.chance(.3)) continue
      const side = random.pick([-1, 1])
      const along = isMainStreet(x, z)
      if (along ? isStreet(x, z + side) : isStreet(x + side, z)) continue
      const edge = side * (.5 - sidewalk - .05)
      const px = x + (along ? random.range(-.3, .3) : edge)
      const pz = z + (along ? edge : random.range(-.3, .3))
      both((target, ink) => {
        const [w, d] = along ? [.17, .075] : [.075, .17]
        target.fillStyle = ink('#4b4a46', .5, .5)
        target.fillRect(px - w / 2, pz - d / 2, w, d)
        target.fillStyle = ink('#0f0e0d', .05, 1)
        for (let slot = 0; slot < 5; slot++) {
          const shift = -.065 + slot * .032
          if (along) target.fillRect(px + shift - .008, pz - .028, .016, .056)
          else target.fillRect(px - .028, pz + shift - .008, .056, .016)
        }
      })
    }
    both(target => target.restore())

    // --- Trottoirs : dalles et bordure de pierre ---
    for (const { x, z, width, depth } of strips) fillPattern('pavement', x, z, width, depth)
    const pavement = new Path2D()
    for (const { x, z, width, depth } of strips) pavement.rect(x - width / 2, z - depth / 2, width, depth)
    forEachPaintedCell((x, z) => {
      if (!isStreet(x, z)) return
      const edge = .5 - sidewalk
      const kerb = .036
      both((target, ink) => {
        for (const side of [-1, 1]) {
          const pieces: [number, number, number, number][] = []
          const low = (across: boolean) => (across ? isStreet(x, z - 1) : isStreet(x - 1, z)) ? -.5 : -edge
          const high = (across: boolean) => (across ? isStreet(x, z + 1) : isStreet(x + 1, z)) ? .5 : edge
          if (!isStreet(x + side, z)) pieces.push([x + side * (edge + kerb / 2) - kerb / 2, z + low(true), kerb, high(true) - low(true)])
          if (!isStreet(x, z + side)) pieces.push([x + low(false), z + side * (edge + kerb / 2) - kerb / 2, high(false) - low(false), kerb])
          for (const piece of pieces) {
            target.fillStyle = ink('#a39a88', .62, .75, .9)
            target.fillRect(...piece)
            target.fillStyle = ink('#5b554b', .4, .9, .8)
            const long = piece[2] > piece[3]
            for (let joint = 0; joint < 3; joint++) {
              if (long) target.fillRect(x - .33 + joint * .33, piece[1], .01, kerb)
              else target.fillRect(piece[0], z - .33 + joint * .33, kerb, .01)
            }
          }
        }
      })
    })
    for (let index = 0; index < 90; index++) {
      const strip = random.pick(strips)
      paint.save()
      paint.clip(pavement)
      crack(strip.x, strip.z, random.range(0, 6.3), 6, .009)
      paint.restore()
    }
    return strips
  }

  const { paved } = theme()
  const strips = paved ? paintCity() : []
  if (!paved) {
    paintDesert(tiles, noise, { random, paint, bumps, scale, painted, motifs, fillPattern, both, blob, fillBlob, crack, track, forEachPaintedCell, isStreet, inBoard,
      floorOf: (use, room) => interiorFloor[use][room] })
  }

  // --- Limites de cases : un joint discret, plus sombre que le sol ---
  for (const { x, z, span, surface } of tiles) {
    if (surface === 'interior') continue
    const [left, top] = [x - span / 2, z - span / 2]
    paint.strokeStyle = surface === 'garden' ? 'rgba(34,36,20,.44)' : surface === 'dune' ? 'rgba(86,52,26,.42)' : 'rgba(24,22,20,.5)'
    paint.lineWidth = .014
    paint.setLineDash(surface === 'garden' || surface === 'dune' ? [.06, .035] : [])
    paint.strokeRect(left, top, span, span)
    paint.setLineDash([])
    paint.fillStyle = 'rgba(232,222,196,.3)'
    if (surface === 'road') for (const [cx, cz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) {
      paint.fillRect(x + cx * .488 - .035, z + cz * .488 - .006, .07, .012)
      paint.fillRect(x + cx * .488 - .006, z + cz * .488 - .035, .012, .07)
    }
  }

  if (paved) {
    // --- Herbe des joints, feuilles mortes, gravats ---
    function sprig(x: number, z: number) {
      paint.strokeStyle = random.pick(['#5d6638', '#737a43', '#4a5430', '#868552'])
      paint.lineWidth = random.range(.008, .015)
      for (let blade = 0; blade < 4; blade++) {
        paint.beginPath()
        paint.moveTo(x, z)
        paint.lineTo(x + random.range(-.03, .03), z - random.range(.01, .055))
        paint.stroke()
      }
    }
    for (const { x, z, width, depth } of strips) for (let index = 0; index < 9; index++) {
      const along = random.range(-.5, .5)
      const side = random.pick([-1, 1]) * .5
      if (width > depth) sprig(x + along * width, z + side * depth)
      else sprig(x + side * width, z + along * depth)
    }
    for (const [x, z] of streets) {
      for (let index = 0; index < 5; index++) if (random.chance(.5)) sprig(x + random.range(-.5, .5), z + .5)
      for (let index = 0; index < 7; index++) if (random.chance(.5)) sprig(x + .5, z + random.range(-.5, .5))
    }
    for (let index = 0; index < 5200; index++) {
      const x = painted.x + random() * painted.width
      const z = painted.z + random() * painted.depth
      if (buildingAt(Math.round(x), Math.round(z))) continue
      paint.fillStyle = random.pick(['#7a5a34', '#6b4a2b', '#857a47', '#5b5132', '#8a847a', '#3d3a36'])
      paint.globalAlpha = random.range(.4, .95)
      paint.beginPath()
      paint.ellipse(x, z, random.range(.007, .02), random.range(.005, .011), random() * 3, 0, 7)
      paint.fill()
    }
    paint.globalAlpha = 1
  }

  // --- Brûlures ---
  for (const { x, z, size } of scorches) {
    const burn = paint.createRadialGradient(x, z, size * .1, x, z, size)
    burn.addColorStop(0, 'rgba(14,11,10,.86)')
    burn.addColorStop(.55, 'rgba(20,16,13,.5)')
    burn.addColorStop(1, 'rgba(20,16,13,0)')
    paint.fillStyle = burn
    paint.fillRect(x - size, z - size, size * 2, size * 2)
  }

  // --- Grandes variations et ombres de contact ---
  const clouds = createCanvas(noise.size, noise.size)
  const cloudPaint = context(clouds)
  const tones = cloudPaint.createImageData(noise.size, noise.size)
  noise.broad.forEach((value, index) => {
    const tone = Math.min(255, Math.max(0, ((value - .5) * 2.4 + .5) * 255))
    tones.data.set([tone, tone, tone, 255], index * 4)
  })
  cloudPaint.putImageData(tones, 0, 0)
  paint.globalCompositeOperation = 'soft-light'
  paint.globalAlpha = .36
  paint.drawImage(clouds, painted.x, painted.z, painted.width, painted.width)
  paint.globalAlpha = 1

  const contact = createCanvas(1024, 768)
  const shade = context(contact)
  const density = 1024 / painted.width
  const away = 4000
  shade.shadowOffsetX = away
  for (const { x, z, width, depth, turn = 0, strength = .7, round } of footprints) {
    shade.shadowColor = `rgba(12,10,14,${strength})`
    shade.shadowBlur = 11
    shade.setTransform(1, 0, 0, 1, (x - painted.x) * density - away, (z - painted.z) * density)
    shade.rotate(-turn)
    shade.fillStyle = '#000'
    if (round) {
      shade.beginPath()
      shade.ellipse(0, 0, width / 2 * density, depth / 2 * density, 0, 0, 7)
      shade.fill()
    } else shade.fillRect(-width / 2 * density, -depth / 2 * density, width * density, depth * density)
  }
  paint.globalCompositeOperation = 'multiply'
  paint.drawImage(contact, painted.x, painted.z, painted.width, painted.depth)
  paint.globalCompositeOperation = 'source-over'

  return { color, relief, kinds, strips }
}
