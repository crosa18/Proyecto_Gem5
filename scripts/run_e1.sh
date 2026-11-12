#!/usr/bin/env bash
# E1: linea base de un nucleo (TimingSimple, Minor y O3 con N = 64 y 128)
set -u
cd "$(dirname "$0")/.."

: "${GEM5_MESI:?Ejecutar dentro del contenedor (gem5docker)}"

OUT=results/e1
BIN=src/gemm_scalar
CPUS="ArmTimingSimpleCPU ArmMinorCPU ArmO3CPU"
TAMANOS="64 128"


# ---------- Compilacion ----------

aarch64-linux-gnu-gcc -O2 -fno-tree-vectorize -static \
    -I"$M5INC" src/gemm_scalar.c -o "$BIN" -L"$M5LIB" -lm5 -lm || exit 1


# ---------- Corridas (las 6 en paralelo) ----------

mkdir -p "$OUT"
for cpu in $CPUS; do
    for n in $TAMANOS; do
        # ArmTimingSimpleCPU -> timingsimple_n64
        nombre=$(echo "$cpu" | sed 's/^Arm//; s/CPU$//' | tr 'A-Z' 'a-z')_n$n
        mkdir -p "$OUT/$nombre"
        echo "Lanzando $nombre"
        "$GEM5_MESI" -d "$OUT/$nombre" "$SE" \
            --cpu-type=$cpu --caches --l2cache \
            -c "$BIN" -o $n > "$OUT/$nombre/salida.log" 2>&1 &
    done
done
wait


# ---------- Verificacion del resultado de GEMM ----------

errores=0
for log in "$OUT"/*/salida.log; do
    corrida=$(basename "$(dirname "$log")")
    if grep -q -- "-> OK" "$log"; then
        echo "  $corrida: OK"
    else
        echo "  $corrida: ERROR (revisar $log)"
        errores=$((errores + 1))
    fi
done


# ---------- CSV ----------

python3 scripts/parse_stats.py "$OUT" -o "$OUT/e1.csv"
python3 scripts/plot_e1.py
echo "Tiempo total: ${SECONDS} s"
[ "$errores" -eq 0 ] || exit 1
