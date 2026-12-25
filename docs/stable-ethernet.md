# X50 v1 stable Ethernet investigation

## Test record · 2026-12-24

- Operator report, Canadian v1 spare A with RTL8367S-VB. Original stock version and isolation during this attempt were unconfirmed. No working UART or verified stock recovery.
- [Build 51706498650](https://github.com/KingBain/openwrt-deco-x50-v1/actions/runs/51706498650), project fb6869e93e5c3dd864a96bfe86d1c04204eb2da9, OpenWrt 9b2171e9c4934faed2e074f9075c26686b55b505. Sysupgrade SHA-256 `eeb180654c5fe8e4f3c025d39a88acd9b1a5f9201e020410a3a3c19cf5ae5ab2`.
- Retained-settings upgrade with an operator-staged timeout intended to return to slot 1. Expected wired management by DHCP on slot 0. Management failed during the trial. The original snapshot was reachable again on slot 1.
- Read-only comparison matched both payloads in slot 0. Overlay names suggest configuration extraction. Neither the timeout mechanism nor the exact runtime failure was observed. Stock restoration remains untested.

## Why change only the software link speed?

The pinned [NSS-DP probe](https://github.com/openwrt/qca-nss-dp/blob/19c51af0c5be0afcbd57a9e0e50928759d7d08da/nss_dp_main.c#L677-L686)
calls [of_phy_register_fixed_link](https://github.com/gregkh/linux/blob/v6.12.122/drivers/net/mdio/of_mdio.c#L417-L461)
before registering eth0. A fixed link starts with link up.
[fixed_phy](https://github.com/gregkh/linux/blob/v6.12.122/drivers/net/phy/fixed_phy.c#L141)
validates that speed against [swphy](https://github.com/gregkh/linux/blob/v6.12.122/drivers/net/phy/swphy.c#L71-L106).
An isolated host test of those speed functions returned -EINVAL for 2500 and success for 1000.

Use 1000 for the emulated MII reported to Linux. The [SSDK parser](https://github.com/openwrt/qca-ssdk/blob/bb4f3f0b947ebfce51c78a8d39f57c7c758521c9/src/init/ssdk_dts.c#L717-L725)
receives the separate forced port speed of 2500. Keep SGMII+, 2500base-x and the RTL8367S HSGMII settings. Linux's displayed PHY speed cannot establish the actual switch clock or throughput. Revisit this workaround when changing Ethernet drivers.

## One next test

After recovery and access review, boot the restricted RAM FIT on the isolated spare and check for eth0, switch detection and bidirectional wired traffic on one LAN jack. Stop if RAM boot or observation is unavailable, the interface is missing or traffic fails. No persistent test is authorized by this record.

## Evidence for a separately approved trial

The full profile enables a nonblocking probe only with the external /etc/x50-trial file present on a slot 0 SquashFS boot with a UBIFS overlay. It does not install a rollback mechanism. After 90 seconds it rechecks the guards and creates one empty directory under /etc in the active overlay. No addresses, keys or raw logs are saved. This changes the trial overlay and must be included in trial review.

On a reachable trial use `ls -d /etc/x50-net-v1-*`. After a return to slot 1, an offline reader can search the inactive overlay bytes for `rb'x50-net-v1-(?:none|[ECVBIFS]+)\x00'`. Directory names can persist after deletion. Use a freshly created trial overlay and treat missing or conflicting markers as inconclusive.

| Flag | Observation at sample time |
| --- | --- |
| E | eth0 exists |
| C | eth0 reports carrier, which may be simulated |
| V | eth0.1 exists |
| B | eth0.1 belongs to br-lan |
| I | br-lan has a global-scope IPv4 address |
| F | Kernel reported an unsupported software PHY speed |
| S | Kernel reported finding the RTL8367S-VB |
| none | Probe ran without detecting any listed condition |
