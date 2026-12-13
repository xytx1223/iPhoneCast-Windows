# Security policy

## Supported versions

iPhoneCast is currently pre-release software. Security fixes are applied to the latest development version only.

| Version | Supported |
| --- | --- |
| 1.2.0-alpha.x | Latest alpha only |
| Earlier private builds | No |

## Reporting a vulnerability

Please report suspected vulnerabilities privately through GitHub's **Report a vulnerability** / private vulnerability reporting feature for this repository once it is enabled.

Do not open a public issue for an unpatched vulnerability. Do not include passwords, pairing keys, access tokens, private IP addresses, packet captures containing private content, or screen recordings in a report unless the maintainer explicitly asks for a redacted sample.

A useful report includes:

- affected version or commit;
- Windows, iPhone, and iOS versions;
- whether the receiver was reachable from the same subnet or another network;
- minimal reproduction steps;
- expected and actual behavior;
- redacted logs, if available.

## Known security boundaries

- Run the receiver only on a trusted home LAN.
- Do not expose it through port forwarding, a public IP address, or public Wi-Fi.
- The current version has no user authentication. Same-subnet filtering reduces exposure but does not authenticate a sender.
- Session identity and keys are generated in memory and are not intentionally written to disk.
- Screen contents are not intentionally saved.
- Unsigned binaries can trigger operating-system warnings. A warning should be investigated, not bypassed by disabling security software.

## Binary safety

Until a signed, reproducible release process is in place, source code is the preferred distribution form. Any future binary release should include SHA-256 checksums, build provenance, dependency hashes, and clear signing status.
