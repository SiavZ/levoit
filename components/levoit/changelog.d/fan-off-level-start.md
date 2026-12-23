[levoit][fix] Turn on at a set speed
the fan level counts as unknown from the ESP start to the first status, so "on" at the restored speed sends the speed and "Manual" with the power (LV600S excepted); an on report without a level ends that state; not tested on hardware
