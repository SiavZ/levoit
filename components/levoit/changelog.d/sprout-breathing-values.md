[levoit-vital][fix] Sprout LED ring
`led_brightness_min` and `led_speed` publish status tag `0x25` also while the breathing is off, and send its maximum and color temperature back; no light command goes out before the first status; not tested on hardware
