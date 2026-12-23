[levoit][fix] Turn on at a set speed
Core 600S and Sprout: turning on at the top speed sends the speed; the level `FF` reported while off read as the top speed, so only power was sent ([`core600s_dump.txt`](./devices/levoit-core600s/uart/core600s_dump.txt), [`uart_dumps`](./devices/levoit-sprout/uart/uart_dumps)); not tested on hardware
