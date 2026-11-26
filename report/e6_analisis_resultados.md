# E6: exploración bajo presupuesto y propuesta

## 1. Objetivo

Seleccionar la configuración que ejecuta GEMM (N = 128) en el menor tiempo y la de mejor rendimiento/costo, con la restricción:

Costo = núcleos × (W/2 + VL/128) ≤ 32

## 2. Metodología

- Benchmark `gemm_omp_sve.c`: filas repartidas con OpenMP (como en E4) y bucle interno con intrínsecos SVE (como en E3).
- Núcleos O3 con L1 privadas, L2 compartida de 2 MB, líneas de 64 B y protocolo MESI_Two_Level.
- Se verificó que VL = 1024 funciona con líneas de 64 B en O3 (N = 64 y N = 128), por lo que no fue necesario usar líneas de 128 B como en E3.
- Cada corrida comprueba el resultado de GEMM, el número de hilos, la VL y el ancho aplicados.
- Rendimiento: GFLOP/s = 2·N³ / tiempo.

## 3. Justificación de las configuraciones

| Resultado previo | Decisión |
|---|---|
| E2: el ancho no mejora el IPC de GEMM escalar | Priorizar ancho 2; incluir W4 y W8 para comprobarlo con SVE |
| E3: SVE reduce los ciclos, con ganancia decreciente al crecer VL | Barrer VL de 128 a 1024 |
| E4: escalado casi ideal (7.98× con 8 núcleos) | Incluir configuraciones de 8 núcleos |
| E5: MESI y MOESI dan el mismo tiempo; MOESI genera ~2.2× más tráfico | Usar MESI_Two_Level |

## 4. Resultados

| Configuración | Costo | Tiempo (µs) | GFLOP/s | GFLOP/s/costo |
|---|---:|---:|---:|---:|
| **8n W4 VL256** | 32 | **63.3** | **66.23** | 2.070 |
| 8n W2 VL256 | 24 | 92.5 | 45.37 | 1.890 |
| 4n W8 VL512 | 32 | 97.9 | 42.83 | 1.339 |
| 4n W4 VL512 | 24 | 99.1 | 42.34 | 1.764 |
| 4n W2 VL512 | 20 | 101.9 | 41.15 | 2.058 |
| 8n W4 VL128 | 24 | 102.8 | 40.80 | 1.700 |
| 2n W8 VL1024 | 24 | 126.1 | 33.27 | 1.386 |
| 2n W2 VL1024 | 18 | 128.1 | 32.73 | 1.818 |
| 8n W2 VL128 | 16 | 158.3 | 26.50 | 1.656 |
| 4n W2 VL256 | 12 | 177.7 | 23.60 | 1.967 |
| **2n W2 VL512** | 10 | 194.1 | 21.61 | **2.161** |

![Tiempo y rendimiento/costo](../results/e6/e6_resultados.png)

- **Mejor por tiempo:** 8n W4 VL256 (63.3 µs), 18.7× más rápida que E4 con 8 núcleos escalares (1184 µs).
- **Mejor por rendimiento/costo:** 2n W2 VL512 (2.161), aunque es la más lenta. Entre las configuraciones rápidas, 8n W4 VL256 obtiene 2.070, a 4 % del máximo.

## 5. Análisis

**Núcleos.** Con la misma VL y ancho, pasar de 4 a 8 núcleos reduce el tiempo casi a la mitad, consistente con el escalado de E4.

**Vector.** Con 8 núcleos y W2, pasar de VL128 a VL256 reduce el tiempo 1.71× (158.3 → 92.5 µs). Con pocos núcleos, los vectores largos no compensan la pérdida de paralelismo: 2n VL1024 tarda 128.1 µs.

**Ancho.** A diferencia de E2, con SVE el ancho sí influye cuando hay muchos núcleos con vectores cortos o medianos:

| Configuración | W2 | W4 | Mejora |
|---|---:|---:|---:|
| 8n VL128 | 158.3 µs | 102.8 µs | 1.54× |
| 8n VL256 | 92.5 µs | 63.3 µs | 1.46× |
| 4n VL512 | 101.9 µs | 99.1 µs | 1.03× |

Una explicación probable es que con vectores cortos cada iteración tiene más instrucciones y un núcleo de ancho 2 no alcanza a emitirlas; con vectores largos hay menos instrucciones y el ancho deja de importar. La conclusión de E2 se mantiene para código escalar, pero no se generaliza a código vectorial.

## 6. Sensibilidad

**Presupuesto de 16 (simulado).** Por tiempo gana 8n W2 VL128 (158.3 µs); por rendimiento/costo, 2n W2 VL512 (2.161). Con menos presupuesto, la mejor opción mantiene el máximo de núcleos y renuncia al ancho.

**N = 1024 (no simulado: 512 veces más trabajo).** Las tres matrices ocuparían 3 × 1024² × 4 B = 12 MB, seis veces la L2 de 2 MB. GEMM pasaría a estar limitado por memoria y la ventaja de vectores más largos o núcleos más anchos se reduciría. Sería necesario aplicar bloqueo por mosaicos (Goto y van de Geijn) para recuperar la reutilización en caché. Esta conclusión es una estimación y requiere verificación.

## 7. Recomendación

Se recomienda **8 núcleos, ancho 4 y VL de 256 bits (costo 32)**: es la configuración más rápida (66.2 GFLOP/s) y su rendimiento/costo está entre los más altos. El presupuesto se aprovecha mejor combinando muchos núcleos con un vector moderado que concentrándolo en vectores largos o núcleos muy anchos.

## 8. Reproducción
El experimento completo se regenera con: gem5docker bash scripts/run_e6.sh

Genera `results/e6/` (corridas), `e6.csv`, `e6_tabla.csv` y `e6_resultados.pdf`.

## 9. Limitaciones

- Resultados de simulación en gem5 v26 (modo SE), no de hardware real.
- La explicación del efecto del ancho con SVE no se verificó con estadísticas detalladas del pipeline.
- N = 1024 se estimó y no se simuló.
