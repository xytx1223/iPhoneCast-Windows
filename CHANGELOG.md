# Changelog

All notable changes to iPhoneCast will be documented in this file.

## Unreleased

## 1.2.0-alpha.2

### Fixed

- Disabled SDL text input in the receiver window and added scancode/character fallbacks for shortcuts, after a Windows setup only delivered plain letter shortcuts when Ctrl was held. This needs confirmation on the affected PC.

### Tested

- First documented physical-device session: a non-120 Hz iPhone mirrored over home Wi-Fi to Windows at 500×1080. With a 120 FPS advertised cap, counters showed about 55–56 received/decoded and 55–57 presented FPS, 50 ms maximum recent frame gaps, an empty decoder queue, and zero errors.
- The clean source tree passed a Defender custom scan with no active threats. Earlier unsigned binaries triggered `Trojan:Script/Wacatac.B!ml` and `Trojan:Win32/Ulthar.A!ml` machine-learning detections; the remaining old ZIP was deleted after its hash was recorded.

### Changed

- Prepared a clean, source-only open-source tree without private notes, downloaded dependencies, Python runtimes, EXE files, or release archives.
- Added Chinese and English documentation, contribution guidance, a security policy, issue templates, CI, testing notes, and a release checklist.
- Made the mDNS discovery integration test opt-in and added deterministic discovery TXT-record tests.
- Moved the canonical GPL license and third-party notices to the repository root while keeping them in generated source and portable packages.

### Known limitations

- No public binary release yet.
- Real-device behavior still needs a broader compatibility matrix and longer stability sessions; 120 FPS has not been tested with a 120 Hz iPhone.
- The exact cause of Defender machine-learning detections for earlier unsigned binaries remains unresolved.
- The receiver has no user authentication and must only be used on a trusted LAN.

## 1.2.0-alpha.1

Initial pre-release prototype prepared for open-source review.

### Added

- Windows AirPlay screen-mirroring receiver with a Chinese UI.
- Network-interface selection and same-subnet connection restriction.
- Separate received, decoded, and presented frame counters.
- Smooth and low-latency presentation modes.
- Advertised 60 FPS / 120 FPS capability switching.
- Ephemeral receiver identity and in-memory session keys.
- Unit tests for timing, pacing, backpressure, discovery records, and frame accounting.
