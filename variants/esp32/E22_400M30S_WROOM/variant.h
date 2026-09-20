#ifndef _VARIANT_ESP32S_E22_400M30S_
#define _VARIANT_ESP32S_E22_400M30S_

#ifdef __cplusplus
extern "C" {
#endif

// --- Дисплей ---
#define HAS_SCREEN 0

// --- I2C (если нужно подключить сенсор или дисплей) ---
#define I2C_SDA 21
#define I2C_SCL 22
#define WIRE_INTERFACES_COUNT 1

// --- GPS ---
#define HAS_GPS 0
#undef GPS_RX_PIN
#undef GPS_TX_PIN
#define GPS_RX_PIN -1
#define GPS_TX_PIN -1
#define NO_GPS 1

// --- Кнопка ---
#define BUTTON_PIN 0
#define BUTTON_NEED_PULLUP

// --- UART (Serial0 для отладки) ---
#define UART_TX 1
#define UART_RX 3
#define MESHTASTIC_EXCLUDE_SERIAL 0

// --- LoRa / E22-400M30S (SX1268 / LLCC68) ---
#undef USE_RF95
// ..#define USE_LLCC68        // E22-400M30S базируется на LLCC68
#define USE_SX1268        // совместимая библиотека

#define LORA_CS   5
#define LORA_RESET 15     
#define LORA_DIO1 32       
#define LORA_BUSY 33       
#define LORA_TXEN 27       
#define LORA_RXEN 14       

#define LORA_SCK 18
#define LORA_MISO 19
#define LORA_MOSI 23

// --- Alias для Radiolib ---
#define SX126X_CS      LORA_CS
#define SX126X_DIO1    LORA_DIO1
#define SX126X_BUSY    LORA_BUSY
#define SX126X_RESET   LORA_RESET
#define SX126X_RXEN    LORA_RXEN
#define SX126X_TXEN    LORA_TXEN



// E22 TCXO support
#ifdef EBYTE_E22
#define SX126X_DIO3_TCXO_VOLTAGE 1.8
#define TCXO_OPTIONAL // make it so that the firmware can try both TCXO and XTAL
#endif


// --- Безопасные значения ---
#ifndef NO_EXT_GPIO
  #define NO_EXT_GPIO 0
#endif
#ifndef NO_GPS
  #define NO_GPS 1
#endif
#ifndef MESHTASTIC_EXCLUDE_SERIAL
  #define MESHTASTIC_EXCLUDE_SERIAL 0
#endif

#ifdef __cplusplus
}
#endif

#endif
