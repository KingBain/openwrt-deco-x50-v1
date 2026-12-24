# Research record, 2026-12-24

## Primary sources

- TP-Link Canada [V1 downloads](https://www.tp-link.com/ca/support/download/deco-x50/v1/) and [V2 downloads](https://www.tp-link.com/ca/support/download/deco-x50/v2/). Match exact label and installed build before selecting files. No vendor image was tested.
- TP-Link [recovery FAQ](https://www.tp-link.com/uk/support/faq/2958/) distinguishes V1 and V1.2 and lists a special recovery prerequisite. The [Canadian FAQ](https://www.tp-link.com/ca/support/faq/2958/) also lists this prerequisite. See [recovery constraints](recovery.md) before drawing conclusions about the installed build.
- OpenWrt [security support policy](https://lists.openwrt.org/pipermail/openwrt-announce/2026-December/000091.html). Plan series migrations. A revision lock alone cannot provide ongoing security support.
- OpenWrt [stable profiles](https://github.com/openwrt/openwrt/blob/9b2171e9c4934faed2e074f9075c26686b55b505/target/linux/qualcommax/image/ipq50xx.mk) and [development profiles](https://github.com/openwrt/openwrt/blob/0db071da02c3a474f3740e6172c697c895598446/target/linux/qualcommax/image/ipq50xx.mk). Neither inspected target tree had a Deco X50 profile.

## Community evidence

- [Oein v1 documentation and patch](https://github.com/Oein/Deco-X50-Firmware-Unpack/tree/405c6402db23387d2bbc3ff5038a2ab166fcb6b3/openwrt). Reports physical testing and references US GPL material. The build expects external board data. Review licenses and the origin of switch code before importing anything.
- [EU v1 report](https://github.com/skin4ik123/deco-x50-perm-root-openwrt/blob/d65a0ba8b83a40b12ebe3d65cf87221229d1e621/README.md). Its RAM procedure changes persistent state. Excluded from our no-write workflow.
- [PoE v2 profile](https://github.com/ey3ball/openwrt/blob/270b92ad80879fac9547f64e6cbce3680b654eec/target/linux/mediatek/image/filogic.mk). Search for tplink_deco-x50-poe-v2.

## Patch applicability

Checked Oein's 0001 patch using Git without applying or executing it. SHA-256 was `d7fe4f612e517c4dfbbb4a11218b6b0f5467e78f55fe6373fb3e5d635e88f5bc`.

| OpenWrt commit | git apply --check |
| --- | --- |
| b3d6d595fff76fd42be7333f0e6dba2ffa1295d2 (author base) | Clean |
| 9b2171e9c4934faed2e074f9075c26686b55b505 (25.12.7) | Conflicts including profile, environment, Wi-Fi, network, preinit and upgrade |
| 0db071da02c3a474f3740e6172c697c895598446 (main snapshot) | Conflict in board.d/02_network |

To repeat, use clean checkouts at the listed commits. Set OEIN and OPENWRT to their absolute checkout paths.

```sh
sha256sum "$OEIN"/openwrt/0001-*.patch
git -C "$OPENWRT" rev-parse HEAD
git -C "$OPENWRT" apply --check "$OEIN"/openwrt/0001-*.patch
```

Patch context checks cannot establish buildability, driver compatibility or boot safety.
