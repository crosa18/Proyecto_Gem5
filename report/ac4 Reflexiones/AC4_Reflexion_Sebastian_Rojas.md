# Reflexión crítica individual de aprendizaje (AC4)

**Estudiante:** Sebastián Rojas Arias\
**Carné:** 2023215890\
**Curso:** EL4314 — Arquitectura de Computadoras I\
**Proyecto 2:** Arquitecturas paralelas para la multiplicación de matrices en gem5\
**Experimento a cargo:** E5 — Coherencia de memoria con Ruby (también participé en E1 y E6)

## 1. Comparación de competencias

Al empezar nunca había usado gem5, no había leído un `stats.txt` y no conocía Ruby ni SLICC; sí tenía experiencia con Git y con Ubuntu sobre WSL. Mi mayor avance fue montar el entorno con Docker, medir el falso compartido con Ruby y explicar, leyendo el código de MOESI, por qué hace menos fallos que MESI. En E1 reproduje las corridas para validar el entorno y entendí por qué O3 gana solo alrededor de 15 % sobre Minor. La tabla compara mi autoevaluación inicial (AC1) con la final.

**Escala:** 0 = no lo conocía; 1 = teoría sin haberlo aplicado; 2 = aplicación con guía o ejemplos; 3 = lo manejo bien.

| Competencia | Inicial | Final | Cambio |
|---|---:|---:|---:|
| Configurar y ejecutar simulaciones en gem5 | 0 | 2 | +2 |
| Interpretar `stats.txt` y medir solo la ROI | 0 | 2 | +2 |
| Compilación cruzada AArch64 con libm5 | 1 | 2 | +1 |
| Docker (instalar, construir y usar imágenes) | 1 | 2 | +1 |
| Git y GitHub | 3 | 3 | 0 |
| Terminal de Linux y scripts de shell | 2 | 3 | +1 |
| Programación en C | 2 | 3 | +1 |
| Programación paralela con hilos | 1 | 2 | +1 |
| Coherencia de caché y protocolos MESI y MOESI | 1 | 3 | +2 |
| Simulación de coherencia con Ruby y SLICC | 0 | 2 | +2 |
| Microarquitectura superescalar y fuera de orden | 1 | 2 | +1 |
| Extensiones vectoriales (SVE) | 2 | 3 | +1 |

## 2. Evaluación de las estrategias de aprendizaje

- **Autodiagnóstico y vigilancia tecnológica (AC1, AC2): eficaz en parte.** Me mostró que Ruby y SLICC era mi mayor brecha, y la meta de explicar qué estado genera el tráfico extra se cumplió en la semana 3. De la ficha, CHI me sirvió para entender cómo se organiza un protocolo en Ruby; SME quedó solo como contexto, porque no se simula.
- **Práctica guiada: eficaz.** Probé Ruby con N = 16 antes de E5 y calibré una corrida de 223 s antes de las 18 finales (1066 s), así que no repetí corridas largas.
- **Consulta del código fuente: la más eficaz.** Leer `MOESI_CMP_directory-L1cache.sm` me dio los estados `M_W` y `MM_W` y el retardo de 50 ciclos, que explican los 3.5 stores por fallo.
- **Análisis de errores: eficaz, pero tardé.** `gemm_omp` abortaba con `TimingSimpleCPU` y lo resolví cambiando a O3 ancho 2, pero lo habría hallado antes probando con 2 hilos desde el inicio. Suponer los nombres de las estadísticas de Ruby no funcionó: los corregí con la salida real de gem5.
- **Apoyo de IA generativa: útil con verificación.** Me ayudó a revisar `false_sharing.c`, los scripts y borradores. Todo se verificó con simulaciones propias.
- **Lo que no funcionó:** la primera fase con gem5 v25.1.0.1: unas siete horas de entorno y repositorio no se usaron cuando el grupo adoptó v26, aunque lo aprendido sirvió para migrar. Tampoco logré verificar por qué MOESI usa el estado O en el GEMM paralelo; queda como hipótesis.

## 3. Qué haría distinto ante una tecnología nueva

Ante algo como SME o CHI haría tres cosas: acordar con el grupo la versión del simulador el primer día; probar con un caso mínimo (por ejemplo, 2 hilos) y leer la documentación o el código de la versión exacta antes de suponer nombres de parámetros o estadísticas; y anotar la bitácora en el momento, porque mis tiempos son aproximados. Aprendí que una explicación vale más cuando la respalda el código fuente o una corrida de control, y no solo un número.

**Evidencias:** `src/false_sharing.c`, `scripts/run_e5.sh`, `scripts/parse_e5.py`, `scripts/ruby_stats.sh`, `scripts/plot_e5.py`, `results/e5/`, `report/e5_analisis_resultados.md`, `report/ac1_ac2/AC1_AC2_sebastian_rojas.pdf`, `report/bitacoras/bitacora_sebastian_rojas.md`.
