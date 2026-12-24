# Patch provenance

[Oein's Build 2 patch](https://github.com/Oein/Deco-X50-Firmware-Unpack/tree/7e5e423d26c5c22109693451f7c20bdd22b55eb7/openwrt)
is fetched by digest at build time. See [inputs](../config/x50/lock.json)
and [Canadian differences](../config/x50/README.md). The DTS declares
GPL-2.0-or-later OR MIT. Review the remaining changes, particularly switch
code referencing the Realtek SDK, before redistribution or upstream submission.
No vendor board files or third-party patch copies are included here.
Retire the patch when upstream support covers the required features.
