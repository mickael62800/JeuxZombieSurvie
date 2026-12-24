import type { BoardTile } from '../../board/types'
import { buildingAt, isMainStreet, plan } from '../../board/maps'
import type { Noise } from './noise'
import { context, createCanvas, reliefInk } from './patterns'
import type { GroundTools } from './groundPaint'

/** Pistes, dalles de la médina et sable qui gagne sur tout. */
export function paintDesert(tiles: BoardTile[], noise: Noise, tools: GroundTools) {
  const { random, paint, bumps, painted, motifs, fillPattern, both, blob, fillBlob, crack, track, forEachPaintedCell, isStreet, inBoard, scale } = tools
  fillPattern('grass', painted.x + painted.width / 2, painted.z + painted.depth / 2, painted.width, painted.depth)

  const city = (x: number, z: number) => inBoard(x, z) && !plan.isDune(x, z)
  const streets: [number, number][] = []
  forEachPaintedCell((x, z) => { if (isStreet(x, z)) streets.push([x, z]) })
  for (const { x, z, span, surface, room } of tiles) {
    if (surface === 'garden') fillPattern('dirt', x, z, span, span)
    if (surface === 'plaza') fillPattern('cobbles', x, z, span, span)
    if (surface === 'interior') fillPattern(tools.floorOf(buildingAt(x, z)!.kind, room ?? 0), x, z, 1, 1)
  }
  for (const [x, z] of streets) fillPattern(city(x, z) ? 'pavement' : 'asphalt', x, z, 1, 1)

  // Frise de zellige autour du souk.
  const plaza = tiles.filter(({ surface }) => surface === 'plaza')
  if (plaza.length) {
    const [left, right] = [Math.min(...plaza.map(({ x, span }) => x - span / 2)), Math.max(...plaza.map(({ x, span }) => x + span / 2))]
    const [back, front] = [Math.min(...plaza.map(({ z, span }) => z - span / 2)), Math.max(...plaza.map(({ z, span }) => z + span / 2))]
    const band = .16
    for (const z of [back + band / 2, front - band / 2]) fillPattern('tiles', (left + right) / 2, z, right - left, band)
    for (const x of [left + band / 2, right - band / 2]) fillPattern('tiles', x, (back + front) / 2, band, front - back)
    paint.strokeStyle = 'rgba(70,44,26,.6)'
    paint.lineWidth = .018
    paint.strokeRect(left + band, back + band, right - left - band * 2, front - back - band * 2)
  }

  // --- Sable soufflé : il efface les bords, s’amasse en langues et comble les joints ---
  const cover = createCanvas(noise.size, noise.size)
  const coverPaint = context(cover)
  const dust = coverPaint.createImageData(noise.size, noise.size)
  noise.broad.forEach((value, index) => { dust.data[index * 4 + 3] = Math.min(255, Math.max(0, (value - .53 + (noise.fine[index] - .5) * .22) * 1100)) })
  coverPaint.putImageData(dust, 0, 0)
  const blown = createCanvas(paint.canvas.width / 2, paint.canvas.height / 2)
  const blownPaint = context(blown)
  blownPaint.drawImage(cover, 0, 0, blown.width * .6, blown.width * .6)
  blownPaint.drawImage(cover, blown.width * .6, 0, blown.width * .6, blown.width * .6)
  blownPaint.drawImage(cover, 0, blown.width * .6, blown.width * .6, blown.width * .6)
  blownPaint.drawImage(cover, blown.width * .6, blown.width * .6, blown.width * .6, blown.width * .6)
  blownPaint.globalCompositeOperation = 'source-in'
  const sand = blownPaint.createPattern(motifs.grass.color, 'repeat')!
  sand.setTransform(new DOMMatrix().scale(.5))
  blownPaint.fillStyle = sand
  blownPaint.fillRect(0, 0, blown.width, blown.height)
  const open = new Path2D()
  for (const [x, z] of streets) open.rect(x - .5, z - .5, 1, 1)
  for (const { x, z, span, surface } of tiles) if (surface === 'garden' || surface === 'plaza') open.rect(x - span / 2, z - span / 2, span, span)
  paint.save()
  paint.clip(open)
  paint.globalAlpha = .8
  paint.drawImage(blown, painted.x, painted.z, painted.width, painted.depth)
  paint.restore()

  // Les langues de sable débordent des dunes sur les pistes et des cours sur les rues.
  const tongue = paint.createPattern(motifs.grass.color, 'repeat')!
  tongue.setTransform(new DOMMatrix().scale(scale * motifs.grass.cells / motifs.grass.color.width))
  const spill = (x: number, z: number, size: number, strength: number) => {
    const outline = blob(x, z, size, random.range(1, 1.7), random() * 3)
    paint.globalAlpha = strength
    paint.fillStyle = tongue
    fillBlob(paint, outline)
    paint.globalAlpha = 1
    bumps.fillStyle = reliefInk(.55, .94, .8 * strength)
    fillBlob(bumps, outline)
  }
  for (const [x, z] of streets) for (const [dx, dz] of [[-1, 0], [1, 0], [0, -1], [0, 1]]) {
    if (isStreet(x + dx, z + dz)) continue
    const dune = !city(x + dx, z + dz)
    for (let step = 0; step < (dune ? 5 : 2); step++) {
      const along = random.range(-.5, .5)
      const reach = .5 - random.range(-.02, dune ? .1 : .05)
      spill(x + (dx ? dx * reach : along), z + (dz ? dz * reach : along), random.range(.07, dune ? .2 : .12), random.range(.45, .95))
    }
  }

  // Les crêtes : arête blonde côté vent, creux sombre à l’abri.
  for (const { x, z, from, to } of plan.ridges ?? []) {
    const at = (x ?? z)!
    const curve = (shift: number) => {
      const path = new Path2D()
      for (let step = 0; step <= 40; step++) {
        const place = from + .12 + (to - from - .24) * step / 40
        const across = at + shift - .055 * Math.sin(place * 2.4 + at)
        path.lineTo(...(x === undefined ? [place, across] : [across, place]) as [number, number])
      }
      return path
    }
    paint.lineCap = 'round'
    for (const [shift, width, tint] of [[.2, .26, 'rgba(92,58,32,.13)'], [.13, .13, 'rgba(92,58,32,.16)'], [-.05, .12, 'rgba(255,236,200,.2)'], [-.01, .035, 'rgba(255,240,210,.4)']] as const) {
      paint.lineWidth = width
      paint.strokeStyle = tint
      paint.stroke(curve(shift))
    }
    paint.lineCap = 'butt'
  }

  // --- Traces : ornières des pistes, pas, chenilles des robots ---
  const lane = new Path2D()
  for (const [x, z] of streets) lane.rect(x - .5, z - .5, 1, 1)
  paint.save()
  paint.clip(lane)
  for (const [x, z] of streets) {
    if (city(x, z)) continue
    const along = isMainStreet(x, z)
    for (const wheel of [-.16, .15]) {
      const wander = () => random.range(-.025, .025)
      const at = (step: number): [number, number] => along ? [x + step, z + wheel + wander()] : [x + wheel + wander(), z + step]
      track([at(-.55), at(0), at(.55)], .085, false, 'rgba(96,68,44,.2)')
      track([at(-.55), at(0), at(.55)], .045, false, 'rgba(84,58,36,.2)')
    }
  }
  paint.restore()
  for (const { cell } of plan.portals) {
    const tile = tiles.find(({ cell: { id } }) => id === cell)!
    const inward = tile.x < 0 && tile.z < 0 ? [1, 0] : tile.x > 10 ? [-1, 0] : [0, -1]
    for (const side of [-.16, .16]) {
      const at = (step: number): [number, number] => [tile.x + inward[0] * step + Math.abs(inward[1]) * side, tile.z + inward[1] * step + Math.abs(inward[0]) * side]
      track([at(-1.4), at(.4), at(2.3)], .085, true, 'rgba(66,42,24,.42)')
    }
  }
  function footprints(x: number, z: number, turn: number, steps: number) {
    for (let step = 0; step < steps; step++) {
      const side = step % 2 ? .035 : -.035
      const [px, pz] = [x + Math.cos(turn) * step * .13 - Math.sin(turn) * side, z + Math.sin(turn) * step * .13 + Math.cos(turn) * side]
      both((target, ink) => {
        target.fillStyle = ink('#6f4a2a', .34, .97, .42)
        target.beginPath()
        target.ellipse(px, pz, .034, .015, turn, 0, 7)
        target.fill()
      })
      turn += random.range(-.08, .08)
    }
  }
  for (const { x, z, surface } of tiles) if (surface === 'dune' && random.chance(.42)) footprints(x + random.range(-.5, .5), z + random.range(-.5, .5), random() * 6.3, Math.floor(random.range(6, 16)))

  for (const [x, z] of streets) {
    if (!city(x, z) || !random.chance(.5)) continue
    crack(x + random.range(-.4, .4), z + random.range(-.4, .4), random.range(0, 6.3), Math.floor(random.range(5, 12)), random.range(.004, .008))
  }

  // --- Sables mouvants : cuvette plus sombre, prête à recevoir leur nappe ---
  for (const { x, z, surface } of tiles) {
    if (surface !== 'water') continue
    const pit = paint.createRadialGradient(x, z, .1, x, z, .72)
    pit.addColorStop(0, 'rgba(74,45,22,.85)')
    pit.addColorStop(.7, 'rgba(92,58,30,.5)')
    pit.addColorStop(1, 'rgba(92,58,30,0)')
    paint.fillStyle = pit
    paint.fillRect(x - .75, z - .75, 1.5, 1.5)
  }

  // Petits cailloux et éclats de poterie.
  for (let index = 0; index < 4200; index++) {
    const x = painted.x + random() * painted.width
    const z = painted.z + random() * painted.depth
    if (buildingAt(Math.round(x), Math.round(z))) continue
    paint.fillStyle = random.pick(['#8a5f38', '#6d4a2d', '#b98d5b', '#a5673c', '#d8b988', '#5b4331'])
    paint.globalAlpha = random.range(.35, .85)
    paint.beginPath()
    paint.ellipse(x, z, random.range(.005, .016), random.range(.004, .01), random() * 3, 0, 7)
    paint.fill()
  }
  paint.globalAlpha = 1
}
