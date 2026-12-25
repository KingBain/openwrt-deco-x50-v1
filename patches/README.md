# Patch provenance

[Oein's Build 2 patch](https://github.com/Oein/Deco-X50-Firmware-Unpack/tree/7e5e423d26c5c22109693451f7c20bdd22b55eb7/openwrt)
is fetched by digest at build time. See [inputs](../config/x50/lock.json)
and [Canadian differences](../config/x50/README.md). The DTS declares
GPL-2.0-or-later OR MIT. Review the remaining changes, particularly switch
code referencing the Realtek SDK, before redistribution or upstream submission.
No vendor board files or third-party patch copies are included here.
Retire the patch when upstream support covers the required features.

The 25.12 adapter reuses only the verified driver hunks and selected additive
blocks. The factory and inactive-slot hooks are adapted from the GPL OpenWrt
[IPQ50xx base files](https://github.com/openwrt/openwrt/tree/b3d6d595fff76fd42be7333f0e6dba2ffa1295d2/target/linux/qualcommax/ipq50xx/base-files).
The stable ESS mapping follows [OpenWrt's IPQ5018 reference](https://github.com/openwrt/openwrt/blob/9b2171e9c4934faed2e074f9075c26686b55b505/target/linux/qualcommax/files/arch/arm64/boot/dts/qcom/ipq5018-gl-b3000.dts).
