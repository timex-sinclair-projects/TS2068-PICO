LOADing Cartridge (DCK) Files

With the SD cards in your TS-Pico, turn on your 2068. Use SAVE "tpi:cd directory" to navigate to the directory that contains your DCK files. Then, enter the following commands:

LOAD "tpi:filename.dck"
LOAD ""

The first command readies the DCK file. The TS-Pico uses the file extension to decide what to do with the file:
- TAP files are mounted as if you were inserting a cassette tape into a virtual tape player.
- DCK files will be "inserted" into DOCK memory, either in the Static RAM or Flash ROM.

The next command, LOAD "", causes the TS-Pico to send a special program to the 2068. The program will ask you a few questions about whether to save the DCK image on Static RAM or Flash and which of the available slots.

If you indicate that you want to keep the configuration, the Pico will reset and use the image you've loaded as a mounted DCK.

Otherwise you'll need to issue SAVE "tpi:memdock" CODE nn,mm to activate the virtual cartridge, with nn=1 to use the SRAM, nn=2 use the Flash, and mm is an even number between 0 and 14 to select the slot.

Any other values will result in error.

The TS-Pico doesn't validate whether there was a previous DCK image in the selected slot; actually, the selected slot gets wiped out prior to writing the image. Use with caution.

As a security measure, you cannot write anything (DCK or ROM) on slots 0 and 1 on the Flash. It is advisable to use SRAM whenever possible; Flash should only be used to store images between reboots.

From this moment on, the image will act exactly as if a physical cartridge is inserted on the slot. Some cartridges must be activated via OUT 244, 3; some others just need a NEW command, and even some others need a physical reset to start.