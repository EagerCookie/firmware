#ifndef Pins_Arduino_h
#define Pins_Arduino_h

#include <stdint.h>

// ESP32-C3 Super Mini Hardware Pinout

// Serial (UART)
static const uint8_t TX = 21;
static const uint8_t RX = 20;

// I2C (Wire)
static const uint8_t SDA = 0;
static const uint8_t SCL = 1;

// SPI Bus (Custom E22 Pinout)
static const uint8_t SCK = 10;
static const uint8_t MISO = 6;
static const uint8_t MOSI = 7;
static const uint8_t SS = 8;

// Analog Inputs
static const uint8_t A0 = 0;
static const uint8_t A1 = 1;
static const uint8_t A2 = 2;
static const uint8_t A3 = 3;

#endif /* Pins_Arduino_h */
