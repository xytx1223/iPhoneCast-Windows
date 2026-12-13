"""iPhoneCast | Windows LAN screen receiver. GPL-3.0."""
import os
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

from collections import deque
from functools import lru_cache
from ipaddress import ip_address, ip_network
from pathlib import Path
import queue
import secrets
import socket
import statistics
import time

import psutil
import pygame as pg
from pygame._sdl2.video import Window, Renderer, Texture
from pacing import Playout
from version import __version__
from iphone_mirror import net
from iphone_mirror.airplay import Receiver

TITLE = "iPhoneCast"
PRIVATE = [ip_network(x) for x in ("192.168.0.0/16", "172.16.0.0/12", "10.0.0.0/8")]
MINT, TEXT, DIM = "#60e8c1", "#f1f6ff", "#a3b6cc"
BG = "#091524"
FONT = next((p for p in (
    Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts/msyh.ttc",
    Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts/simhei.ttf",
    Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
) if p.is_file()), None)


def networks():
    found = []
    stats = psutil.net_if_stats()
    for name, entries in psutil.net_if_addrs().items():
        if name not in stats or not stats[name].isup:
            continue
        for entry in entries:
            if entry.family != socket.AF_INET or not entry.netmask:
                continue
            if any(ip_address(entry.address) in block for block in PRIVATE):
                network = ip_network((entry.address, entry.netmask), strict=False)
                found.append((name, entry.address, network))
    def rank(item):
        label = item[0].lower()
        if any(word in label for word in ("wi-fi", "wifi", "wlan", "无线")):
            return 0
        if any(word in label for word in ("virtual", "vmware", "vpn", "tun", "hyper-v", "wsl")):
            return 2
        return 1
    return sorted(found, key=rank)


_SHORTCUT_KEYS = {
    pg.K_b, pg.K_d, pg.K_f, pg.K_h, pg.K_m, pg.K_n, pg.K_r,
    pg.K_ESCAPE, pg.K_F11,
}
_SCANCODE_KEYS = {}
for _scan_name, _key in (
    ("KSCAN_B", pg.K_b), ("KSCAN_D", pg.K_d), ("KSCAN_F", pg.K_f),
    ("KSCAN_H", pg.K_h), ("KSCAN_M", pg.K_m), ("KSCAN_N", pg.K_n),
    ("KSCAN_R", pg.K_r), ("KSCAN_ESCAPE", pg.K_ESCAPE),
    ("KSCAN_F11", pg.K_F11),
):
    _scan_code = getattr(pg, _scan_name, None)
    if _scan_code is not None:
        _SCANCODE_KEYS[_scan_code] = _key
_UNICODE_KEYS = {
    "b": pg.K_b, "d": pg.K_d, "f": pg.K_f, "h": pg.K_h,
    "m": pg.K_m, "n": pg.K_n, "r": pg.K_r,
}


def normalized_key(event):
    """Return a shortcut key even when an IME/layout changes event.key.

    Some Windows input-method setups only delivered these shortcuts with Ctrl
    held. Prefer the normal key code, then fall back to the physical scancode
    and finally the typed character.
    """
    if event.type != pg.KEYDOWN:
        return None
    if event.key in _SHORTCUT_KEYS:
        return event.key
    scancode = getattr(event, "scancode", None)
    if scancode in _SCANCODE_KEYS:
        return _SCANCODE_KEYS[scancode]
    return _UNICODE_KEYS.get(getattr(event, "unicode", "").lower(), event.key)


class Session(dict):
    """Ephemeral receiver identity. No credentials are stored on disk."""
    def __init__(self):
        super().__init__(name=TITLE, width=1920, height=1080, fps=120, audio=True,
                         ed25519_seed=secrets.token_hex(32))
        self.raop_prefix = "02" + secrets.token_hex(5).upper()
        self.device_id = bytes.fromhex(self.raop_prefix).hex(":")


@lru_cache(maxsize=20)
def font(size):
    return pg.font.Font(str(FONT) if FONT else None, size)


def text(surface, label, x, y, size, color=TEXT, center=False):
    image = font(size).render(label, True, color)
    rect = image.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.midleft = (x, y)
    surface.blit(image, rect)


