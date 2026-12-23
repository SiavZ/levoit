[levoit-vital][fix] Sprout LED ring
nothing is sent before the first status, which sets the brightness and color temperature; the off command repeats both, also after a fade, as the app does ([`uart_dumps`](../../devices/levoit-sprout/uart/uart_dumps)), instead of 0; not tested on hardware
