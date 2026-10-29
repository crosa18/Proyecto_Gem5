#!/usr/bin/env bash
# Abre el contenedor del proyecto con el usuario actual (evita archivos de root).
# Uso:  scripts/gem5docker.sh              -> terminal dentro del contenedor
#       scripts/gem5docker.sh <comando>    -> ejecuta el comando y sale

IMAGE="${GEM5_IMAGE:-crosa21/gem5-arqui:v26}"

# Raiz del repositorio, sin importar desde que carpeta se llame
REPO="$(cd "$(dirname "$0")/.." && pwd)"

# -it solo si hay terminal (permite usarlo dentro de otros scripts)
TTY=""
[ -t 0 ] && TTY="-it"

exec docker run $TTY --rm \
  -v "$REPO":/work -w /work \
  --user "$(id -u):$(id -g)" \
  -e HOME=/tmp \
  "$IMAGE" "$@"
