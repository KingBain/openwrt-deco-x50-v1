# OpenWrt Port — TP-Link Deco X50 v1.0

## Objective

Develop a maintainable, upstream-compatible OpenWrt port for the Canadian TP-Link Deco X50 v1.0. The primary use case is a VLAN-aware Wi-Fi 6 access point behind an existing OpenWrt router. Prioritize recoverability, reproducible builds, security and eventual upstream submission. The end product is a permanently installed, upgradeable OpenWrt system, not a RAM-only demonstration.

## Available resources

- Physical Deco X50 v1.0 devices; dedicate one to development and retain the others on stock firmware.
- FT232RL USB-to-UART adapter with 3.3 V and 5 V selection; a suitable 1.8 V interface may be required. Verify actual board and adapter logic voltages before connecting.
- Community Deco X50 v2 OpenWrt work, subject to verification.
- TP-Link stock firmware and GPL sources, where available.
- Official OpenWrt source and supported device definitions.
- GitHub Actions and a human operator (John) for physical testing.

## Target architecture

```mermaid
flowchart TD
    A[Internet] --> B[TekSavvy modem]
    B --> C[Existing OpenWrt router: firewall, DNS, DHCP, banIP]
    C -->|802.1Q trunk via suitable switching| D[Deco X50 OpenWrt APs]
    D --> E[Trusted SSID / VLAN 10]
    D --> F[IoT SSID / VLAN 20]
    D --> G[Guest SSID / VLAN 30]
```

VLAN IDs are illustrative. Each AP should broadcast the required SSIDs. Wired backhaul is the initial target; wireless mesh is a later enhancement. The existing router remains responsible for inter-VLAN policy and internet security.

## Functional requirements

- Canadian X50 v1.0 hardware support.
- All Ethernet ports, 2.4 GHz and 5 GHz radios, and Wi-Fi 6 where supported by upstream drivers.
- 802.1Q VLAN tagging, multiple SSIDs mapped to VLANs, wireless client isolation and wired backhaul.
- LuCI management without TP-Link cloud dependency.
- Investigate 802.11k/v/r roaming and, after basic AP stability, 802.11s mesh.
- Preserve device-specific MAC addresses and radio calibration data.

## Required firmware lifecycle and definition of done

| Deliverable | Purpose | Required acceptance evidence |
|---|---|---|
| Experimental `initramfs` | Non-persistent development and hardware validation | Boots from RAM, does not modify flash or persistent boot settings, and returns to stock on power cycle |
| `factory` image or equivalent initial installation path | Transition from stock or the verified RAM environment to persistent OpenWrt | Board-specific image/procedure, validated format and write boundaries, successful cold boot from flash |
| `sysupgrade` image | Normal upgrades of installed OpenWrt | Correct board metadata and compatibility checks; tested upgrades with and without retaining configuration; documented LuCI and CLI procedures |
| Recovery procedure | Restore stock firmware or recover a failed OpenWrt installation | Verified backups and a documented, physically demonstrated recovery path on the spare; protected data remains intact |
| Release and maintenance pipeline | Build supported OpenWrt revisions and deliver future upgrades | Pinned inputs, clean CI builds, versioned artifacts, checksums, provenance, validation gates and update review |
| Upstream contribution | Reduce downstream maintenance | Reviewable, attributed and licensed device-support patches, tests and installation documentation; submit for upstream review when ready |

All six deliverables are required for the project lifecycle. A separate factory image is not required if the verified device needs a different initial installation method (for example, a reviewed installer launched from initramfs). The initial installation path itself is mandatory. Do not assume a stock web upgrade, flash layout, image format or bootloader behavior before evidence establishes it. A blocked deliverable stays visible as a blocker; a successful RAM boot is not completion, and upstream acceptance is an external outcome, not a prerequisite for a validated local stable release.

## Development principles

- Use upstream OpenWrt and investigate existing v2 ports before implementing new code; do not assume v1/v2 compatibility.
- Prefer upstream drivers, minimize downstream patches and pin source and feed revisions.
- Avoid unnecessary copies of the upstream source tree.
- Never invent GPIO assignments, hardware addresses, partition offsets or device-tree properties.
- Record evidence for hardware decisions and distinguish confirmed facts, assumptions and unknowns.
- Preserve original firmware and recovery capabilities.

