# X50 patch ownership

Maintain the stable port here. The Git history records each change to the
board and the pinned stable release. Apply patches in the order specified in
[scripts/x50_stable.py](../scripts/x50_stable.py).

| Input | Used by | Purpose |
| --- | --- | --- |
| [010-board.patch](x50/010-board.patch) | Both | Device profile, ipq-wifi packaging, installer switch layout |
| [ipq5018-deco-x50-v1.dts](x50/ipq5018-deco-x50-v1.dts) | Both | Board description including stable ESS mapping |
| [020-persistent.patch](x50/020-persistent.patch) | Full | Factory MAC, ART calibration, boot environment mapping |
| [Local hooks and seeds](../config/x50/) | Profile specific | Factory mount, upgrade, AP behaviour and package choices |

## Provenance

The local DTS and board integration adapt [Oein's Build 2 port](https://github.com/Oein/Deco-X50-Firmware-Unpack/tree/7e5e423d26c5c22109693451f7c20bdd22b55eb7/openwrt)
for [OpenWrt 25.12.7](https://github.com/openwrt/openwrt/tree/9b2171e9c4934faed2e074f9075c26686b55b505).
The DTS retains its original SPDX notice. Its ESS section follows the GPL
[IPQ5018 reference](https://github.com/openwrt/openwrt/blob/9b2171e9c4934faed2e074f9075c26686b55b505/target/linux/qualcommax/files/arch/arm64/boot/dts/qcom/ipq5018-gl-b3000.dts).
The factory and inactive-slot hooks adapt the GPL OpenWrt
[IPQ50xx base files](https://github.com/openwrt/openwrt/tree/b3d6d595fff76fd42be7333f0e6dba2ffa1295d2/target/linux/qualcommax/ipq50xx/base-files).
Review upstream changes per release and retire local changes as official support lands.

## Remaining external inputs

The only external patch hunks applied are for rtl8367.h and rtl8367b.c.
Their Realtek SDK provenance still needs licensing review. The full profile
also extracts two verified ath11k board files from Oein's reference image.
Keep these third-party inputs private pending redistribution review.

By default CI fetches the originals. To build without Oein's repository or
release service, set X50_INPUTS_DIR to a private directory outside Git
containing the following original files. The same SHA-256 checks in
[lock.json](../config/x50/lock.json) apply. Missing or altered files stop
the build without a network fallback.

- `oein.patch` — the original Build 2 patch, renamed without changing its contents.
- `openwrt-qualcommax-ipq50xx-tplink_deco-x50-v1-squashfs-sysupgrade.bin` — full profile only.

This option still needs OpenWrt sources, feeds and package downloads.
The repository does not automatically archive those inputs.
