[levoit-vital][fix] Sprout LED ring
the light keeps its state, brightness and color temperature when the ESP restarts, and switching it off no longer sets both to 0; the app does the same ([`uart_dumps`](./devices/levoit-sprout/uart/uart_dumps)); not tested on hardware
