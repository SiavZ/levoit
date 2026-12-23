[levoit-vital][fix] Vital minute ranges
`quick_clean_minutes` (or `quick_clean_min`) and `white_noise_min` are 1 to 239 step 1, `sleep_minutes` (or `sleep_mode_min`) 0 to 720; captured app writes hold quick clean at 1, 2, 65 and 239 and sleep at 423 (`devices/commands_vital_sleep_conf.png`)
