# Testing notes

This document separates automated tests, synthetic stream tests, and real-device validation. They must not be conflated in release notes or marketing copy.

## Automated tests

Run from the repository root on Windows:

```powershell
.venv\Scripts\python.exe -m compileall -q app build
Set-Location app
..\.venv\Scripts\python.exe -m unittest -v
```

The default suite covers:

- AirPlay timing-sample conversion and expiry;
- presented-frame accounting;
- same-subnet scope checks;
- deterministic mDNS TXT-record construction;
- smooth and low-latency pacing;
- burst arrival handling;
- decoder backpressure without dropping H.264 reference frames;
- recent frame counts and maximum gaps;
- advertised 60 FPS / 120 FPS display offers.

The live mDNS discovery test is opt-in because CI and sandboxed environments may block multicast:

```powershell
$env:XIAOGUANGCAST_NETWORK_TESTS = "1"
..\.venv\Scripts\python.exe -m unittest -v
```

## Synthetic stream results recorded for the prototype

These results were recorded before the clean open-source tree was prepared. They are useful regression evidence, not a real-device guarantee.

### 120 FPS synthetic source

- Linux virtual display.
- Pre-encoded 1920×1080 H.264 dynamic test image.
- Local encrypted mirroring simulation sending 120 packets per second for 9 seconds.
- Received: 1080 packets.
- Decoded: 1080 frames.
- Presented: 1072 frames.
- Average over the target duration: approximately 119.1 FPS.
- Median computer processing time: 20.4 ms.
- Not tested: real Wi-Fi, a Windows display, a physical iPhone, audio, or end-to-end latency.

### 60 FPS synthetic source

- 540 compressed frames sent in bursts of three.
- Smooth mode presented 537 frames in each of two runs.
- Display intervals over 33 ms: 20 and 27, compared with 170 in the earlier immediate mode.
- Median computer processing time increased from 10.3 ms to 25.1 ms and 25.6 ms.
- Approximate presented rates by first-to-last frame time: 59.13 FPS and 57.12 FPS.
- Not tested on the target user's physical devices.

### Earlier loopback checks

- Discovery, address scope, clock conversion, and counters were tested.
- Two simulated mirroring sessions covered handshake, fullscreen toggling, disconnect, and reconnect.
- A 15-second 1920×1080 dynamic-source stress test delivered 900 frames, decoded 900, and presented 894.
- Audio playback was not validated in that environment because PortAudio was unavailable.

## First real-device result (2026-12-13)

- Sender: physical iPhone without a 120 Hz display; exact model and iOS version were not recorded in the public notes.
- Receiver: Windows PC on home Wi-Fi, running 1.2.0-alpha.1 from source with Python 3.12.
- Advertised cap during the measured connection: 120 FPS. This does **not** validate 120 FPS sending because the phone is not a 120 Hz model.
- Mirrored video size: 500×1080.
- Short scrolling/home-screen session counters:
  - received 55–56;
  - decoded 56;
  - presented 55–57 FPS;
  - computer processing median about 15.9–24.0 ms;
  - maximum recent receive and present gaps: 50 ms;
  - decoder queue: 0;
  - errors: 0.
- The end-to-end estimate displayed `-- ms`, so no screen-to-screen latency claim is made.
- Keyboard finding: on that PC, plain letter shortcuts only worked with Ctrl held. Alpha.2 disables SDL text input and adds scancode/character fallbacks; confirmation on the affected PC is still pending.

This is evidence that discovery, connection, decoding, and presentation work on one real setup near 60 FPS. It is not a stability guarantee.

## Real-device validation still required

Before claiming stable 60 FPS or any 120 FPS support, record at least:

| Area | Required evidence |
| --- | --- |
| Devices | iPhone model, iOS version, Windows version, CPU/GPU |
| Display | Resolution, refresh rate, windowed/fullscreen state |
| Network | Band, router/AP, PC wired or wireless, distance, interference |
| Content | Static screen, fast scrolling, local 60 FPS video, game if applicable |
| Duration | At least 10 minutes for stability, plus reconnect cycles |
| Counters | Received, decoded, presented, decoder queue, errors |
| Latency | UI estimate plus an external camera method if claiming screen-to-screen latency |
| Audio | Presence, sync, mute, disconnect behavior |
| Failure modes | AP isolation, wrong interface, firewall prompt, protected content, sleep/wake |

A static iPhone screen may legitimately send fewer frames. Frame-rate tests should use continuously changing content.

## Security validation still required

- Earlier unsigned binaries triggered Defender machine-learning detections named `Trojan:Script/Wacatac.B!ml` (ZIP) and `Trojan:Win32/Ulthar.A!ml` (EXE). The `!ml` suffix indicates heuristic classification, not proof of either safety or malware.
- The remaining old ZIP matched the private source-branch file size, its SHA-256 was recorded privately, and it was deleted without being opened or run.
- The clean 47-file source tree passed a Defender custom scan with no active threats, and its hashed Python dependencies installed successfully.
- Scan any newly built artifact and publish its SHA-256 checksum before distribution.
- Prefer code signing and reproducible builds before public binary distribution.
- Test that another subnet cannot connect.
- Test malformed RTSP, plist, RTP, audio, and video inputs for crashes and unbounded memory use.
- Confirm no screen contents, pairing keys, or session secrets are written to disk or logs.
