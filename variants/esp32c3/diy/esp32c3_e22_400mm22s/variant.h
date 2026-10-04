#ifndef _VARIANT_ESP32C3_SUPER_MINI_
#define _VARIANT_ESP32C3_SUPER_MINI_

/*----------------------------------------------------------------------------
 *        Headers
 *----------------------------------------------------------------------------*/

#ifdef __cplusplus
extern "C" {
#endif // __cplusplus

// I2C (Wire)
#define WIRE_INTERFACES_COUNT (1)
#define I2C_SDA (0)
#define I2C_SCL (1)

// GPS (Disabled)
#define HAS_GPS 0
#undef GPS_RX_PIN
#undef GPS_TX_PIN

// LoRa SX1262 / E22-400MM22S Configuration
#define USE_SX1262

// SX1262 does not use DIO0 (it is replaced by DIO1 + BUSY)
#define LORA_DIO0 RADIOLIB_NC

// Hardware SPI Pinout (synchronized with pins_arduino.h)
#define LORA_SCK (10)
#define LORA_MISO (6)
#define LORA_MOSI (7)
#define LORA_CS (8)

// SX1262 Control Pins
#define LORA_RESET (5)
#define LORA_DIO1 (3)
#define LORA_BUSY (4)
#define LORA_RXEN (2)

// RadioLib mappings for SX126x
#define SX126X_CS LORA_CS
#define SX126X_DIO1 LORA_DIO1
#define SX126X_BUSY LORA_BUSY
#define SX126X_RESET LORA_RESET
#define SX126X_RXEN LORA_RXEN

// TCXO Voltage supply from DIO3 for E22 modules
#define SX126X_DIO3_TCXO_VOLTAGE (1.8)
#define TCXO_OPTIONAL

#ifdef __cplusplus
}
#endif

#endif
