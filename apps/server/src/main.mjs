import { randomInt } from 'node:crypto'
import { buildDoors, buildHedges, buildTiles, portalDefinitions, teamSpawn, barricades } from '../../web/src/board/arcades.ts'
import { readFile } from 'node:fs/promises'
import { LuaFactory } from 'wasmoon'
import { createNeighbors, createSightGeometry } from './adapters/primary/transport/board.mjs'
import { createGameServer } from './adapters/primary/transport/http.mjs'

const lua = await new LuaFactory().createEngine({ enableProxy: false })
const readLua = path => readFile(new URL(path, import.meta.url), 'utf8')
const [rules, application, cards, combat, portals, mission, progression, perception, classes, robots, specials] = await Promise.all([
  readLua('./core/domain/turns.lua'),
  readLua('./core/application/usecases/game.lua'),
  readLua('./core/domain/cards.lua'),
  readLua('./core/domain/combat.lua'),
  readLua('./core/domain/portals.lua'),
  readLua('./core/domain/mission.lua'),
  readLua('./core/domain/progression.lua'),
  readLua('./core/domain/perception.lua'),
  readLua('./core/domain/classes.lua'),
  readLua('./core/domain/robots.lua'),
  readLua('./core/domain/specials.lua'),
])
const neighbors = createNeighbors()
const tiles = buildTiles()
const edges = {}
const water = Object.fromEntries(tiles.filter(tile => tile.surface === 'water').map(tile => [tile.cell.id, true]))
const passages = [
  ...barricades.map(edge => ({ ...edge, kind: 'barricade' })),
  ...buildHedges(tiles).map(edge => ({ ...edge, cost: 2, kind: 'hedge' })),
]
for (const { from, to, cost, kind } of passages) {
  if (!neighbors[from]?.includes(to)) throw new Error('Obstacle hors passage : ' + from + ' / ' + to)
  const fromEdges = edges[from] ??= {}
  const toEdges = edges[to] ??= {}
  fromEdges[to] = toEdges[from] = { kind, cost }
}
lua.global.set('board_neighbors', neighbors)
lua.global.set('board_doors', Object.fromEntries(buildDoors().map(door => [door.id, door])))
lua.global.set('board_terrain', { edges, water })
lua.global.set('board_geometry', { ...createSightGeometry(), edges })
lua.global.set('board_interiors', Object.fromEntries(
  tiles.filter(tile => tile.surface === 'interior').map(tile => [tile.cell.id, true]),
))
lua.global.set('board_portals', portalDefinitions)
lua.global.set('team_spawn', teamSpawn)
lua.global.set('game_random', maximum => randomInt(1, maximum + 1))
const loadModule = source => 'function(...)\n' + source + '\nend'
await lua.doString(
  'local cards = (' + loadModule(cards) + ')()\n'
  + 'local portals = (' + loadModule(portals) + ')()\n'
  + 'local mission = (' + loadModule(mission) + ')()\n'
  + 'local progression = (' + loadModule(progression) + ')()\n'
  + 'local perception = (' + loadModule(perception) + ')()\n'
  + 'local combat = (' + loadModule(combat) + ')(cards)\n'
  + 'local robots = (' + loadModule(robots) + ')(perception, combat)\n'
  + 'local specials = (' + loadModule(specials) + ')(perception, robots, progression)\n'
  + 'local classes = (' + loadModule(classes) + ')()\n'
  + 'local rules = (' + loadModule(rules) + ')(cards, combat, portals, mission, progression, perception, classes, robots, specials)\n'
  + 'local setup = ' + loadModule(application) + '\nlocal board = { neighbors = board_neighbors, doors = board_doors, interiors = board_interiors, terrain = board_terrain, geometry = board_geometry }\nsetup(rules, board, board_portals, team_spawn, game_random)',
)
const play = lua.global.get('play_action')
const advance = lua.global.get('advance_enemies')
const timers = new Set()

function scheduleEnemyAction(id, due) {
  const timer = setTimeout(() => {
    timers.delete(timer)
    const nextDue = advance(id, Date.now())
    if (nextDue) scheduleEnemyAction(id, nextDue)
  }, Math.max(1, due - Date.now()))
  timers.add(timer)
}

const server = createGameServer({
  newGame: lua.global.get('new_game'),
  gameState: lua.global.get('game_state'),
  playAction(id, revision, player, command, destination) {
    const result = play(id, revision, player, command, destination, Date.now())
    if (!result.error && result.state.enemyDueAt) scheduleEnemyAction(id, result.state.enemyDueAt)
    return result
  },
})
const port = Number(process.env.ZONE04_PORT) || 5174
server.listen(port, '127.0.0.1', () => console.log('API de jeu sur http://127.0.0.1:' + port))
server.on('close', () => {
  timers.forEach(timer => clearTimeout(timer))
  lua.global.close()
})














