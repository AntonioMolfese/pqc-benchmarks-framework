#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#include <oqs/oqs.h>
#include <openssl/rand.h>

#include "common.h"
#include "timer.h"
#include "stats.h"
#include "hash.h"
#include "openssl_sig.h"

static void usage(const char *p) {
  fprintf(stderr,
    "Usage:\n"
    "  %s --lib oqs|openssl --scheme <name> --hash none|sha256 --msg-len <n>\n"
    "     --iters-keygen <k> --iters-op <n> --out <csv> [--impl <tag>] [--run-id <id>]\n\n"
    "OpenSSL baseline supported: RSA-PSS-3072\n",
    p);
}

static int is_sha256_mode(const char *h) {
  return h && strcmp(h, "sha256") == 0;
}

int main(int argc, char **argv) {
  const char *lib = get_arg(argc, argv, "--lib", NULL);
  const char *scheme = get_arg(argc, argv, "--scheme", NULL);
  const char *hash = get_arg(argc, argv, "--hash", "none");
  const char *outp = get_arg(argc, argv, "--out", NULL);
  const char *impl = get_arg(argc, argv, "--impl", "default");
  const char *runid = get_arg(argc, argv, "--run-id", "run0");

  long msg_len = atol(get_arg(argc, argv, "--msg-len", "0"));
  long it_k = atol(get_arg(argc, argv, "--iters-keygen", "0"));
  long it_op = atol(get_arg(argc, argv, "--iters-op", "0"));

  if (!lib || !scheme || !outp || msg_len <= 0 || it_k <= 0 || it_op <= 0) {
    usage(argv[0]);
    return 1;
  }

  uint8_t *msg = malloc((size_t)msg_len);
  if (!msg) die("malloc msg");
  if (RAND_bytes(msg, (int)msg_len) != 1) die("RAND_bytes");

  uint8_t digest[32];
  const uint8_t *input = msg;
  size_t input_len = (size_t)msg_len;

  int prehash = is_sha256_mode(hash);
  if (prehash) {
    if (!sha256_bytes(msg, (size_t)msg_len, digest)) die("sha256");
    input = digest;
    input_len = 32;
  }

  char host[128], utc[64];
  get_host(host, sizeof(host));
  get_utc_iso8601(utc, sizeof(utc));

  uint64_t *t_keygen = calloc((size_t)it_k, sizeof(uint64_t));
  uint64_t *t_sign   = calloc((size_t)it_op, sizeof(uint64_t));
  uint64_t *t_verify = calloc((size_t)it_op, sizeof(uint64_t));
  if (!t_keygen || !t_sign || !t_verify) die("calloc times");

  size_t pk_bytes=0, sk_bytes=0, sig_bytes=0;

  if (strcmp(lib, "oqs") == 0) {
    OQS_SIG *sig = OQS_SIG_new(scheme);
    if (!sig) { fprintf(stderr, "Unknown OQS SIG: %s\n", scheme); return 2; }

    pk_bytes = sig->length_public_key;
    sk_bytes = sig->length_secret_key;
    sig_bytes = sig->length_signature;

    uint8_t *pk = malloc(pk_bytes);
    uint8_t *sk = malloc(sk_bytes);
    uint8_t *signature = malloc(sig_bytes);
    if (!pk || !sk || !signature) die("malloc oqs buffers");

    // warm-up
    OQS_SIG_keypair(sig, pk, sk);
    size_t slen = sig_bytes;
    OQS_SIG_sign(sig, signature, &slen, input, input_len, sk);
    OQS_SIG_verify(sig, input, input_len, signature, slen, pk);

    // keygen
    for (long i=0;i<it_k;i++) {
      uint64_t t0 = now_ns();
      if (OQS_SIG_keypair(sig, pk, sk) != OQS_SUCCESS) { fprintf(stderr, "OQS keypair fail\n"); return 3; }
      uint64_t t1 = now_ns();
      t_keygen[i] = t1 - t0;
    }

    // fixed key for ops
    if (OQS_SIG_keypair(sig, pk, sk) != OQS_SUCCESS) { fprintf(stderr, "OQS keypair fail\n"); return 3; }

    // sign
    for (long i=0;i<it_op;i++) {
      size_t sl = sig_bytes;
      uint64_t t0 = now_ns();
      if (OQS_SIG_sign(sig, signature, &sl, input, input_len, sk) != OQS_SUCCESS) { fprintf(stderr, "OQS sign fail\n"); return 4; }
      uint64_t t1 = now_ns();
      t_sign[i] = t1 - t0;
      sig_bytes = sl;
    }

    // one signature for verify loop
    size_t sl = sig_bytes;
    if (OQS_SIG_sign(sig, signature, &sl, input, input_len, sk) != OQS_SUCCESS) { fprintf(stderr, "OQS sign fail\n"); return 4; }
    sig_bytes = sl;

    for (long i=0;i<it_op;i++) {
      uint64_t t0 = now_ns();
      OQS_STATUS v = OQS_SIG_verify(sig, input, input_len, signature, sig_bytes, pk);
      uint64_t t1 = now_ns();
      if (v != OQS_SUCCESS) { fprintf(stderr, "OQS verify fail\n"); return 5; }
      t_verify[i] = t1 - t0;
    }

    free(pk); free(sk); free(signature);
    OQS_SIG_free(sig);

  } else if (strcmp(lib, "openssl") == 0) {
    if (strcmp(scheme, "RSA-PSS-3072") != 0) {
      fprintf(stderr, "OpenSSL baseline supports only RSA-PSS-3072 (got %s)\n", scheme);
      return 2;
    }

    ossl_sig_keypair kp = {0};

    // warm-up
    if (!ossl_keygen_rsa3072(&kp)) { fprintf(stderr, "RSA keygen failed\n"); return 3; }
    pk_bytes = kp.pk_bytes;
    sk_bytes = kp.sk_bytes;

    size_t sigcap = 4096;
    uint8_t *sigbuf = malloc(sigcap);
    if (!sigbuf) die("malloc sigbuf");

    size_t slen = sigcap;
    int ok = ossl_sign_rsa_pss(kp.pkey, prehash, input, input_len, sigbuf, &slen);
    if (ok) ok = ossl_verify_rsa_pss(kp.pkey, prehash, input, input_len, sigbuf, slen);
    if (!ok) { fprintf(stderr, "OpenSSL warm-up sign/verify failed\n"); return 4; }
    sig_bytes = slen;

    // keygen timings
    ossl_sig_free(&kp);
    for (long i=0;i<it_k;i++) {
      uint64_t t0 = now_ns();
      int gok = ossl_keygen_rsa3072(&kp);
      uint64_t t1 = now_ns();
      if (!gok) { fprintf(stderr, "RSA keygen failed\n"); return 3; }
      t_keygen[i] = t1 - t0;
      if (i != it_k-1) ossl_sig_free(&kp);
    }

    // fixed key for ops
    ossl_sig_free(&kp);
    if (!ossl_keygen_rsa3072(&kp)) return 3;
    pk_bytes = kp.pk_bytes;
    sk_bytes = kp.sk_bytes;

    // sign timings
    for (long i=0;i<it_op;i++) {
      size_t sl = sigcap;
      uint64_t t0 = now_ns();
      int sok = ossl_sign_rsa_pss(kp.pkey, prehash, input, input_len, sigbuf, &sl);
      uint64_t t1 = now_ns();
      if (!sok) { fprintf(stderr, "RSA sign failed\n"); return 5; }
      t_sign[i] = t1 - t0;
      sig_bytes = sl;
    }

    // signature for verify loop
    slen = sigcap;
    ok = ossl_sign_rsa_pss(kp.pkey, prehash, input, input_len, sigbuf, &slen);
    if (!ok) { fprintf(stderr, "RSA sign failed\n"); return 5; }
    sig_bytes = slen;

    for (long i=0;i<it_op;i++) {
      uint64_t t0 = now_ns();
      int vok = ossl_verify_rsa_pss(kp.pkey, prehash, input, input_len, sigbuf, sig_bytes);
      uint64_t t1 = now_ns();
      if (!vok) { fprintf(stderr, "RSA verify failed\n"); return 6; }
      t_verify[i] = t1 - t0;
    }

    free(sigbuf);
    ossl_sig_free(&kp);

  } else {
    fprintf(stderr, "Unknown --lib %s (use oqs|openssl)\n", lib);
    return 2;
  }

  double keygen_mean, keygen_p95, sign_mean, sign_p95, verify_mean, verify_p95;
  stats_mean_pxx_us(t_keygen, (size_t)it_k, 0.95, &keygen_mean, &keygen_p95);
  stats_mean_pxx_us(t_sign,   (size_t)it_op, 0.95, &sign_mean,   &sign_p95);
  stats_mean_pxx_us(t_verify, (size_t)it_op, 0.95, &verify_mean, &verify_p95);

  long rss_kb = rss_peak_kb();

  FILE *f = fopen(outp, "a");
  if (!f) die("fopen out");

  fprintf(f,
    "%s,%s,%s,%s,%s,%s,%s,%ld,%zu,%ld,%ld,%zu,%zu,%zu,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%ld\n",
    runid, host, utc, lib, scheme, impl, hash, msg_len, input_len,
    it_k, it_op,
    pk_bytes, sk_bytes, sig_bytes,
    keygen_mean, keygen_p95,
    sign_mean, sign_p95,
    verify_mean, verify_p95,
    rss_kb
  );

  fclose(f);

  free(msg);
  free(t_keygen); free(t_sign); free(t_verify);
  return 0;
}
