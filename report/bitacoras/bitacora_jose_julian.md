# Bitácora individual de aprendizaje (AC3)

**Estudiante:** José Julián Rojas Hernández\
**Carné:** 2022437754\
**Curso:** EL4314 — Arquitectura de Computadoras I\
**Proyecto 2:** Arquitecturas paralelas para la multiplicación de matrices en gem5\
**Experimento a cargo:** E3 — Extensiones vectoriales ARM SVE

## 1. Registro de actividades

Al comenzar el proyecto ya había trabajado con procesamiento escalar y SIMD, con AVX2 en x86-64 y con comandos básicos de Linux. En cambio, nunca había utilizado gem5 ni programado con intrínsecos ARM SVE. Durante el proyecto tuve que aprender a configurar el simulador y a comprobar que las mediciones correspondieran realmente al cálculo que quería estudiar.

La siguiente tabla registra las actividades realizadas, el tiempo aproximado dedicado, los resultados y las evidencias correspondientes.

| Fecha | Acción | Necesidad de aprendizaje | Tiempo aproximado | Resultado | Evidencia |
|---|---|---|---|---|---|
| **14–15 nov. 2026** | Instalé y utilicé Docker con la imagen inicial `srojas18/gem5-arm:v25.1.0.1` y trabajé con el repositorio de esa etapa. Ejecuté verificaciones de herramientas, modelos de CPU y simulaciones básicas. | Entender el entorno del proyecto y aprender a comprobar que gem5 estaba funcionando antes de desarrollar los experimentos. | **4 h** | Verifiqué la presencia de los binarios MESI/MOESI, `libm5.a` y el compilador AArch64. El programa de prueba se ejecutó y las pruebas básicas finalizaron correctamente. | Registros locales `reporte_verificacion_gem5.txt`, `reporte_verificacion_gem5(1).txt` y `verificacion_A.txt` a `verificacion_D_MOESI.txt`. |
| **18 nov. 2026** | Migré a la imagen definitiva del grupo `crosa21/gem5-arqui:v26`, configuré el acceso al contenedor y compilé y ejecuté un programa sencillo de prueba para AArch64. | Adaptarme al cambio de versión y verificar que el entorno grupal fuera reproducible en mi computadora. | **1 h** | gem5 v26.0.0.0 funcionó en modo SE y mostró `hola gem5`. El repositorio nuevo quedó preparado para comenzar E3. | Registro local `resultados_instalacion_gem5_v26.txt` (verificación del 18/11); `README.md` del repositorio. |
| **21–22 nov. 2026** | Revisé `gemm_scalar.c`, preparé `gemm_sve.c` y compilé para AArch64 con intrínsecos SVE. Inspeccioné el desensamblado. | Aprender la programación con vectores escalables y comprobar que la implementación utilizara instrucciones SVE. | **3 h** | Confirmé instrucciones como `cntw`, `whilelo`, `ld1w`, `fmla` y `st1w`. | `src/gemm_sve.c`; commit `c0d5bfe`. |
| **21–22 nov. 2026** | Ejecuté el barrido escalar y SVE para N = 64 y 128, con VL = 128, 256, 512 y 1024 bits. Analicé un fallo del modelo `ArmTimingSimpleCPU` al utilizar VL = 1024 y líneas de caché de 64 bytes. | Aprender a ejecutar configuraciones comparables y resolver errores del simulador sin alterar la validez de la comparación. | **3 h** | Obtuve diez corridas finales correctas utilizando líneas de caché de 128 bytes en todas las configuraciones. | `scripts/run_e3.sh`; `results/e3/*_cl128/` (configuraciones, estadísticas y registros). |
| **22 nov. 2026** | Procesé los bloques de estadísticas de la ROI, calculé el speedup y redacté el análisis de los resultados. | Aprender a distinguir la región de cálculo de la inicialización y explicar las diferencias de rendimiento. | **2 h** | Elaboré CSV, gráfica y análisis. Los mayores speedups fueron 14.802× para N = 64 y 8.731× para N = 128, ambos con VL = 1024 bits. | `scripts/analizar_e3.py`; `results/e3/e3_cl128.csv`; `results/e3/e3_speedup_cl128.svg`; `report/e3_analisis_resultados.md`; commit `8324be0`. |
| **23 nov. 2026** | Repetí el experimento con N = 16 para el caso escalar y cuatro longitudes vectoriales. Preparé una versión compilada con `-DNATIVE` para probarla fuera de gem5 mediante QEMU AArch64. | Comprobar la corrección con un caso pequeño y entender la diferencia entre simulación, emulación y ejecución nativa. | **2 h** | Las cinco corridas en gem5 terminaron con `OK`. La validación mediante QEMU también dio `N=16 error maximo=1.277e-07 -> OK`. QEMU **no es hardware ARM nativo**. | `results/e3/scalar_n16_cl128/run.log`; `results/e3/sve_n16_vl*_cl128/run.log`; `results/e3/validacion_n16/qemu_n16.log`; commit `75d1b97`. |
| **27 nov. 2026** | Revisé mis conocimientos iniciales y preparé AC1 y AC2 con una matriz de 12 competencias, tres brechas prioritarias y una ficha sobre ARM SVE2 y ARM SME. | Identificar qué sabía al comenzar, reconocer lo aprendido y relacionar el proyecto con otras tecnologías ARM. | **2 h** | Documento individual terminado y revisado. | `report/ac1_ac2/AC1_AC2_Jose_Julian.pdf`. |
| **27 nov. 2026** | Publiqué AC1/AC2 en la rama `ac1-ac2-julian`, revisé que solo se agregara mi archivo y fusioné el PR #51 hacia `main`. | Entregar el documento sin modificar el trabajo de otros integrantes. | **1 h** | Documento integrado a `main` sin modificar ni eliminar otros archivos. | [PR #51](https://github.com/crosa18/Proyecto_Gem5/pull/51); commit de integración `5261d29`. |

