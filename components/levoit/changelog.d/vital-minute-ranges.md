[levoit-vital][fix] Vital minute ranges
`quick_clean_minutes` and `white_noise_min` are 1 to 239 step 1, `sleep_minutes` is 0 to 720 step 1; captured app writes hold quick clean at 1, 2, 65 and 239 and sleep at 423 (`devices/commands_vital_sleep_conf.png`)
