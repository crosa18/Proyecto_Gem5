# Reflexión crítica individual de aprendizaje (AC4)

**Estudiante:** José Julián Rojas Hernández\
**Carné:** 2022437754\
**Curso:** EL4314 — Arquitectura de Computadoras I\
**Proyecto 2:** Arquitecturas paralelas para la multiplicación de matrices en gem5\
**Experimento a cargo:** E3 — Extensiones vectoriales ARM SVE

## 1. Comparación de competencias

Al comenzar el proyecto tenía conocimientos de C, Linux y procesamiento SIMD con AVX2, pero no había utilizado gem5 ni programado con intrínsecos ARM SVE. Mi mayor avance fue aprender a configurar el simulador, implementar E3 y analizar sus resultados. Esta comparación resume mi autoevaluación inicial (AC1) y final.

**Escala:** 0 = no lo conocía; 1 = teoría básica; 2 = aplicación con guía o ejemplos; 3 = lo manejo bien.

| Competencia | Inicial | Final | Cambio |
|---|---:|---:|---:|
| Configurar y ejecutar gem5 | 0 | 2 | +2 |
| Interpretar `stats.txt` y medir ROI | 0 | 2 | +2 |
| Compilar AArch64 y utilizar `libm5` | 0 | 2 | +2 |
| Comprender SIMD | 2 | 3 | +1 |
| Programar con AVX2 | 2 | 2 | 0 |
| Programar con ARM SVE | 0 | 2 | +2 |
| Programar en C | 2 | 2 | 0 |
| Analizar rendimiento y speedup | 2 | 3 | +1 |
| Utilizar Linux | 2 | 2 | 0 |
| Utilizar Docker | 1 | 2 | +1 |
| Utilizar Git y GitHub | 2 | 2 | 0 |
| Automatizar con Python y Bash | 2 | 2 | 0 |

## 2. Evaluación de las estrategias de aprendizaje

- **Práctica guiada:** Fue la más útil para comenzar: verifiqué Docker y gem5 con pruebas pequeñas antes de ejecutar los experimentos completos.
- **Documentación y comprobación técnica:** Estudié los intrínsecos ARM SVE y confirmé instrucciones como `fmla` y `ld1w` mediante desensamblado. Leer ejemplos sin verificarlos habría sido insuficiente.
- **Análisis de errores:** La ejecución con VL = 1024 bits falló con líneas de caché de 64 bytes. Revisé la configuración y repetí todas las pruebas finales con 128 bytes para compararlas en igualdad de condiciones.
- **Automatización y análisis de resultados:** Organicé métricas de la región de interés y construí gráficas. Los mayores speedups fueron 14.802× (N = 64) y 8.731× (N = 128), ambos con VL = 1024 bits.
- **Apoyo de IA generativa:** Me ayudó a comprender comandos y errores, pero sus sugerencias solo fueron útiles cuando las comprobé mediante compilaciones, configuraciones y resultados propios.

## 3. Mejoras para futuros proyectos

En proyectos futuros registraría las actividades y el tiempo de estudio desde el inicio, probaría antes las limitaciones del entorno y prepararía pruebas pequeñas para cada cambio. Organizaría mejor las evidencias y definiría desde el inicio criterios claros para comprobar cada resultado. Aprendí que una mejora de rendimiento debe respaldarse con mediciones comparables y explicaciones, no solo con que el programa funcione.

**Evidencias:** `src/gemm_sve.c`, `scripts/run_e3.sh`, `scripts/analizar_e3.py`, `results/e3/e3_cl128.csv`, `report/e3_analisis_resultados.md`, `report/bitacoras/bitacora_jose_julian.md`.
