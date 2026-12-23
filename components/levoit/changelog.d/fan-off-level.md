[levoit][fix] Turn on at a set speed
the fan level `FF` of an off unit is no level on any model (captured: Core 600S, Sprout, Vital 200S; `LEVOIT_UART.md`: Core 400S), and "on" at a speed then sends the speed with the power; units that report their level while off send power alone, as before; not tested on hardware
