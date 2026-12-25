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

## Full build for one permanent installation

Run `bash scripts/build-x50.sh /absolute/path/to/checkout full` in a second
clean checkout with squashfs-tools installed. This keeps Oein's original
NAND, factory-data, Ethernet, calibration and dual-slot hooks. It builds a
NAND-capable initramfs FIT for temporary use, a SquashFS sysupgrade.bin
for the proposed single installation from RAM and subsequent upgrades,
and a raw factory.ubi for inspection. Never submit these to TP-Link's UI.
The PR #11 RAM-only profile has NAND disabled and cannot install the image.

Only the two ath11k board files are read from the pinned Build 2 sysupgrade
archive. Verify the archive and both files against lock.json, including
a second check inside the rebuilt sysupgrade. The stock log showed US country
selection on both bands and 128 KiB board data per band. This does not prove
the US reference files match this unit. Check them against stock before
enabling wireless. Keep the unit's own ART intact. Country defaults to CA,
SSIDs start disabled and root password login is locked. Verify console
access and set an individual password before using LuCI. No shared credentials.

CI checks the 42 MiB slot ceiling, UBI magic, upgrade metadata and contents.
A size check cannot establish usable space after bad blocks and UBI overhead.
PR builds still compile and verify both profiles. Full firmware downloads
are opt-in. After reviewing redistribution rights for the bundled radio data,
choose **Actions → X50 RAM and persistent builds → Run workflow**, select the
reviewed ref and check **Upload unencrypted full firmware**. Leave it unchecked
to retain only the usual reports and restricted RAM artifact.

The seven-day `x50-full-review-<run>-<attempt>` ZIP is readable by anyone
with repository read access, including signed-in users on a public repo.
Extract it to an empty folder and run from the extracted root.

~~~sh
sha256sum -c x50-report/SHA256SUMS
~~~

Compare with the run summary. No installation approval is implied. Before
using the full FIT, review automatic UBI attachment and factory mounts.
Verify backups, recovery, active slot and target independently. The inherited
handler selects a destination from the kernel command line and changes
tp_boot_idx before writing it. A RAM boot may lack the active slot marker.
Stop on ambiguity. Review the exact procedure and hash with the operator.
Keep vendor files out of git and review redistribution rights before release.

## Mesh-capable AP defaults for the full build

The full seed selects `wpad-mbedtls` at the locked OpenWrt revision. The
build checks the resolved selection and requires exactly that wpad variant
in the image manifest. Keep the bundled wireless stack together. Installing
newer snapshot packages on the previous build mixed library versions and
both wireless daemons crashed. The exact crash cause remains unconfirmed.

| Boot context | Expected behaviour |
| --- | --- |
| Restricted RAM | Existing restrictions, no radio setup or persistent AP changes |
| Full RAM installer | Original two LAN jacks and one WAN jack, existing installer addressing |
| Fresh persistent configuration | All three jacks on LAN VLAN 1, tagged CPU port 6, management via DHCP on br-lan. LAN DHCP serving, RA and NDP proxy disabled |
| Upgrade retaining network settings | Existing network and DHCP settings remain authoritative. Inspect retained wireless settings before boot because previously enabled mesh interfaces may start |

Board detection checks for SquashFS at / or /rom because OpenWrt can cache
the board before mounting the overlay. The preinit hook checks for retained
network settings after restoration and before default configuration.
No SSIDs, mesh secrets, fixed addresses or household VLAN policies ship in
the image. Keep a single uplink. For fresh setups, use an isolated DHCP
server and check its leases for the management address. Set a unique root
password at the console before SSH or LuCI. Verify all jacks, absence of
downstream DHCP offers and RA, and both daemon logs before joining a LAN.

After hardware and calibration review, test one encrypted 5 GHz mesh link
on the spare. Verify a stable mesh interface with iw dev, peer establishment
with `iw dev <mesh-interface> station dump`, and client DHCP across the link.
VLAN transport, isolation and roaming still require separate configuration
and hardware tests. Do not install APKs from rolling feeds to enable mesh.
