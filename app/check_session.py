# SPDX-License-Identifier: GPL-3.0-only
"""Loopback integration. Run with the unmodified upstream simulator path as argument."""
import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
import sys
import subprocess
import time
from pathlib import Path
from threading import Thread
from unittest.mock import patch

import iphonecast as app
from iphonecast import pg, net
from ipaddress import ip_network

net.ADVERTISE = False
net.PORT = 0
link = []
frames = []
errors = []
status = []


class TestLink(app.Link):
    def __init__(self, interface):
        super().__init__(interface)
        link.append(self)


class TestMeter(app.Meter):
    def add(self, stamp, arrival, source):
        super().add(stamp, arrival, source)
        frames.append((stamp, stamp-arrival, source))


def drive():
    try:
        limit = time.perf_counter() + 8
        while not link or not link[0].ready:
            if time.perf_counter() >= limit:
                raise TimeoutError('receiver did not start')
            time.sleep(.02)
        pg.event.post(pg.event.Event(pg.KEYDOWN, key=pg.K_d))
        for trial in range(2):
            if trial:
                pg.event.post(pg.event.Event(pg.KEYDOWN, key=pg.K_f))
                pg.event.post(pg.event.Event(pg.KEYDOWN, key=pg.K_b))
            pg.event.post(pg.event.Event(pg.KEYDOWN, key=pg.K_F11))
            time.sleep(.2)
            pg.event.post(pg.event.Event(pg.KEYDOWN, key=pg.K_ESCAPE))
            time.sleep(.2)
            assert link[0].latest.smooth == (trial == 0)
            assert link[0].settings["fps"] == (60 if trial else 120)
            before = len(frames)
            subprocess.run([sys.executable, str(Path(sys.argv[1]).absolute()), '127.0.0.1',
                            str(link[0].rx.port), '3'], check=True, timeout=20)
            time.sleep(.4)
            status.append(link[0].status)
            if len(frames) - before < 20:
                raise AssertionError('too few frames rendered')
    except BaseException as e:
        errors.append(e)
    finally:
        pg.event.post(pg.event.Event(pg.QUIT))


if __name__ == '__main__':
    worker = Thread(target=drive, daemon=True)
    worker.start()
    with patch.object(app, 'networks', lambda: [('Loopback','127.0.0.1',ip_network('127.0.0.0/8'))]), \
         patch.object(app, 'Link', TestLink), patch.object(app, 'Meter', TestMeter):
        app.run()
    worker.join(2)
    if errors:
        raise errors[0]
    rx = link[0].rx.decoder
    print('received/decoded/presented/errors:', rx.received, rx.decoded, len(frames), rx.errors)
    assert status == ['等待 iPhone 连接'] * 2
    assert rx.decoded and not rx.errors
    assert all(row[1] >= 0 and row[2] is None for row in frames)
