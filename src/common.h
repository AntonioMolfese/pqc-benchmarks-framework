#pragma once
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

#if defined(_WIN32)
  #include <winsock2.h>
#else
  #include <unistd.h>
#endif

#include <sys/resource.h>

static inline void die(const char *msg) {
  perror(msg);
  exit(1);
}

static inline const char* get_arg(int argc, char **argv, const char *key, const char *defval) {
  for (int i = 1; i < argc - 1; i++) {
    if (strcmp(argv[i], key) == 0) return argv[i+1];
  }
  return defval;
}

static inline void get_host(char *buf, size_t n) {
  if (!buf || n == 0) return;
  buf[0] = '\0';
  char tmp[256];
  if (gethostname(tmp, sizeof(tmp)) == 0) {
    tmp[sizeof(tmp)-1] = '\0';
    strncpy(buf, tmp, n-1);
    buf[n-1] = '\0';
  } else {
    strncpy(buf, "unknown", n-1);
    buf[n-1] = '\0';
  }
}

static inline void get_utc_iso8601(char *buf, size_t n) {
  if (!buf || n == 0) return;
  time_t t = time(NULL);
  struct tm gmt;
#if defined(_WIN32)
  gmtime_s(&gmt, &t);
#else
  gmtime_r(&t, &gmt);
#endif
  strftime(buf, n, "%Y-%m-%dT%H:%M:%SZ", &gmt);
}

static inline long rss_peak_kb(void) {
  // Linux: ru_maxrss in KB; macOS: in bytes. Normalizziamo a KB.
  struct rusage ru;
  getrusage(RUSAGE_SELF, &ru);
#if defined(__APPLE__)
  return (long)(ru.ru_maxrss / 1024);
#else
  return (long)ru.ru_maxrss;
#endif
}

static inline int file_exists_nonempty(const char *path) {
  FILE *f = fopen(path, "r");
  if (!f) return 0;
  int c = fgetc(f);
  fclose(f);
  return c != EOF;
}
