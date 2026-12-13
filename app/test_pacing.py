# SPDX-License-Identifier: GPL-3.0-only
import asyncio
import unittest
from collections import deque

from iphone_mirror.video import VideoDecoder
from pacing import Playout
from iphonecast import max_gap


class TimingTests(unittest.TestCase):
    def test_burst(self):
        play = Playout()
        for i in range(3):
            play.push(i, 5, None, 2 + i/60)
        self.assertIsNone(play.take(5.005))
        for i, t in enumerate((5.017, 5.034, 5.047)):
            self.assertEqual(play.take(t), (i, 5, None))
        self.assertIsNone(play.take(5.1))

    def test_late_frame_and_long_pause(self):
        play = Playout()
        play.push(0, 0, None, 1)
        play.push(1, .1, None, 1.017)
        self.assertEqual(play.take(.1)[0], 1)
        play.push(2, 5, None, 6)
        self.assertEqual(play.take(5.02)[0], 2)
        play.push(3, 6, None, 0)
        self.assertEqual(play.take(6)[0], 3)

    def test_bounded_and_immediate(self):
        play = Playout()
        for i in range(99):
            play.push(i, 5, None, 1+i/60)
        self.assertLessEqual(len(play.pending), 7)
        self.assertEqual(play.take(5.047)[0], 98)
        play.toggle()
        play.push(100, 7, None, 4)
        play.push(101, 7, None, 4.016)
        self.assertEqual(play.take(7)[0], 101)
        play.clear()
        self.assertFalse(play.smooth)
        self.assertIsNone(play.take(8))

    def test_recent_gap(self):
        self.assertEqual(max_gap(deque([1, 2, 5, 5.04, 5.05]), 6), "40")
        self.assertEqual(max_gap(deque([1, 2]), 6), "--")

    def test_backpressure_keeps_reference_frames(self):
        async def check():
            d = VideoDecoder(None)
            for n in range(12):
                await d.submit((n, n, None, n))
            put = asyncio.create_task(d.submit((12, 12, None, 12)))
            await asyncio.sleep(.005)
            self.assertFalse(put.done())
            self.assertEqual(d.q.get_nowait()[1][0], 0)
            await asyncio.wait_for(put, timeout=1)
            self.assertEqual(d.generation, 0)
            self.assertEqual([d.q.get_nowait()[1][0] for _ in range(12)], list(range(1, 13)))
        asyncio.run(check())

    def test_high_refresh_burst(self):
        play = Playout()
        for i in range(5):
            play.push(i, 5, None, 1 + i / 120)
        for i in range(5):
            self.assertEqual(play.take(5.017 + i / 120)[0], i)

    def test_rate_counts(self):
        from iphonecast import recent_count, Session
        self.assertEqual(Session()['fps'], 120)
        for rate in (60, 120):
            stamps = deque(i/rate for i in range(2*rate+1))
            self.assertEqual(recent_count(stamps, 2), rate)
            self.assertEqual(recent_count(stamps, 3), 0)

    def test_airplay_display_offer(self):
        import plistlib
        from types import SimpleNamespace
        from iphone_mirror.airplay import Connection, Request, Response
        from iphonecast import Session

        settings = Session()
        rx = SimpleNamespace(settings=settings, identity=SimpleNamespace(public=bytes(32)))
        req = Request('GET', '/info', 'RTSP/1.0', {'cseq': '1'}, b'')
        for fps in (120, 60):
            settings['fps'] = fps
            response = Response()
            Connection.on_info(SimpleNamespace(rx=rx), req, response)
            display = plistlib.loads(response.body)['displays'][0]
            self.assertEqual(display['maxFPS'], fps)
            self.assertAlmostEqual(display['refreshRate'], 1 / fps)
            self.assertEqual((display['width'], display['height']), (1920, 1080))
