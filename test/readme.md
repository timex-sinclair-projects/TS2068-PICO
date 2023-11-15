# TS Pico Test & Debug

This small script should come in handy to test and debug the four main components of the board:

1) Rasberry Pico itself
2) TX/RX stage
3) SD Card module
4) ROM/DCK mappings

The only requirements are: a TS 2068, a compliant board to be tested connected to it (complete with a 512K Flash IC and the corresponding ROM/DCK images to be tested), the main TS Pico routines (in development, these will be taken from TS.TPI_backend_RC.py or similar), the sdcard.py library (located on the TS folder), a suitable SD Card populated with some files, Thonny correctly installed and running, and nothing more

The tests are pretty self-explanatories, however a small description follows:

a) The Raspberry Pico itself should boot, read the main files from flash, and all the pins should be accesible

b) The TX/RX stage is tested by typing a small program on the TS, and have the TS Pico send and receive random values. A final score is printed on Thonny's screen

c) The SD card module allows to inspect the SD Card contents, move between directories, create/delete them, and show some file contents, all in Thonny's screen with no intervention of the TS

d) The ROM/DCK tests allows to select one image from the Flash to be used as a ROM and another to be used as DCK. These images can be dynamically changed an tested

