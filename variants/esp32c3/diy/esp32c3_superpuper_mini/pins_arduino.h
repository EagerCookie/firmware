#ifndef Pins_Arduino_h
#define Pins_Arduino_h

#include <stdint.h>

static const uint8_t TX = 21;
static const uint8_t RX = 20;

static const uint8_t SDA = 8;
static const uint8_t SCL = 9;

static const uint8_t SS = 7;
static const uint8_t MOSI = 6;
static const uint8_t MISO = 5;
static const uint8_t SCK = 4;

// LoRa SX1278 specific pins
static const uint8_t LORA_CS = 7;      // NSS
static const uint8_t LORA_RST = 10;    // RESET
static const uint8_t LORA_DIO0 = 0;    // DIO0 (interrupt)
static const uint8_t LORA_MOSI = 6;
static const uint8_t LORA_MISO = 5;
static const uint8_t LORA_SCK = 4;

static const uint8_t A0 = 0;
static const uint8_t A1 = 1;
static const uint8_t A2 = 2;
static const uint8_t A3 = 3;

#endif /* Pins_Arduino_h */
