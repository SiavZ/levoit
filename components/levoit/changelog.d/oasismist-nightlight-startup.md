[levoit-humidifiers][fix] OasisMist 450S
the night light sends nothing before the first status, so a start of the ESP no longer sends "off" with color 0 over the state and color of the MCU ([`session1`](../../devices/levoit-oasismist-450s/uart/session1.txt), 9.673); not tested on hardware
