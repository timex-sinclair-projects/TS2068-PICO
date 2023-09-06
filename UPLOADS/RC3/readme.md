## DESCRIPTION: ##
uPython modules for RC3. Notice hardware is Jeff's board with modifications according to the image below. 


![New pinout for Jeff's board. Notice changes on GPIOs 19, 22 and 26](https://github.com/TS-Pico-dev/TS2068-PICO/blob/main/UPLOADS/Pico%20new%20pinout.jpg)


## UPDATES AND FIXES: ##
- **ROM** and **BANK** StateMachines redefined to work with the new hardware. They also implement Gus' and Jeff's timings
- The old schema of **IO_main** and **TSPico_IO** is now replaced with **TPI_frontend** and **TPI_backend**. The script starts executing TPI_frontend. Given the minimalistic of this file, it will be integrated to main.py on production. This schema allows distribution of TPI_backend either merged onto MicroPython itself, or via a .mpy file, at production
- Spectrum ROM: fixed SAVE under ZX Spectrum mode located con cartridge slot 10. SLVM now works
- Pico onboard LED shows activity/status: hearbeat (2s aprox), solid on working, three fast blinks error on last operation
- Commands now use a dictionary of functions. Unlimited number of commands
- Commands still not implemented now inform so.
- New commands added: **TPI:MEMBOOT** and **TPI:MEMDOCK** for changing ROM/DCK images on the fly
- Support for external, user-defined commands vía the external, dynamically- imported library **ext_cmd.py**

## KNOWN ISSUES: ##
- Clearly there's something off with the power-on sequence. When the Pico is only powered by the TS, the latter hangs and there's no way to start it properly. When we power the Pico up from the USB, everything works as expected, even if we don't open Thonny at all
- We should devise a mechanism for "returning" to normal commands processing, or resetting the TS Pico to startup, given sometimes it gets "trapped" on a ROM or DCK that cannot process commands, hence cannot exit that ROM/DCK. Currently, only cure is full rebooting

## USAGE: ##

- Update MicroPython to 1.20 (download firmware and follow instructions from [here](https://micropython.org/download/RPI_PICO/)
- Burn the [ROM image](https://github.com/TS-Pico-dev/TS2068-PICO/blob/main/UPLOADS/img%20Aug23.bin) on the Flash memory
- Replicate the directory structure of this directory on the Pico, including the .py scripts.
- Don't forget to add the /TAP directory with the TAPs you want to try.
