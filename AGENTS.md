# Working on this port

Read PLAN.md, ROADMAP.md and the relevant issue. Use a branch and PR per change. Keep upstream checkouts outside version control. Record immutable references, assumptions and unresolved conflicts in docs. Preserve attribution and review redistribution rights before importing code, board data or firmware.

The operator supplies physical evidence and makes installation decisions. The agent handles research, code, CI, log interpretation and a single precise next test. Record actual outcomes using docs/test-record.md. Never infer board compatibility from compilation or another region. Never commit identifiers, credentials, raw logs, dumps or keys.

Require research review before implementation. Never guess voltages, GPIOs, offsets or boot commands. No UART connection until voltage and pinout are established. No VCC. Begin receive-only. Stop on uncertainty. No boot environment changes for RAM testing. Audit early boot for implicit writes. Keep radios off until calibration and country settings are verified.

No persistent installation until layout, backups and integrity, recovery, successful RAM tests or explicitly reviewed alternative, and separate operator approval are documented. Protect bootloader, factory, calibration and device identity at all times.

Treat initramfs as a development milestone only. The required outcome is persistent OpenWrt, with a validated factory image or equivalent first-install procedure, a standard sysupgrade image, tested stock recovery, reproducible release CI and a path to official OpenWrt support. Design image profiles and build metadata for all stages from the beginning, but publish only experimental initramfs before installation review. Never treat a compile, RAM login or AP test as completion.

For persistent testing, obtain separate operator approval of the exact procedure and artifact hash. On the isolated spare, record initial installation, unassisted cold boot, configuration retention, the AP/VLAN matrix, normal version-to-version sysupgrade with and without retained configuration, incompatible image rejection, stock restoration and return to OpenWrt. Require LuCI and CLI upgrade documentation. Never invent an unsupported factory format or bypass compatibility checks; record blockers instead.

Maintain pinned OpenWrt and feed revisions, scheduled release checks and security review. Require reviewed updates, clean builds, profile/size/metadata checks, checksums and provenance, and physical regression evidence before a stable release. No automatic deployment. Preserve attribution and licensing, keep patches small and upstream-compatible, prepare and submit device-support changes for upstream review when ready and authorized, and track feedback without claiming acceptance.

Run both README checks. Report exact commands, failures, what remains untested and which hardware evidence is needed. Update the issue and roadmap when a gate changes.
