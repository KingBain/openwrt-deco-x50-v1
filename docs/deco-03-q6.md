# Deco-03 Q6 recovery trial

This full build keeps OpenWrt 25.12.7, the X50 PD1/PD3 mapping, Qualcomm
firmware, flash layout and full wpad. The incident did not establish a
firmware crash. This trial addresses recovery from one. No timed reboot or
Xiaomi watchdog is installed.

The source is [ADCDS v1, GPL v2](https://github.com/ADCDS/openwrt-xiaomi-ax3000t-rd03v2/tree/492a85d13569cf73f049db4f0a1d00b3e946910b)
for [issue 15](https://github.com/ADCDS/openwrt-xiaomi-ax3000t-rd03v2/issues/15).
The build verifies each patch by SHA-256 before staging it with its authorship.
Use q6.tar.gz under X50_INPUTS_DIR for an offline copy of the pinned GitHub
archive. The current build imports 0819, 0821–0825, 0918, 950, 954–958 and
960. Patch 0823 uses the stable probe's cached descriptor. See the
[ath11k patch inventory](../patches/README.md#recovery-series) for the
changes since this trial. The X50 opts into SMP2P restart acknowledgement. No foreign board
data, partition definitions, regulatory overrides or keys are used.

## LuCI trial

Use only the extracted squashfs-sysupgrade.bin from the deco-03-luci-q6
artifact on the X50 v1 running OpenWrt. Back up settings locally on
deco-03 first. In System → Backup / Flash Firmware → Flash image, verify
the SHA-256 against the build summary and keep settings. Stop on any
compatibility warning. Never force an upgrade. Wait for a complete reboot.
Retain the prior working image separately.

Check the node name, mesh peers, VLAN connectivity and both SSID bands.
The live tree should contain qcom,smp2p-feature-ssr-ack and remoteproc
should show the root, pd-1 and pd-3 running. Record the build hash and
outcomes in the test record. Boot success alone cannot verify crash recovery.
