#pragma once
#include <stdint.h>

#if defined(__APPLE__)
  #include <mach/mach_time.h>
  static inline uint64_t now_ns(void) {
    static mach_timebase_info_data_t timebase = {0,0};
    if (timebase.denom == 0) mach_timebase_info(&timebase);
    uint64_t t = mach_absolute_time();
    return (t * timebase.numer) / timebase.denom;
  }
#else
  #include <time.h>
  static inline uint64_t now_ns(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (uint64_t)ts.tv_sec * 1000000000ull + (uint64_t)ts.tv_nsec;
  }
#endif
