## Files in the uPython section

- ``prueba_lec.py`` is a simple program designed to transfer data from the TS to the Rpi. This program won´t use any of the ROM switching features of the board; only will transfer the specified amount of bytes (250 by default) and store it on the RPi. Try it at the maximum possible speed on the TS side, to see if the Pico can whitstand the data transfer rate. Also a good idea is to send N 64K bytes blocks to see if all of them arrive safely. 

- `prueba_esc.py` Same as before, only for sending data FROM the RPi to the TS.

- `escritura_opt.py`  is the routine used to LOAD a .TAP to the TS. It is optimized for high speed uPython execution 

- `escritura.py`  same as before, without the speed optimizations.

- `bank_escr.py`  implements the switching routines for cartridge and ROMs, in addition to the routines to LOAD a .TAP. **NOTE**: Most likely this routine will suffer changes for optimizations. It will probably include some rewiring of the board, due to different assignment of /BE, A14, etc.

- `bank_escr_opt.py` This is the new version, with optimized timing of output control signals A14_B, /BE_L, /U10_E, and /U10_OE. Notice the wiring change to the board for this to work: /U10_E and /BE_L must trade places, as A14_B and /BE_L must be adjacents now. Also, as mentioned before, HOME ROM must be in the SECOND 16K block of the page in the SRAM/FLASH, and EXROM must be on the FIRST 16K, as opposite as now. The rest of the routine is commented out, as it doesn't play any role in the control signals switching. For testing, all you need to do is assign value to the input control lines /EXROM_L, /RDROM_L and /ROSCS_L (/MREQ_L is simulated internally on the routine) and monitor the changes in the output control signals. 

- `banksw.py` Uploaded 01/24/23. This routine interactively updates values for ROM (0-7) and DCK (8 - 10 - 12 - 14) images, from user input, and switches the control line on TS-Pico accordingly. The video "banskw.mp4" shows routine in action. This is the routine most likely to be the definitive. All other routines are kept as a timeline of evolution.

- `Test for SRAM.py` Uploaded 02/11/23. Same as the previous routine, but this version is intended to try ROM switching for the SRAM schema. Mainly to check timings and general behavior. 

- `2SMs V2.py` Uploaded 03/28/23. This routine sends and receives using the same SM. Example taken from https://github.com/keyvin/docnotes/blob/master/z80/Python/z80io.py. Notice some changes are needed to hardwar: 
      . GPIO10 (previously /+R_L) is now A0_L, to accomodate a 9th bit separating data (port 14 -> A0=0) and control (port 15 -> A0=1) channels, and allowing           reading all 9 bits at the same time
      . /M1 line is taken to pin 1 of U1 (7LS04) and its complement is available on pin 2
      . This signal, ~/M1, is now fed to U5 pin 3 (previously /WR). This equation now is ~(~/M1 OR /IORQ OR +X), and is connected to pin 9 of U7, and its low           level output (U7 pin 11) is connected to the Pico on GPIO14, and now serves as a sort of /PICOSEL
      