def waiting(status, name, interface, ready, target=120):
    page = pg.Surface((960, 560))
    page.fill(BG)
    pg.draw.rect(page, "#16344a", (34, 25, 43, 43), border_radius=13)
    pg.draw.rect(page, MINT, (43, 36, 25, 17), width=2, border_radius=4)
    pg.draw.line(page, MINT, (49, 57), (61, 57), width=2)
    text(page, TITLE, 90, 46, 22)
    text(page, "F11  全屏     Esc  返回 / 退出", 677, 46, 16, DIM)
    pg.draw.line(page, "#213349", (34, 90), (926, 90))
    pg.draw.circle(page, MINT if ready else "#f4bc76", (61, 145), 5)
    text(page, status, 80, 144, 18, MINT if ready else "#f4bc76")
    text(page, name, 53, 210, 53)
    text(page, "在 iPhone 上打开控制中心", 56, 297, 23)
    text(page, "轻点「屏幕镜像」，选择上方名称。", 56, 339, 21, DIM)
    text(page, "手机和电脑需要连同一个可信 WiFi。", 56, 382, 18, DIM)
    text(page, f"协商上限 {target} FPS   ·   F 切换 60 / 120 后再连接", 56, 422, 17, MINT)
    # Illustration of the iOS Screen Mirroring control.
    pg.draw.circle(page, "#10273a", (734, 277), 151)
    pg.draw.circle(page, "#193a4b", (734, 277), 129, 1)
    pg.draw.rect(page, "#99aefb", (659, 222, 116, 83), width=6, border_radius=15)
    pg.draw.rect(page, "#10273a", (695, 248, 124, 94), border_radius=18)
    pg.draw.rect(page, MINT, (699, 252, 116, 84), width=6, border_radius=15)
    pg.draw.rect(page, "#112639", (35, 464, 890, 65), border_radius=16)
    text(page, interface, 56, 496, 17, TEXT)
    text(page, "N  切换网卡     R  重试", 713, 496, 16, MINT)
    return page


def recent_count(stamps, now):
    return sum(now - 1 < t <= now for t in stamps.copy())


def max_gap(stamps, now):
    recent = [t for t in stamps.copy() if now - 3 <= t <= now]
    if len(recent) < 2:
        return "--"
    return str(round(1000 * max(b - a for a, b in zip(recent, recent[1:]))))


class Meter:
    def __init__(self):
        self.rows = deque()
        self.presents = deque(maxlen=600)

    def add(self, stamp, arrival, source):
        self.presents.append(stamp)
        self.rows.append((stamp, stamp - arrival, stamp - source if source is not None else None))

    def read(self, now):
        while self.rows and self.rows[0][0] <= now - 1:
            self.rows.popleft()
        def median(i):
            values = [x[i] for x in self.rows if x[i] is not None]
            return f"{statistics.median(values)*1000:.1f}" if values else "--"
        return len(self.rows), median(1), median(2)


class Link:
    def __init__(self, interface):
        self.events = queue.SimpleQueue()
        self.latest = Playout()
        self.settings = Session()
        self.interface = interface
        self.status = "正在启动局域网接收…"
        self.ready = False
        self.rx = None
        if not interface:
            self.status = "没找到局域网地址，连接 WiFi 后按 R"
            return
        _, net.BIND_HOST, net.SUBNET = interface
        self.rx = Receiver(self.settings, self.latest.push,
                           lambda event, info: self.events.put(event))
        self.rx.start()

    def stop(self):
        if self.rx:
            self.rx.stop()


