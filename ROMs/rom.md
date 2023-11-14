This contains the following ROM/DCK slots structure:

|SLOT	|	OFFSET	|	Description |
===========================================
|Slot 0 |	000000-007FFF |	TS-Pico customized Spectrum ROM |
|Slot 1 | 	008000-00FFFF	| TS-Pico customized TS-2068 ROM |
|Slot 2 | 	010000-017FFF | Spectrum Diagnostics ROM |
|Slot 3 | 	018000-01FFFF |	Rodolfo Guerra's team TK90/95 ROMs |
|Slots 4..7 | 	020000-03FFFF	| Spare space for additional ROMs/DCKs |
|Slot 8 | 	040000-04FFFF | Pinball DCK |
|Slot 10 | 	050000-05FFFF |	Flight Simulator DCK |
|Slot 12 | 	060000-06FFFF |	Crazy Bugs DCK |
|Slot 14 | 	070000-07FFFF |	Casino DCK |

The new config.ini takes into account this structure.
