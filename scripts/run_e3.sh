#!/usr/bin/env bash
set -euo pipefail

cd /work

N="${1:-64}"
case "$N" in
    16|64|128) ;;
    *) echo "Uso: bash scripts/run_e3.sh [16|64|128]"; exit 1 ;;
esac

: "${GEM5_MESI:?Falta GEM5_MESI}"
: "${SE:?Falta SE}"
: "${M5INC:?Falta M5INC}"
: "${M5LIB:?Falta M5LIB}"

mkdir -p results/e3

echo "=== Compilando GEMM escalar ==="
aarch64-linux-gnu-gcc \
    -std=c11 -O3 -march=armv8-a \
    -fno-tree-vectorize -fno-tree-slp-vectorize \
    -static -I "$M5INC" \
    src/gemm_scalar.c "$M5LIB/libm5.a" -lm \
    -o /tmp/gemm_scalar

echo "=== Compilando GEMM SVE ==="
aarch64-linux-gnu-gcc \
    -std=c11 -O3 -march=armv8-a+sve \
    -static -I "$M5INC" \
    src/gemm_sve.c "$M5LIB/libm5.a" -lm \
    -o /tmp/gemm_sve

ejecutar() {
    local nombre="$1"
    local binario="$2"
    local unidades="$3"
    local carpeta="results/e3/${nombre}_cl128"

    if [[ -f "$carpeta/stats.txt" &&
          -f "$carpeta/run.log" ]] &&
       grep -Fq -- '-> OK' "$carpeta/run.log"; then
        echo "=== $nombre: prueba existente, se conserva ==="
        return
    fi

    if [[ -e "$carpeta/stats.txt" ||
          -e "$carpeta/run.log" ]]; then
        echo "ERROR: $nombre tiene resultados incompletos."
        echo "Revisar antes de repetir; no se sobrescriben."
        exit 1
    fi

    mkdir -p "$carpeta"
    echo "=== Ejecutando $nombre ==="

    "$GEM5_MESI" \
        -d "$carpeta" \
        "$SE" \
        --cpu-type=ArmTimingSimpleCPU \
        --caches \
        --cacheline_size=128 \
        --param "system.cpu[:].isa[:].sve_vl_se=$unidades" \
        -c "$binario" -o "$N" \
        2>&1 | tee "$carpeta/run.log"

    grep -Fq -- '-> OK' "$carpeta/run.log" || {
        echo "ERROR: $nombre no pasó la verificación"
        exit 1
    }

    grep -q "^sve_vl_se=$unidades$" "$carpeta/config.ini" || {
        echo "ERROR: longitud SVE no confirmada"
        exit 1
    }

    test -s "$carpeta/stats.txt" || {
        echo "ERROR: faltan estadísticas"
        exit 1
    }

    echo "=== $nombre: OK ==="
}

ejecutar "scalar_n${N}" /tmp/gemm_scalar 1

for VL in 128 256 512 1024; do
    UNIDADES=$((VL / 128))
    ejecutar "sve_n${N}_vl${VL}" /tmp/gemm_sve "$UNIDADES"
done

echo
echo "=== E3: pruebas para N=$N completadas ==="
