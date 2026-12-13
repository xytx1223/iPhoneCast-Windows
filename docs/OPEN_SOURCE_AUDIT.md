# Pre-publication audit

Date: 2026-12-13

Scope: clean local source tree prepared from the private `iphone-wifi-cast` branch. This audit did not publish anything and did not inspect or redistribute old EXE/ZIP artifacts.

## Included

- Application source under `app/`.
- Build scripts under `build/`.
- GPL-3.0 license text and third-party attribution.
- Chinese and English README files.
- Security, contribution, testing, changelog, CI, and issue-template files.
- A generated waiting-screen image with no private content.

## Excluded

- Private shared notebook and all other files from the private repository.
- Old EXE files and ZIP archives, including the large portable bundle.
- Python runtimes, virtual environments, downloaded dependencies, caches, logs, and recordings.
- Personal domains, email addresses, server IP addresses, tokens, and private keys found in unrelated projects.

## Checks performed

- Compared fetched source file sizes with the private branch listing.
- Searched the clean tree for common personal identifiers, private-key markers, passwords, tokens, and secret assignments.
- Reviewed subprocess, network, launcher, bootstrap, and dependency-installation paths.
- Confirmed that session identity is generated with `secrets` and is not intentionally persisted.
- Confirmed that the UI selects a private LAN interface and that connection scope is restricted to that subnet.
- Ran Python bytecode compilation.
- Ran the unit suite in an isolated environment. Eleven tests passed; live mDNS discovery failed in the sandbox multicast environment and was converted to an opt-in integration test, with deterministic TXT-record tests added for the default suite.

## Findings requiring follow-up

1. **Unsigned binary warning unresolved.** An earlier EXE triggered a Windows security warning. The exact Defender threat name and file hash still need to be recorded and investigated.
2. **Real-device evidence incomplete.** Synthetic tests do not establish stable physical iPhone-to-Windows performance.
3. **No sender authentication.** Same-subnet filtering is useful but is not access control. Pairing confirmation or an allowlist should be considered.
4. **Bootstrap downloads dependencies.** The single-file launcher path creates a local environment and installs hashed Windows wheels from PyPI. This behavior must remain clearly documented and should be replaced or constrained for signed releases if it complicates trust.
5. **Protocol and trademark review needed.** The project adapts GPL AirPlay receiver code and implements FairPlay-related session handling. Maintainers should keep attribution complete, avoid implying Apple endorsement, and obtain qualified legal advice if distribution scale or commercial use changes.
6. **Malformed-input hardening needs more tests.** RTSP, plist, RTP, audio, and H.264 parsers should receive fuzz-like regression tests before a broad public binary release.

## Publication decision

The clean tree is suitable for continued local development and maintainer review. It should not be presented as a finished public release until the release checklist is complete, especially real-device validation and binary-safety investigation.
