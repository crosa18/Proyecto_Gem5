# Reflexión crítica individual de aprendizaje (AC4)

**Estudiante:** Cristian David Rosa Rodas\
**Carné:** 2023086218\
**Curso:** EL4314 — Arquitectura de Computadoras I\
**Proyecto 2:** Arquitecturas paralelas para la multiplicación de matrices en gem5\
**Experimento a cargo:** E4 — Multiprocesador (también participé en E1, en la verificación de E2 y en E6)

## 1. Comparación de competencias

Al iniciar el proyecto dominaba la terminal de Linux, bash y Git, pero no conocía gem5, Docker ni OpenMP, y nunca había compilado para otra arquitectura. El mayor avance fue montar el entorno común del grupo (gem5 v26 en Docker), paralelizar GEMM con OpenMP en E4 y explicar con la ley de Amdahl por qué el speedup fue casi ideal. La tabla compara el diagnóstico del AC1 con la autoevaluación final.

**Escala:** 0 = no lo conocía; 1 = conocía la teoría sin aplicarla; 2 = lo aplica con guía o ejemplos; 3 = lo conoce bien.

| # | Competencia | Inicial | Final | Cambio | Evidencia del avance |
|---|---|---:|---:|---:|---|
| 1 | Configurar y ejecutar simulaciones en gem5 | 0 | 2 | +2 | Compilación con Kconfig (MESI y MOESI); corridas de E1, E4 y E6 |
| 2 | Interpretar `stats.txt` y medir solo la ROI | 0 | 2 | +2 | `parse_stats.py`; revisión de `config.ini` en cada corrida |
| 3 | Compilación cruzada AArch64 con `libm5` | 0 | 2 | +2 | Benchmarks estáticos validados con N = 16 |
| 4 | Microarquitectura superescalar (ROB, IQ, LSQ) | 1 | 2 | +1 | Cola de cargas llena en E1; prueba de control con LQ = 16 en E2 |
| 5 | Vectorización SIMD/SVE | 1 | 2 | +1 | `gemm_omp_sve.c` y barrido de VL en E6 |
| 6 | Programación paralela con OpenMP | 0 | 2 | +2 | `gemm_omp.c`: 7.98× con 8 núcleos |
| 7 | Métricas: speedup, eficiencia y ley de Amdahl | 2 | 3 | +1 | Fracción serial de 0.03 % despejada de Amdahl |
| 8 | Coherencia de caché y falso compartido | 1 | 2 | +1 | Resultados de E5 usados para elegir MESI en E6 |
| 9 | Linux y scripting en bash | 3 | 3 | 0 | `run_e1.sh`, `run_e4.sh`, `run_e6.sh` |
| 10 | Procesamiento de datos y gráficos en Python | 2 | 3 | +1 | `plot_e4.py`, `plot_e6.py` y gráficos del informe |
| 11 | Git/GitHub para trabajo en equipo | 3 | 3 | 0 | Repositorio del grupo, ramas y pull requests |
| 12 | Contenedores Docker | 0 | 2 | +2 | Imagen `crosa21/gem5-arqui:v26` y `gem5docker.sh` |

Las tres metas del AC1 se cumplieron; la de gem5 se completó una semana después de lo planeado:

| Brecha | Meta planteada | Resultado |
|---|---|---|
| gem5 | Compilar para ARM (MESI y MOESI), hola mundo en SE y automatizar las 6 corridas de E1 (semana 1) | Binarios y hola mundo en la semana 1; las 6 corridas de E1 automatizadas en la semana 2 |
| Compilación cruzada | Validar los benchmarks con N = 16 en nativo y en gem5 (semana 1) | Cumplida: cada benchmark se validó contra una versión de referencia |
| OpenMP | Eficiencia ≥ 90 % con 8 núcleos (semana 3) | Cumplida en la semana 3: 99.8 % con N = 128 |

## 2. Evaluación de las estrategias de aprendizaje

El registro de la bitácora (AC3) suma unas 23.5 horas de trabajo, y cerca de la mitad se fue en el entorno y la línea base (E1).

- **Práctica con casos pequeños: la más eficaz.** Validar cada programa con N = 16 y probar cada script con pocas configuraciones evitó repetir corridas largas.
- **Empaquetar el entorno en Docker: eficaz para el grupo.** Costó unas 3 horas, pero los cuatro integrantes trabajaron con la misma versión de gem5 sin recompilar.
- **Comprobar hipótesis con experimentos de control: eficaz.** Mi primera explicación del IPC anómalo de E2 (congestión en la cola de cargas) se descartó con la prueba de LQ = 16. Antes de E6 también verifiqué en O3 que VL = 1024 funcionaba con líneas de 64 B.
- **Documentación oficial: útil en parte.** *Learning gem5* y los videos del Bootcamp sirvieron para entender los conceptos, pero varios comandos no aplican a gem5 v26; la compilación se resolvió con Kconfig.
- **Vigilancia tecnológica (AC2): útil como contexto.** SME/SME2 mostró hacia dónde evoluciona la vectorización de GEMM después de SVE, y RVV me permitió relacionar E3 con mi experiencia en RISC-V; ninguna se simuló.
- **IA generativa (Claude): útil solo con verificación.** Ayudó con errores de instalación, conceptos y primeras versiones de código y análisis; cada resultado se contrastó con `stats.txt` y `config.ini`.

**Lo que no funcionó:** seguir los comandos del enunciado tal cual, suponer que un parámetro se había aplicado sin revisar `config.ini`, y hacer el diagnóstico del AC1 en la semana 3, cuando ya había avanzado bastante, en lugar de al inicio.

## 3. Qué haría distinto ante una tecnología nueva

Ante una tecnología como SME o RVV haría el diagnóstico de competencias el primer día, para que las metas guíen el trabajo desde el inicio. Probaría primero un caso mínimo con la configuración final; el aborto por `TimeBuffer` solo apareció con ancho 2 y 8 núcleos, y lo habría detectado antes. Revisaría en la documentación o en el código de la versión exacta cada parámetro antes de usarlo, y anotaría la bitácora en el momento, porque mis tiempos son aproximados. Aprendí que un resultado vale cuando está respaldado por una medición comparable y una explicación comprobada, no solo porque el programa termina sin errores.

**Evidencias:** `src/gemm_omp.c`, `src/gemm_omp_sve.c`, `scripts/run_e4.sh`, `scripts/plot_e4.py`, `scripts/run_e6.sh`, `results/e4/`, `results/e2_lq16/`, `docker/Dockerfile`, `report/e4_analisis_resultados.md`, `report/ac1_ac2/AC1_AC2_Cristian_Rosa.pdf`, `report/ac3 bitacoras/bitacora_cristian_rosa.md`.
