# E3 — Análisis de rendimiento de ARM SVE en gem5

## 1. Objetivo

Evaluar la aceleración de la multiplicación de matrices densas
(GEMM) mediante extensiones vectoriales ARM SVE, comparando
una implementación escalar con longitudes vectoriales
de 128, 256, 512 y 1024 bits.

Se evaluaron matrices cuadradas de N = 64 y N = 128.

## 2. Metodología

Se utilizó gem5 v26.0.0.0 en modo SE con el modelo de CPU
ArmTimingSimpleCPU.

La implementación vectorial utiliza intrínsecas ARM SVE.
La presencia de instrucciones vectoriales se verificó
mediante desensamblado, identificando instrucciones como
`cntw`, `whilelo`, `ld1w`, `fmla` y `st1w`.

Los programas fueron compilados para AArch64.

Las estadísticas corresponden a la región de interés (ROI)
del cálculo GEMM, delimitada mediante `m5_reset_stats()`
y `m5_dump_stats()`.

Se utilizaron líneas de caché de 128 bytes en todas las
simulaciones finales debido a un fallo observado al ejecutar
SVE de 1024 bits con líneas de 64 bytes.

La configuración fue uniforme para las comparaciones
entre la implementación escalar y SVE.

## 3. Resultados

El speedup se calculó como:

Speedup = ciclos escalares / ciclos SVE

| N | VL (bits) | Ciclos escalar | Ciclos SVE | Instrucciones SVE | Speedup |
|---|---:|---:|---:|---:|---:|
| 64 | 128 | 4029726 | 1517436 | 557837 | 2.656x |
| 64 | 256 | 4029726 | 796540 | 295693 | 5.059x |
| 64 | 512 | 4029726 | 436092 | 164621 | 9.241x |
| 64 | 1024 | 4029726 | 272252 | 99085 | 14.802x |
| 128 | 128 | 33869752 | 13883456 | 4326925 | 2.440x |
| 128 | 256 | 33869752 | 8061628 | 2229773 | 4.201x |
| 128 | 512 | 33869752 | 5186292 | 1181197 | 6.531x |
| 128 | 1024 | 33869752 | 3879220 | 656909 | 8.731x |

Las diez simulaciones finales terminaron con verificación
matemática correcta.

### Gráfico de aceleración

![Speedup frente a longitud vectorial](../results/e3/e3_speedup_cl128.svg)

## 4. Análisis del comportamiento

El aumento de la longitud vectorial reduce el número
de instrucciones ejecutadas y la cantidad de ciclos
necesarios para completar GEMM.

Sin embargo, la aceleración no crece proporcionalmente
con la longitud vectorial.

Al aumentar VL de 128 a 1024 bits, el ancho vectorial
aumenta ocho veces.

Durante ese mismo cambio, los ciclos SVE disminuyen
aproximadamente 5.57 veces para N = 64 y 3.58 veces
para N = 128.

Esto indica que existen componentes del tiempo de
ejecución que no se reducen en la misma proporción
que el ancho vectorial.

Entre las posibles limitaciones están:

- Las instrucciones escalares y el control de los bucles.
- Las cargas y los almacenamientos de memoria.
- Las dependencias entre operaciones.
- Las latencias y características del modelo de CPU.
- Otros costos de ejecución no acelerados por SVE.

Para N = 128, el speedup pasa de 6.531x a 8.731x
cuando VL aumenta de 512 a 1024 bits.

Aunque el ancho vectorial se duplica, la ganancia
adicional es considerablemente menor.

Esto evidencia rendimientos marginales decrecientes
en las condiciones evaluadas.

Los datos disponibles no permiten identificar
definitivamente un único cuello de botella.
Para ello serían necesarias estadísticas adicionales.

## 5. Conclusiones

La implementación ARM SVE mejoró significativamente
el rendimiento de GEMM respecto a la versión escalar.

La mayor aceleración fue de 14.802x para N = 64
y 8.731x para N = 128, utilizando VL de 1024 bits.

La ganancia no es proporcional al incremento de VL,
lo que demuestra la importancia de considerar las
limitaciones de ejecución además del ancho vectorial.

Los resultados corresponden a las configuraciones
simuladas en gem5 y no deben interpretarse como
predicciones directas del rendimiento de hardware físico.

## 6. Evidencias y reproducción

Código:
- `src/gemm_sve.c`

Scripts:
- `scripts/run_e3.sh`
- `scripts/analizar_e3.py`

Resultados:
- `results/e3/e3_cl128.csv`
- `results/e3/e3_speedup_cl128.svg`

Las diez carpetas finales con sufijo `_cl128`
contienen los archivos `stats.txt`, `config.ini`
y `run.log` utilizados para validar los resultados.

Comandos de reproducción dentro del entorno Docker:

- `bash scripts/run_e3.sh 64`
- `bash scripts/run_e3.sh 128`
- `python3 scripts/analizar_e3.py`
