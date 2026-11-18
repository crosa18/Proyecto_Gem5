#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <omp.h>

#ifdef NATIVE
  #define m5_reset_stats(a, b)
  #define m5_dump_stats(a, b)
#else
  #include <gem5/m5ops.h>
#endif

#define TOL 1e-3

static void init(float *A, float *B, float *C, int N)
{
    srand(42);
    for (int i = 0; i < N * N; i++) {
        A[i] = (float)rand() / RAND_MAX - 0.5f;
        B[i] = (float)rand() / RAND_MAX - 0.5f;
        C[i] = 0.0f;
    }
}

/* Cada hilo calcula un bloque de filas de C, sin carreras de datos */
static void gemm(const float *A, const float *B, float *C, int N)
{
    #pragma omp parallel for schedule(static)
    for (int i = 0; i < N; i++) {
        for (int k = 0; k < N; k++) {
            float a = A[i * N + k];
            for (int j = 0; j < N; j++)
                C[i * N + j] += a * B[k * N + j];
        }
    }
}

static int check(const float *A, const float *B, const float *C, int N)
{
    double max_err = 0.0;

    for (int i = 0; i < N; i++) {
        for (int j = 0; j < N; j++) {
            double ref = 0.0;
            for (int k = 0; k < N; k++)
                ref += (double)A[i * N + k] * B[k * N + j];

            double err = fabs(ref - C[i * N + j]);
            if (err > max_err)
                max_err = err;
        }
    }

    printf("N=%d  error maximo=%.3e  -> %s\n", N, max_err,
           max_err < TOL ? "OK" : "ERROR");
    return max_err < TOL ? 0 : 1;
}

int main(int argc, char **argv)
{
    int N = (argc > 1) ? atoi(argv[1]) : 64;
    int hilos = (argc > 2) ? atoi(argv[2]) : 1;
    size_t bytes = (size_t)N * N * sizeof(float);

    float *A = aligned_alloc(64, bytes);
    float *B = aligned_alloc(64, bytes);
    float *C = aligned_alloc(64, bytes);
    if (!A || !B || !C) {
        printf("Error: no se pudo reservar memoria\n");
        return 1;
    }

    omp_set_dynamic(0);
    omp_set_num_threads(hilos);

    /* Los hilos se crean antes de la ROI para no medir su creacion */
    int activos = 0;
    #pragma omp parallel
    {
        #pragma omp single
        activos = omp_get_num_threads();
    }

    init(A, B, C, N);

    m5_reset_stats(0, 0);
    gemm(A, B, C, N);
    m5_dump_stats(0, 0);

    printf("Hilos: %d\n", activos);
    int r = check(A, B, C, N);

    free(A);
    free(B);
    free(C);
    return r;
}
