# Canadian test unit

The owner supplied a Deco X50(CA) Ver 1.0 label and confirmed that the photographed unit runs the same firmware as the separate app screenshot, 1.11.1 Build 26081714 Rel. 32981. No device identifiers or photos are retained here. PCB revision, switch, flash and serial electrical levels require physical confirmation. See [stock evidence](firmware-analysis.md).

## First operator check

1. Designate one spare. Leave other units on stock firmware.
2. Transcribe the model including any region suffix, Ver field and any FCC or IC model ID. In the Deco app record the complete firmware version and build for that unit. No upgrade needed.
3. If sharing a photo, cover MAC, serial number, QR codes, Wi-Fi details and barcodes. Do not post raw device evidence to a public issue.

No opening or wiring is needed for this check. Later, if inspection is appropriate, request photos of both PCB faces and readable switch, SoC, flash and PCB revision markings with the unit unplugged. Never assume a pad assignment from a different board.

The reference v1 console is reported as 1.8 V. Leave the 3.3/5 V FT232 disconnected. Confirm board logic levels, pinout and adapter I/O compatibility independently before serial work. Never connect adapter power. First capture must be receive-only. No bootloader commands or flash changes are authorized here.
