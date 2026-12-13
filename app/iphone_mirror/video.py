# Adapted for iPhoneCast 2026-12-12. See THIRD_PARTY.md.
"""Screen-mirroring video: TCP stream parsing, AES-CTR decryption, H.264 decoding."""
import asyncio
from collections import deque
import hashlib
import logging
import queue
import struct
import threading
import time

import av
import numpy as np
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

from . import net

log = logging.getLogger(__name__)

START = b"\x00\x00\x00\x01"


def mirror_cipher(aeskey: bytes, stream_connection_id: int):
    """AES-128-CTR decryptor for the mirror stream (key/iv derived like the receiver)."""
    skey = f"AirPlayStreamKey{stream_connection_id}".encode()
    siv = f"AirPlayStreamIV{stream_connection_id}".encode()
    key = hashlib.sha512(skey + aeskey).digest()[:16]
    iv = hashlib.sha512(siv + aeskey).digest()[:16]
    return Cipher(algorithms.AES(key), modes.CTR(iv))


def avcc_to_annexb(data: bytes):
    """4-byte big-endian length prefixed NALs -> start-code NALs. None if malformed."""
    out = bytearray()
    pos, n = 0, len(data)
    while pos < n:
        if pos + 4 > n:
            return None
        size = int.from_bytes(data[pos:pos + 4], "big")
        if size <= 0 or pos + 4 + size > n or data[pos + 4] & 0x80:
            return None
        out += START
        out += data[pos + 4:pos + 4 + size]
        pos += 4 + size
    return bytes(out)


class VideoDecoder(threading.Thread):
    """Bounded decoder queue; discard obsolete display work, retain H.264 references."""
    def __init__(self, on_frame):
        super().__init__(name="decoder", daemon=True)
        self.on_frame = on_frame
        self.q = queue.Queue(maxsize=12)
        self.closed = False
        self.generation = 0
        self.arrivals = deque(maxlen=600)
        self.completions = deque(maxlen=600)
        self.received = self.decoded = self.overflow = self.errors = 0

    def reset(self):
        self.generation += 1
        self.arrivals.clear()
        self.completions.clear()
        while True:
            try:
                self.q.get_nowait()
            except queue.Empty:
                return

    async def submit(self, item):
        self.received += 1
        self.arrivals.append(item[1])
        # Pause only this TCP reader. Clearing the compressed packet queue
        # breaks H.264 prediction until the phone sends another keyframe.
        if self.q.full():
            self.overflow += 1
            while self.q.full() and not self.closed:
                await asyncio.sleep(.001)
        if not self.closed:
            self.q.put_nowait((self.generation, item))

    def stop(self):
        self.closed = True
        self.reset()
        self.q.put_nowait(None)

    def run(self):
        generation = -1
        while not self.closed:
            entry = self.q.get()
            if entry is None:
                return
            current, (data, arrival, remote, pts) = entry
            if current != generation:
                codec = av.CodecContext.create("h264", "r")
                codec.thread_type = "SLICE"
                timestamps = {}
                serial = 0
                codec.thread_count = 3
                codec.options = {"flags": "low_delay"}
                generation = current
            try:
                packet = av.Packet(data)
                serial += 1
                packet.pts = serial
                timestamps[serial] = (arrival, remote, pts)
                timestamps.pop(serial - 48, None)
                frames = codec.decode(packet)
                if generation != self.generation:
                    continue
                self.decoded += len(frames)
                if frames:
                    self.completions.extend([time.perf_counter()] * len(frames))
                if not frames or self.q.qsize() > 4:
                    continue
                frame = frames[-1]
                pixels = np.ascontiguousarray(frame.to_ndarray(format="rgb24"))
                if generation == self.generation:
                    timing = timestamps.pop(frame.pts, None)
                    if timing:
                        self.on_frame(pixels, *timing)
            except (av.error.FFmpegError, ValueError):
                self.errors += 1


