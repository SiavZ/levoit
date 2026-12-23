[levoit][fix] Filter reset
`reset_filter_stats` sends `01 E4 A5` on the Core 300S / 400S and `02 05 55` with `03 00` on the Vital 100S / 200S; the panel reset is decoded on the Core 400S and Vital 100S / 200S (UART sheet, "Commands and Responses" rows 24, 60, 109, 120)
