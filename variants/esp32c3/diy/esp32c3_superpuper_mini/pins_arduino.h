#ifndef Pins_Arduino_h
#define Pins_Arduino_h

#include <stdint.h>

static const uint8_t TX = 21;
static const uint8_t RX = 20;

static const uint8_t SDA = 8;
static const uint8_t SCL = 9; // Strapping pin (BOOT): при старте/сбросе должен быть HIGH (внутренняя подтяжка/свободен) для обычной загрузки из SPI Flash; LOW = режим прошивки (Download)

// Единые номера пинов SPI / LoRa (число задается один раз для совместимости с C, C++ и #if)
#define PIN_LORA_CS 7   // NSS
#define PIN_LORA_RST 10 // RESET
#define PIN_LORA_DIO0 0 // DIO0 (interrupt)
#define PIN_LORA_MOSI 6
#define PIN_LORA_MISO 5
#define PIN_LORA_SCK 4

static const uint8_t SS = PIN_LORA_CS;
static const uint8_t MOSI = PIN_LORA_MOSI;
static const uint8_t MISO = PIN_LORA_MISO;
static const uint8_t SCK = PIN_LORA_SCK;

// LoRa SX1278 specific pins
static const uint8_t LORA_CS = PIN_LORA_CS;
static const uint8_t LORA_RST = PIN_LORA_RST;
static const uint8_t LORA_DIO0 = PIN_LORA_DIO0;
static const uint8_t LORA_MOSI = PIN_LORA_MOSI;
static const uint8_t LORA_MISO = PIN_LORA_MISO;
static const uint8_t LORA_SCK = PIN_LORA_SCK;

// Пины АЦП и контроля питания (число задается один раз для C, C++ и #if в variant.h)
// GPIO1 (ADC1_CH1): макс. на пине 3.3V, но верхний предел шкалы АЦП ~2.5V (выше ~2.5-2.8V показания упираются в 4095 и обрезаются, нужен делитель)
#define PIN_BATTERY_ADC 1
#define PIN_EXT_PWR_DETECT 3 // GPIO3

// Стандартное нижнее напряжение 3100мВ что может недостаточно для питания после LDO dropdown
#define OCV_ARRAY 4190, 4050, 3990, 3890, 3800, 3720, 3630, 3530, 3420, 3300, 3100
#define NUM_CELLS 1

static const uint8_t A0 = PIN_LORA_DIO0; // GPIO0 (общий с LORA_DIO0)
static const uint8_t A1 = PIN_BATTERY_ADC;
static const uint8_t A2 = 2; // Strapping pin (GPIO2): при старте/сбросе должен быть HIGH или свободен (не тянуть к GND) для нормальной загрузки из SPI Flash
static const uint8_t A3 = PIN_EXT_PWR_DETECT;

#endif /* Pins_Arduino_h */
