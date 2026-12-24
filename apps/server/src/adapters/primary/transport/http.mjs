import { createServer } from 'node:http'
import { randomUUID } from 'node:crypto'

const destinations = new Map([
  ['resolve-loot', /^(keep|leave|[1-6])$/],
  ['give-item', /^[1-6]:[1-3]$/],
  ['craft', /^(fire_vial|decoy)$/], ['throw-item', /^[1-6]:[A-Z](?:[1-9]|1[0-8])$/],
  ['choose-mission', /^[a-z]{1,20}$/], ['interact', null], ['start-game', null], ['new-game', null], ['choose-skill', /^[1-8]$/], ['use-skill', /^[1-4]$/],
  ['move', /^[A-Z](?:[1-9]|1[0-8])$/], ['confirm-move', /^[A-Z](?:[1-9]|1[0-8])$/], ['cross-barricade', /^[A-Z](?:[1-9]|1[0-8])$/], ['open-door', /^[A-Z](?:[1-9]|1[0-8])$/],
  ['mount-left', /^[1-6]$/], ['mount-right', /^[1-6]$/], ['unmount-left', null], ['unmount-right', null],
  ['equip-left', /^[1-6]$/], ['equip-right', /^[1-6]$/], ['discard', /^[1-6]$/],
  ['attack', /^(left|right|skill):[A-Z](?:[1-9]|1[0-8])(:(legs|weapon|sensor))?$/], ['search', null], ['end-turn', null],
  ['mark', /^[A-Z](?:[1-9]|1[0-8])$/], ['shove', /^[A-Z](?:[1-9]|1[0-8])$/], ['close-door', /^[A-Z](?:[1-9]|1[0-8])$/],
  ['revive', /^[1-3]$/], ['adrenaline', /^[1-3]$/], ['fury', null], ['taunt', null],
  ['unequip-left', null], ['unequip-right', null],
])

function normalizeState(state) {
  if (!Array.isArray(state.options.moves)) state.options.moves = []
  if (!Array.isArray(state.noises)) state.noises = []
  if (!Array.isArray(state.fires)) state.fires = []
  if (!Array.isArray(state.enemies)) state.enemies = []
  for (const player of state.players) {
    if (!Array.isArray(player.bag)) player.bag = []
    if (Array.isArray(player.buffs)) player.buffs = {}
    if (Array.isArray(player.usedSpecials)) player.usedSpecials = {}
  }
  for (const key of ['signals', 'blasts']) if (!Array.isArray(state[key])) state[key] = []
  for (const key of ['specials', 'relays']) if (!Array.isArray(state.options[key])) state.options[key] = []
  for (const special of state.options.specials) if (special.targets && !Array.isArray(special.targets)) special.targets = []
  for (const blast of state.blasts) if (!Array.isArray(blast.victims)) blast.victims = []
  if (!Array.isArray(state.options.targets)) state.options.targets = []
  if (!Array.isArray(state.options.throwTargets)) state.options.throwTargets = []
  return state
}

function send(response, status, payload) {
  response.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' })
  response.end(JSON.stringify(payload))
}

async function readCommand(request) {
  let body = ''
  for await (const chunk of request) {
    body += chunk
    if (body.length > 4096) return null
  }
  try { return JSON.parse(body) } catch { return null }
}

export function createGameServer({ newGame, gameState, playAction }) {
  return createServer(async (request, response) => {
    try {
      const cookie = request.headers.cookie?.match(/(?:^|;\s*)zone04=([a-f0-9-]{36})(?:;|$)/)?.[1]
      if (request.method === 'GET' && request.url === '/api/game') {
        const state = cookie && gameState(cookie)
        if (state) return send(response, 200, normalizeState(state))
        const id = randomUUID()
        response.setHeader('Set-Cookie', 'zone04=' + id + '; Path=/api; HttpOnly; SameSite=Strict')
        return send(response, 200, normalizeState(newGame(id)))
      }

      if (request.method === 'POST' && request.url === '/api/game/action') {
        if (!cookie) return send(response, 401, { error: 'unknown_game' })
        if (request.headers['content-type']?.split(';')[0] !== 'application/json') {
          return send(response, 415, { error: 'invalid_command' })
        }
        const command = await readCommand(request)
        const destinationPattern = destinations.get(command?.type)
        if (!command || !Number.isSafeInteger(command.revision) || ![1, 2, 3].includes(command.player)
          || destinationPattern === undefined
          || (destinationPattern && (typeof command.destination !== 'string' || !destinationPattern.test(command.destination)))) {
          return send(response, 400, { error: 'invalid_command' })
        }
        const result = playAction(cookie, command.revision, command.player, command.type, command.destination ?? '')
        const status = result.error === 'unknown_game' ? 401 : result.error ? 409 : 200
        if (result.state) normalizeState(result.state)
        return send(response, status, result)
      }
      send(response, 404, { error: 'not_found' })
    } catch (cause) {
      console.error(cause)
      if (!response.headersSent) send(response, 500, { error: 'internal_error' })
    }
  })
}











