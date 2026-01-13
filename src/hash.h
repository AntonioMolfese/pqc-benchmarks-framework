#pragma once
#include <stdint.h>
#include <stddef.h>
#include <openssl/evp.h>

static inline int sha256_bytes(const uint8_t *in, size_t inlen, uint8_t out[32]) {
  EVP_MD_CTX *ctx = EVP_MD_CTX_new();
  if (!ctx) return 0;
  int ok = 1;
  if (EVP_DigestInit_ex(ctx, EVP_sha256(), NULL) != 1) ok = 0;
  if (ok && EVP_DigestUpdate(ctx, in, inlen) != 1) ok = 0;
  unsigned int outlen = 0;
  if (ok && EVP_DigestFinal_ex(ctx, out, &outlen) != 1) ok = 0;
  EVP_MD_CTX_free(ctx);
  return ok && outlen == 32;
}
