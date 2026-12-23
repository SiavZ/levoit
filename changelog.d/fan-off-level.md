[levoit][fix] Turn on at a set speed
"on" at a speed sends the speed on the units that report no level while off: their level `FF` read as the top speed, so only power was sent. Captured on the Core 600S, Sprout ([`uart_dumps`](./devices/levoit-sprout/uart/uart_dumps)) and Vital 200S, documented for the Core 400S; not tested on hardware
