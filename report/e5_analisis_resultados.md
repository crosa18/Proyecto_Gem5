# E5: coherencia de memoria con Ruby

## 1. Objetivo

Medir cuánto cuesta el falso compartido y comparar los protocolos de coherencia MESI_Two_Level y MOESI_CMP_directory en gem5, con 2, 4 y 8 núcleos. Se usaron dos programas: un microbenchmark de contadores compartidos (`false_sharing.c`) y el GEMM paralelo (`gemm_omp.c`).

## 2. Metodología

- gem5 v26.0.0.0, modo SE, ARMv8, memoria Ruby. Los binarios son `ARM_MESI` y `ARM_MOESI`.
- `false_sharing.c`: un contador de 8 bytes por hilo, con 100000 incrementos por hilo. Sin relleno (`nopad`) los contadores quedan contiguos en una misma línea de 64 B. Con relleno (`pad`) cada uno ocupa su propia línea. CPU: `ArmTimingSimpleCPU`.
- `gemm_omp.c`: GEMM con N = 128 y un hilo por núcleo. CPU: `ArmO3CPU` con ancho 2, igual que E4. Con `TimingSimpleCPU` el simulador aborta al salir (assert en `suspendContext` durante `exit_group`) porque OpenMP deja hilos suspendidos; el cálculo sí daba correcto, y por eso se usó O3.
- Las estadísticas son solo las de la región de interés (primer bloque de `stats.txt`), delimitada con `m5_reset_stats()` y `m5_dump_stats()` desde el hilo 0.
- Matriz de corridas: 2 protocolos x {2, 4, 8} núcleos x (falso compartido con y sin relleno + GEMM) = 18 corridas. Todas verificaron el resultado del programa, el número de hilos y el protocolo cargado.
- Script de reproducción: `scripts/run_e5.sh`. Datos: `results/e5/e5.csv` y `results/e5/e5_ruby_detalle.csv`. Gráficos: `scripts/plot_e5.py`.

## 3. Falso compartido

![Tiempo y costo del falso compartido](../results/e5/e5_falso_compartido.png)

Con relleno, el tiempo de la región de interés es de unos 800 M ticks (0.8 ms) con cualquier número de núcleos y en ambos protocolos: cada núcleo trabaja sobre su propia línea y no hay tráfico entre cachés (menos de 1000 mensajes en total).

Sin relleno, el tiempo crece de forma casi lineal con el número de hilos, porque todos los incrementos pasan por una sola línea que va de una L1 a otra:

| Núcleos | MESI (sin/con relleno) | MOESI (sin/con relleno) |
|---|---|---|
| 2 | 2.75x | 2.20x |
| 4 | 5.50x | 4.39x |
| 8 | 11.0x | 8.78x |

MOESI tarda cerca de un 20 % menos que MESI en todos los tamaños, pero el falso compartido sigue costando entre 2 y 9 veces más que la versión con relleno.

## 4. Qué genera el tráfico

![Tráfico y latencia](../results/e5/e5_trafico.png)
![Solicitudes reenviadas](../results/e5/e5_fwd.png)

**MESI.** Sin relleno hay unos 2.0 mensajes por instrucción. Casi todos los eventos son `Fwd_GETX`: unos 200000 con 2 hilos, que equivale a uno por cada store (200000). `Inv` casi no aparece (5 eventos). Como solo una L1 tiene la línea, en estado M, el L2 no invalida compartidores: reenvía la solicitud de escritura al dueño, que cede la línea y pasa de M a I. Cada incremento provoca un fallo de escritura (`I.Store`), unos 200015 fallos con 2 hilos.

**MOESI.** Sin relleno hay 0.64 mensajes por instrucción, con 143 mil `Fwd_GETX` y 143 mil `Fwd_GETS` con 2 hilos. El estado O casi no se usa en este programa (8 accesos con 2 hilos). Hay menos fallos que en MESI (57157 contra 200015 con 2 hilos), es decir, unos 3.5 stores por fallo contra 1, pero la latencia media de cada fallo es mayor.

