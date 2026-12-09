# ANENJI 4200 W / 24 V — ESP32 + RS485 → ESPHome

**[Українська інструкція / Ukrainian README](README.md)**

This repository documents a **locally confirmed working** non-cloud connection between an ANENJI 4200 W / 24 V inverter's **external RJ45 RS485** port and an ESP32 via a V1264 TTL–RS485 adapter. It is **not Ethernet**, and it is not a guide for the internal Wi-Fi UART.

![Wiring](docs/wiring.svg)

- ESP32 **GPIO16 (`tx_pin`) → V1264 TXD**; ESP32 **GPIO17 (`rx_pin`) → V1264 RXD**; 3V3 → VCC; GND → logic GND. **These exact `tx_pin: GPIO16` / `rx_pin: GPIO17` settings worked for the author of this guide.** Other converter boards or revisions may instead require conventional crossed UART wiring (`ESP32 TX → converter RXD`, `ESP32 RX ← converter TXD`). Verify the actual signal directions on your module; do not swap wires on energized equipment or assume that one pinout applies to every converter.
- Anenji RJ45 pin 1 (RS485-B) → V1264 B; RJ45 pin 2 (RS485-A) → V1264 A.
- Modbus RTU 9600 baud, 8N1, slave ID `02` (set program 25 accordingly), Holding Registers/FC03.
- Read-only ESPHome configs: [`anenji-4200-rs485.yaml`](esphome/anenji-4200-rs485.yaml) and optional [`anenji-4200-with-jk-bms.yaml`](esphome/anenji-4200-with-jk-bms.yaml) using `packages:`. For the JK BMS extension, you need **both files** in the same ESPHome directory.
- Copy [`secrets.example.yaml`](esphome/secrets.example.yaml) to an ignored `secrets.yaml` and fill your own Wi-Fi, Home Assistant API/OTA credentials and optional BMS MAC.
- Confirmed live Modbus readings: **229.1 V output**, **225 W load**. See [frames and registers](docs/modbus-registers.md) and [troubleshooting](docs/troubleshooting.md).

**SAFETY:** The RS485 galvanic isolation of this exact inverter communication board has *not* been verified. Use an isolated transceiver for a permanent installation if needed; do not hot-plug into an energized inverter. Disabling discharge on an optional JK BMS can immediately cut AC loads. No remote inverter shutdown/write-register commands are provided.

This is a community implementation, **not affiliated with ANENJI**. Use the manufacturer's documentation for your exact hardware revision.
