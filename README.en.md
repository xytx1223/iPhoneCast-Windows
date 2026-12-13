# iPhoneCast for Windows

[简体中文](README.md)

iPhoneCast is an open-source AirPlay screen-mirroring receiver for Windows. Put an iPhone and a Windows PC on the same trusted local network, then choose the receiver from the iPhone's built-in Screen Mirroring control. No iPhone app is required.

> **Status: 1.2.0-alpha.2, not yet released.**
>
> In one real-device test on 2026-12-13, a non-120 Hz iPhone mirrored over home Wi-Fi to Windows at 500×1080, with about 55–56 received/decoded frames and 55–57 presented FPS, an empty decoder queue, and zero errors. That was a short test on one setup; it does not prove stable 60 FPS everywhere or any 120 FPS support. Earlier unsigned binaries were blocked by Defender machine-learning heuristics for reasons not yet fully identified, so do not distribute those old binaries.

![iPhoneCast waiting screen](docs/assets/waiting-screen.png)

## Features

- Receive iPhone Screen Mirroring on Windows without an iPhone app
- Chinese UI with interface selection, fullscreen, and mute
- Separate counters for received video packets, decoded frames, and newly presented frames
- Latency estimates, decoder queue depth, and frame-interval diagnostics
- Smooth and low-latency presentation modes
- Advertised 60 FPS or 120 FPS capability; the sender, content, and network decide the actual rate
- Ephemeral receiver identity; pairing credentials are not stored on disk
- Connections are restricted to the selected interface's subnet by default

## Requirements

- Windows 10/11 x64
- Python 3.12 x64 when running from source
- iPhone and PC on the same trusted home LAN
- Client-to-client traffic and mDNS must be allowed; guest networks and AP isolation can hide the receiver

Only H.264 mirroring is currently handled. Protected video, some app content, and incompatible iOS versions may show a black screen or fail to connect.

## Run from source

From the repository root in PowerShell:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install --disable-pip-version-check --index-url https://pypi.org/simple --only-binary=:all: --require-hashes -r app\requirements.txt
.venv\Scripts\python.exe app\iphonecast.py
```

The hashes in `app/requirements.txt` are for Windows x64 packages. Do not disable Windows security features to run the program.

After startup:

1. Confirm that the displayed interface and LAN address are correct. Press `N` to switch interfaces and `R` to retry.
2. If Windows Firewall asks, allow **Private networks** only.
3. Open Screen Mirroring in iPhone Control Center and select “iPhoneCast”.
4. Stop mirroring on the iPhone, or press `Esc` on the PC.

## Keyboard shortcuts

| Key | Action |
| --- | --- |
| `F11` / double-click | Toggle fullscreen |
| `Esc` | Leave fullscreen or quit |
| `F` | Before connecting, switch the advertised cap between 60 and 120 FPS |
| `B` | Toggle smooth / low-latency mode |
| `D` | Toggle detailed diagnostics |
| `H` | Toggle the statistics bar |
| `M` | Mute / unmute |
| `N` | Switch network interface |
| `R` | Rescan interfaces and retry |

## Frame-rate counters

- **Received**: video packets received during the last second.
- **Decoded**: frames successfully decoded during the last second.
- **Presented**: new frames submitted to the display system during the last second.

Presented frames are not the same as physical display refreshes, and repeated redraws are not counted as new frames. Advertising 120 FPS only declares receiver capability; it does not force an iPhone to send at 120 FPS. See [docs/TESTING.md](docs/TESTING.md) for test records and limitations.

## Privacy and security

- Use only on a trusted home LAN. Do not port-forward the receiver or run it on public Wi-Fi.
- This version has no user authentication. Subnet restriction is not a substitute for pairing confirmation or access control.
- Screen contents are not saved. Session identity and keys are generated in memory.
- Notifications may appear on the PC; consider enabling Focus on the iPhone before mirroring.
- Report security issues privately as described in [SECURITY.md](SECURITY.md).

## Development

```powershell
.venv\Scripts\python.exe -m compileall -q app build
Set-Location app
..\.venv\Scripts\python.exe -m unittest -v
```

The mDNS discovery integration test is opt-in because it needs a working multicast environment:

```powershell
$env:XIAOGUANGCAST_NETWORK_TESTS = "1"
..\.venv\Scripts\python.exe -m unittest -v
```

Before any public binary release, complete [docs/RELEASE_CHECKLIST.md](docs/RELEASE_CHECKLIST.md). Do not commit EXE files, ZIP archives, Python runtimes, or downloaded dependencies to the source repository.

## Contributing

Bug reports, device compatibility reports, and code contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License and attribution

iPhoneCast is licensed under [GPL-3.0-only](LICENSE). The protocol layer includes and adapts code from other GPL-3.0 projects; see [THIRD_PARTY.md](THIRD_PARTY.md).

This project is not affiliated with, sponsored by, or endorsed by Apple Inc. AirPlay, iPhone, and related marks belong to their respective owners. Use the software only with devices and content you are authorized to use.
