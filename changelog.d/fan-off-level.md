[levoit][fix] Turn on at a set speed
"on" at a speed sends the speed on units whose off report has no fan level (`FF` or 0); only power was sent. Captured: Core 200S, Core 600S, Sprout, Vital 200S, Superior 6000S ([`power.txt`](./devices/levoit-superior-6000s/uart/power.txt)); documented: Core 400S, EverestAir, Eleva 300X; not tested on hardware
