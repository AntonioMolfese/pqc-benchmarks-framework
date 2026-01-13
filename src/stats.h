#pragma once
#include <stdint.h>
#include <stdlib.h>

static int cmp_u64(const void *a, const void *b) {
  uint64_t x = *(const uint64_t*)a;
  uint64_t y = *(const uint64_t*)b;
  return (x > y) - (x < y);
}

static inline void stats_mean_pxx_us(uint64_t *arr_ns, size_t n, double pxx,
                                    double *mean_us, double *p_us) {
  if (n == 0) { *mean_us = 0; *p_us = 0; return; }
  long double sum = 0;
  for (size_t i = 0; i < n; i++) sum += (long double)arr_ns[i];
  *mean_us = (double)(sum / (long double)n) / 1000.0;

  qsort(arr_ns, n, sizeof(uint64_t), cmp_u64);
  size_t idx = (size_t)(pxx * (double)(n - 1));
  if (idx >= n) idx = n - 1;
  *p_us = (double)arr_ns[idx] / 1000.0;
}
