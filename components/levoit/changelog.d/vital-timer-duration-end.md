[levoit-vital][fix] Timer Duration
`timer_duration_initial` goes to "Off" with the other timer entities on an empty timer reply (`02 1A 50`), as on the Core models; it kept its last value; not tested on hardware