## 2. Estrategias de aprendizaje que utilicé

- **Práctica guiada:** para empezar con gem5 probé primero el entorno y ejecuté un programa pequeño. Después hice pruebas de GEMM con tamaños reducidos antes de confiar en los experimentos completos. Esta estrategia fue útil para separar los problemas de instalación de los del código.
- **Consulta de documentación y ejemplos:** estudié cómo funcionan los intrínsecos SVE, la compilación cruzada AArch64 y las operaciones especiales de gem5. No bastaba con que el compilador aceptara el código: comprobé las instrucciones mediante desensamblado y los parámetros mediante los archivos de configuración.
- **Análisis de errores y experimentación:** cuando falló VL = 1024 bits con líneas de caché de 64 bytes, revisé el error y probé otra configuración. Utilizar 128 bytes en todas las corridas finales permitió continuar y comparar bajo las mismas condiciones.
- **Comparación de resultados:** organicé las métricas de la ROI y calculé el speedup para observar cómo cambiaba el rendimiento al aumentar la longitud vectorial. La gráfica mostró que el rendimiento mejoraba, aunque no de forma perfectamente proporcional.
- **Apoyo de IA generativa con verificación propia:** utilicé herramientas de IA generativa para entender comandos, revisar errores y orientar scripts y explicaciones. Las recomendaciones se comprobaron con compilaciones, desensamblado, `config.ini`, `stats.txt` y resultados de las ejecuciones; no se tomaron las respuestas de IA como evidencia suficiente por sí solas.

## 3. Evaluación de las estrategias

**Lo que funcionó:** comenzar por pruebas pequeñas y verificar el entorno antes de ejecutar todo el barrido; revisar el desensamblado para asegurar que las instrucciones SVE existían; automatizar la extracción de las métricas; y utilizar la gráfica para explicar el speedup, en vez de limitarme a mostrar números. La documentación técnica y el apoyo de IA fueron útiles cuando pude contrastarlos con salidas concretas.

**Lo que no funcionó al primer intento:** asumir que la configuración de caché de 64 bytes serviría para todas las longitudes SVE. En mi caso, VL = 1024 bits produjo un fallo en el modelo elegido y tuve que investigar y repetir las corridas con una configuración uniforme. También comprobé que mi computadora x86-64 no ejecuta directamente un binario ARM SVE: QEMU permitió hacer una prueba funcional por emulación, pero queda pendiente conocer si el profesor acepta esa alternativa para el requisito de ejecución nativa.
