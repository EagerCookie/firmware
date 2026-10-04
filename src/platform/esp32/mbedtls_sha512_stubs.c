#include "sdkconfig.h"

// Stubs for mbedtls_sha512 functions referenced by Espressif IDF precompiled libmbedcrypto.a
// on ESP32-S3 targets where software SHA-512 is omitted from framework-arduinoespressif32-libs.
// On classic ESP32 (CONFIG_IDF_TARGET_ESP32), libmbedcrypto.a already contains esp_sha512.c.o.

#if defined(CONFIG_IDF_TARGET_ESP32S3)

#include <stddef.h>

void mbedtls_sha512_init(void *ctx) { (void)ctx; }
void mbedtls_sha512_free(void *ctx) { (void)ctx; }
int mbedtls_sha512_starts(void *ctx, int is384) { (void)ctx; (void)is384; return 0; }
int mbedtls_sha512_update(void *ctx, const unsigned char *input, size_t ilen) { (void)ctx; (void)input; (void)ilen; return 0; }
int mbedtls_sha512_finish(void *ctx, unsigned char *output) { (void)ctx; (void)output; return 0; }

#endif
