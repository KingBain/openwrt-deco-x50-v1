# X50 v1 Canadian compile test

Our native Actions job applies [Oein Build 2](https://github.com/Oein/Deco-X50-Firmware-Unpack/releases/tag/deco-x50-v1-r37324.2)
to the author's OpenWrt snapshot r37324. [The lock](lock.json) pins both commits,
the patch SHA-256 and five downstream feed revisions. Oein fetched moving feeds.
We selected the last commits available at the base commit time (2026-10-15
12:57:38 UTC) from the OpenWrt mirrors. A byte-identical release is not expected.

Use a fresh disposable checkout at the OpenWrt SHA in lock.json and run
`bash scripts/build-x50.sh /absolute/path/to/checkout` from the project root.
The script downloads the patch, verifies it before application, applies the
Canadian RAM restrictions, verifies feed checkouts, selects LuCI and the switch
driver and builds the initramfs. Actions retains the configuration, manifest,
input lock, image size and checksum. For same-repository PRs and manual runs, a separate seven-day experimental RAM artifact contains only the initramfs FIT, SHA256SUMS and a warning. Extract it and verify the image against the run summary before use. Never flash the ITB.

## Reuse and remaining checks

| Oein evidence | Canadian build | Next check |
| --- | --- | --- |
| Working wired jacks, top two LAN and bottom WAN | Reuse DTS, RTL8367S-VB driver, ARL table and port mapping | Confirm silicon ID and jack mapping on spare |
| Stable eth0 MAC from factory data | Retain network fix. NAND and factory preinit are disabled, so the label MAC is unavailable | Verify safe factory access before relying on the MAC fix |
| Dual-band Wi-Fi with US board files | Keep radio definitions disabled, omit proprietary files, set country CA | Verify local board data, calibration and regulatory behaviour |
| Flash boot, persistent settings and alternating sysupgrade slots | Keep upstream implementation pinned for later review. Exclude UBI images, upgrade hook and environment edits from RAM build | Confirm partitions, backup and recovery under issue 5 |

Oein's results establish a reference for these features. Concentrate local
tests on board differences, our changes and the AP/VLAN requirements. The
author's release notes describe an open WLAN and empty root password. We skip
that Wi-Fi setup and lock the root password in this RAM test build.
LuCI is compiled but this configuration has no password login. Review access,
boot arguments, early writes and RAM loading before hardware testing.

Preserve the separate stable-release monitor in upstream.json. Updating that
file does not change the X50 snapshot. To move the build, review and update
lock.json and repeat the patch, feed, build and hardware checks.