def run():
    pg.display.init()
    pg.font.init()
    # This is a shortcut-driven receiver, not a text field. Leaving SDL text
    # input enabled can let a Chinese IME consume plain letter shortcuts.
    if hasattr(pg.key, "stop_text_input"):
        pg.key.stop_text_input()
    window = Window(f"{TITLE} {__version__}", size=(960, 560), resizable=True)
    window.minimum_size = (720, 420)
    renderer = Renderer(window, vsync=False)
    renderer.draw_color = (5, 10, 18, 255)
    interfaces = networks()
    index = 0
    link = Link(interfaces[0] if interfaces else None)
    full = muted = False
    show_stats = True
    details = False
    diagnostic = None
    meter = Meter()
    video = panel = bar = None
    redraw = True
    tick = 0
    last_click = -1
    try:
        while True:
            now = time.perf_counter()
            for e in pg.event.get():
                if e.type == pg.QUIT:
                    return
                if e.type in (pg.WINDOWRESIZED, pg.WINDOWEXPOSED):
                    redraw = True
                key = normalized_key(e)
                if key == pg.K_ESCAPE and not full:
                    return
                double = False
                if e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
                    double = now - last_click < .32
                    last_click = -1 if double else now
                if double or key in (pg.K_F11, pg.K_ESCAPE):
                    full = not full
                    if full:
                        window.set_fullscreen(desktop=True)
                    else:
                        window.set_windowed()
                    redraw = True
                if key == pg.K_f and link.ready and not video:
                    link.settings["fps"] = 60 if link.settings["fps"] == 120 else 120
                    panel = None
                if key in (pg.K_n, pg.K_r) and not video:
                    if link.rx and not link.ready and link.status.startswith("正在启动"):
                        continue
                    target = link.settings["fps"]
                    link.stop()
                    interfaces = networks()
                    index = ((index + 1) if key == pg.K_n else 0) % max(1, len(interfaces))
                    link = Link(interfaces[index] if interfaces else None)
                    link.settings["fps"] = target
                    muted = False
                    panel = None
                if key == pg.K_b:
                    link.latest.toggle()
                    tick = 0
                if key == pg.K_d:
                    details = not details
                    show_stats = True
                    tick = 0
                if key == pg.K_h:
                    show_stats = not show_stats
                    redraw = True
                if key == pg.K_m and link.rx:
                    muted = not muted
                    link.rx.set_muted(muted)
                    tick = 0

            while not link.events.empty():
                event = link.events.get()
                if event == "listening":
                    link.ready = True
                    link.status = "等待 iPhone 连接"
                elif event == "connecting":
                    link.status = "正在连接 iPhone…"
                elif event in ("paused", "mirror_stopped", "error", "decrypt_error"):
                    video = None
                    meter = Meter()
                    link.latest.clear()
                    link.status = {"paused": "手机已暂停", "mirror_stopped": "等待 iPhone 连接",
                                   "error": "发布失败，请检查防火墙后按 R",
                                   "decrypt_error": "未收到兼容画面，请重新连接" }[event]
                    link.ready = event not in ("error", "decrypt_error")
                panel = None

            fresh = False
            item = link.latest.take(time.perf_counter())
            if item is not None:
                pixels, arrival, remote = item
                height, width = pixels.shape[:2]
                surface = pg.image.frombuffer(pixels, (width, height), "RGB")
                if video is None or (video.width, video.height) != (width, height):
                    video = Texture.from_surface(renderer, surface)
                    tick = 0
                else:
                    video.update(surface)
                fresh = redraw = True
            if not video and not panel:
                label = "请检查网络"
                if link.interface:
                    label = f"{link.interface[0][:24]}    /    {link.interface[1]}"
                page = waiting(link.status, link.settings["name"], label, link.ready, link.settings["fps"])
                panel = Texture.from_surface(renderer, page)
                redraw = True
            if video and now >= tick:
                now = time.perf_counter()
                fps, local, total = meter.read(now)
                decoder = link.rx.decoder
                incoming = recent_count(decoder.arrivals, now)
                decoded = recent_count(decoder.completions, now)
                line = (f"  {video.width}×{video.height}   收到 {incoming}   解码 {decoded}   提交 {fps} FPS"
                        f"   投屏估计 {total} ms   电脑 {local} ms   B {'平滑' if link.latest.smooth else '低延迟'}   D 详情  ")
                bar = Texture.from_surface(renderer, font(16).render(line, True, MINT, BG))
                if details:
                    more = (f"  协商上限 {link.settings['fps']}   近 3 秒最长间隔    收帧 {max_gap(decoder.arrivals, now)} ms"
                            f"    提交 {max_gap(meter.presents, now)} ms"
                            f"    解码队列 {decoder.q.qsize()}    错误 {decoder.errors}  ")
                    diagnostic = Texture.from_surface(renderer, font(16).render(more, True, TEXT, BG))
                tick = now + .25
                redraw = True
            if redraw:
                renderer.clear()
                texture = video or panel
                dest = pg.Rect(0, 0, texture.width, texture.height).fit(pg.Rect((0, 0), window.size))
                texture.draw(dstrect=dest)
                if video and show_stats and bar:
                    bar.draw(dstrect=pg.Rect(10, 10, bar.width, bar.height))
                    if details and diagnostic:
                        diagnostic.draw(dstrect=pg.Rect(10, 14+bar.height, diagnostic.width, diagnostic.height))
                renderer.present()
                if fresh:
                    meter.add(time.perf_counter(), arrival, remote)
                redraw = False
            else:
                time.sleep(.001 if video else .005)
    finally:
        link.stop()
        font.cache_clear()
        pg.quit()


if __name__ == "__main__":
    run()
