[levoit-vital][fix] Sprout LED ring
the off command repeats the brightness and color temperature of the last command or status, as the app does ([`uart_dumps`](../../devices/levoit-sprout/uart/uart_dumps)), instead of 0; not tested on hardware
