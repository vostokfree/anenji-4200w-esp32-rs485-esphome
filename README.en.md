# Anenji 4200W — ESP32 + RS485 + ESPHome

Українська версія: `README.md`

A working connection between an **Anenji 4200W / 24V** inverter and ESPHome using the **external RJ45 RS485 port**, an ESP32 and a V1264 TTL–RS485 adapter. The original Wi-Fi module stays installed; Home Assistant gets the readings locally.

![Wiring](docs/wiring.svg)

## Hardware photos

| Anenji 4200W / 24V | RS485–TTL V1264 Ver2.0 |
|:---:|:---:|
| <img src="images/anenji-4200w.webp" width="340" alt="Anenji 4200W / 24V front and ports"> | <img src="images/v1264-rs485-ttl.webp" width="250" alt="RS485–TTL V1264 Ver2.0 converter"> |

The inverter image illustrates the model and port locations, not my installation.

## Wiring used in this build

| ESP32 | V1264 |
|---|---|
| **GPIO16** | **TXD** |
| **GPIO17** | **RXD** |
| 3V3 | VCC |
| GND | GND |

Anenji RJ45 **pin 1 (B) → V1264 B**, **pin 2 (A) → V1264 A**.

**Important:** `tx_pin: GPIO16`, `rx_pin: GPIO17` and GPIO16→TXD / GPIO17→RXD **worked on my V1264 board**. This is not a universal pinout: other converters **may instead require conventional crossed UART wiring** (ESP32 TX→converter RXD, ESP32 RX←converter TXD). Check your module's pin functions.

**RJ45 is RS485, not Ethernet.** Do not connect it to network equipment. Never rewire a live inverter. I have not tested whether this port is galvanically isolated, but I hope that it is.

## Setup

1. Use `esphome/anenji-4200-rs485.yaml`. For optional JK BMS V19 BLE monitoring, use `esphome/anenji-4200-with-jk-bms.yaml` with the base YAML alongside it.
2. Copy `esphome/secrets.example.yaml` to a local `secrets.yaml` and enter your own credentials. Do not commit it.
3. Set/check the inverter's **program 25 Modbus ID**; this build uses `02` (`address: 0x02`). Battery type is `LIB`.
4. Validate, flash, and open ESPHome logs. Successful communication has both `>>>` TX and `<<<` RX lines.

Confirmed readings: **229.1 V output** and **225 W output power**. Register information is in `docs/modbus-registers.md` and troubleshooting in `docs/troubleshooting.md`.

Read-only inverter monitoring. Tested on one hardware combination; other revisions may differ.
