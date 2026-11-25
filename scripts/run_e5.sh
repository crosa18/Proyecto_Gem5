#!/usr/bin/env bash
# E5: coherencia con Ruby. MESI_Two_Level vs MOESI_CMP_directory, con y sin
# relleno (falso compartido) y GEMM paralelo, de 2 a 8 nucleos.
# Variables opcionales: ITER (iteraciones), N (tamano de GEMM), JOBS (corridas
# simultaneas), FORCE=1 (repetir corridas que ya terminaron bien).
set -u
cd "$(dirname "$0")/.."

: "${GEM5_MESI:?Ejecutar dentro del contenedor (gem5docker)}"
: "${GEM5_MOESI:?Ejecutar dentro del contenedor (gem5docker)}"

OUT=results/e5
NUCLEOS="2 4 8"
ITER=${ITER:-100000}
N=${N:-128}
JOBS=${JOBS:-4}
FORCE=${FORCE:-0}
CPU_FS=ArmTimingSimpleCPU
# gemm_omp deja hilos de libgomp vivos al terminar y TimingSimple aborta en
# exit_group, asi que el GEMM paralelo se corre con O3 (ancho 2, igual que E4)
CPU_GEMM=ArmO3CPU
ANCHO=2

PARAMS_O3=()
for p in fetchWidth decodeWidth renameWidth dispatchWidth issueWidth wbWidth commitWidth squashWidth; do
    PARAMS_O3+=(--param "system.cpu[:].$p=$ANCHO")
done
PARAMS_O3+=(--param "system.cpu[:].forwardComSize=16" --param "system.cpu[:].backComSize=16")

aarch64-linux-gnu-gcc -O2 -static -pthread -I"$M5INC" src/false_sharing.c \
    -o src/false_sharing -L"$M5LIB" -lm5 || exit 1
aarch64-linux-gnu-gcc -O2 -fno-tree-vectorize -fopenmp -static -I"$M5INC" \
    src/gemm_omp.c -o src/gemm_omp -L"$M5LIB" -lm5 -lm || exit 1

# Una corrida termina bien si existe stats.txt y el programa imprimio OK
terminada() {
    [ -f "$1/stats.txt" ] && grep -q -- "-> OK" "$1/salida.log" 2>/dev/null
}

# tarea <gem5> <carpeta> <nucleos> <binario> "<argumentos>" <cpu>
tarea() {
    local gem5=$1 carpeta=$2 p=$3 bin=$4 args=$5 cpu=$6
    local extra=()
    [ "$cpu" = ArmO3CPU ] && extra=("${PARAMS_O3[@]}")
    if [ "$FORCE" != 1 ] && terminada "$carpeta"; then
        echo "Ya existe $carpeta, se conserva"
        return
    fi
    rm -rf "$carpeta"
    mkdir -p "$carpeta"
    echo "Lanzando $carpeta"
    (
        inicio=$SECONDS
        "$gem5" -d "$carpeta" "$SE" -n "$p" --ruby --cpu-type="$cpu" "${extra[@]}" \
            -c "$bin" -o "$args" > "$carpeta/salida.log" 2>&1
        echo $((SECONDS - inicio)) > "$carpeta/tiempo.txt"
    ) &
    while [ "$(jobs -rp | wc -l)" -ge "$JOBS" ]; do
        wait -n
    done
}

mkdir -p "$OUT/fs" "$OUT/gemm"
for proto in mesi moesi; do
    if [ "$proto" = mesi ]; then gem5=$GEM5_MESI; else gem5=$GEM5_MOESI; fi
    for p in $NUCLEOS; do
        for modo in nopad pad; do
            tarea "$gem5" "$OUT/fs/${proto}_n${p}_${modo}" "$p" \
                src/false_sharing "$p $modo $ITER" $CPU_FS
        done
        tarea "$gem5" "$OUT/gemm/${proto}_n${p}" "$p" src/gemm_omp "$N $p" $CPU_GEMM
    done
done
wait

errores=0
for dir in "$OUT"/fs/*/ "$OUT"/gemm/*/; do
    corrida=$(basename "$dir")
    p=${corrida#*_n}; p=${p%%_*}
    proto=${corrida%%_*}
    if ! grep -q -- "-> OK" "$dir/salida.log"; then
        echo "  $corrida: ERROR en el resultado (revisar salida.log)"
        errores=$((errores + 1))
    elif ! grep -q "^Hilos: $p$" "$dir/salida.log"; then
        echo "  $corrida: ERROR, numero de hilos distinto de $p"
        errores=$((errores + 1))
    elif [ ! -f "$dir/stats.txt" ]; then
        echo "  $corrida: ERROR, falta stats.txt"
        errores=$((errores + 1))
    elif [ "$(basename "$(dirname "$dir")")" = gemm ] &&
         ! grep -q "^issueWidth=$ANCHO$" "$dir/config.ini"; then
        echo "  $corrida: ERROR, el ancho no quedo en $ANCHO"
        errores=$((errores + 1))
    else
        echo "  $corrida: OK ($p hilos)"
    fi
    # La advertencia de gem5 nombra el protocolo que se cargo
    patron=MESI_Two_Level
    [ "$proto" = moesi ] && patron=MOESI_CMP_directory
    grep -q "$patron" "$dir/salida.log" || echo "  $corrida: aviso, no aparece $patron en salida.log"
done

python3 scripts/parse_e5.py "$OUT" -o "$OUT/e5.csv"

echo "Corridas mas lentas (segundos):"
for f in "$OUT"/fs/*/tiempo.txt "$OUT"/gemm/*/tiempo.txt; do
    [ -f "$f" ] || continue
    d=${f%/tiempo.txt}
    echo "$(cat "$f") ${d#"$OUT"/}"
done | sort -rn | head -6
echo "Tiempo total: ${SECONDS} s"
[ "$errores" -eq 0 ] || exit 1
