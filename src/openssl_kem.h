#pragma once
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include <openssl/evp.h>

typedef struct {
  EVP_PKEY *pkey;
  size_t pk_bytes; // 32
  size_t sk_bytes; // 32
} ossl_kem_keypair;

static inline void ossl_kem_free(ossl_kem_keypair *kp) {
  if (kp && kp->pkey) EVP_PKEY_free(kp->pkey);
  if (kp) memset(kp, 0, sizeof(*kp));
}

static inline int ossl_keygen_x25519(ossl_kem_keypair *out) {
  EVP_PKEY_CTX *ctx = EVP_PKEY_CTX_new_id(EVP_PKEY_X25519, NULL);
  if (!ctx) return 0;
  if (EVP_PKEY_keygen_init(ctx) != 1) { EVP_PKEY_CTX_free(ctx); return 0; }
  EVP_PKEY *pkey = NULL;
  if (EVP_PKEY_keygen(ctx, &pkey) != 1) { EVP_PKEY_CTX_free(ctx); return 0; }
  EVP_PKEY_CTX_free(ctx);

  size_t pklen=0, sklen=0;
  EVP_PKEY_get_raw_public_key(pkey, NULL, &pklen);
  EVP_PKEY_get_raw_private_key(pkey, NULL, &sklen);

  out->pkey = pkey;
  out->pk_bytes = pklen;
  out->sk_bytes = sklen;
  return (pklen == 32 && sklen == 32);
}

static inline int ossl_pub_bytes_x25519(EVP_PKEY *pkey, uint8_t out[32]) {
  size_t len = 32;
  return EVP_PKEY_get_raw_public_key(pkey, out, &len) == 1 && len == 32;
}

static inline EVP_PKEY* ossl_pkey_from_x25519_pub(const uint8_t pub[32]) {
  return EVP_PKEY_new_raw_public_key(EVP_PKEY_X25519, NULL, pub, 32);
}

static inline EVP_PKEY* ossl_pub_only_from_pkey(EVP_PKEY *pkey) {
  uint8_t pub[32];
  if (!ossl_pub_bytes_x25519(pkey, pub)) return NULL;
  return ossl_pkey_from_x25519_pub(pub);
}

static inline int ossl_derive_secret(EVP_PKEY *priv, EVP_PKEY *peer_pub,
                                    uint8_t *out, size_t *outlen) {
  EVP_PKEY_CTX *ctx = EVP_PKEY_CTX_new(priv, NULL);
  if (!ctx) return 0;
  int ok = 1;
  if (EVP_PKEY_derive_init(ctx) != 1) ok = 0;
  if (ok && EVP_PKEY_derive_set_peer(ctx, peer_pub) != 1) ok = 0;
  size_t len = 0;
  if (ok && EVP_PKEY_derive(ctx, NULL, &len) != 1) ok = 0;
  if (ok && len > *outlen) ok = 0;
  if (ok && EVP_PKEY_derive(ctx, out, &len) != 1) ok = 0;
  EVP_PKEY_CTX_free(ctx);
  if (ok) *outlen = len;
  return ok;
}
