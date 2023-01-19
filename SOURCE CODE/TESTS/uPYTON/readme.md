## Files in the uPython section

- ``prueba_lec.py`` is a simple program designed to transfer data from the TS to the Rpi. This program won´t use any of the ROM switching features of the board; only will transfer the specified amount of bytes (250 by default) and store it on the RPi. Try it at the maximum possible speed on the TS side, to see if the Pico can whitstand the data transfer rate. Also a good idea is to send N 64K bytes blocks to see if all of them arrive safely. 

- `prueba_esc.py` Same as before, only for sending data FROM the RPi to the TS.

- `escritura_opt.py`  is the routine used to LOAD a .TAP to the TS. It is optimized for high speed uPython execution 

- `escritura.py`  same as before, without the speed optimizations.

- `bank_escr.py`  implements the switching routines for cartridge and ROMs, in addition to the routines to LOAD a .TAP. **NOTE**: Most likely this routine will suffer changes for optimizations. It will probably include some rewiring of the board, due to different assignment of /BE, A14, etc.

- `bank_escr_opt.py` This is the new version, with optimized timing of output control signals A14_B, /BE_L, /U10_E, and /U10_OE. Notice the wiring change to the board for this to work: /U10_E and /BE_L must trade places, as A14_B and /BE_L must be adjacents now. Also, as mentioned before, HOME ROM must be in the SECOND 16K block of the page in the SRAM/FLASH, and EXROM must be on the FIRST 16K, as opposite as now. The rest of the routine is commented out, as it doesn't play any role in the control signals switching. For testing, all you need to do is assign value to the input control lines /EXROM_L, /RDROM_L and /ROSCS_L (/MREQ_L is simulated internally on the routine) and monitor the changes in the output control signals. 
