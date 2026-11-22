# Bitácora individual de aprendizaje — AC3

**Estudiante:** José Julián Rojas Hernández
**Curso:** EL4314 Arquitectura de Computadoras I
**Proyecto:** Arquitecturas paralelas para la multiplicación de matrices en gem5
**Experimento asignado:** E3 — Extensiones vectoriales ARM SVE

Este documento registra las actividades, estrategias de aprendizaje,
resultados y evidencias obtenidas durante el desarrollo del proyecto.

---

## 21 y 22 de noviembre de 2026 — Desarrollo del experimento E3: ARM SVE

### Necesidad de aprendizaje

Comprender el funcionamiento de las extensiones vectoriales ARM SVE,
su aplicación en la multiplicación de matrices y la manera de evaluar
su rendimiento mediante el simulador gem5.

### Actividades realizadas

- Revisión del programa `gemm_scalar.c` para comprender la multiplicación
  de matrices, el manejo de memoria y la región de interés (ROI).
- Elaboración de `gemm_sve.c` utilizando instrucciones intrínsecas ARM SVE.
- Compilación cruzada para la arquitectura AArch64.
- Verificación de las instrucciones vectoriales mediante el desensamblado.
- Ejecución de simulaciones con longitudes vectoriales de 128, 256,
  512 y 1024 bits.
- Identificación de un fallo del simulador con SVE de 1024 bits.
- Prueba y verificación de una configuración con líneas de caché de 128 bytes.
- Ejecución de diez simulaciones finales con matrices de 64x64 y 128x128.
- Elaboración de scripts para automatizar las simulaciones, extraer
  estadísticas, calcular el speedup y generar gráficos.

### Estrategias de aprendizaje

Se utilizaron la práctica guiada, la experimentación mediante simulaciones,
la consulta de documentación técnica, el análisis de errores y la
comparación de resultados.

### Resultados obtenidos

Las diez simulaciones finales terminaron correctamente y los resultados
matemáticos cumplieron la tolerancia establecida.

La mayor aceleración obtenida fue de 14.802x para N=64 y de 8.731x
para N=128, utilizando SVE de 1024 bits.

### Uso de inteligencia artificial generativa

Se utilizó ChatGPT como herramienta de apoyo para comprender los comandos
de Ubuntu, Docker y gem5, interpretar errores, aclarar conceptos relacionados
con ARM SVE y entender el funcionamiento del código. También se recibió
orientación para elaborar y corregir los scripts utilizados. Las
recomendaciones se comprobaron mediante compilaciones, revisión de
instrucciones y simulaciones propias.

### Evidencias

- `src/gemm_sve.c`
- `scripts/run_e3.sh`
- `scripts/analizar_e3.py`
- `results/e3/e3_cl128.csv`
- `results/e3/e3_speedup_cl128.svg`
- Archivos `stats.txt`, `config.ini` y registros de simulación en `results/e3/`.

### Registro de tiempo

- **Inicio aproximado:** 21 de noviembre de 2026, 5:29 p. m.
- **Última actualización de esta entrada:** 22 de noviembre de 2026, 10:45 a. m.
- **Zona horaria:** Costa Rica (UTC-6).

**Observación:** Las actividades se realizaron en diferentes sesiones,
con pausas y períodos de descanso. Las horas indicadas corresponden
al inicio aproximado y a la última actualización del registro.
No representan tiempo continuo ni la cantidad total de horas
efectivamente dedicadas.

---
