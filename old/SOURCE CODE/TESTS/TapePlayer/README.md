# Raspberry Pi Pico TS/ZX Tape Player

## Overview
Allows you to load TAP files from a Pi Pico with a `LOAD ""` command on the Timex Sinclair 2068 or ZX Spectrum. It uses the EAR socket of the TS/ZX, just like plugging in a cassette tape player. No modification are required to the TS/ZX.

## Wiring
Simply connect the Pi Pico's `GPIO0` to the tip of a 3.5mm mono headphone jack and any of the Pi Pico's ground pins to the jack's sleeve. Any GPIO port can be used by changing the EAR_PIN Pin assignment at the top of the code.