[levoit-vital][fix] Sprout LED ring
a status without the light tags leaves the light as it is, instead of reading it as off; no captured status lacks them (97 of 97 in [`uart_dumps`](../../devices/levoit-sprout/uart/uart_dumps) carry all three); not tested on hardware
