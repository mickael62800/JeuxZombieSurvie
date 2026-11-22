const survivorColors = [0x4cc8f2, 0xb09af8, 0xf0d66b]

export function survivorColor(player: number) {
  return survivorColors[player - 1] ?? survivorColors[0]
}

export function survivorAccent(player: number) {
  return { '--survivor-color': '#' + survivorColor(player).toString(16) }
}
