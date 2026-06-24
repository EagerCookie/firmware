# TODO: Реализация режима MESH_BRIDGE для SerialModule

> Ветка: `feature/serial-mesh-bridge`
> Цель: добавить в SerialModule режим, при котором UART выступает прозрачным
> транспортом для mesh-пакетов (аналог UDP-моста, но через проводное соединение).

---

## Этап 1: Protobuf-изменения

### 1.1 Новый режим Serial_Mode
**Файл:** `protobufs/meshtastic/module_config.proto`

- [ ] Добавить `MESH_BRIDGE = 11` в enum `Serial_Mode` (после `LOGTEXT = 10`)

### 1.2 Новый TransportMechanism
**Файл:** `protobufs/meshtastic/mesh.proto`

- [ ] Добавить `TRANSPORT_SERIAL_BRIDGE = 7` в enum `TransportMechanism` (после `TRANSPORT_MULTICAST_UDP = 6`)

### 1.3 Регенерация C-кода из protobuf
- [ ] Запустить генерацию nanopb
- [ ] Убедиться, что константы появились в сгенерированных `.pb.h` файлах

---

## Этап 2: Реализация в SerialModule

### 2.1 Заголовочный файл
**Файл:** `src/modules/SerialModule.h`

- [ ] Добавить публичный метод `void bridgeSend(const meshtastic_MeshPacket *mp)`

### 2.2 Фрейминг-протокол

Формат фрейма:
```
[1 байт:  0xAA — START_MARKER]
[2 байта: длина N, big-endian]
[N байт:  pb_encode(MeshPacket) — зашифрованный]
```

- [ ] `bridgeSend()` — отправка MeshPacket в UART с фреймингом
  - Anti-loopback: `transport_mechanism == TRANSPORT_SERIAL_BRIDGE` → return
  - `pb_encode_to_bytes()` → `serialPrint->write()`

### 2.3 Приём из UART
**Файл:** `src/modules/SerialModule.cpp` — `runOnce()`

- [ ] Добавить ветку `MESH_BRIDGE`
  - Конечный автомат: ищем 0xAA → читаем длину → читаем данные → `pb_decode`
  - Валидация: только `encrypted_tag`, не `isFromUs()`
  - `transport_mechanism = TRANSPORT_SERIAL_BRIDGE`
  - `router->enqueueReceivedMessage()`

### 2.4 Конструктор и handleReceived
- [ ] `SerialModuleRadio()`: добавить `MESH_BRIDGE` в switch
- [ ] `handleReceived()`: для MESH_BRIDGE не выводим данные на serialPrint

---

## Этап 3: Хук в Router

**Файл:** `src/mesh/Router.cpp`

- [ ] После UDP-хука (~строка 388) добавить вызов `serialModule->bridgeSend(p)`

---

## Этап 4: Снятие блокировки ESP32-C3 (опционально)

**Файлы:** `SerialModule.h`, `SerialModule.cpp`, `Modules.cpp`, `AdminModule.cpp`

- [ ] Убрать `!defined(CONFIG_IDF_TARGET_ESP32C3)` в охранных `#if`
- [ ] Собирать с `-D ARDUINO_USB_MODE=0`

---

## Этап 5: Тестирование с Python-скриптом

**Файл:** `tools/serial_bridge_debug.py`

- [ ] Скрипт подключается к ПК через USB-UART адаптер
- [ ] Принимает фреймы от ESP32, декодирует MeshPacket, выводит содержимое
- [ ] Отправляет сгенерированные MeshPacket обратно в ESP32

---

## Этап 6: Сборка и прошивка

- [ ] Выбрать variant
- [ ] `pio run -e <variant>`
- [ ] `pio run -e <variant> -t upload -t monitor`

---

## Этап 7: Финальное тестирование (два реальных узла)

- [ ] Узел A + Узел B соединены по UART, оба в режиме MESH_BRIDGE
- [ ] Отправить сообщение → проверить прохождение через UART-мост
- [ ] Проверить отсутствие петель
