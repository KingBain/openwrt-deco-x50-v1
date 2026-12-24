# Image layout and unresolved flash map

All offsets below are byte positions in the [recovery ZIP member](stock-sources.json)
for 1.2.2 only. Never use them as device addresses. No physical partition
boundaries have been established for the Canadian spare.

| Recovery member observation | Evidence |
| --- | --- |
| UBI image | 246 consecutive headers from 0x1814 at 0x20000 intervals |
| Within each block | VID header at 0x800 and data at 0x1000 |
| Volume table | First two blocks carry the layout volume |
| ID 0, kernel | 50 reserved, 35 present. First FDT marker at 0x42814 |
| ID 1, ubi_rootfs | 209 reserved, 209 present. SquashFS marker at 0x4a2814 |

The inspector reads the first volume table and checks block headers and
logical numbering for this exact archive. Reserved counts describe volume
capacity in that image. Neither the actual NAND geometry nor available
space for an OpenWrt build follows from those counts.

## Evidence required before installation design

| Unknown on actual CA v1.0 | Evidence to collect in issues 2 and 5 |
| --- | --- |
| NAND type, page/erase sizes, ECC, OOB and bad-block handling | Chip marking and read-only stock detection logs |
| Partition map, UBI volumes, boot slots and fallback | Stock boot log, partition listing, volume metadata and boot policy |
| Bootloader, environment, factory data, radio calibration and identity | Locate and exclude protected regions, verify offline backups |
| First installation | Confirm accepted format, signing requirements, board match, allowed destinations, usable sizes and recovery before selecting factory or equivalent |
| Sysupgrade | Establish profile metadata, compatibility rejection, slot handling, volume limits and configuration retention from confirmed geometry |

No write targets or supported installation images are defined at this stage.