class MirrorStream:
    """Accepts the iPhone's mirror TCP connection and feeds the decoder."""

    def __init__(self, aeskey: bytes, stream_connection_id: int, decoder: VideoDecoder, events, peer_ip, clock):
        self.peer_ip, self.clock = peer_ip, clock
        self.decryptor = mirror_cipher(aeskey, stream_connection_id).decryptor()
        self.decoder = decoder
        self.events = events  # callable(event: str, **info)
        self.server = None
        self.port = 0
        self._sps_pps = None
        self._checked = False
        self._bad = 0
        self._task = None
        self.frames = 0

    async def start(self) -> int:
        self.server = await asyncio.start_server(self._handle, host=net.BIND_HOST, port=0)
        self.port = self.server.sockets[0].getsockname()[1]
        log.info("mirror data port %d", self.port)
        return self.port

    async def stop(self):
        if self.server:
            self.server.close()
            self.server = None
        if self._task:
            self._task.cancel()
            self._task = None

    async def _handle(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        peer = writer.get_extra_info("peername")
        if not peer or peer[0] != self.peer_ip or self._task:
            writer.close()
            return
        self._task = asyncio.current_task()
        log.info("mirror stream connected from %s", peer)
        sock = writer.get_extra_info("socket")
        try:
            import socket as _s
            sock.setsockopt(_s.SOL_SOCKET, _s.SO_RCVBUF, 4 * 1024 * 1024)
        except Exception:
            pass
        self.decoder.reset()
        try:
            while True:
                hdr = await reader.readexactly(128)
                size = struct.unpack_from("<I", hdr, 0)[0]
                if size > 8 * 1024 * 1024:
                    break
                payload = await reader.readexactly(size) if size else b""
                await self._packet(hdr, payload)
        except (asyncio.IncompleteReadError, ConnectionError):
            log.info("mirror stream closed")
        except asyncio.CancelledError:
            pass
        except Exception:
            log.exception("mirror stream error")
        finally:
            writer.close()
            self.events("mirror_stopped")

    async def _packet(self, hdr: bytes, payload: bytes):
        arrival = time.perf_counter()
        ptype = hdr[4]
        if ptype == 0:  # encrypted video access unit
            dec = self.decryptor.update(payload)
            nal = avcc_to_annexb(dec)
            if nal is None:
                self._bad += 1
                if not self._checked:
                    self._checked = True
                    log.error("first video packet failed to decrypt into valid H.264 (key mismatch?)")
                    self.events("decrypt_error")
                return
            if not self._checked:
                self._checked = True
                log.info("video decryption OK")
            if self._sps_pps:
                nal = self._sps_pps + nal
                self._sps_pps = None
            self.frames += 1
            raw = struct.unpack_from("<Q", hdr, 8)[0]
            remote = self.clock.map_time(raw, arrival)
            await self.decoder.submit((nal, arrival, remote, raw / 2**32))
        elif ptype == 1:  # unencrypted codec config (SPS + PPS)
            if payload[4:8] == b"hvc1":
                log.error("client sent H.265, which is not supported")
                return
            sps_size = struct.unpack_from(">H", payload, 6)[0]
            sps = payload[8:8 + sps_size]
            pps_size = struct.unpack_from(">H", payload, sps_size + 9)[0]
            pps = payload[sps_size + 11:sps_size + 11 + pps_size]
            self._sps_pps = START + sps + START + pps
            w, h = struct.unpack_from("<ff", hdr, 56)
            sw, sh = struct.unpack_from("<ff", hdr, 40)
            log.info("codec config: video %dx%d (source %dx%d) option %02x", w, h, sw, sh, hdr[6])
            if hdr[6] in (0x56, 0x5E):
                self.events("paused")
            else:
                self.events("format", width=int(w), height=int(h))
        # 2 = heartbeat (old protocol), 5 = streaming report: nothing to do
