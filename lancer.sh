#!/usr/bin/env bash
# Lance le serveur de jeu, attend qu’il réponde, puis lance le client. Ctrl+C arrête les deux.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

api=5174
web=5173

# Vrai si un programme écoute déjà sur ce port. Essayer de l’ouvrir est immédiat ; s’y connecter prend deux secondes sous Windows.
occupe() {
  node -e '
    const { createServer } = require("node:net")
    const essai = hosts => {
      if (!hosts.length) process.exit(1)
      const porte = createServer()
      porte.once("error", ({ code }) => code === "EADDRINUSE" ? process.exit(0) : essai(hosts.slice(1)))
      porte.listen({ port: +process.argv[1], host: hosts[0], exclusive: true }, () => porte.close(() => essai(hosts.slice(1))))
    }
    essai(["127.0.0.1", "::1"])
  ' "$1"
}

command -v node >/dev/null || { echo "Node.js est introuvable : installe-le depuis https://nodejs.org"; exit 1; }
for port in $api $web; do
  if occupe $port; then
    echo "Le port $port est déjà pris : le jeu tourne sans doute déjà (http://localhost:$web)."
    exit 1
  fi
done
for dossier in apps/server apps/web; do
  [ -d "$dossier/node_modules" ] || { echo "Installation de $dossier…"; npm --prefix "$dossier" ci; }
done

serveur=
client=
arreter() {
  trap - EXIT INT TERM
  kill $client $serveur 2>/dev/null || true
  sleep .3
  # Sous Windows, Node ignore l’arrêt demandé par Git Bash : on l’impose. Les parties ne vivent qu’en mémoire.
  kill -KILL $client $serveur 2>/dev/null || true
  wait 2>/dev/null || true
  echo "Serveur et client arrêtés."
}
trap arreter EXIT
trap 'exit 0' INT TERM

echo "Serveur de jeu…"
node apps/server/src/main.mjs &
serveur=$!
until occupe $api; do
  kill -0 $serveur 2>/dev/null || { echo "Le serveur de jeu n’a pas démarré."; exit 1; }
  sleep .2
done

echo "Client… (Ctrl+C pour tout arrêter)"
(cd apps/web && exec node node_modules/vite/bin/vite.js --port $web --strictPort --open) &
client=$!

# Si l’un des deux tombe, l’autre s’arrête aussi.
wait -n $serveur $client
