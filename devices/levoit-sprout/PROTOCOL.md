[← Back](./README.md)

# Sprout — hardware and protocol notes

## Protocol Notes

The Sprout uses the same Vital flat-TLV serial protocol. Additional Sprout commands:

| CMD | Direction | Function |
|-----|-----------|----------|
| `02 08 55` | MCU→ESP | Async events: tag01=button press/release, tag03=white noise state change `{active, vol, sound}`, tag04=cover open/close |
| `02 0B 55` | ESP→MCU | Nightlight: tag01=on/off, tag02=brightness (0–100 %), tag03=LE16 color temperature (2000–3500 K) |
| `02 0C 55` | ESP→MCU | Breathing: tag01=mode, tag02=cycle time (1–10 s), tag03=LE16 color temperature (2000–3500 K), tag04=min brightness (%), tag05=max brightness (%) |
| `02 07 55` | ESP→MCU | White noise: tag01=`{active, volume, sound_index}` + constant trailer `03 03 05 08 F2` |
| `02 02 55` | ESP→MCU | White noise fan mode: payload `10 01 01` (enable) / `10 01 00` (disable) |

> **Note:** The ESP32 handles all of the white noise volume and sound selection. The MCU only receives the final active/volume/sound state.
