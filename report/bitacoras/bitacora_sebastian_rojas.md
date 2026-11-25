EL4314 Arquitectura de Computadoras I

Bitácora de aprendizaje (AC3)

# **Bitácora individual de aprendizaje (AC3)**

Sebastián Rojas Arias, carné 2023215890

Proyecto 2: Arquitecturas paralelas para la multiplicación de matrices en gem5. Experimento a cargo: E5, coherencia de memoria con Ruby.

# **1. Contexto: cambio de versión de gem5**

Entre el 8 y el 10 de noviembre, al inicio del proyecto, el grupo era de tres integrantes y yo preparé el entorno con mi propio repositorio (`S-Rojas-A/proyecto-gem5`) y una imagen de Docker construida por mí con gem5 v25.1.0.1. Ese trabajo llegó a estar listo y verificado: un compañero descargó la imagen y su identificador coincidió con el de la mía. Cuando el grupo pasó a cuatro integrantes se decidió adoptar el repositorio y la versión de gem5 del cuarto integrante (gem5 v26.0.0.0, imagen `crosa21/gem5-arqui:v26`), que ya tenía E1 terminado. Por eso la Fase 1 de la Tabla 1 corresponde a la versión anterior y la Fase 2 a la migración; en la Fase 3 el trabajo de E5 se hizo ya sobre la versión definitiva.

# **2. Registro de actividades**

La Tabla 1 resume, por fase, las acciones, la necesidad que las motivó, el tiempo dedicado (aproximado), el resultado y la evidencia.

Tabla 1: Registro de actividades

|**Fecha**|**Acción**|**Necesidad**|**Tiempo**|**Resultado**|**Evidencia**|
|---|---|---|---|---|---|
|8 nov (fase 1)|Instalación de Docker en Ubuntu sobre WSL y construcción de la imagen con gem5 v25.1.0.1 (ARM, MESI y MOESI, libm5)|Nunca había usado gem5 ni simuladores; se necesitaba un entorno común|3 h|Imagen de unos 22.7 GB, replicada por un compañero con el mismo ID|Dockerfile del repositorio anterior|
|9 nov (fase 1)|Creación del repositorio y del tablero de issues con las tareas del enunciado|Dividir el trabajo entre los integrantes y no haber creado antes un repositorio|2 h|Repositorio y tablero listos|`S-Rojas-A/proyecto-gem5`|
|9 nov (fase 1)|Diagnóstico de competencias (AC1): matriz de 12 competencias con nivel de 0 a 3 y priorización de 3 brechas con meta, estrategia y fecha|Saber dónde necesitaba aprender más antes de empezar los experimentos|2 h|Matriz y 3 brechas: Ruby y SLICC, lectura de `stats.txt` y ROI, programación paralela y falso compartido|`report/AC1_AC2_sebastian_rojas.md` (Tablas 2 y 3)|
|9 nov (fase 1)|Vigilancia tecnológica (AC2): selección de 2 tecnologías emergentes (Arm SME y protocolo CHI en Ruby), búsqueda de fuentes y 2 recursos de aprendizaje|Relacionar el proyecto con tecnologías actuales de cálculo de matrices y coherencia de caché|2 h|Ficha con 2 tecnologías, 2 recursos y 8 fuentes citadas|`report/AC1_AC2_sebastian_rojas.md` (Tabla 4 y secciones 2.2 y 2.3)|
|10 nov (fase 1)|Documento de instalación y verificación de la imagen para los compañeros|Que todos pudieran usar el mismo entorno|2 h|Instrucciones enviadas al grupo|Archivo de instalación|
|18 nov (fase 2)|Migración a la versión del grupo: eliminar la instalación anterior, clonar el repositorio de Cristian, descargar la imagen v26|El grupo pasó a 4 integrantes y adoptó otra versión de gem5|2 h|Entorno gem5 v26.0.0.0 operativo|README del repositorio|
|18 nov (fase 2)|Recreación del tablero (48 issues, 16 etiquetas y 4 hitos con un script), ajuste de `.gitignore` y fusión de los dos README|Dejar el trabajo ya hecho marcado y repartir el resto|2 h|Tablero, `.gitignore` y README unificados|Repositorio `crosa18/Proyecto_Gem5`|
|23 nov (fase 3)|Reproducción de E1 y pruebas de Ruby con `gemm_scalar` (N = 16) en MESI y MOESI|Validar el entorno antes de E5|2 h|E1 reproducido; resultado correcto en ambos protocolos|`E5_registro_comandos_sesion2.md`|
|23 nov (fase 3)|Escritura y prueba de `false_sharing.c`, `run_e5.sh` y `parse_e5.py` con 2, 4 y 8 hilos|Medir el falso compartido con y sin relleno|2 h|Contadores correctos en ambos protocolos|Registro de comandos|
|23 nov (fase 3)|Diagnóstico del aborto de `gemm_omp` con `TimingSimpleCPU` y cambio a O3 ancho 2|Correr el GEMM paralelo con Ruby|2 h|GEMM correcto con 2, 4 y 8 hilos|Registro de comandos|
|24 nov (fase 3)|Calibración (223 s) y corrida final de 18 simulaciones (1066 s)|Obtener los datos de E5|2 h|18 corridas verificadas, `e5.csv`|`results/e5/`|
|24 nov (fase 3)|Gráficos, análisis y revisión del código SLICC de `MOESI_CMP_directory` (estados `M_W`, `MM_W` y `Use_Timeout`)|Explicar por qué MOESI hace menos fallos|2 h|Cuatro gráficos y `e5_analisis_resultados.md`|`report/`, `scripts/plot_e5.py`|

# **3. Estrategias de aprendizaje**

Se combinaron cinco tipos de estrategia: autodiagnóstico y vigilancia tecnológica (matriz de competencias y ficha de tecnologías emergentes, AC1 y AC2), práctica guiada (pruebas con tamaños pequeños antes de cada corrida completa), análisis de errores (el aborto de `gemm_omp` y los nombres de las estadísticas de Ruby), consulta de código fuente y documentación (código SLICC del protocolo y documentación de gem5) y uso de IA generativa.

Uso de IA: el asistente propuso `false_sharing.c`, `run_e5.sh`, `parse_e5.py`, `plot_e5.py` y borradores de los documentos, entre ellos el de AC1 y AC2, en el que además ayudó a buscar las fuentes de la ficha; los niveles de la matriz son mi autoevaluación y las fuentes las revisé yo. Todos los resultados se verificaron con simulaciones propias, y los nombres de las estadísticas de Ruby se corrigieron con la salida real de gem5.

# **4. Qué funcionó y qué no**

Funcionó probar cada pieza con N pequeño antes de lanzar las 18 corridas, y guardar las pruebas en `/work/m5out` en lugar de `/tmp` del contenedor, que se borra al salir. No funcionó suponer los nombres de las estadísticas de Ruby sin verificarlos ni correr `gemm_omp` con `TimingSimpleCPU`. Queda pendiente la reflexión final (AC4).