## Roadmap

| Phase | GitHub issue | Work package | Owner | Estimated effort |
|---|---|---|---|---|
| 1 | Foundation PR | Repository setup and hardware research | Codex | 2–4 h |
| 2 | [#1](https://github.com/KingBain/openwrt-deco-x50-v1/issues/1) | Stock firmware, partition mapping and recovery | Codex | 3–6 h |
| 3 | [#2](https://github.com/KingBain/openwrt-deco-x50-v1/issues/2) | UART, bootloader and hardware validation | John + Codex | 1–3 h |
| 4 | [#3](https://github.com/KingBain/openwrt-deco-x50-v1/issues/3) | Initial port, CI and RAM-boot image | Codex | 4–10 h |
| 5 | [#4](https://github.com/KingBain/openwrt-deco-x50-v1/issues/4) | Hardware bring-up and functional validation | John + Codex | 8–30+ h |
| 6 | [#5](https://github.com/KingBain/openwrt-deco-x50-v1/issues/5) | Persistent installation, upgrades, recovery, release and maintenance setup | John + Codex | 3–8 h |

Total original indicative effort: 21–61+ hours, excluding ongoing maintenance and upstream review. These are planning estimates, not verified timelines; persistent installation and validation may take longer. Bootloader restrictions, driver compatibility and calibration handling could substantially increase effort or block the port.

## Phase 1 — Repository setup and hardware research

Create the repository structure, README.md, AGENTS.md, roadmap and GitHub issue backlog.

Research existing X50 v1/v2 ports, regional differences, SoC, RAM, flash, Ethernet PHY/switch, wireless chipsets, bootloader, UART voltage/pinout/baud rate, GPIOs and closest supported OpenWrt devices. Create a comparison matrix for v1, v2 and reference devices. Record source URLs, commits and evidence. Determine whether an existing port can be extended or a separate definition is necessary.

**Deliverables:** AGENTS.md, README.md, ROADMAP.md, docs/hardware.md, docs/hardware-comparison.md, docs/references.md and issues for remaining phases.

**Gate:** Human review of research and unresolved hardware questions before implementation.

## Phase 2 — Stock firmware and recovery analysis

Locate Canadian v1.0 stock firmware and applicable GPL source. Record URLs, versions and SHA-256 hashes. Analyze containers, compression, kernels, device trees, filesystems and bootloader expectations.

Investigate flash layout, NAND geometry/ECC and UBI if applicable, factory/calibration partitions, bootloader environment, MAC storage, image signing, vendor recovery, TFTP and RAM boot. Evaluate candidate initial installation and sysupgrade image formats alongside RAM boot and stock recovery, recording constraints and unknowns without writing flash. Develop repeatable extraction scripts. Do not redistribute proprietary firmware or device-specific secrets without authorization.

**Deliverables:** scripts/extract-stock-firmware.sh, docs/firmware-analysis.md, docs/partition-layout.md, docs/recovery.md, source manifest and checksums.

**Gate:** Document candidate recovery methods and all findings requiring physical confirmation.

## Phase 3 — UART and hardware discovery

Prepare safe serial connection instructions. Verify actual logic voltage and pinout; do not connect adapter VCC to the Deco. Use a suitable level shifter or voltage-compatible interface if needed. Begin with receive-only monitoring (common ground and compatible adapter RX connected to board TX).

Collect complete stock boot logs, bootloader version/capabilities, kernel command line, flash and partition detection, memory, Ethernet and wireless initialization, read-only bootloader environment information where accessible, and secure boot/image verification status.

Identify a non-destructive RAM-boot method. Develop a read-only backup procedure for device-specific partitions, including appropriate NAND/OOB handling where required. John performs physical tests and returns logs. Do not modify persistent bootloader settings or flash contents.

**Deliverables:** docs/uart.md, docs/bootloader.md, docs/backup.md, sanitized test logs and confirmed RAM-boot strategy or documented blocker.

**Gate:** Confirm safe loading procedure, RAM addresses and image requirements before hardware boot testing.

## Phase 4 — Initial port and automated builds

Using confirmed evidence, implement device-tree source/includes, device build definition, required kernel configuration, Ethernet, GPIOs, wireless drivers and firmware, board detection, default networking, MAC handling and calibration references.

Create GitHub Actions workflow to check out pinned upstream and feeds, apply patches, configure target, download dependencies, compile, cache appropriate dependencies, generate SHA-256 checksums, publish logs/artifacts and record source revisions and configuration. Trigger on relevant PRs and manual dispatch. Pin third-party actions to reviewed commit SHAs and use least-privilege permissions.

Initially produce and publish only an experimental initramfs image suitable for RAM boot. Structure the device profile and build workflow so a reviewed initial installation artifact (factory or equivalent) and sysupgrade image can be added later using the same board definition and pinned source baseline. Investigate image layout constraints in parallel; do not publish installation or upgrade artifacts before the installation gate. Ensure experimental boot does not automatically write persistent flash.

**Deliverables:** device patches, build configuration/scripts, CI workflow, experimental initramfs, manifest and checksums.

**Gate:** Successful CI compilation and review of image format and non-destructive boot instructions. Compilation is not proof of hardware support.

## Phase 5 — Hardware bring-up and testing

Test one dedicated Deco in an isolated lab network, iterating in this order:

1. Bootloader loads experimental image into RAM.
2. Linux kernel starts.
3. Serial console works.
4. OpenWrt userspace starts.
5. RAM and flash are detected correctly.
6. Ethernet initializes.
7. SSH and LuCI become accessible.
8. All Ethernet ports operate.
9. Both wireless radios initialize.
10. Factory calibration data and correct MAC addresses are loaded.
11. Wi-Fi clients connect; Canadian regulatory settings are respected.
12. VLAN tagging works across Ethernet.
13. Multiple SSIDs map to assigned VLANs.
14. Client isolation works; verify negative tests for unauthorized cross-VLAN traffic and management access.
15. Wired backhaul operates reliably.
16. Roaming and optional mesh are evaluated.
17. Stability, throughput and memory usage are measured.

For each failure, analyze logs, identify likely causes, make minimal evidence-supported changes, build a new image, provide exact next-test instructions and record results. Never mark hardware tests passed without physical evidence.

**Gate:** Successful basic AP and VLAN testing, verified return to stock after RAM-only power cycle, verified backups and credible recovery strategy before persistent installation. Capture artifact hashes and any residual installation constraints; this gate is not project completion.

## Phase 6 — Persistent installation and release

Begin only after successful RAM-boot testing (or explicitly reviewed alternative), verified backups, credible recovery procedure and explicit human approval.

### Permanent installation and upgrades

- Implement a board-specific factory image or equivalent documented initial installation procedure, plus a normal sysupgrade image. Use the same validated board support as initramfs.
- Before writing, review hardware compatibility, image headers/metadata, partition and volume boundaries, image size limits, NAND/ECC/UBI constraints where applicable, protected regions, backup integrity and recovery prerequisites. Obtain separate operator approval of the exact first-write procedure and artifact hash.
- On the isolated spare, demonstrate initial installation, boot without TFTP/UART assistance, cold boot after power loss, configuration persistence and repeat the Phase 5 functional matrix.
- Test a normal sysupgrade to a separately built compatible version, with and without configuration retention; verify the correct device/profile is accepted and incompatible images are rejected. Document LuCI and CLI upgrade paths and recovery if an upgrade fails. A development reflash is not an acceptable substitute for normal upgrades.
- Demonstrate stock restoration via the verified recovery method and confirm protected bootloader, calibration and device identity data and stock functionality. Then demonstrate return to persistent OpenWrt using the documented installation path. Keep sensitive backups offline.
- Produce install/upgrade/recovery documentation, artifact checksums, source and feed revisions, config, build/test logs, known limitations and SBOM where supported. Label candidate artifacts experimental until physical validation and release review.

### Long-term CI maintenance and upstream contribution

Extend the pinned-source preflight/update checks into an auditable firmware build and release process: run clean builds for relevant PRs and reviewed release updates, schedule stable-release checks, review security advisories and supported-series transitions, and verify new pins and patch applicability. Build the applicable image types, check profile/metadata/size, publish checksums and provenance with versioned artifacts, and repeat the applicable hardware matrix on the spare before promoting releases. Keep previous validated releases and recovery instructions available. Never automatically deploy firmware or promote an untested build to stable.

Keep patches minimal and attributable, verify licenses/redistribution rights, follow OpenWrt device-support conventions, and prepare a reviewable upstream submission with build and hardware evidence and installation/upgrade guidance. Once ready, submit for upstream review with maintainer/operator authorization and track feedback, revisions and acceptance. Continue maintaining validated downstream releases until official support is available; do not claim official support prematurely.

**Gate:** A documented and physically demonstrated permanent install, normal sysupgrade, recovery and functional stability; reproducible build/release maintenance process and an upstream-ready contribution (or explicit tracked blockers). Do not declare a stable release without physical validation. Upstream review/merge may continue after the local stable release.

## Mandatory safety rules

Never instruct the operator to erase or overwrite flash until exact hardware revision and partition layout are verified, calibration and other device-specific data are backed up, backup integrity is verified, recovery is established, RAM-boot testing succeeds (or an alternative is explicitly reviewed), and the operator approves persistent installation.

Never overwrite bootloader, factory, calibration or device identity partitions during normal installation. Never publish unverified firmware as stable. Never commit private keys, credentials, serial numbers or unredacted device-specific dumps to a public repository. Keep backups offline and verify hashes. Stop if voltage, flash geometry, image compatibility or recovery is uncertain.

## Repository structure

```text
deco-x50-openwrt/
├── .github/workflows/build.yaml
├── docs/
│   ├── hardware.md
│   ├── hardware-comparison.md
│   ├── references.md
│   ├── partition-layout.md
│   ├── firmware-analysis.md
│   ├── uart.md
│   ├── bootloader.md
│   ├── backup.md
│   └── recovery.md
├── patches/
├── config/
├── scripts/
├── tests/
├── hardware-logs/   # sanitized only
├── AGENTS.md
├── README.md
├── ROADMAP.md
├── PLAN.md
├── upstream.json
└── LICENSE
```

Use a lightweight patch-based repository tracking a pinned upstream revision rather than maintaining a full OpenWrt fork unless research demonstrates a need.

## Collaboration and test loop

```mermaid
flowchart TD
    A[Codex updates patches in PR] --> B[GitHub Actions builds initramfs]
    B --> C[John loads image into RAM via verified method]
    C --> D[Collect serial logs and test results]
    D --> E[Codex analyzes evidence]
    E --> F{Acceptance tests pass?}
    F -->|No| A
    F -->|Yes| G[Review backups and recovery]
    G --> H[Explicit approval for persistent installation]
    H --> I[Install from factory or equivalent path]
    I --> J[Verify cold boot and persistence]
    J --> K[Test sysupgrade and recovery]
    K --> L[Review release and maintain CI]
    L --> M[Submit upstream support]
```

Use GitHub issues as the authoritative backlog and pull requests for implementation. Each issue must contain objective, scope, dependencies, tasks, acceptance criteria, hardware testing requirements, human actions and deliverables.

Maintain a test log with date, hardware revision, artifact hash, upstream commit, procedure, actual result, logs and next action. When physical testing is required, stop and provide clear instructions. Never simulate results or claim hardware success based on compilation alone.

## Initial Codex assignment

**Complete Phase 1 only.** Establish the repository, investigate existing ports, identify the most promising upstream foundation, document confirmed hardware information and create remaining project issues. Do not begin firmware implementation before research review. Summarize findings, unresolved questions, next steps and required physical evidence.

The first major milestone is an OpenWrt login prompt on the Deco serial console without modifying persistent flash. The final firmware milestone is a proven permanent installation that can be upgraded normally and recovered, with ongoing CI maintenance and an upstream contribution path.

## Known uncertainties

The v2 community port, its compatibility with v1, Canadian hardware details, UART logic voltage and RAM-boot support have not yet been independently verified. Treat them as research tasks, not established facts.
