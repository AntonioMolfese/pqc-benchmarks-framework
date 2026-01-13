#pragma once
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include <openssl/evp.h>
#include <openssl/rsa.h>

typedef struct {
  EVP_PKEY *pkey;
  size_t pk_bytes;
  size_t sk_bytes;
} ossl_sig_keypair;

static inline void ossl_sig_free(ossl_sig_keypair *kp) {
  if (kp && kp->pkey) EVP_PKEY_free(kp->pkey);
  if (kp) memset(kp, 0, sizeof(*kp));
}

static inline int ossl_keygen_rsa3072(ossl_sig_keypair *out) {
  EVP_PKEY_CTX *ctx = EVP_PKEY_CTX_new_id(EVP_PKEY_RSA, NULL);
  if (!ctx) return 0;
  if (EVP_PKEY_keygen_init(ctx) != 1) { EVP_PKEY_CTX_free(ctx); return 0; }
  if (EVP_PKEY_CTX_set_rsa_keygen_bits(ctx, 3072) != 1) { EVP_PKEY_CTX_free(ctx); return 0; }

  EVP_PKEY *pkey = NULL;
  if (EVP_PKEY_keygen(ctx, &pkey) != 1) { EVP_PKEY_CTX_free(ctx); return 0; }
  EVP_PKEY_CTX_free(ctx);

  const RSA *rsa = EVP_PKEY_get0_RSA(pkey);
  if (!rsa) { EVP_PKEY_free(pkey); return 0; }

  int pk_len = i2d_RSAPublicKey(rsa, NULL);
  int sk_len = i2d_RSAPrivateKey(rsa, NULL);
  if (pk_len <= 0 || sk_len <= 0) { EVP_PKEY_free(pkey); return 0; }

  out->pkey = pkey;
  out->pk_bytes = (size_t)pk_len;
  out->sk_bytes = (size_t)sk_len;
  return 1;
}

static inline int rsa_pss_set_params(EVP_PKEY_CTX *pctx) {
  if (EVP_PKEY_CTX_set_rsa_padding(pctx, RSA_PKCS1_PSS_PADDING) != 1) return 0;
  if (EVP_PKEY_CTX_set_rsa_mgf1_md(pctx, EVP_sha256()) != 1) return 0;
  if (EVP_PKEY_CTX_set_rsa_pss_saltlen(pctx, -1) != 1) return 0;
  return 1;
}

static inline int ossl_sign_rsa_pss(EVP_PKEY *pkey,
                                   int prehashed_sha256,
                                   const uint8_t *msg, size_t msglen,
                                   uint8_t *sig, size_t *siglen) {
  if (!prehashed_sha256) {
    EVP_MD_CTX *mdctx = EVP_MD_CTX_new();
    if (!mdctx) return 0;
    EVP_PKEY_CTX *pctx = NULL;
    int ok = 1;
    if (EVP_DigestSignInit(mdctx, &pctx, EVP_sha256(), NULL, pkey) != 1) ok = 0;
    if (ok && !rsa_pss_set_params(pctx)) ok = 0;
    if (ok && EVP_DigestSign(mdctx, NULL, siglen, msg, msglen) != 1) ok = 0;
    if (ok && EVP_DigestSign(mdctx, sig, siglen, msg, msglen) != 1) ok = 0;
    EVP_MD_CTX_free(mdctx);
    return ok;
  } else {
    EVP_PKEY_CTX *ctx = EVP_PKEY_CTX_new(pkey, NULL);
    if (!ctx) return 0;
    int ok = 1;
    if (EVP_PKEY_sign_init(ctx) != 1) ok = 0;
    if (ok && EVP_PKEY_CTX_set_signature_md(ctx, EVP_sha256()) != 1) ok = 0;
    if (ok && !rsa_pss_set_params(ctx)) ok = 0;
    if (ok && EVP_PKEY_sign(ctx, NULL, siglen, msg, msglen) != 1) ok = 0;
    if (ok && EVP_PKEY_sign(ctx, sig, siglen, msg, msglen) != 1) ok = 0;
    EVP_PKEY_CTX_free(ctx);
    return ok;
  }
}

static inline int ossl_verify_rsa_pss(EVP_PKEY *pkey,
                                     int prehashed_sha256,
                                     const uint8_t *msg, size_t msglen,
                                     const uint8_t *sig, size_t siglen) {
  if (!prehashed_sha256) {
    EVP_MD_CTX *mdctx = EVP_MD_CTX_new();
    if (!mdctx) return 0;
    EVP_PKEY_CTX *pctx = NULL;
    int ok = 1;
    if (EVP_DigestVerifyInit(mdctx, &pctx, EVP_sha256(), NULL, pkey) != 1) ok = 0;
    if (ok && !rsa_pss_set_params(pctx)) ok = 0;
    if (ok && EVP_DigestVerify(mdctx, sig, siglen, msg, msglen) != 1) ok = 0;
    EVP_MD_CTX_free(mdctx);
    return ok;
  } else {
    EVP_PKEY_CTX *ctx = EVP_PKEY_CTX_new(pkey, NULL);
    if (!ctx) return 0;
    int ok = 1;
    if (EVP_PKEY_verify_init(ctx) != 1) ok = 0;
    if (ok && EVP_PKEY_CTX_set_signature_md(ctx, EVP_sha256()) != 1) ok = 0;
    if (ok && !rsa_pss_set_params(ctx)) ok = 0;
    if (ok && EVP_PKEY_verify(ctx, sig, siglen, msg, msglen) != 1) ok = 0;
    EVP_PKEY_CTX_free(ctx);
    return ok;
  }
}
