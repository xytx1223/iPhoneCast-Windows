# Release checklist

Do not publish a binary release until every required item below is complete or explicitly waived in the release notes with a clear risk statement.

## Source readiness

- [ ] Repository contains no private notes, personal domains, email addresses, IP addresses, tokens, keys, logs, recordings, or downloaded dependencies.
- [ ] `LICENSE`, `THIRD_PARTY.md`, and bundled dependency licenses are present and accurate.
- [ ] Version number is updated consistently in code, README files, and `CHANGELOG.md`.
- [ ] README claims match measured real-device evidence.
- [ ] Screenshots contain no notifications or private content.
- [ ] Git history is clean and does not contain private repositories or personal commit metadata that should not be public.

## Automated verification

- [ ] `python -m compileall -q app build` passes.
- [ ] Unit tests pass on Windows with Python 3.12 x64.
- [ ] Opt-in mDNS discovery test passes on a real LAN.
- [ ] Simulated session test passes.
- [ ] Dependency hashes match the exact Windows x64 wheels used for the release.
- [ ] Source archive is generated from the tagged tree and inspected file by file.

## Real-device verification

- [ ] At least one physical iPhone and Windows PC complete a 10-minute mirroring session.
- [ ] Fast scrolling and continuously changing 60 FPS content are tested.
- [ ] Received, decoded, and presented counters are recorded.
- [ ] Audio, mute, fullscreen, rotation, disconnect, and reconnect are tested.
- [ ] Wrong-interface and firewall-denied cases produce understandable behavior.
- [ ] A second subnet cannot connect.
- [ ] 120 FPS wording is supported by physical-device evidence or removed from release claims.

## Binary safety

- [ ] Earlier Windows security warning is reproduced, identified, and resolved or explained with evidence.
- [ ] Release binary is built from the tagged source in a clean environment.
- [ ] Build inputs, compiler, Python version, and dependency hashes are recorded.
- [ ] Binary is code-signed, or the release clearly states that it is unsigned.
- [ ] SHA-256 checksums are published beside every downloadable file.
- [ ] Downloaded release files are scanned after upload and compared with local hashes.
- [ ] No instruction tells users to disable Defender, SmartScreen, or firewall protection.

## GitHub repository settings

- [ ] Repository description and topics are set.
- [ ] Private vulnerability reporting is enabled.
- [ ] Issue templates and pull-request template are present.
- [ ] Branch protection requires CI for the default branch.
- [ ] Release assets are uploaded to GitHub Releases, not committed to Git.
- [ ] Old private builds and archives are not attached to the public release.
- [ ] Maintainer account has strong authentication enabled.

## Release notes

- [ ] Supported Windows, iPhone, and iOS versions are stated only where tested.
- [ ] Known limitations and security boundaries are visible near the download links.
- [ ] Frame-rate claims distinguish received, decoded, presented, and display refresh.
- [ ] Upgrade and rollback instructions are included.
- [ ] Checksums and signing status are included.
