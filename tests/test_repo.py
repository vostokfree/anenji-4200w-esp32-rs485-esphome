#!/usr/bin/env python3
"""Checks for tracked sample frame CRCs and YAML structure. No live hardware involved."""
from __future__ import annotations
import pathlib
import unittest
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]

class ESPHomeLoader(yaml.SafeLoader):
    pass

def secret(loader, node):
    return f"[secret:{loader.construct_scalar(node)}]"

def include(loader, node):
    return f"[include:{loader.construct_scalar(node)}]"

ESPHomeLoader.add_constructor("!secret", secret)
ESPHomeLoader.add_constructor("!include", include)


def crc16_modbus(data: bytes) -> int:
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ (0xA001 if (crc & 1) else 0)
    return crc


def frame_ok(hex_string: str) -> bool:
    raw = bytes.fromhex(hex_string)
    crc = crc16_modbus(raw[:-2])
    return raw[-2:] == bytes((crc & 0xFF, crc >> 8))


class RepoTest(unittest.TestCase):
    def test_healthy_frames_crc(self):
        for frame in (
            '02 03 00 CA 00 03 25 C6',
            '02 03 06 00 00 00 00 00 00 35 85',
            '02 03 00 D2 00 01 24 00',
            '02 03 02 08 F3 BB C1',
            '02 03 00 D5 00 01 95 C1',
            '02 03 02 00 E1 3C 0C',
        ):
            with self.subTest(frame=frame):
                self.assertTrue(frame_ok(frame))

    def test_voltage_and_power(self):
        self.assertEqual(int('08F3', 16) / 10, 229.1)
        self.assertEqual(int('00E1', 16), 225)

    def test_base_yaml(self):
        config = yaml.load((ROOT/'esphome/anenji-4200-rs485.yaml').read_text(), Loader=ESPHomeLoader)
        self.assertEqual(config['uart']['tx_pin'], 'GPIO16')
        self.assertEqual(config['uart']['rx_pin'], 'GPIO17')
        self.assertEqual(config['uart']['baud_rate'], 9600)
        self.assertEqual(config['modbus_controller'][0]['address'], 2)
        regs = {sensor['address'] for sensor in config['sensor']}
        self.assertTrue({201, 202, 203, 204, 210, 213, 215, 219, 223, 227, 229}.issubset(regs))
        self.assertFalse({'switch', 'number', 'select'} & set(config)) # no write path to inverter

    def test_combined_yaml(self):
        config = yaml.load((ROOT/'esphome/anenji-4200-with-jk-bms.yaml').read_text(), Loader=ESPHomeLoader)
        self.assertIn('packages', config)
        self.assertEqual(config['jk_bms_ble'][0]['protocol_version'], 'JK02_32S')
        self.assertEqual(len([x for x in config['sensor'] if x['platform']=='jk_bms_ble']), 1)


    def test_wiring_consistency(self):
        readme = (ROOT/'README.md').read_text()
        wiring = (ROOT/'docs/wiring.md').read_text()
        svg = (ROOT/'docs/wiring.svg').read_text()
        for content in (readme, wiring):
            self.assertIn('GPIO16', content)
            self.assertIn('GPIO17', content)
            self.assertIn('TXD', content)
            self.assertIn('RXD', content)
        self.assertIn('tx_pin: GPIO16', readme)
        self.assertIn('rx_pin: GPIO17', readme)
        self.assertIn('перехресне', readme)
        self.assertIn('may instead require conventional crossed UART wiring', (ROOT/'README.en.md').read_text())
        for marker in ('GPIO16', 'GPIO17', 'TXD', 'RXD', 'Pin 1', 'Pin 2'):
            self.assertIn(marker, svg)
        import xml.etree.ElementTree as ET
        ET.fromstring(svg)

    def test_local_photos(self):
        expected = {'anenji-4200w.webp', 'v1264-rs485-ttl.webp'}
        self.assertEqual({p.name for p in (ROOT / 'images').iterdir()}, expected)
        for image in expected:
            self.assertTrue((ROOT / 'images' / image).is_file())
        for readme in ('README.md', 'README.en.md'):
            page = (ROOT / readme).read_text()
            for image in expected:
                self.assertIn('images/' + image, page)
            for old in ('esp32-devkit.jpg','v1264-front.jpg','v1264-back.jpg','v1264-connected.jpg'):
                self.assertNotIn(old, page)

    def test_secret_is_example_only(self):
        self.assertFalse((ROOT/'esphome/secrets.yaml').exists())
        self.assertTrue((ROOT/'esphome/secrets.example.yaml').exists())

if __name__ == '__main__':
    unittest.main()
