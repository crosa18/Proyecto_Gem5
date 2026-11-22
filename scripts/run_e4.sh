#!/usr/bin/env bash
# E4: multiprocesador (1, 2, 4 y 8 nucleos O3 de ancho 2, N = 64 y 128)
set -u
cd "$(dirname "$0")/.."

: "${GEM5_MESI:?Ejecutar dentro del contenedor (gem5docker)}"

OUT=results/e4
BIN=src/gemm_omp
NUCLEOS="1 2 4 8"
TAMANOS="64 128"
ANCHO=2

# Todas las etapas del pipeline O3 con el mismo ancho
PARAMS=()
for p in fetchWidth decodeWidth renameWidth dispatchWidth issueWidth wbWidth commitWidth squashWidth; do
    PARAMS+=(--param "system.cpu[:].$p=$ANCHO")
done


# Colas internas del simulador entre etapas (no son hardware); con ancho 2
# el valor por defecto (5) se desborda al terminar muchas instrucciones juntas
PARAMS+=(--param "system.cpu[:].forwardComSize=16" --param "system.cpu[:].backComSize=16")


# ---------- Compilacion ----------

aarch64-linux-gnu-gcc -O2 -fno-tree-vectorize -fopenmp -static \
    -I"$M5INC" src/gemm_omp.c -o "$BIN" -L"$M5LIB" -lm5 -lm || exit 1


# ---------- Corridas (las 8 en paralelo) ----------

mkdir -p "$OUT"
for n in $TAMANOS; do
    for p in $NUCLEOS; do
        nombre=n${n}_p${p}
        mkdir -p "$OUT/$nombre"
        echo "Lanzando $nombre"
        "$GEM5_MESI" -d "$OUT/$nombre" "$SE" -n $p \
            --cpu-type=ArmO3CPU --caches --l2cache "${PARAMS[@]}" \
            -c "$BIN" -o "$n $p" > "$OUT/$nombre/salida.log" 2>&1 &
    done
done
wait


# ---------- Verificacion ----------

errores=0
for dir in "$OUT"/n*_p*/; do
    corrida=$(basename "$dir")
    p=${corrida#*_p}
    if ! grep -q -- "-> OK" "$dir/salida.log"; then
        echo "  $corrida: ERROR en el resultado (revisar salida.log)"
        errores=$((errores + 1))
    elif ! grep -q "^Hilos: $p$" "$dir/salida.log"; then
        echo "  $corrida: ERROR, numero de hilos distinto de $p"
        errores=$((errores + 1))
    elif ! grep -q "^issueWidth=$ANCHO$" "$dir/config.ini"; then
        echo "  $corrida: ERROR, el ancho no quedo en $ANCHO"
        errores=$((errores + 1))
    else
        echo "  $corrida: OK ($p hilos, ancho $ANCHO)"
    fi
done


# ---------- CSV ----------

python3 scripts/parse_stats.py "$OUT" -o "$OUT/e4.csv"
python3 scripts/plot_e4.py
echo "Tiempo total: ${SECONDS} s"
[ "$errores" -eq 0 ] || exit 1
