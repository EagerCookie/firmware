#ifndef Pins_Arduino_h
#define Pins_Arduino_h

#include <stdint.h>

// #define USB_VID 0x303a
// #define USB_PID 0x1001

static const uint8_t TX = 1;
static const uint8_t RX = 3;

// The default Wire will be mapped to PMU and RTC
static const uint8_t SDA = 21;
static const uint8_t SCL = 22;

// Default SPI will be mapped to Radio
static const uint8_t MISO = 19;
static const uint8_t SCK = 18;
static const uint8_t MOSI = 23;
static const uint8_t SS = 5;


#endif /* Pins_Arduino_h */
