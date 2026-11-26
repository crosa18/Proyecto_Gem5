# E1: línea base de un núcleo

## 1. Objetivo

Comparar la ejecución de GEMM escalar en tres modelos de CPU de un núcleo: TimingSimple (sin pipeline), Minor (en orden) y O3 (fuera de orden), para N = 64 y N = 128.

## 2. Metodología

- Benchmark `gemm_scalar.c`, compilado con `-O2 -fno-tree-vectorize` (sin vectorización automática).
- gem5 v26.0.0.0 en modo SE, con L1 y L2 (`--caches --l2cache`) y protocolo MESI_Two_Level.
- Estadísticas tomadas solo de la región de interés (ROI), entre `m5_reset_stats` y `m5_dump_stats`.
- Las 6 corridas dieron resultado correcto (`-> OK`).

## 3. Resultados

| CPU | N | Instrucciones | Ciclos | IPC | Fallos L1D |
|---|---:|---:|---:|---:|---:|
| TimingSimple | 64 | 1 872 460 | 5 326 284 | 0.352 | 1 |
| Minor | 64 | 1 872 460 | 2 717 379 | 0.689 | 1 |
| O3 | 64 | 1 860 172 | 2 359 314 | 0.788 | 4 |
| TimingSimple | 128 | 14 828 684 | 43 048 940 | 0.344 | 32 317 |
| Minor | 128 | 14 828 684 | 21 952 422 | 0.675 | 32 898 |
| O3 | 128 | 14 779 532 | 18 888 778 | 0.782 | 101 701 |

![IPC por modelo de CPU](../results/e1/e1_ipc.png)

**Speedup en ciclos respecto a TimingSimple:**

| CPU | N = 64 | N = 128 |
|---|---:|---:|
| Minor | 1.96× | 1.96× |
| O3 | 2.26× | 2.28× |

## 4. Análisis

**En orden vs. sin pipeline.** Minor casi duplica el IPC de TimingSimple (0.69 frente a 0.35) porque su pipeline superpone las etapas de varias instrucciones.

**Fuera de orden.** O3 solo es 15 % más rápido que Minor, a pesar de su ancho de 8 y su ROB de 192 entradas. La etapa de *rename* registra bloqueos por cola de cargas llena (LQ, 32 entradas) equivalentes al 86 % de los ciclos. El predictor de dependencias de memoria marca una carga de C por iteración (262 207 conflictos ≈ 64³) como dependiente del almacenamiento anterior, aunque no comparten dirección (0 cargas reenviadas desde almacenamientos). La explicación más coherente con estas estadísticas es que esa dependencia encadena las iteraciones del bucle interno y limita la ventaja de la ejecución fuera de orden.

**Tamaño de las matrices.** Con N = 64 las tres matrices ocupan 48 KB y caben en la L1D de 64 KB (casi sin fallos). Con N = 128 ocupan 192 KB y aparecen fallos de L1D, pero la L2 de 2 MB los atiende y el IPC casi no cambia.

**Instrucciones.** Escalan con N³: 14 828 684 / 1 872 460 = 7.92 ≈ 8. O3 cuenta 3N² instrucciones menos, probablemente instrucciones de alineación del bucle que no confirma; no afecta las conclusiones.

## 5. Conclusión

La ejecución fuera de orden mejora el IPC, pero en GEMM escalar su ventaja queda limitada por dependencias de memoria entre iteraciones y no por el ancho del núcleo. Este resultado motiva E2 y anticipa que un núcleo angosto es suficiente para este programa.

## 6. Reproducción

El experimento completo (corridas, CSV y gráfico) se regenera con: `gem5docker bash scripts/run_e1.sh`
