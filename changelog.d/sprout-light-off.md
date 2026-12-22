[levoit-vital][fix] Sprout LED ring
switching the light off keeps the brightness and color temperature that the unit has, as the app does ([`uart_dumps`](./devices/levoit-sprout/uart/uart_dumps)), instead of 0; not tested on hardware
