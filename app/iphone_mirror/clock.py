"""iPhoneCast · AirPlay timing samples. All local readings use perf_counter."""
import struct
import time
from collections import deque

EPOCH = 2208988800
UNIT = 1 << 32


class Clock:
    def __init__(self):
        self.samples = deque(maxlen=10)
        self.request = None

    def probe(self):
        stamp = int((time.time() + EPOCH) * UNIT) % (1 << 64)
        self.request = stamp, time.perf_counter()
        return struct.pack(">BBH20xQ", 128, 210, 7, stamp)

    def reply(self, packet):
        t4 = time.perf_counter()
        if not self.request or len(packet) < 32 or packet[1] & 127 != 83:
            return
        echo, received, sent = struct.unpack_from(">QQQ", packet, 8)
        key, t1 = self.request
        if echo != key or not received or sent < received:
            return
        rtt = t4 - t1 - (sent - received) / UNIT
        if 0 <= rtt < 0.25:
            self.samples.append((rtt, (received + sent) / (2 * UNIT) - (t1 + t4) / 2, t4))
            self.request = None

    def map_time(self, raw, arrival):
        sample = min((s for s in self.samples if arrival - s[2] < 6), default=None)
        if not raw or not sample:
            return None
        # Most senders use a 1970 base in video headers, others use NTP.
        for delta in (EPOCH, 0, EPOCH - UNIT):
            local = raw / UNIT + delta - sample[1]
            if 0 <= arrival - local < 3:
                return local
        return None
