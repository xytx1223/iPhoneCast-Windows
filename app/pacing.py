# SPDX-License-Identifier: GPL-3.0-only
"""Small playback buffer for irregular delivery of ordered AirPlay frames."""
from collections import deque
from threading import Lock


class Playout:
    def __init__(self):
        self.lock = Lock()
        self.smooth = True
        self._reset()

    def _reset(self):
        self.pending = deque(maxlen=7)
        self.last_pts = self.last_due = None

    def clear(self):
        with self.lock:
            self._reset()

    def toggle(self):
        with self.lock:
            self.smooth = not self.smooth
            self._reset()

    def push(self, pixels, arrival, source, pts):
        # Keep relative sender times separate from synchronized latency data.
        # A phone can supply useful frame intervals even before clock sync.
        with self.lock:
            due = arrival
            if self.smooth:
                delta = pts - self.last_pts if self.last_pts is not None else 0
                if 0 < delta <= .15:
                    planned = self.last_due + delta
                    # Avoid building up lag after a stall. For a late packet,
                    # slide the clock forward, then recover slowly (0.5 ms/frame).
                    due = max(arrival, min(arrival + .046, planned))
                    if due - arrival > .018:
                        due -= .0005
                else:
                    # Restart pacing on timebase jumps; missing or repeated
                    # timestamps cannot reliably separate a group of frames.
                    self.pending.clear()
                    if pts and (self.last_pts is None or abs(delta) > .15):
                        due += .016
                self.last_pts, self.last_due = pts, due
            self.pending.append((due, (pixels, arrival, source)))

    def take(self, now):
        with self.lock:
            newest = None
            while self.pending and self.pending[0][0] <= now:
                _, newest = self.pending.popleft()
            return newest
