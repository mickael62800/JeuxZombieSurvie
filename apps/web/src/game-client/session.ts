import type { GameCommand, GameResult, GameState } from '../../../../packages/protocol/game'

export async function getGame(): Promise<GameState> {
  const response = await fetch('/api/game')
  if (!response.ok) throw new Error('API indisponible')
  return response.json()
}

export async function sendAction(command: GameCommand): Promise<GameResult> {
  const response = await fetch('/api/game/action', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(command),
  })
  return response.json()
}
