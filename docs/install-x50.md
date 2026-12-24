# Deco X50(CA) v1.0 · first installation from Windows

**Review draft for [PR #12](https://github.com/KingBain/openwrt-deco-x50-v1/pull/12), commit `4669fa7`. Complete section 1 only for now.** The goal is one permanent installation. A temporary RAM boot provides the installer. Keep the other units on stock.

| File in the full bundle | Use |
| --- | --- |
| `*-initramfs-uImage.itb` | Temporary installer via UART and TFTP. It has NAND access. |
| `*-squashfs-sysupgrade.bin` | Proposed first installation from the running installer, then future upgrades |
| `*-squashfs-factory.ubi` | Raw UBI for inspection only. Keep it out of TFTP. |

**Never upload any of these to the Deco app or TP-Link web UI.** The separate experimental RAM artifact and PR #11 have NAND disabled. Their ITB filenames can be identical to the full installer. Start with an empty TFTP folder.

## 1. Prepare and verify on the PC

1. Wait for the [full job](https://github.com/KingBain/openwrt-deco-x50-v1/actions/runs/51668138987/job/159713569069) to succeed. Download the seven-day `x50-full-review-51668138987-1` artifact from the [run](https://github.com/KingBain/openwrt-deco-x50-v1/actions/runs/51668138987). If rerun, match the attempt number and its summary.
2. Extract the ZIP to a new private folder. Put [age.exe for Windows](https://github.com/FiloSottile/age/releases) and the operator's private `x50-build-12.txt` in that folder. Keep it outside TFTP, Git and shared folders.
3. Open PowerShell there. Run one line at a time. Stop on any error. Match the first hash against the encrypted file hash in the full job summary before decrypting.

~~~powershell
Get-FileHash .\x50-full.tar.age -Algorithm SHA256
.\age.exe -d -i .\x50-build-12.txt -o x50-full.tar .\x50-full.tar.age
tar.exe -xf .\x50-full.tar
Get-Content .\x50-report\SHA256SUMS
$images = '.\bin\targets\qualcommax\ipq50xx'
Get-ChildItem $images -File | Get-FileHash -Algorithm SHA256 | Format-List Hash,Path
~~~

Compare all three file hashes with both SHA256SUMS and the full job summary, ignoring case. Keep that summary and the build report. Missing files, unexpected filenames or mismatched hashes mean stop.

**Hold before booting the full ITB.** The [pinned port](https://github.com/Oein/Deco-X50-Firmware-Unpack/tree/7e5e423d26c5c22109693451f7c20bdd22b55eb7/openwrt) attaches factory UBI before mounting UBIFS read-only. Attachment itself can change flash. Review early writes and arrange a safe backup path first. The [Canadian recovery package](recovery.md) is older than installed stock 1.11.1, which carries a downgrade warning. Confirm a viable restoration route for this revision. Returning from a RAM boot alone does not prove restoration.

## 2. Establish the stock slot and boot the installer after review

- Use the isolated spare, stable power, the existing 1.8 V UART setup and PuTTY at 115200, 8N1, no flow control, local echo off. Keep UART VCC disconnected. Log privately.
- Capture a normal stock boot. The earlier stock log showed `ubi.mtd=rootfs` (slot 0). Confirm that remains true. On the next power-up interrupt U-Boot with `tpl`. At `IPQ5018#` run `printenv tp_boot_idx`. Require 0 for this procedure. Stop if missing, different or inconsistent. Preserve the output privately.
- Disconnect the PC from other networks. Connect directly to a top or middle LAN jack. Set Ethernet to `192.168.1.2/24`, no gateway. Bind the TFTP server to that adapter. Copy only the verified full ITB into the empty TFTP root as `x50-full.itb`.
- At U-Boot use the [reference RAM sequence](https://github.com/Oein/Deco-X50-Firmware-Unpack/blob/7e5e423d26c5c22109693451f7c20bdd22b55eb7/openwrt/README.md). Never save environment changes during RAM testing.

~~~text
setenv ipaddr 192.168.1.1
setenv serverip 192.168.1.2
tftpboot 0x44000000 x50-full.itb
~~~

Require a successful transfer and exact byte count from the full report. Ignore any old size from PR #11. Only then enter `bootm 0x44000000`. Stop on FIT errors, reboot loops or a missing shell. Press Enter in PuTTY after Linux starts.

## 3. Check the running installer and protect stock

At the OpenWrt shell run each command separately.

~~~sh
ubus call system board
cat /proc/cmdline
cat /proc/mounts
cat /proc/mtd
fw_printenv tp_boot_idx
command -v ubinfo && ubinfo -a
dmesg | grep -Ei 'nand|ecc|bad block|ubi'
~~~

Require `tplink,deco-x50-v1`, a RAM root, a readable environment agreeing with U-Boot, and the expected partition map. Check both firmware slots are 0x02a00000 bytes each. Stop on missing NAND, CRC warnings, unreadable data, unexpected attachment or an uncertain slot. The RAM command line alone cannot identify the active stock slot.

If ubinfo is missing, inspect the UBI mappings under /sys/class/ubi before proceeding. After confirming RAM operation, run `passwd` over UART to set a temporary password. Verify SSH on the isolated link. On the console, use `dropbearkey -y -f /etc/dropbear/dropbear_ed25519_host_key` for an Ed25519 host key. Match the fingerprint to the PC prompt for the same key type. Do not bypass a changed-key warning.

**Backups are required before installation.** Use the reviewed backup method for all partitions, including both firmware slots, bootloader, environment, ART, factory and runtime data. Keep two private copies off-device with the partition map, sizes, checksums and ECC/bad-block notes. For example, for one confirmed partition, in Windows **Command Prompt** in a new private backup folder use

~~~bat
ssh -T root@192.168.1.1 "cat /dev/mtd0" > mtd0.bin
certutil -hashfile mtd0.bin SHA256
ssh -T root@192.168.1.1 "sha256sum /dev/mtd0"
~~~

Compare hashes and byte length with the partition listing. Repeat for each actual MTD number. Do not use Windows PowerShell text redirection for binary dumps. A logical MTD read omits OOB data. It cannot by itself prove a restorable NAND backup. Stop on any read error or mismatch. Never publish dumps or raw logs.

## 4. Stage the image and test compatibility

From the original PowerShell folder, use the verified full sysupgrade file. The legacy SCP option avoids needing SFTP on the router.

~~~powershell
$bin = Join-Path $images 'openwrt-qualcommax-ipq50xx-tplink_deco-x50-v1-squashfs-sysupgrade.bin'
scp.exe -O $bin root@192.168.1.1:/tmp/x50.bin
~~~

On the OpenWrt UART console, compare the following hash to the full job summary first. Then run the test and check its status immediately.

~~~sh
sha256sum /tmp/x50.bin
sysupgrade -T /tmp/x50.bin
echo $?
~~~

Require status 0 and no warnings. Never force an upgrade. This test checks image acceptance only.

**Stop for a separate decision on the exact SHA-256 and procedure.** The [platform handler](https://github.com/openwrt/openwrt/blob/b3d6d595fff76fd42be7333f0e6dba2ffa1295d2/target/linux/qualcommax/ipq50xx/base-files/lib/upgrade/platform.sh) with Oein's patch defaults to writing slot 1 unless it sees `ubi.mtd=rootfs_1`, which selects slot 0. A missing marker also selects slot 1. It sets `tp_boot_idx` **before** removing OEM volumes and writing the destination. An interruption can leave the wrong slot selected. Resolve any ambiguity before proceeding.

For this plan preserve confirmed stock slot 0 and write only slot 1. Require verified backups, a reviewed recovery path, known environment layout, valid image test, stable power and explicit operator approval. If any condition fails, leave flash alone.

## 5. Permanent write and first boot · blocked pending approval

Only after section 4 is signed off, the proposed single write command at the **OpenWrt shell** is `sysupgrade -n /tmp/x50.bin`. It discards configuration. Never enter this at U-Boot. Keep UART logging and power connected through the automatic reboot. SSH will disconnect.

1. Expect an unaided boot from `rootfs_1`. Check `cat /proc/cmdline`, `ubus call system board`, `mount` and `df -h /overlay`. Require flash-backed storage and a writable persistent overlay.
2. Set a new permanent password via UART with `passwd`. Verify LuCI at `http://192.168.1.1/` over isolated Ethernet. Verify the first two ports, identity and switch mapping. Leave SSIDs disabled until the reference radio files, local calibration and CA regulatory settings are verified. Configure encryption before enabling either band.
3. After a clean shutdown or completed reboot and an idle system, test cold boot without TFTP. Verify the password and a harmless saved setting survive. Record results using the [test template](test-record.md).
4. **Do not immediately run another upgrade.** The next normal upgrade from slot 1 targets slot 0 and can erase the remaining stock firmware.

## If startup fails

Keep the UART log. Do not repeatedly flash, erase NAND, format UBI or save guessed environment values. U-Boot may fall back on a kernel load failure. A loaded kernel that crashes may never trigger fallback. If the system hangs after the write, use the pre-reviewed UART recovery plan to select the confirmed intact stock slot. Stop if its identity or integrity is uncertain. OpenWrt failsafe can help with a bad configuration but cannot restore stock. No Canadian stock restoration has been demonstrated.
