import * as T from 'three'
import { grid } from '../board/maps'
import type { BoardTile } from '../board/types'
import { painted, paintGround, type Footprint, type Strip } from './scenery/groundPaint'
import { commonShader, grainShader, type SharedUniforms } from './scenery/materials'
import type { Noise } from './scenery/noise'
import type { HeightAt } from './scenery/relief'
import { theme } from './scenery/theme'
import { paintScale } from './scenery/patterns'
import { surfaceShader, surfaceSize, type SurfaceSheet } from './scenery/surfaces'

/** Les anneaux de jeu sont posés entre ces deux hauteurs et la tête des pions. */
export const groundLevel = .065
export const kerbLevel = .108

const { cellScale } = grid

/** Boîtes de clic : le lancer de rayon les teste. Hors de la scène, elles ne coûtent rien à chaque image. */
export function createTileTargets(board: T.Group, tiles: BoardTile[]) {
  const shape = new T.BoxGeometry(1, .13, 1)
  const targets = new Map<T.Object3D, BoardTile>()
  board.updateMatrixWorld()
  for (const tile of tiles) {
    const target = new T.Mesh(shape)
    target.position.set(tile.x, 0, tile.z)
    target.scale.set(tile.span - .03, 1, tile.span - .03)
    target.updateMatrix()
    target.matrixWorld.multiplyMatrices(board.matrixWorld, target.matrix)
    targets.set(target, tile)
  }
  return targets
}

function groundShape(strips: Strip[]) {
  const positions: number[] = []
  const normals: number[] = []
  const indices: number[] = []
  function quad(corners: [number, number, number][], normal: [number, number, number]) {
    const start = positions.length / 3
    for (const corner of corners) {
      positions.push(corner[0] * cellScale, corner[1], corner[2] * cellScale)
      normals.push(...normal)
    }
    indices.push(start, start + 1, start + 2, start, start + 2, start + 3)
  }
  function top(left: number, right: number, back: number, front: number, y: number) {
    quad([[left, y, back], [left, y, front], [right, y, front], [right, y, back]], [0, 1, 0])
  }
  top(painted.x, painted.x + painted.width, painted.z, painted.z + painted.depth, groundLevel)
  for (const { x, z, width, depth } of strips) {
    const [left, right, back, front] = [x - width / 2, x + width / 2, z - depth / 2, z + depth / 2]
    const [low, high] = [groundLevel - .02, kerbLevel]
    top(left, right, back, front, high)
    quad([[left, high, front], [left, low, front], [right, low, front], [right, high, front]], [0, 0, 1])
    quad([[right, high, back], [right, low, back], [left, low, back], [left, high, back]], [0, 0, -1])
    quad([[right, high, front], [right, low, front], [right, low, back], [right, high, back]], [1, 0, 0])
    quad([[left, high, back], [left, low, back], [left, low, front], [left, high, front]], [-1, 0, 0])
  }
  const geometry = new T.BufferGeometry()
  geometry.setAttribute('position', new T.Float32BufferAttribute(positions, 3))
  geometry.setAttribute('normal', new T.Float32BufferAttribute(normals, 3))
  geometry.setIndex(indices)
  return geometry
}

/** Même sol, soulevé par les dunes : assez serré pour que leurs crêtes restent nettes. */
function duneShape(heightAt: HeightAt) {
  const steps = 10
  const [columns, rows] = [painted.width * steps, painted.depth * steps]
  const positions = new Float32Array((columns + 1) * (rows + 1) * 3)
  const normals = new Float32Array(positions.length)
  const indices = new Uint32Array(columns * rows * 6)
  const reach = .04
  const facing = new T.Vector3()
  for (let row = 0, at = 0; row <= rows; row++) for (let col = 0; col <= columns; col++, at += 3) {
    const [x, z] = [painted.x + col / steps, painted.z + row / steps]
    positions.set([x * cellScale, groundLevel + heightAt(x, z), z * cellScale], at)
    facing.set(heightAt(x - reach, z) - heightAt(x + reach, z), reach * 2 * cellScale, heightAt(x, z - reach) - heightAt(x, z + reach)).normalize().toArray(normals, at)
  }
  for (let row = 0, at = 0; row < rows; row++) for (let col = 0; col < columns; col++, at += 6) {
    const corner = row * (columns + 1) + col
    indices.set([corner, corner + columns + 1, corner + 1, corner + 1, corner + columns + 1, corner + columns + 2], at)
  }
  const geometry = new T.BufferGeometry()
  geometry.setAttribute('position', new T.BufferAttribute(positions, 3))
  geometry.setAttribute('normal', new T.BufferAttribute(normals, 3))
  geometry.setIndex(new T.BufferAttribute(indices, 1))
  return geometry
}

