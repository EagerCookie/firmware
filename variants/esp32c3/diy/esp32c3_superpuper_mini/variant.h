#ifndef _VARIANT_ESP32C3_SUPERPUPER_MINI_
#define _VARIANT_ESP32C3_SUPERPUPER_MINI_

/*----------------------------------------------------------------------------
 *        Headers
 *----------------------------------------------------------------------------*/
#ifdef __cplusplus
extern "C" {
#endif // __cplusplus

// I2C (Wire) - если используется OLED
#define WIRE_INTERFACES_COUNT (1)
#define I2C_SDA (SDA)
#define I2C_SCL (SCL)
#define USE_SSD1306
#undef USE_SSD1306

// GPS
#define HAS_GPS 0
#undef GPS_RX_PIN
#undef GPS_TX_PIN
// #define NO_GPS

// #define MESHTASTIC_EXCLUDE_SERIAL 0
// Button (снята с GPIO9, так как GPIO9 - strapping pin BOOT/SCL)
// #define BUTTON_PIN (9)

// Battery & External Power Detection
// BATTERY_PIN (GPIO1, ADC1_CH1): пин держит до 3.3V, но верхний предел шкалы АЦП ~2.5V (выше ~2.5-2.8V обрезка на 4095) - нужен делитель (напр. 100k+100k -> до 2.1V)
#define BATTERY_PIN PIN_BATTERY_ADC
#define ADC_CHANNEL ADC_CHANNEL_1
#define ADC_MULTIPLIER 2.0

// EXT_PWR_DETECT (GPIO3): пин работает на вход (INPUT, макс. допустимое напряжение 3.3V - через делитель от 5V VBUS).
// Логика: HIGH = внешнее питание (режим сна отключен), LOW = питание от АКБ (сон разрешен при активном энергосбережении).
// Отключает программное определение внешнего питания по порогу напряжения АКБ (в отсутствие BATTERY_PIN плата всегда считает питание внешним).
#define EXT_PWR_DETECT PIN_EXT_PWR_DETECT
#define EXT_PWR_DETECT_MODE INPUT //INPUT_PULLDOWN/INPUT_PULLUP
#define EXT_PWR_DETECT_VALUE HIGH

// LoRa SX1278 configuration
// Отключаем модули, которые используются в стандартной конфигурации
#undef USE_LLCC68
#undef USE_SX1262
#undef USE_SX1268
#undef USE_RF95

// Включаем SX1278 (RF95 - это имя SX1278 в RadioLib)
#define USE_RF95

// SX1278 пины (ваша кастомная конфигурация)
#define LORA_CS PIN_LORA_CS     // NSS
#define LORA_RESET PIN_LORA_RST // RESET
#define LORA_DIO0 PIN_LORA_DIO0 // DIO0 (RxDone/TxDone interrupt)
#define LORA_DIO1 RADIOLIB_NC   // DIO1 не используется
#define LORA_RXEN RADIOLIB_NC   // Нет контроля приемника
#define LORA_BUSY RADIOLIB_NC   // SX1278 не имеет BUSY пина
#define LORA_TXEN RADIOLIB_NC   // Нет контроля передатчика

// SPI пины для SX1278
#define LORA_SCK PIN_LORA_SCK
#define LORA_MISO PIN_LORA_MISO
#define LORA_MOSI PIN_LORA_MOSI

// Частота SPI для SX1278 (максимум 10 MHz)
#define SX127X_SPI_FREQUENCY 10000000

// RF95 конфигурация (SX1278 = RF95)
#define RF95_CS LORA_CS
#define RF95_DIO0 LORA_DIO0
#define RF95_RST LORA_RESET
#define RF95_INT LORA_DIO0

// LoRa параметры SX1278
// #define LORA_FREQ_RANGE_START 410000000  // 410 МГц
// #define LORA_FREQ_RANGE_END 1020000000   // 1020 МГц

#ifdef __cplusplus
}
#endif

#endif