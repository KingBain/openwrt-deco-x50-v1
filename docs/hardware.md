# Canadian test unit

The owner supplied a Deco X50(CA) Ver 1.0 label and confirmed that the photographed unit runs the same firmware as the separate app screenshot, 1.11.1 Build 26081714 Rel. 32981. No device identifiers or photos are retained here. The following observations come from owner photographs of the spare. See [stock evidence](firmware-analysis.md).

## Board observations

- PCB marking appears to read 2050501765. Assembly revision remains uncertain.
- Qualcomm IPQ5018 and Realtek RTL8367S markings are visible. The switch suffix, silicon ID and external interface remain unresolved.
- U28 reads ESMT F50D1G41LB. The [datasheet](https://www.esmt.com.tw/upload/pdf/ESMT/datasheets/F50D1G41LB%282M%29_operation%20temperature%20condition%20-40~85%C2%B0C.pdf) describes 128 MiB SPI NAND, 2048 + 64 bytes per page and 128 KiB erase blocks. Check actual ECC and partition handling against stock logs.
- U4 appears to be Zentel A3T4GF40BBN (likely 512 MiB). The separate Qualcomm radio appears to read QCN6102. Confirm both at runtime.

## Serial and backup prerequisites

The edge legend reads TX RX GND VCC. Its offset leaves pad mapping unconfirmed.
Use the [community reference](references.md) of 1.8 V, 115200 8N1, no flow control for planning.
Voltage is unmeasured on this unit. Keep the 3.3/5 V adapter disconnected.
Leave VCC disconnected. After pin mapping and adapter compatibility are established,
capture receive-only stock startup on the spare. Keep raw logs private.

Record switch ID, RAM, NAND ID, ECC, boot policy, slot and volume metadata from
sanitized evidence. RAM loading and backup procedures remain blocked pending that evidence.
Before any write, document read-only backup coverage including OOB handling, verify
offline copies by hash and establish recovery. No persistent environment changes.