| Núcleos | Latencia media de fallo, MESI | Latencia media de fallo, MOESI |
|---|---|---|
| 2 | 29 | 68 |
| 4 | 73 | 191 |
| 8 | 161 | 437 |

(La latencia está en las unidades de la estadística `m_missLatencyHistSeqr` de Ruby.) La latencia crece con los núcleos porque más hilos compiten por la misma línea.

**Por qué MOESI hace menos fallos.** En `MOESI_CMP_directory-L1cache.sm` (gem5 v26.0.0.0) el L1 que recibe una línea en modo exclusivo pasa a los estados `M_W` o `MM_W` y programa un retardo de uso (`use_timeout_latency`, 50 ciclos). Mientras dura, las solicitudes `Fwd_GETS`, `Fwd_GETX` e `Inv` se reciclan en la cola en vez de atenderse (transición `{M_W, MM_W}` en esos eventos). Al vencer el retardo ocurre el evento `Use_Timeout` y la línea pasa a `M` o `MM`. Así, el hilo que acaba de obtener la línea completa varios stores antes de cederla, lo que explica los unos 3.5 stores por fallo y el mayor tiempo por fallo. El evento `Use_Timeout` aparece en las estadísticas de MOESI (5724 en una prueba de 10000 iteraciones) y no en las de MESI, que no tienen ese retardo. La lectura del código se hizo sobre el archivo publicado en el repositorio de gem5 para esa versión.

## 5. GEMM paralelo

![GEMM paralelo](../results/e5/e5_gemm.png)

El tiempo es prácticamente igual en ambos protocolos (N = 128, ticks): 4.731 M y 4.742 M con 2 núcleos, 2.365 M y 2.369 M con 4, 1.184 M y 1.186 M con 8 (MESI y MOESI). La diferencia es menor al 0.3 %. El speedup respecto a 2 núcleos es casi ideal (2.0x con 4 y 4.0x con 8), porque cada hilo calcula filas distintas de C y no hay falso compartido en la matriz resultado.

Lo que cambia es el tráfico. Con 2 núcleos MOESI envía 634050 mensajes contra 234482 de MESI, y con 4 y 8 núcleos unas 2.2 veces los de MESI. En GEMM el estado O sí se usa (804260 accesos con 2 núcleos, 281229 con 4 y 198445 con 8), mientras que en MESI no existe. Una explicación probable, que no se verificó, es que A y B se inicializan en un núcleo y los demás las leen, de modo que en MOESI el dueño de la línea modificada sirve los datos a los lectores desde su L1 en vez de pasar por el L2. Ese tráfico adicional no se refleja en el tiempo, probablemente porque el núcleo O3 lo oculta.

## 6. Conclusiones

1. El falso compartido es muy costoso: de 2.2x a 11x más tiempo que con relleno, y crece con los núcleos. El relleno a 64 B lo elimina por completo, con ambos protocolos.
2. En el falso compartido MOESI es cerca de un 20 % más rápido que MESI y genera menos de un tercio de los mensajes por instrucción, aunque cada fallo tarda más.
3. En GEMM paralelo, con datos bien particionados, ambos protocolos dan el mismo tiempo y el speedup es casi ideal; MOESI solo manda más mensajes.
4. Para E6, el protocolo importa poco si el programa evita el falso compartido; el costo de un diseño pesa más en núcleos, ancho y VL.

## 7. Limitaciones

- Una corrida por configuración (la simulación es determinista).
- El falso compartido usa `TimingSimpleCPU` y el GEMM usa O3 ancho 2, así que sus tiempos no son comparables entre sí.
- Las unidades de latencia de fallo son las de Ruby; las comparaciones son válidas solo entre corridas del mismo experimento.
- La explicación del estado O en GEMM (sección 5) no se ha verificado contra el código SLICC.

## Referencias

- Nagarajan, Sorin, Hill y Wood (2020), *A Primer on Memory Consistency and Cache Coherence*.
- Documentación de Ruby en gem5 y Learning gem5, parte III.
