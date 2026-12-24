# Recovery remains unverified

The [Canadian recovery FAQ](https://www.tp-link.com/ca/support/faq/2958/)
directs X50 and X55 V1 owners to a specific 1.2.2 Build 230301 recovery
package. V1.2 has a different package. The V1 [archive](stock-sources.json)
uses an X55 filename. Its support list includes X50 1.0.0 with special ID
43410000, consistent with CA. This supports investigating the package.

The [Canadian V1 release notes](https://www.tp-link.com/ca/support/download/deco-x50/v1/)
warn that 1.11.1 cannot be downgraded. The FAQ does not establish how that
restriction interacts with recovery from this build. A return to stock after
a RAM boot would only test normal boot, leaving restoration unproven.

**Do not test a downgrade or recovery now.** Ask TP-Link Canada whether the
specified V1 recovery package applies to X50(CA) Ver 1.0 running 1.11.1
Build 26081714 Rel. 32981, and which supported route restores that release.
Record their answer and any prerequisites. Until resolved, keep persistent
installation blocked. Require the [physical map and backups](partition-layout.md),
RAM validation, and separate operator approval before any persistent test.
Use only the isolated spare for eventual recovery validation.
