# E2: arquitectura superescalar

## 1. Objetivo

Barrer el ancho del núcleo O3 (1, 2, 4 y 8) y el tamaño del ROB (32, 64 y 192 entradas) para identificar qué recurso limita el IPC de GEMM escalar.

## 2. Metodología

- Benchmark `gemm_scalar.c` (`-O2 -fno-tree-vectorize`), N = 64 y N = 128.
- Núcleo `ArmO3CPU` con el mismo ancho en `fetchWidth`, `decodeWidth`, `renameWidth`, `dispatchWidth`, `issueWidth` y `commitWidth`, y `numROBEntries` variable. L1 y L2 por defecto, MESI_Two_Level.
- 24 corridas (4 anchos × 3 ROB × 2 tamaños), todas con resultado correcto y parámetros verificados en `config.ini`.
- Métricas de bloqueo de la etapa *rename* (eventos por cada mil ciclos): ROB lleno, IQ llena, LQ llena y SQ llena.
- Pruebas adicionales: `results/e2b/` (LQ de 128 entradas, N = 64), `results/e2_check/` (repetición de una corrida) y `results/e2_lq16/` (LQ de 16 entradas).

## 3. Resultados

**IPC, N = 64:**

| Ancho | ROB 32 | ROB 64 | ROB 192 |
|---:|---:|---:|---:|
| 1 | 0.793 | 0.794 | 0.909 |
| 2 | 0.794 | 0.794 | 0.794 |
| 4 | 0.794 | 0.794 | 0.794 |
| 8 | 0.809 | 0.794 | 0.794 |

**IPC, N = 128:**

| Ancho | ROB 32 | ROB 64 | ROB 192 |
|---:|---:|---:|---:|
| 1 | 0.783 | 0.785 | 0.826 |
| 2 | 0.784 | 0.785 | 0.785 |
| 4 | 0.784 | 0.785 | 0.785 |
| 8 | 0.791 | 0.785 | 0.785 |

![IPC por ancho y ROB](../results/e2/e2_ipc.png)

**Recurso que bloquea *rename* (N = 64, eventos por cada mil ciclos):**

| Ancho | ROB 32: ROB lleno | ROB 192: LQ llena | ROB 192 con LQ = 128: IQ llena |
|---:|---:|---:|---:|
| 1 | 0 | 37 | 0 |
| 2 | 104 | 428 | 215 |
| 4 | 199 | 701 | 460 |
| 8 | 278 | 857 | 529 |

## 4. Análisis

**El ancho no aumenta el IPC.** En 22 de las 24 configuraciones el IPC queda entre 0.78 y 0.81, lo que equivale a unos 9 ciclos por iteración del bucle interno (2 359 497 ciclos / 64³ iteraciones = 9.00). Ampliar el núcleo de 1 a 8 no cambia el resultado.

**El cuello de botella se desplaza, pero no desaparece.** Con ROB de 32 o 64 entradas se llena el ROB. Con 192 entradas, el bloqueo pasa a la cola de cargas (LQ, 32 entradas). Al agrandar la LQ a 128 entradas (`e2b`), el bloqueo pasa a la cola de emisión (IQ) y el IPC sigue en 0.79. Cada estructura que se agranda deja de limitar y otra ocupa su lugar, sin mejorar el rendimiento.

**El límite real son las dependencias.** En todas las configuraciones revisadas, la unidad de dependencias de memoria marca unas 262 000 cargas en conflicto (≈ 64³, una por iteración): la carga de C de cada iteración espera al almacenamiento de la anterior, aunque no comparten dirección. Esa cadena serializa las iteraciones, y por eso más ancho o estructuras más grandes no ayudan. Este resultado es consistente con lo observado en E1.

**Predicción de saltos.** Hay unos 4 170 fallos de predicción con N = 64 (≈ 64², uno por cada salida del bucle interno), es decir, 2.2 fallos por cada mil instrucciones. No es un factor limitante.

## 5. Caso particular: ancho 1 con ROB de 192

Esta configuración obtuvo el mayor IPC (0.909 con N = 64 y 0.826 con N = 128), aunque es el núcleo más angosto. Se verificó de dos formas:

1. **Reproducibilidad:** al repetir la corrida se obtuvieron exactamente los mismos 2 059 645 ciclos, por lo que no es un error de una ejecución.
2. **Hipótesis de congestión en la LQ:** se propuso que los núcleos anchos llenan la LQ con cargas de iteraciones futuras y retrasan la carga crítica. Si fuera así, reducir la LQ a 16 entradas debería acelerar los núcleos de ancho 2 y 8. El resultado fue el contrario:

| Configuración (ROB 192, N = 64) | LQ = 16 | LQ = 32 | LQ = 128 |
|---|---:|---:|---:|
| Ancho 1 (ciclos por iteración) | 8.74 | 7.86 | 8.94 |
| Ancho 2 | 9.00 | 9.00 | 9.00 |
| Ancho 8 | 8.99 | 9.00 | 9.00 |

Los núcleos de ancho 2 y 8 no cambiaron, lo que **descarta la hipótesis**. La mejora del ancho 1 solo aparece con LQ de 32 entradas; con 16 o 128 vuelve a unos 9 ciclos por iteración. Se interpreta como una interacción puntual de tiempos en el modelo O3, que no altera la conclusión general.

## 6. Conclusión

En GEMM escalar, el IPC está limitado por la dependencia de memoria entre iteraciones y no por el ancho del núcleo ni por el tamaño del ROB, la LQ o la IQ. Bajo un presupuesto de costo, un núcleo de ancho 2 rinde igual que uno de ancho 8 para este código. En E6 se comprobó que esta conclusión no se extiende a código vectorial: con SVE y vectores cortos, el ancho sí mejora el rendimiento.

## 7. Reproducción

Corridas: `./scripts/gem5docker.sh bash scripts/run_e2.sh`. CSV y gráfico: `./scripts/gem5docker.sh python3 scripts/parse_e2.py`. Las pruebas adicionales se generan con las variables de `run_e2.sh` (`OUT`, `LQ`, `ANCHOS`, `ROBS`, `TAMANOS`), descritas en el README.
