# E4: multiprocesador

## 1. Objetivo

Medir el escalado de GEMM paralelo con 1, 2, 4 y 8 núcleos O3 de ancho 2, calcular speedup y eficiencia, y estimar la fracción serial con la ley de Amdahl.

## 2. Metodología

- Benchmark `gemm_omp.c`: el bucle de filas se reparte con OpenMP (`parallel for`, reparto estático); cada hilo escribe filas distintas de C, sin carreras de datos.
- Número de hilos igual al número de núcleos simulados (verificado en cada corrida).
- Los hilos se crean antes de la ROI para no medir su creación.
- Núcleos O3 con ancho 2 en todas las etapas, L1 privadas y L2 compartida de 2 MB (misma configuración de caché que E1), protocolo MESI_Two_Level.
- Con ancho 2, gem5 v26 abortaba por desbordamiento de su estructura interna `TimeBuffer`. Se aumentaron `forwardComSize` y `backComSize` a 16; son parámetros del simulador y no modifican la microarquitectura modelada.
- Speedup S(p) = T(1) / T(p), con el tiempo simulado de la ROI. Eficiencia E(p) = S(p) / p.
- Fracción serial despejada de la ley de Amdahl (métrica de Karp-Flatt): f = (1/S − 1/p) / (1 − 1/p).

## 3. Resultados

| N | Núcleos | Tiempo (ticks) | Speedup | Eficiencia | f |
|---:|---:|---:|---:|---:|---:|
| 64 | 1 | 1 181 295 000 | 1.000 | 100.0 % | – |
| 64 | 2 | 592 364 000 | 1.994 | 99.7 % | 0.29 % |
| 64 | 4 | 297 942 500 | 3.965 | 99.1 % | 0.30 % |
| 64 | 8 | 150 268 000 | 7.861 | 98.3 % | 0.25 % |
| 128 | 1 | 9 452 948 500 | 1.000 | 100.0 % | – |
| 128 | 2 | 4 727 912 500 | 1.999 | 100.0 % | 0.030 % |
| 128 | 4 | 2 365 285 500 | 3.997 | 99.9 % | 0.029 % |
| 128 | 8 | 1 184 048 500 | 7.984 | 99.8 % | 0.029 % |

![Speedup y eficiencia](../results/e4/e4_speedup.png)

**Fracción serial media:** 0.28 % para N = 64 y 0.030 % para N = 128. El speedup máximo teórico (1/f) sería de unas 360 veces y 3 400 veces, respectivamente.

## 4. Análisis

**Escalado casi ideal.** El reparto por filas no genera dependencias entre hilos: no hay escrituras compartidas ni sincronización durante el cálculo, solo una barrera al final del bucle paralelo. La fracción serial estimada es casi constante al variar p, lo que indica que el comportamiento se ajusta a la ley de Amdahl.

**Por qué N = 64 tiene más fracción serial.** El costo de OpenMP (reparto y barrera) es casi fijo, mientras que el trabajo de GEMM crece con N³. Con 8 núcleos se ejecutan unas 38 000 instrucciones adicionales en ambos tamaños: 37 375 (+2.01 %) para N = 64 y 38 020 (+0.26 %) para N = 128.

**Memoria.** Con N = 128, los fallos de L2 aumentan de 8 (1 núcleo) a 52 (8 núcleos), porque las L1 de los núcleos adicionales empiezan vacías. Las tres matrices (192 KB) caben en la L2 compartida, por lo que la memoria no limita el escalado. Los fallos de L1D bajan de 82 432 a unos 35 000, probablemente porque cada núcleo trabaja con menos filas y la capacidad total de L1 crece con el número de núcleos.

**Relación con E1 y E2.** Con un solo hilo y N = 128, el núcleo de ancho 2 tarda 9 452 948 500 ticks, frente a 9 444 389 000 del núcleo O3 de ancho 8 en E1 (diferencia de 0.09 %, IPC ≈ 0.78 en ambos). Se confirma que en GEMM escalar el ancho no limita el rendimiento.

## 5. Conclusión

GEMM paralelizado por filas escala de forma casi ideal hasta 8 núcleos (7.98× con N = 128). Bajo un presupuesto de costo, conviene invertir en más núcleos angostos antes que en núcleos más anchos para código escalar.

## 6. Reproducción

El experimento completo (corridas, CSV, tabla y gráficos) se regenera con: `gem5docker bash scripts/run_e4.sh`
