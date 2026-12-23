[project][fix] LV-PUR131S config
`levoit-lv131s-c3.yaml` builds again on ESPHome 2026.6.0 and 2026.12.2: the lambdas take the fan preset as the `StringRef` that ESPHome returns and compare its text; compiles, not tested on hardware
