[levoit-humidifiers][fix] OasisMist 450S
a start of the ESP no longer sends "off" with color 0 to the night light; the light keeps its state and the color the MCU reports, also while off ([`session1`](./devices/levoit-oasismist-450s/uart/session1.txt), 9.673); not tested on hardware
