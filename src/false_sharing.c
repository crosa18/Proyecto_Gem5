#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <pthread.h>

#ifdef NATIVE
  #define m5_reset_stats(a, b)
  #define m5_dump_stats(a, b)
#else
  #include <gem5/m5ops.h>
#endif

#define MAX_HILOS 8
#define LINEA 64
#define ITER_DEF 100000

/* Un contador de 8 bytes por hilo. Sin relleno quedan todos contiguos
 * (en la misma linea de cache de 64 B); con relleno cada uno ocupa su linea */
static volatile uint64_t *cont;
static size_t paso;          /* separacion entre contadores, en uint64_t */
static long iter;
static int hilos;
static pthread_barrier_t listos, inicio, fin;

static void *trabajo(void *arg)
{
    long t = (long)arg;

    pthread_barrier_wait(&listos);
    if (t == 0)
        m5_reset_stats(0, 0);
    pthread_barrier_wait(&inicio);

    for (long i = 0; i < iter; i++)
        cont[t * paso]++;

    pthread_barrier_wait(&fin);
    if (t == 0)
        m5_dump_stats(0, 0);
    return NULL;
}

int main(int argc, char **argv)
{
    hilos = (argc > 1) ? atoi(argv[1]) : 2;
    const char *modo = (argc > 2) ? argv[2] : "nopad";
    iter = (argc > 3) ? atol(argv[3]) : ITER_DEF;

    if (hilos < 1 || hilos > MAX_HILOS ||
        (strcmp(modo, "pad") != 0 && strcmp(modo, "nopad") != 0)) {
        printf("Uso: %s <hilos 1-%d> <pad|nopad> [iteraciones]\n",
               argv[0], MAX_HILOS);
        return 1;
    }
    paso = (strcmp(modo, "pad") == 0) ? LINEA / sizeof(uint64_t) : 1;

    cont = aligned_alloc(LINEA, MAX_HILOS * LINEA);
    if (!cont) {
        printf("Error: no se pudo reservar memoria\n");
        return 1;
    }
    memset((void *)cont, 0, MAX_HILOS * LINEA);

    pthread_barrier_init(&listos, NULL, hilos);
    pthread_barrier_init(&inicio, NULL, hilos);
    pthread_barrier_init(&fin, NULL, hilos);

    /* El hilo principal hace de hilo 0; hilos en total = nucleos simulados */
    pthread_t th[MAX_HILOS];
    for (long t = 1; t < hilos; t++)
        pthread_create(&th[t], NULL, trabajo, (void *)t);
    trabajo(0);
    for (int t = 1; t < hilos; t++)
        pthread_join(th[t], NULL);

    int errores = 0;
    for (int t = 0; t < hilos; t++)
        if (cont[t * paso] != (uint64_t)iter)
            errores++;

    printf("Hilos: %d\n", hilos);
    printf("Modo: %s  iteraciones por hilo: %ld\n", modo, iter);
    printf("Contadores correctos: %d de %d  -> %s\n", hilos - errores, hilos,
           errores == 0 ? "OK" : "ERROR");

    free((void *)cont);
    return errores != 0;
}
