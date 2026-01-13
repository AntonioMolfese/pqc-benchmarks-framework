#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#include <oqs/oqs.h>

#include "common.h"
#include "timer.h"
#include "stats.h"
#include "openssl_kem.h"

static void usage(const char *p) {
  fprintf(stderr,
    "Usage:\n"
    "  %s --lib oqs|openssl --scheme <name>\n"
    "     --iters-keygen <k> --iters-op <n> --out <csv> [--impl <tag>] [--run-id <id>]\n\n"
    "OpenSSL baseline supported: X25519\n",
    p);
}

int main(int argc, char **argv) {
  const char *lib = get_arg(argc, argv, "--lib", NULL);
  const char *scheme = get_arg(argc, argv, "--scheme", NULL);
  const char *outp = get_arg(argc, argv, "--out", NULL);
  const char *impl = get_arg(argc, argv, "--impl", "default");
  const char *runid = get_arg(argc, argv, "--run-id", "run0");

  long it_k = atol(get_arg(argc, argv, "--iters-keygen", "0"));
  long it_op = atol(get_arg(argc, argv, "--iters-op", "0"));

  if (!lib || !scheme || !outp || it_k <= 0 || it_op <= 0) {
    usage(argv[0]);
    return 1;
  }

  char host[128], utc[64];
  get_host(host, sizeof(host));
  get_utc_iso8601(utc, sizeof(utc));

  uint64_t *t_keypair = calloc((size_t)it_k, sizeof(uint64_t));
  uint64_t *t_encaps  = calloc((size_t)it_op, sizeof(uint64_t));
  uint64_t *t_decaps  = calloc((size_t)it_op, sizeof(uint64_t));
  if (!t_keypair || !t_encaps || !t_decaps) die("calloc times");

  size_t pk_bytes=0, sk_bytes=0, ct_bytes=0, ss_bytes=0;

  if (strcmp(lib, "oqs") == 0) {
    OQS_KEM *kem = OQS_KEM_new(scheme);
    if (!kem) { fprintf(stderr, "Unknown OQS KEM: %s\n", scheme); return 2; }

    pk_bytes = kem->length_public_key;
    sk_bytes = kem->length_secret_key;
    ct_bytes = kem->length_ciphertext;
    ss_bytes = kem->length_shared_secret;

    uint8_t *pk = malloc(pk_bytes);
    uint8_t *sk = malloc(sk_bytes);
    uint8_t *ct = malloc(ct_bytes);
    uint8_t *ss1 = malloc(ss_bytes);
    uint8_t *ss2 = malloc(ss_bytes);
    if (!pk || !sk || !ct || !ss1 || !ss2) die("malloc oqs buffers");

    // warm-up
    OQS_KEM_keypair(kem, pk, sk);
    OQS_KEM_encaps(kem, ct, ss1, pk);
    OQS_KEM_decaps(kem, ss2, ct, sk);

    // keypair timings
    for (long i=0;i<it_k;i++) {
      uint64_t t0 = now_ns();
      if (OQS_KEM_keypair(kem, pk, sk) != OQS_SUCCESS) { fprintf(stderr, "OQS keypair fail\n"); return 3; }
      uint64_t t1 = now_ns();
      t_keypair[i] = t1 - t0;
    }

    // fixed receiver keypair
    if (OQS_KEM_keypair(kem, pk, sk) != OQS_SUCCESS) { fprintf(stderr, "OQS keypair fail\n"); return 3; }

    for (long i=0;i<it_op;i++) {
      uint64_t t0 = now_ns();
      if (OQS_KEM_encaps(kem, ct, ss1, pk) != OQS_SUCCESS) { fprintf(stderr, "OQS encaps fail\n"); return 4; }
      uint64_t t1 = now_ns();
      if (OQS_KEM_decaps(kem, ss2, ct, sk) != OQS_SUCCESS) { fprintf(stderr, "OQS decaps fail\n"); return 5; }
      uint64_t t2 = now_ns();

      t_encaps[i] = t1 - t0;
      t_decaps[i] = t2 - t1;

      if (memcmp(ss1, ss2, ss_bytes) != 0) { fprintf(stderr, "OQS ss mismatch\n"); return 6; }
    }

    free(pk); free(sk); free(ct); free(ss1); free(ss2);
    OQS_KEM_free(kem);

  } else if (strcmp(lib, "openssl") == 0) {
    if (strcmp(scheme, "X25519") != 0) {
      fprintf(stderr, "OpenSSL baseline supports only X25519 (got %s)\n", scheme);
      return 2;
    }

    // Sizes for X25519
    pk_bytes = 32; sk_bytes = 32; ct_bytes = 32; ss_bytes = 32;

    // keypair timings
    for (long i=0;i<it_k;i++) {
      ossl_kem_keypair kp = {0};
      uint64_t t0 = now_ns();
      int ok = ossl_keygen_x25519(&kp);
      uint64_t t1 = now_ns();
      if (!ok) { fprintf(stderr, "X25519 keygen failed\n"); return 3; }
      t_keypair[i] = t1 - t0;
      ossl_kem_free(&kp);
    }

    // fixed receiver keypair
    ossl_kem_keypair recv = {0};
    if (!ossl_keygen_x25519(&recv)) { fprintf(stderr, "X25519 receiver keygen failed\n"); return 3; }
    EVP_PKEY *recv_pub = ossl_pub_only_from_pkey(recv.pkey);
    if (!recv_pub) { fprintf(stderr, "X25519 recv_pub failed\n"); return 4; }

    uint8_t ctbuf[32];
    uint8_t ss1[32], ss2[32];

    for (long i=0;i<it_op;i++) {
      uint64_t t0 = now_ns();

      // encaps: ephemeral keygen + derive(ss1) with recv_pub
      ossl_kem_keypair eph = {0};
      if (!ossl_keygen_x25519(&eph)) { fprintf(stderr, "X25519 eph keygen failed\n"); return 5; }
      if (!ossl_pub_bytes_x25519(eph.pkey, ctbuf)) { fprintf(stderr, "X25519 eph pub failed\n"); return 6; }

      size_t sslen1 = sizeof(ss1);
      int ok = ossl_derive_secret(eph.pkey, recv_pub, ss1, &sslen1);
      uint64_t t1 = now_ns();
      if (!ok || sslen1 != 32) { fprintf(stderr, "X25519 derive(enc) failed\n"); return 7; }

      // decaps: derive(ss2) with recv_priv and eph_pub (ciphertext)
      EVP_PKEY *eph_pub = ossl_pkey_from_x25519_pub(ctbuf);
      if (!eph_pub) { fprintf(stderr, "X25519 eph_pub obj failed\n"); return 8; }

      size_t sslen2 = sizeof(ss2);
      ok = ossl_derive_secret(recv.pkey, eph_pub, ss2, &sslen2);
      uint64_t t2 = now_ns();

      EVP_PKEY_free(eph_pub);
      ossl_kem_free(&eph);

      if (!ok || sslen2 != 32) { fprintf(stderr, "X25519 derive(dec) failed\n"); return 9; }
      if (memcmp(ss1, ss2, 32) != 0) { fprintf(stderr, "X25519 ss mismatch\n"); return 10; }

      t_encaps[i] = t1 - t0;
      t_decaps[i] = t2 - t1;
    }

    EVP_PKEY_free(recv_pub);
    ossl_kem_free(&recv);

  } else {
    fprintf(stderr, "Unknown --lib %s (use oqs|openssl)\n", lib);
    return 2;
  }

  double keypair_mean, keypair_p95, encaps_mean, encaps_p95, decaps_mean, decaps_p95;
  stats_mean_pxx_us(t_keypair, (size_t)it_k, 0.95, &keypair_mean, &keypair_p95);
  stats_mean_pxx_us(t_encaps,  (size_t)it_op, 0.95, &encaps_mean,  &encaps_p95);
  stats_mean_pxx_us(t_decaps,  (size_t)it_op, 0.95, &decaps_mean,  &decaps_p95);

  long rss_kb = rss_peak_kb();

  FILE *f = fopen(outp, "a");
  if (!f) die("fopen out");

  fprintf(f,
    "%s,%s,%s,%s,%s,%s,%ld,%ld,%zu,%zu,%zu,%zu,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%ld\n",
    runid, host, utc, lib, scheme, impl,
    it_k, it_op,
    pk_bytes, sk_bytes, ct_bytes, ss_bytes,
    keypair_mean, keypair_p95,
    encaps_mean, encaps_p95,
    decaps_mean, decaps_p95,
    rss_kb
  );

  fclose(f);
  free(t_keypair); free(t_encaps); free(t_decaps);
  return 0;
}
