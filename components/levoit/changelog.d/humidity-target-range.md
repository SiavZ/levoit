[levoit-humidifiers][fix] Target humidity range
`humidity_target` goes from 30 to 80 when the YAML sets no `min_value` and `max_value`; it was 0 to 1000, more than its one byte holds
