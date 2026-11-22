#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <arm_sve.h>
#include <stdint.h>

#ifdef NATIVE
  #define m5_reset_stats(a, b)
  #define m5_dump_stats(a, b)
#else
  #include <gem5/m5ops.h>
#endif

/* Inicializa A y B con valores pseudoaleatorios en [-0.5, 0.5] y C = 0 */
static void init(float *A, float *B, float *C, int N) {
    srand(42);
    for (int i = 0; i < N * N; i++) {
        A[i] = (float)rand() / RAND_MAX - 0.5f;
        B[i] = (float)rand() / RAND_MAX - 0.5f;
        C[i] = 0.0f;
    }
}

/* GEMM usando intrinsecos ARM SVE, independiente del VL */
static void gemm(const float *A, const float *B, float *C, int N) {
    for (int i = 0; i < N; i++) {
        for (int k = 0; k < N; k++) {
            float a = A[(size_t)i * N + k];

            for (uint64_t j = 0; j < (uint64_t)N; j += svcntw()) {
                svbool_t pg = svwhilelt_b32_u64(j, (uint64_t)N);

                svfloat32_t vb = svld1_f32(pg, &B[(size_t)k * N + j]);
                svfloat32_t vc = svld1_f32(pg, &C[(size_t)i * N + j]);

                vc = svmla_n_f32_m(pg, vc, vb, a);

                svst1_f32(pg, &C[(size_t)i * N + j], vc);
            }
        }
    }
}

/* Referencia i-j-k acumulando en double; compara elemento a elemento */
static int check(const float *A, const float *B, const float *C, int N) {
    double max_err = 0.0;
    for (int i = 0; i < N; i++)
        for (int j = 0; j < N; j++) {
            double ref = 0.0;
            for (int k = 0; k < N; k++)
                ref += (double)A[i * N + k] * B[k * N + j];
            double err = fabs(ref - C[i * N + j]);
            if (err > max_err) max_err = err;
        }
    printf("N=%d  error maximo=%.3e  -> %s\n", N, max_err,
           max_err < 1e-3 ? "OK" : "ERROR");
    return max_err < 1e-3 ? 0 : 1;
}

int main(int argc, char **argv) {
    int N = (argc > 1) ? atoi(argv[1]) : 64;
    size_t bytes = (size_t)N * N * sizeof(float);
    float *A = aligned_alloc(64, bytes);
    float *B = aligned_alloc(64, bytes);
    float *C = aligned_alloc(64, bytes);

    init(A, B, C, N);          /* fuera de la ROI */
    m5_reset_stats(0, 0);      /* inicio ROI */
    gemm(A, B, C, N);
    m5_dump_stats(0, 0);       /* fin ROI */
    int r = check(A, B, C, N); /* fuera de la ROI */

    free(A); free(B); free(C);
    return r;
}
