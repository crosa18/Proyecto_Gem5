#!/usr/bin/env bash
# E2: barrido de ancho superescalar y tamano del ROB (O3, 1 nucleo, escalar)
set -u
cd "$(dirname "$0")/.."

: "${GEM5_MESI:?Ejecutar dentro del contenedor (gem5docker)}"
: "${SE:?Falta SE}"
: "${M5INC:?Falta M5INC}"
: "${M5LIB:?Falta M5LIB}"

OUT="${OUT:-results/e2}"
LQ="${LQ:-}"
BIN=/tmp/gemm_scalar_e2
ANCHOS="${ANCHOS:-1 2 4 8}"
ROBS="${ROBS:-32 64 192}"
TAMANOS="${TAMANOS:-64 128}"
MAXJOBS="${MAXJOBS:-4}"

aarch64-linux-gnu-gcc -O2 -fno-tree-vectorize -static \
    -I"$M5INC" src/gemm_scalar.c -o "$BIN" -L"$M5LIB" -lm5 -lm || exit 1

lanzar() {
    local w=$1 r=$2 n=$3
    local dir="$OUT/w${w}_rob${r}_n${n}"
    if [[ -s "$dir/stats.txt" ]] && grep -q -- "-> OK" "$dir/salida.log" 2>/dev/null; then
        echo "  w${w}_rob${r}_n${n}: ya existe, se conserva"
        return
    fi
    rm -rf "$dir"; mkdir -p "$dir"
    local extra=()
    [[ -n "$LQ" ]] && extra+=(--param "system.cpu[:].LQEntries=$LQ" --param "system.cpu[:].SQEntries=$LQ")
    echo "Lanzando w${w}_rob${r}_n${n}"
    "$GEM5_MESI" -d "$dir" "$SE" \
        --cpu-type=ArmO3CPU --caches --l2cache \
        --param "system.cpu[:].fetchWidth=$w" \
        --param "system.cpu[:].decodeWidth=$w" \
        --param "system.cpu[:].renameWidth=$w" \
        --param "system.cpu[:].issueWidth=$w" \
        --param "system.cpu[:].commitWidth=$w" \
	--param "system.cpu[:].dispatchWidth=$w" \
        --param "system.cpu[:].numROBEntries=$r" \
        "${extra[@]}" \
        -c "$BIN" -o "$n" > "$dir/salida.log" 2>&1
}

mkdir -p "$OUT"
for n in $TAMANOS; do
  for w in $ANCHOS; do
    for r in $ROBS; do
      while (( $(jobs -rp | wc -l) >= MAXJOBS )); do wait -n; done
      lanzar "$w" "$r" "$n" &
    done
  done
done
wait

errores=0
for n in $TAMANOS; do
  for w in $ANCHOS; do
    for r in $ROBS; do
      dir="$OUT/w${w}_rob${r}_n${n}"
      if ! grep -q -- "-> OK" "$dir/salida.log" 2>/dev/null; then
          echo "  w${w}_rob${r}_n${n}: ERROR GEMM (revisar $dir/salida.log)"
          errores=$((errores+1)); continue
      fi
      if ! grep -q "^issueWidth=$w$" "$dir/config.ini" || ! grep -q "^numROBEntries=$r$" "$dir/config.ini"; then
          echo "  w${w}_rob${r}_n${n}: ERROR parametros no aplicados"
          errores=$((errores+1)); continue
      fi
      echo "  w${w}_rob${r}_n${n}: OK"
    done
  done
done
echo "Tiempo total: ${SECONDS} s"
[ "$errores" -eq 0 ] || exit 1
