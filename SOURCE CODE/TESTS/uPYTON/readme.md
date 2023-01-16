## Files in the uPython section

- ``prueba_lec.py`` is a simple program designed to transfer data from the TS to the Rpi. This program won´t use any of the ROM switching features of the board; only will transfer the specified amount of bytes (250 by default) and store it on the RPi. Try it at the maximum possible speed on the TS side, to see if the Pico can whitstand the data transfer rate. Also a good idea is to send N 64K bytes blocks to see if all of them arrive safely. 

- `prueba_esc.py` Same as before, only for sending data FROM the RPi to the TS.

- `escritura_opt.py`  is the routine used to LOAD a .TAP to the TS. It is optimized for high speed uPython execution 

- `escritura.py`  same as before, without the speed optimizations.

- `bank_escr.py`  implements the switching routines for cartridge and ROMs, in addition to the routines to LOAD a .TAP. **NOTE**: Most likely this routine will suffer changes for optimizations. It will probably include some rewiring of the board, due to different assignment of /BE, A14, etc.
