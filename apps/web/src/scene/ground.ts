import * as T from 'three'
import { district } from '../board/arcades'
import type { BoardTile } from '../board/types'
import { painted, paintGround, type Footprint, type Strip } from './scenery/groundPaint'
import { commonShader, type SharedUniforms } from './scenery/materials'
import type { Noise } from './scenery/noise'

/** Les anneaux de jeu sont posés entre ces deux hauteurs et la tête des pions. */
export const groundLevel = .065
export const kerbLevel = .108

const { cellScale } = district

/** Boîtes de clic, invisibles : le lancer de rayon les teste, le rendu les ignore. */
export function createTileTargets(board: T.Group, tiles: BoardTile[]) {
  const shape = new T.BoxGeometry(1, .13, 1)
  const targets = new Map<T.Object3D, BoardTile>()
  for (const tile of tiles) {
    const target = new T.Mesh(shape)
    target.position.set(tile.x, 0, tile.z)
    target.scale.set(tile.span - .03, 1, tile.span - .03)
    target.visible = false
    board.add(target)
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

/** Sol peint d’un seul tenant, trottoirs en relief et eau des chaussées effondrées. */
export function createGround(tiles: BoardTile[], noise: Noise, shared: SharedUniforms, footprints: Footprint[], scorches: { x: number; z: number; size: number }[]) {
  const group = new T.Group()
  const { color, relief, strips } = paintGround(tiles, noise, footprints, scorches)
  const map = new T.CanvasTexture(color)
  map.colorSpace = T.SRGBColorSpace
  const bumps = new T.CanvasTexture(relief)
  for (const texture of [map, bumps]) {
    texture.anisotropy = 8
    texture.flipY = false
  }
  const origin = new T.Vector2(painted.x, painted.z).multiplyScalar(cellScale)
  const extent = new T.Vector2(painted.width, painted.depth).multiplyScalar(cellScale)

  const material = new T.MeshStandardMaterial()
  material.onBeforeCompile = shader => {
    Object.assign(shader.uniforms, shared, {
      paintMap: { value: map }, reliefMap: { value: bumps }, origin: { value: origin }, extent: { value: extent },
    })
    shader.vertexShader = 'varying vec3 vPlace;\n' + shader.vertexShader
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvPlace = (modelMatrix * vec4(transformed, 1.)).xyz;')
    shader.fragmentShader = commonShader + /* glsl */`
      varying vec3 vPlace;
      uniform sampler2D paintMap;
      uniform sampler2D reliefMap;
      uniform vec2 origin;
      uniform vec2 extent;
    ` + shader.fragmentShader
      .replace('#include <map_fragment>', /* glsl */`
        vec2 spot = (vPlace.xz - origin) / extent;
        vec4 bumpy = texture2D(reliefMap, spot);
        diffuseColor.rgb = texture2D(paintMap, spot).rgb;
        diffuseColor.rgb *= .84 + .32 * texture2D(noiseMap, vPlace.xz * .73).g;`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(bumpy.g, .03, 1.);')
      .replace('#include <normal_fragment_maps>', /* glsl */`
        vec2 texel = 1.4 / vec2(2048., 1536.);
        vec2 slope = vec2(
          texture2D(reliefMap, spot + vec2(texel.x, 0.)).r - texture2D(reliefMap, spot - vec2(texel.x, 0.)).r,
          texture2D(reliefMap, spot + vec2(0., texel.y)).r - texture2D(reliefMap, spot - vec2(0., texel.y)).r);
        float wet = 1. - smoothstep(.04, .3, bumpy.g);
        vec2 ripple = (texture2D(noiseMap, vPlace.xz * .35 + time * .012).rg - .5) * .05 * wet;
        vec3 painted = normalize(vec3(-slope.x * 1.15 + ripple.x, 1., -slope.y * 1.15 + ripple.y));
        if (dot(normal, (viewMatrix * vec4(0., 1., 0., 0.)).xyz) > .9) normal = normalize((viewMatrix * vec4(painted, 0.)).xyz);`)
      .replace('#include <emissivemap_fragment>', /* glsl */`
        // Les flaques renvoient le ciel : bandes chaudes à l’ouest, bleu froid ailleurs.
        float shine = pow(1. - smoothstep(.02, .66, bumpy.g), 2.5);
        float cloud = texture2D(noiseMap, vPlace.xz * vec2(.05, .11) + vec2(time * .004, 0.)).r;
        vec3 mirrored = mix(vec3(.022, .055, .075), vec3(.3, .165, .08), smoothstep(.36, .74, cloud));
        diffuseColor.rgb *= 1. - .55 * shine;
        totalEmissiveRadiance += shine * mirrored * (.7 + .6 * texture2D(noiseMap, vPlace.xz * .6 + time * .02).g);`)
      .replace('#include <fog_fragment>', '#include <fog_fragment>\ngl_FragColor.rgb = fadeOutskirts(gl_FragColor.rgb, vPlace.xz);')
  }
  const surface = new T.Mesh(groundShape(strips), material)
  surface.receiveShadow = true
  group.add(surface)

  const water = new T.MeshStandardMaterial({ color: 0x1d3f45, roughness: .06, transparent: true, opacity: .84 })
  water.onBeforeCompile = shader => {
    Object.assign(shader.uniforms, shared)
    shader.vertexShader = 'varying vec3 vPlace;\n' + shader.vertexShader
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvPlace = (modelMatrix * vec4(transformed, 1.)).xyz;')
    shader.fragmentShader = commonShader + 'varying vec3 vPlace;\n' + shader.fragmentShader
      .replace('#include <normal_fragment_maps>', /* glsl */`
        vec2 wave = texture2D(noiseMap, vPlace.xz * .16 + vec2(time * .02, time * .013)).rg
          + texture2D(noiseMap, vPlace.xz * .29 - vec2(time * .017, -time * .021)).gr - 1.;
        normal = normalize((viewMatrix * vec4(wave.x * .34, 1., wave.y * .34, 0.)).xyz);
        float foam = smoothstep(.17, .2, abs(wave.x + wave.y)) * smoothstep(.29, .22, abs(wave.x + wave.y));
        diffuseColor.rgb += foam * vec3(.05, .1, .1);`)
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
      material.dispose()
      water.dispose()
    },
  }
}
