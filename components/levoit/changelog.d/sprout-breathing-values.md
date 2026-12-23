[levoit-vital][fix] Sprout LED ring
`led_brightness_min` and `led_speed` publish status tag `0x25` also while the breathing is off, and send its maximum and color temperature back; the light shows the color temperature of a running breathing; no light command goes out before the first status; not tested on hardware
