[levoit-humidifiers][fix] Superior 6000S
`timer` sends a part of an hour, as in [`protocol_sheet_1.0.5.txt`](../../devices/levoit-superior-6000s/uart/protocol_sheet_1.0.5.txt) c25; it was cut to whole hours, and less than one hour switched the timer off; not tested on hardware
