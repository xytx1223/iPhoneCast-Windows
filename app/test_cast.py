# SPDX-License-Identifier: GPL-3.0-only
import os
import unittest
from unittest.mock import patch
import struct
from types import SimpleNamespace
import pygame as pg
from zeroconf import IPVersion, Zeroconf
from iphonecast import Meter, Session, net, normalized_key
from iphone_mirror.discovery import Advertiser, airplay_txt, raop_txt
from iphone_mirror.clock import Clock

class TestCast(unittest.TestCase):
    def test_timing(self):
        c = Clock()
        unit = 2**32
        with patch("time.perf_counter", side_effect=[99.99, 100.01]):
            req = c.probe()
            c.reply(b"\x80\xd3" + bytes(6) + req[24:] + struct.pack(">QQ", 200*unit, 200*unit))
        self.assertAlmostEqual(c.map_time(201*unit, 101.05), 101)
        self.assertIsNone(c.map_time(201*unit, 109))
        self.assertIsNone(c.map_time(205*unit, 101.05))

    def test_only_presented_frames(self):
        m = Meter()
        m.add(9, 8.990, 8.95)
        self.assertEqual(m.read(9.1), (1,"10.0","50.0"))
        self.assertEqual(m.read(10.1), (0,"--","--"))
        m.add(11, 10.99, None)
        self.assertEqual(m.read(11.1), (1,"10.0","--"))

    def test_shortcut_key_normalization(self):
        def event(key, scancode=None, unicode=""):
            return SimpleNamespace(
                type=pg.KEYDOWN, key=key, scancode=scancode, unicode=unicode
            )

        self.assertEqual(normalized_key(event(pg.K_f)), pg.K_f)
        f_scancode = getattr(pg, "KSCAN_F", None)
        if f_scancode is not None:
            self.assertEqual(normalized_key(event(0, f_scancode)), pg.K_f)
        self.assertEqual(normalized_key(event(0, unicode="D")), pg.K_d)
        self.assertIsNone(normalized_key(SimpleNamespace(type=pg.KEYUP)))

    def test_scope(self):
        self.assertTrue(net.allowed('127.0.0.1'))
        self.assertFalse(net.allowed('192.168.1.1'))

    def test_discovery_records(self):
        session = Session()
        airplay = airplay_txt(session, '0'*64)
        raop = raop_txt('0'*64)
        self.assertEqual(airplay["deviceid"], session.device_id)
        self.assertEqual(airplay["pw"], "false")
        self.assertEqual(raop["pw"], "false")
        self.assertEqual(raop["tp"], "UDP")

    @unittest.skipUnless(
        os.environ.get("XIAOGUANGCAST_NETWORK_TESTS") == "1",
        "live mDNS discovery requires a multicast-capable LAN",
    )
    def test_discovery(self):
        a = Advertiser(Session(), '0'*64, 7800)
        b = Zeroconf(interfaces=["127.0.0.1"], ip_version=IPVersion.V4Only)
        try:
            a.start()
            info = b.get_service_info('_airplay._tcp.local.', 'iPhoneCast._airplay._tcp.local.', timeout=3000)
            self.assertIsNotNone(info)
            self.assertEqual(info.port, 7800)
            self.assertEqual(info.parsed_addresses(), ['127.0.0.1'])
        finally:
            b.close()
            a.stop()

if __name__ == "__main__":
    unittest.main()
