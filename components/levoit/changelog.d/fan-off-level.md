[levoit][fix] Turn on at a set speed
Core 600S and Sprout: the fan level `FF` of an off unit is no level, as on the EverestAir, so "on" at the top speed sends the speed and not power alone ([`core600s_dump.txt`](../../devices/levoit-core600s/uart/core600s_dump.txt), [`uart_dumps`](../../devices/levoit-sprout/uart/uart_dumps)); not tested on hardware