/** Sol peint d’un seul tenant, trottoirs en relief et eau des chaussées effondrées. */
export function createGround(tiles: BoardTile[], noise: Noise, sheet: SurfaceSheet, shared: SharedUniforms, footprints: Footprint[], scorches: { x: number; z: number; size: number }[], heightAt?: HeightAt) {
  const group = new T.Group()
  const { color, relief, kinds, strips } = paintGround(tiles, noise, sheet, footprints, scorches)
  const map = new T.CanvasTexture(color)
  map.colorSpace = T.SRGBColorSpace
  const bumps = new T.CanvasTexture(relief)
  const kindMap = new T.CanvasTexture(kinds)
  kindMap.minFilter = kindMap.magFilter = T.NearestFilter
  kindMap.generateMipmaps = false
  for (const texture of [map, bumps, kindMap]) {
    texture.anisotropy = texture === kindMap ? 1 : 8
    texture.flipY = false
    // Le dessin n’est plus utile une fois copié sur la carte graphique : ses dizaines de mégaoctets sont rendus.
    texture.onUpdate = () => { (texture.image as HTMLCanvasElement).width = (texture.image as HTMLCanvasElement).height = 1 }
  }
  const origin = new T.Vector2(painted.x, painted.z).multiplyScalar(cellScale)
  const extent = new T.Vector2(painted.width, painted.depth).multiplyScalar(cellScale)

  const material = new T.MeshStandardMaterial()
  material.onBeforeCompile = shader => {
    Object.assign(shader.uniforms, shared, {
      paintMap: { value: map }, surfaceMap: shared.surfaceMap, reliefMap: { value: bumps }, kindMap: { value: kindMap }, origin: { value: origin }, extent: { value: extent },
    })
    shader.vertexShader = 'varying vec3 vPlace;\n' + shader.vertexShader
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvPlace = (modelMatrix * vec4(transformed, 1.)).xyz;')
    shader.fragmentShader = commonShader + grainShader + surfaceShader + /* glsl */`
      varying vec3 vPlace;
      uniform sampler2D paintMap;
      uniform sampler2D kindMap;
      uniform sampler2D reliefMap;
      uniform vec2 origin;
      uniform vec2 extent;
    ` + shader.fragmentShader
      .replace('#include <map_fragment>', /* glsl */`
        vec2 spot = (vPlace.xz - origin) / extent;
        vec4 bumpy = texture2D(reliefMap, spot);
        diffuseColor.rgb = texture2D(paintMap, spot).rgb;
        // De près, la matière d’origine rend au sol peint la finesse que sa taille ne permet pas.
        int layer = int(texture2D(kindMap, spot).r * 255. + .5);
        float cells = surfaceCells[layer] * ${grid.cellScale.toFixed(2)};
        vec2 place = vPlace.xz / cells;
        vec2 slideX = dFdx(vPlace.xz) / cells;
        vec2 slideY = dFdy(vPlace.xz) / cells;
        float level = .5 * log2(max(dot(slideX, slideX), dot(slideY, slideY)) * ${(surfaceSize ** 2).toFixed(1)});
        float coarse = log2(${surfaceSize.toFixed(1)} / (surfaceCells[layer] * ${paintScale.toFixed(1)})) + .4;
        float nearby = 1. - smoothstep(coarse - .9, coarse + .1, level);
        float dry = smoothstep(.1, .5, bumpy.g);
        vec3 detail = vec3(1.);
        vec3 tilt = vec3(0.);
        if (nearby > 0.) {
          vec3 sharp = textureGrad(surfaceMap, vec3(place, float(layer)), slideX, slideY).rgb;
          vec3 soft = textureLod(surfaceMap, vec3(place, float(layer)), coarse).rgb;
          detail = mix(vec3(1.), clamp(sharp / max(soft, .02), .35, 2.2), nearby * dry);
          tilt = reliefOf(layer, place, vec3(1., 0., 0.), vec3(0., 0., 1.), 2.2) * nearby * dry;
        }
        diffuseColor.rgb *= detail * fineGrain(vPlace.xz, .11 * dry);
        diffuseColor.rgb *= .84 + .32 * texture2D(noiseMap, vPlace.xz * .73).g;`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(bumpy.g, .03, 1.);')
      .replace('#include <normal_fragment_maps>', /* glsl */`
        vec2 texel = 1.4 / vec2(${(painted.width * paintScale / 2).toFixed(1)}, ${(painted.depth * paintScale / 2).toFixed(1)});
        vec2 slope = vec2(
          texture2D(reliefMap, spot + vec2(texel.x, 0.)).r - texture2D(reliefMap, spot - vec2(texel.x, 0.)).r,
          texture2D(reliefMap, spot + vec2(0., texel.y)).r - texture2D(reliefMap, spot - vec2(0., texel.y)).r);
        float wet = 1. - smoothstep(.04, .3, bumpy.g);
        vec2 ripple = (texture2D(noiseMap, vPlace.xz * .35 + time * .012).rg - .5) * .05 * wet;
        vec3 painted = normalize(vec3(-slope.x * 1.15 + ripple.x, 1., -slope.y * 1.15 + ripple.y));
        if (dot(normal, (viewMatrix * vec4(0., 1., 0., 0.)).xyz) > .3) normal = normalize(normal + (viewMatrix * vec4(painted - vec3(0., 1., 0.), 0.)).xyz);
        normal = normalize(normal + (viewMatrix * vec4(tilt, 0.)).xyz);`)
      .replace('#include <emissivemap_fragment>', /* glsl */`
        // Les flaques renvoient le ciel : bandes chaudes à l’ouest, bleu froid ailleurs.
        float shine = pow(1. - smoothstep(.02, .66, bumpy.g), 2.5);
        float cloud = texture2D(noiseMap, vPlace.xz * vec2(.05, .11) + vec2(time * .004, 0.)).r;
        vec3 mirrored = mix(vec3(.022, .055, .075), vec3(.3, .165, .08), smoothstep(.36, .74, cloud));
        diffuseColor.rgb *= 1. - .55 * shine;
        totalEmissiveRadiance += shine * mirrored * (.7 + .6 * texture2D(noiseMap, vPlace.xz * .6 + time * .02).g);`)
      .replace('#include <fog_fragment>', '#include <fog_fragment>\ngl_FragColor.rgb = fadeOutskirts(gl_FragColor.rgb, vPlace.xz);')
  }
  const surface = new T.Mesh(heightAt ? duneShape(heightAt) : groundShape(strips), material)
  surface.receiveShadow = true
  surface.castShadow = !!heightAt
  group.add(surface)

  const { paved } = theme()
  const water = paved ? new T.MeshStandardMaterial({ color: 0x1d3f45, roughness: .06, transparent: true, opacity: .84 })
    : new T.MeshStandardMaterial({ color: 0x9a6a3c, roughness: .62, transparent: true })
  water.onBeforeCompile = shader => {
    Object.assign(shader.uniforms, shared)
    shader.vertexShader = 'varying vec3 vPlace;\n' + shader.vertexShader
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvPlace = (modelMatrix * vec4(transformed, 1.)).xyz;')
    shader.fragmentShader = commonShader + 'varying vec3 vPlace;\n' + shader.fragmentShader
      .replace('#include <normal_fragment_maps>', paved ? /* glsl */`
        vec2 wave = texture2D(noiseMap, vPlace.xz * .16 + vec2(time * .02, time * .013)).rg
          + texture2D(noiseMap, vPlace.xz * .29 - vec2(time * .017, -time * .021)).gr - 1.;
        normal = normalize((viewMatrix * vec4(wave.x * .34, 1., wave.y * .34, 0.)).xyz);
        float foam = smoothstep(.17, .2, abs(wave.x + wave.y)) * smoothstep(.29, .22, abs(wave.x + wave.y));
        diffuseColor.rgb += foam * vec3(.05, .1, .1);` : /* glsl */`
        // Sable aspiré : des rides concentriques glissent vers le centre de la case.
        vec2 hole = (fract(vPlace.xz / ${cellScale.toFixed(2)} + .5) - .5) * 2.;
        float away = length(hole) + .12 * (texture2D(noiseMap, vPlace.xz * .3).r - .5);
        float turn = atan(hole.y, hole.x);
        float ring = sin(away * 26. + turn * 2. + time * 1.5 * restless);
        vec2 outward = hole / max(away, .06);
        normal = normalize((viewMatrix * vec4(outward.x * (cos(away * 26. + turn * 2. + time * 1.5 * restless) * .3 - .42 * (1. - away)), 1., outward.y * (cos(away * 26. + turn * 2. + time * 1.5 * restless) * .3 - .42 * (1. - away)), 0.)).xyz);
        diffuseColor.rgb *= (.5 + .5 * smoothstep(0., .8, away)) * (.93 + .07 * ring) * (.85 + .3 * texture2D(noiseMap, vPlace.xz * .9).g);
        diffuseColor.a = 1. - smoothstep(.72, 1.02, away);`)
  }
  const pool = new T.PlaneGeometry(cellScale, cellScale).rotateX(-Math.PI / 2)
  for (const { x, z, surface: kind } of tiles) {
    if (kind !== 'water') continue
    const sheet = new T.Mesh(pool, water)
    sheet.position.set(x * cellScale, groundLevel + .004, z * cellScale)
    sheet.receiveShadow = true
    group.add(sheet)
  }

  return {
    group,
    dispose() {
      map.dispose()
      bumps.dispose()
      kindMap.dispose()
      material.dispose()
      water.dispose()
    },
  }
}
