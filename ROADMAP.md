# Roadmap

The [plan](PLAN.md) numbers phases. GitHub numbers the remaining issues starting at 1. Phase 2 [stock analysis](docs/firmware-analysis.md) is underway. Phase 3 [board photos](docs/hardware.md) support a parallel [Phase 4 stable port using Oein Build 2 hardware support](config/x50/README.md). The operator reported a RAM load with #11. The first [25.12.7 trial](docs/stable-ethernet.md) matched both payloads but failed wired management. The revised candidate requires new RAM Ethernet evidence before persistent testing under #5. The operator reports a backup, persistent boot and SSH on the earlier #12 image. Backup restoration, clean mesh operation and version-to-version upgrades remain unverified. RAM boot is an intermediate milestone; permanent, maintainable OpenWrt is the project goal.

| Phase | Work | Exit condition |
| --- | --- | --- |
| 1 | Repository and research | Review the baseline, unknowns and operator checklist |
| 2 | [Stock and recovery](https://github.com/KingBain/openwrt-deco-x50-v1/issues/1) | Canadian source manifest, partition map, persistent image constraints and recovery candidates |
| 3 | [Physical validation](https://github.com/KingBain/openwrt-deco-x50-v1/issues/2) | Safe serial capture, verified backup procedure, RAM load path and installation/recovery blockers |
| 4 | [Port and CI](https://github.com/KingBain/openwrt-deco-x50-v1/issues/3) | Rebuildable initramfs, no-write review and build design for later installation/upgrade images |
| 5 | [Lab tests](https://github.com/KingBain/openwrt-deco-x50-v1/issues/4) | Serial login, stock reboot after RAM-only testing, AP and isolation evidence, verified backups and recovery readiness |
| 6 | [Installation and release](https://github.com/KingBain/openwrt-deco-x50-v1/issues/5) | Separate approval, factory or equivalent initial install, power-cycle persistence, normal sysupgrade, demonstrated stock recovery, release CI and upstream-ready support |

Keep the remaining units on stock. A blocked phase stays blocked until evidence resolves it.

## Phase 6 completion checklist

- [ ] Factory image or equivalent documented installation path validated on the spare.
- [ ] OpenWrt boots from flash without external assistance and retains configuration across cold boots; AP/VLAN matrix passes again.
- [ ] Version-to-version sysupgrade tested with and without retained configuration; LuCI/CLI instructions and incompatible-image checks validated.
- [ ] Stock recovery and return to persistent OpenWrt demonstrated; calibration, identity and bootloader preserved.
- [ ] Versioned release artifacts, checksums, provenance, known limitations and reviewed maintenance workflow established; stable promotions require hardware evidence.
- [ ] Upstream-compatible patches and documentation reviewed for attribution/licensing, prepared for submission, and upstream review tracked when submitted.

No install or upgrade image may be released before its applicable safety and hardware gates. Track ongoing release/security updates and upstream feedback after the initial stable release; upstream acceptance is not assumed.
