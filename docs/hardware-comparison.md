# Board comparison, 2026-12-24

All non-Canadian rows are references. See [sources and revision checks](references.md). No measurements have been made on the Canadian unit.

| Device | Platform and storage | Networking | Decision |
| --- | --- | --- | --- |
| X50 v1.0 Canada | CA v1.0 label confirmed. IPQ50xx GPL target, actual SoC and flash pending PCB evidence | Switch variant and radios unknown | Target only |
| X50 v1, Oein | IPQ5018, 512 MiB RAM, ESMT F50D1G41LB 128 MiB SPI-NAND | RTL8367S-VB (0x6642), extif0 HSGMII, internal 2.4 GHz and QCN6102/6122 family 5 GHz | Closest board evidence |
| X50 v1 EU, skin4ik123 | IPQ5018, memory and flash unverified here | Classic RTL8367S (6367/00a0), extif1 | Different switch initialization reported |
| Ordinary X50 v2 | Separate vendor selector, internals unresolved | No matching source port verified | Do not infer from PoE |
| X50-PoE v2, ey3ball | MT7981B, MediaTek Filogic | MT7915 driver family | Exclude from Qualcomm port |
| Archer AX55 v1, upstream main | IPQ5018, mp03.3, 128 MiB NAND profile | IPQ5018/QCN6122 firmware | Compare FIT and radio integration only |
| GL-B3000, upstream 25.12.7 | IPQ5018, 128 MiB NAND profile | Different product | Stable target and build pattern only |

Oein reports U-Boot, unsigned FIT loading, 115200 8N1 at 1.8 V, reset GPIO33, RGB GPIO23/24/29 and switch reset GPIO39. None is confirmed for Canada. Board pad order, secure boot state, memory addresses, flash boundaries, calibration offsets, MAC storage and recovery remain open.

## Recommendation

Investigate a dedicated X50 v1 profile on qualcommax/ipq50xx. Start from upstream and review the v1 changes individually. If the switch differs, verify how to distinguish variants before choosing separate board definitions or runtime detection. Reusing the wrong switch initialization could leave all three jacks inaccessible.

Use 25.12.7 as the stable comparison baseline. The smaller main-branch conflict makes main a promising upstream development target. Check kernel and driver dependencies before deciding whether a stable backport is maintainable. Do not adopt the community build defaults (US country and open Wi-Fi without a key). Identify legitimate Canadian board data separately from per-unit calibration. Keep initial radios disabled.
