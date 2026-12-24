# Working on this port

Read PLAN.md, ROADMAP.md and the relevant issue. Use a branch and PR per change. Keep upstream checkouts outside version control. Record immutable references, assumptions and unresolved conflicts in docs. Preserve attribution and review redistribution rights before importing code, board data or firmware.

The operator supplies physical evidence and makes installation decisions. The agent handles research, code, CI, log interpretation and a single precise next test. Record actual outcomes using docs/test-record.md. Never infer board compatibility from compilation or another region. Never commit identifiers, credentials, raw logs, dumps or keys.

Require research review before implementation. Never guess voltages, GPIOs, offsets or boot commands. No UART connection until voltage and pinout are established. No VCC. Begin receive-only. Stop on uncertainty. No boot environment changes for RAM testing. Audit early boot for implicit writes. Keep radios off until calibration and country settings are verified.

No persistent installation until layout, backups and integrity, recovery, successful RAM tests or explicitly reviewed alternative, and separate operator approval are documented. Protect bootloader, factory, calibration and device identity at all times.

Run both README checks. Report exact commands, failures, what remains untested and which hardware evidence is needed. Update the issue and roadmap when a gate changes.
