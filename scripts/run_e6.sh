#!/usr/bin/env bash
# E6: configuraciones con costo <= 32 (nucleos x ancho x VL), GEMM N = 128
set -u
cd "$(dirname "$0")/.."

: "${GEM5_MESI:?Ejecutar dentro del contenedor (gem5docker)}"

OUT=results/e6
BIN=/tmp/gemm_omp_sve_e6
N=128

# nucleos:ancho:VL(bits)   costo = nucleos * (ancho/2 + VL/128)
CONFIGS="
8:2:128
8:2:256
4:2:512
2:2:1024
8:4:128
4:4:512
2:8:1024
4:2:256
2:2:512
8:4:256
4:8:512
"


# ---------- Compilacion ----------

aarch64-linux-gnu-gcc -O3 -march=armv8-a+sve -fopenmp -static \
    -I"$M5INC" src/gemm_omp_sve.c -o "$BIN" -L"$M5LIB" -lm5 -lm || exit 1


# ---------- Corridas (en paralelo) ----------

mkdir -p "$OUT"
for c in $CONFIGS; do
    IFS=: read -r p w vl <<< "$c"
    nombre=p${p}_w${w}_vl${vl}
    mkdir -p "$OUT/$nombre"

    PARAMS=()
    for e in fetchWidth decodeWidth renameWidth dispatchWidth issueWidth wbWidth commitWidth squashWidth; do
        PARAMS+=(--param "system.cpu[:].$e=$w")
    done
    # Colas internas del simulador (evitan el panic del TimeBuffer con anchos pequenos)
    PARAMS+=(--param "system.cpu[:].forwardComSize=16" --param "system.cpu[:].backComSize=16")
    PARAMS+=(--param "system.cpu[:].isa[:].sve_vl_se=$((vl / 128))")

    echo "Lanzando $nombre"
    "$GEM5_MESI" -d "$OUT/$nombre" "$SE" -n "$p" \
        --cpu-type=ArmO3CPU --caches --l2cache "${PARAMS[@]}" \
        -c "$BIN" -o "$N $p" > "$OUT/$nombre/salida.log" 2>&1 &
done
wait


# ---------- Verificacion ----------

errores=0
for c in $CONFIGS; do
    IFS=: read -r p w vl <<< "$c"
    nombre=p${p}_w${w}_vl${vl}
    dir=$OUT/$nombre
    if ! grep -q -- "-> OK" "$dir/salida.log"; then
        echo "  $nombre: ERROR en el resultado (revisar salida.log)"
        errores=$((errores + 1))
    elif ! grep -q "^Hilos: $p  VL: $vl bits$" "$dir/salida.log"; then
        echo "  $nombre: ERROR, hilos o VL distintos de lo configurado"
        errores=$((errores + 1))
    elif ! grep -q "^issueWidth=$w$" "$dir/config.ini"; then
        echo "  $nombre: ERROR, el ancho no quedo en $w"
        errores=$((errores + 1))
    else
        echo "  $nombre: OK"
    fi
done


# ---------- CSV ----------

python3 scripts/parse_stats.py "$OUT" -o "$OUT/e6.csv"
python3 scripts/plot_e6.py
echo "Tiempo total: ${SECONDS} s"
[ "$errores" -eq 0 ] || exit 1
