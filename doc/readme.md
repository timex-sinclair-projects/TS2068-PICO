# Welcome to the TS2068-PICO wiki!

## Configuration settings

- Specify a "default" TAP file to load. This will be useful for cartridge-based software.

TS-Pico special variable: 6340h

--------------------------------------------------------------------------------------------------------
 Timex Pico Interface (TPI)	Used as "TPI:" en the following commands
--------------------------------------------------------------------------------------------------------
 LOAD "TPI:<FILENAME>"			LOAD "tpi:GAMES.TAP"				Load or Create Current File  (20 CHARS MAXIMUN)
											(.TAP File for support SAVE LOAD VERIFY MERGE only)
											Any Other filename was created or open as a
											data file, allways in binary mode codes (0 - 255).

 SAVE "TPI:TAPDIR"			SAVE "TPI:TAPDIR"				Show .TAP Block Info

 SAVE "TPI:SDDIR"			SAVE "TPI:SDDIR"				Show SD Directory

 SAVE "TPI:CD "			SAVE "TPI:CD "					Change Directory

 SAVE "TPI:CD\"			SAVE "TPI:CD\"					Change Directory to the ROOT

 SAVE "TPI:PATH"			SAVE "TPI:PATH"					Print SD Path

 SAVE "TPI:CLOSE"			SAVE "TPI:CLOSE"				Close Current TAP File

 SAVE "TPI:CLOSE"			SAVE "TPI:CLOSE"				Close Current TAP File

 SAVE "TPI:REWIND"			SAVE "TPI:REWIND"				Rewind Tape Pointer

 SAVE "TPI:NEXT"			SAVE "TPI:NEXT"					Move pointer to next Program Block

 SAVE "TPI:APPEND"			SAVE "TPI:APPEND"				Move Pointer to the End of file

 SAVE "TPI:TAPE"			SAVE "TPI:TAPE"					Force to use Standart Tape Storage

 SAVE "TPI:SDCARD"			SAVE "TPI:SDCARD"				Force to use SD Storage

 SAVE "TPI:STOP"			SAVE "TPI:STOP"					Force to Stop and Cclose the SD Storage

 SAVE "TPI:SCR0"			SAVE "TPI:COPY"					Save on Current File (.JPG OR .BMP) (256x192) D0FILE (4000-5AFF)

 SAVE "TPI:SCR1"			SAVE "TPI:COPY"					Save on Current File (.JPG OR .BMP) (256x192) D0FILE (6000-7AFF)

 SAVE "TPI:SCR2"			SAVE "TPI:COPY"					Save on Current File (.JPG OR .BMP) (512x192) D0FILE+D1FILE (4000-5AFF)+(6000-7AFF)

 SAVE "TPI:HOME" CODE M,B		SAVE "TPI:HOME"	CODE M,B			Poke HOME Working memory Location M with Data B 

 SAVE "TPI:DOCK" CODE M,B		SAVE "TPI:DOCK"	CODE M,B			Poke DOCK Working memory  Location M with Data B

 SAVE "TPI:XHOME" CODE M,B		SAVE "TPI:XHOME" CODE M,B			Poke DOCK Working memory  Location M with Data B	

 SAVE "TPI:HCOPY"			SAVE "TPI:HCOPY"				Write Current File into HOME Boot ROM Image

 SAVE "TPI:XCOPY"			SAVE "TPI:XCOPY"				Write Current File into EXHOME Boot ROM Image

 SAVE "TPI:DCOPY"			SAVE "TPI:DCOPY"				Write Current File into DOCK Boot ROM Image

 SAVE "TPI:DHCP ON"			SAVE "TPI:DHCP ON"				Write Current File into DOCK Boot ROM Image

 SAVE "TPI:DHCP OFF"			SAVE "TPI:DHCP OFF"				Write Current File into DOCK Boot ROM Image

 SAVE "TPI:DNS 192.168.123.123"	SAVE "TPI:DHCP ON"				Write Current File into DOCK Boot ROM Image

 SAVE "TPI:DG 192.168.10.1"		SAVE "TPI:DHCP OFF"				Write Current File into DOCK Boot ROM Image

 SAVE "TPI:MSK 255.255.255.0"		SAVE "TPI:DHCP OFF"				Write Current File into DOCK Boot ROM Image

 SAVE "TPI:IP 192.168.10.10"		SAVE "TPI:DHCP OFF"				Write Current File into DOCK Boot ROM Image

 SAVE "TPI:PING 192.168.10.10"		SAVE "TPI:DHCP OFF"				Write Current File into DOCK Boot ROM Image

 SAVE "TPI:PORT UDP 5000"		SAVE "TPI:DHCP OFF"				Write Current File into DOCK Boot ROM Image

 SAVE "TPI:PORT TCP 5000"		SAVE "TPI:DHCP OFF"				Write Current File into DOCK Boot ROM Image

 SAVE "TPI:PORT CONNECT"		SAVE "TPI:DHCP OFF"				Write Current File into DOCK Boot ROM Image

 SAVE "TPI:PORT DISCONNECT"		SAVE "TPI:DHCP OFF"				Write Current File into DOCK Boot ROM Image

 SAVE "TPI:PORT READ" CODE AA,BB	SAVE "TPI:PORT READ" CODE 32768,1000		Read TCP/IP Port data in Memory Location AA, maximun BB Bytes

 SAVE "TPI:PORT WRITE" CODE AA,BB	SAVE "TPI:PORT WRITE" CODE 32768,1000		Write TCP/IP Port with the Location AA, BB Bytes.

 SAVE "TPI:PORT MODE CLI"		SAVE "TPI:PORT MODE CLI"			Write Current File into DOCK Boot ROM Image

 SAVE "TPI:PORT MODE SVR"		SAVE "TPI:PORT MODE SVR"			Write Current File into DOCK Boot ROM Image

 SAVE "TPI:WIFI CONNECT"		SAVE "TPI:PORT MODE SVR"			Write Current File into DOCK Boot ROM Image

 SAVE "TPI:WIFI DISCONNECT"		SAVE "TPI:PORT MODE SVR"			Write Current File into DOCK Boot ROM Image

-----------------------------------------------------------------------------------------------
	OPEN,	CLOSE,	FLUSH,	STATUS
-----------------------------------------------------------------------------------------------
 SAVE "TPI:FOP [MODE] [STRM] "		SAVE "TPI:FOP SR 5"		File Open using Stream 5

	MODE SR		Open File in Sequential mode for READ ONLY
	MODE SW		Open File in Sequential mode for WRITE ONLY
	MODE SA		Open File in Sequential mode for WRITE APPEND ONLY

 SAVE "TPI:FOP [MODE] [STRM] [RECL]"	SAVE "TPI:FOP RR 5 256"		File Open Read/Write using Stream 5

	MODE RR		Open File in Random mode for READ ONLY
	MODE RW		Open File in Random mode for WRITE ONLY
	MODE RA		Open File in Random mode for WRITE APPEND ONLY

 SAVE "TPI:FRN [STRM] [RECORD]"	SAVE "TPI:FRN 5 10"		File Set Record Number using Stream 5

 SAVE "TPI:FCS [STRM]"			SAVE "TPI:FCS 5"		File Close Stream 5

 SAVE "TPI:FRS [STRM]"			SAVE "TPI:FRS 5"		File Read Status using Stream 5

 SAVE "TPI:FFF [STRM]"			SAVE "TPI:FFF 5"		File Flush using Stream 5

---------------------------------------------------------------------------------------------------
 LOAD "FILENAME"		LOAD "FILENAME"		Load Program from Storage Media

 SAVE "FILENAME"		SAVE "FILENAME"		Save Program from Storage Media

 VERIFY "FILENAME"		SAVE "FILENAME"		Verify Program from Storage Media

 MERGE "FILENAME"		SAVE "FILENAME"		Merge Program from Storage Media

-----------------------------------------------------------------------------------------------

				HARDWARE COMMUNICATION

-----------------------------------------------------------------------------------------------

	;---------------------------------------------------------------
	; bit     7    6    5    4    3    2    1    0    OUT PORT #15
	;---------------------------------------------------------------
	;	  |    |    |    |    |    |    |    |
	;	  |    |    |    |     \            /
	;	  |    |    |    |      ------------
	;	  |    |    |    |           |
	;	  |    |    |    |         0000  --------> IDLE
	;	  |    |    |    |
	;	  |    |    |    |         0001  --------> CMD FOR SEND    HEADER BYTE FOR SAVE OPERATION (SAME AS A TAPE FORMAT)
	;	  |    |    |    |         0010  --------> CMD FOR RECEIVE BYTE FOR SAVE HEADER OPERATION (STATUS)
	;	  |    |    |    |
	;	  |    |    |    |         0011  --------> CMD FOR SEND    DATA BLOCK FOR SAVE (SAME AS A TAPE FORMAT)
	;	  |    |    |    |         0100  --------> CMD FOR RECEIVE BYTE FOR SAVE DATA BLOCK OPERATION (STATUS)
	;	  |    |    |    |
	;	  |    |    |    |         0101  --------> CMD FOR SEND    HEADER BYTE FOR LOAD OPERATIONS (SAME AS A TAPE FORMAT)
	;	  |    |    |    |         0110  --------> CMD FOR RECEIVE BYTE FOR LOAD HEADER OPERATIONS
	;	  |    |    |    |
	;	  |    |    |    |         0111  --------> CMD FOR GET     DATA BLOCK FOR LOAD (SAME AS A TAPE FORMAT)
	;	  |    |    |    |         1000  --------> CMD FOR SEND BYTE FOR LOAD DATA BLOCK OPERATIONS
	;	  |    |    |    |
	;	  |    |    |    |         1001  --------> CMD FOR SEND    DATA BLOCK RAW      (WITH PRE-DEFINED-FORMAT AND HEADER)
	;	  |    |    |    |         1010  --------> CMD FOR RECEIVE DATA BLOCK RAW      (WITH PRE-DEFINED-FORMAT AND HEADER)
	;	  |    |    |    |
	;	  |    |    |    |         1011  --------> CMD FOR SOFTWARE RESET
	;	  |    |    |    |         1100  --------> CMD FOR PING (CHECK OPERATIONAL STATUS)
	;	  |    |    |    |
	;	  |    |    |    |         1101  --------> SPECIAL CMD SOFTWARE WRITE
	;	  |    |    |    |         1110  --------> SPECIAL CMD SOFTWARE READ
	;	  |    |    |    |
	;	  |    |    |    |	   1111  --------> DICONNECTED
	;	  |    |    |    \     
	;	  |    |    |     -------------------> RESERVED      
	;	  |    |    \                        
	;	  |    |     ------------------------> BIT 5 = 1 CMD COMMUNICATION IN PROCESS  / 0 = NO COMMAND - IDLE  
	;	  |    \                           
	;	  |     -----------------------------> BIT 6 = 1 HWR PICO RESET  (PULSE ON/OFF)
	;	  \                             
	;	   ----------------------------------> BIT 7 = 1 BYTE READ ACK   (SET READ FLIP_FLOP / NO BIT MEMORY)
	;							 (PULSE - VALID DURING THE I/O WRITE CICLE ONLY) 
	;
	;					Z80	/IORQ   --------____________----------------
	;
	;					Z80	/WR     -----------_____--------------------
	;
	;					Z80	D7	xxxxx-------------xxxxxxxxxxxxxxxxxx
	;
	;					OUTPUT	LATCH	___________----------_______________
	;
	;			PICO READ DATA PORT	-----------------------------______---------
	;
	;
	;------------------------------------------------------------------------------------------------------------

	
	;---------------------------------------------------------------
	; bit     7    6    5    4    3    2    1    0    IN PORT #15
	;---------------------------------------------------------------
	;	  |    |    |    |    |    |    |    |
	;	  |    |    |    |    |    |    |    |    
	;	  |    |    |    |    |    |    |    |
	;	  |    |    |    |     \            /
	;	  |    |    |    |      ------------
	;	  |    |    |    |           |
	;	  |    |    |    |         0000  --------> IDLE / NO ERROR
	;	  |    |    |    |         0001  --------> CMD ACCEPTED (MODE SEND HEADER)
	;	  |    |    |    |         0010  --------> CMD ACCEPTED (MODE SEND DATA BLOCK)
	;	  |    |    |    |         0011  --------> CMD ACCEPTED (MODE HEADER FOR LOAD)
	;	  |    |    |    |         0100  --------> CMD ACCEPTED (MODE GET DATA BLOCK)
	;	  |    |    |    |         0101  --------> CMD ACCEPTED (MODE SEND RAW)
	;	  |    |    |    |         0110  --------> CMD ACCEPTED (MODE RECEIVE RAW)
	;	  |    |    |    |         0111  --------> CMD RESET WAS ACCEPTED (ACK STATUS)
	;	  |    |    |    |         1000  --------> CMD LOGICAL PING WAS ACCEPTED  (ACK STATUS)
	;	  |    |    |    |         1001  --------> ERROR 1	INVALID COMMAND 
	;	  |    |    |    |         1010  --------> ERROR 2	CRC SOFTWARE ERROR
	;	  |    |    |    |         1011  --------> ERROR 3	SD MEMORY ERROR
	;	  |    |    |    |         1100  --------> ERROR 4	PROGRAM ERROR
	;	  |    |    |    |         1101  --------> ERROR 5	TIMEOUT ERROR
	;	  |    |    |    |         1110  --------> ERROR 6	HALT ERROR
	;	  |    |    |    |	   1111  --------> ERROR 7	HARDWARE ERROR
	;	  |    |    |    \     
	;	  |    |    |     -------------------> RESERVED      
	;	  |    |    \                        
	;	  |    |     ------------------------> BIT 5 = 1 STATUS MODE IN PROCESS / 0 = NO STATUS or IDLE  (PICO BUSY=1 / READY=0)
	;	  |    \                           
	;	  |     -----------------------------> BIT 6 = 1 PICO TERMINAL MODE REQUEST (SCREEN/KEYBOARD D0-D3=MODO) 
	;	  |					BITS -> D3-D0
	;	  |					MODO =	 0001  --------> 32 COLUM WHITE / BLACK (ASCII 0-127)
	;	  |					MODO =	 0010  --------> 32 COLUM BLACK / WHITE (ASCII 0-127)
	;	  |					MODO =	 0011  --------> 64 COLUM WHITE / BLACK (ASCII 0-127)
	;	  |					MODO =	 0100  --------> 64 COLUM BLACK / WHITE (ASCII 0-127)
	;	  |					         0101 to 1000 ->             RESERVED    
	;	  |					MODO =	 1001  --------> 32 COLUM WHITE / BLACK (TIMEX TOKENS)
	;	  |					MODO =	 1010  --------> 32 COLUM BLACK / WHITE (TIMEX TOKENS)
	;	  |					MODO =	 1011  --------> 64 COLUM WHITE / BLACK (TIMEX TOKENS)
	;	  |					MODO =	 1100  --------> 64 COLUM BLACK / WHITE (TIMEX TOKENS)
	;	  |					         1101 to 1111 ->             RESERVED    
	;	  \                             
	;	   ----------------------------------> BIT 7 = 1 BYTE AVAILABLE FOR READ (BUSY) / BIT 7 = 0 ACCEPT DATA (FREE)
	;
	;-----------------------------------------------------------------------------------------------------------------------------

================================================================================================================

			TS2068 - MASS STORAGE COMMANDS
			-------------------------------

AUTHOR: Gustavo Pane
Date: 10/01/2023
Vers: 2.0 Beta - For the TS-PICO Project

================================================================================================================

LOAD "TPI:GAMES.TAP"		Load or Create .TAP File FILENAME (20 CHARS MAX.)              

This command is used to select a digital tape image file in .TAP format located on the SD.

The file is read the first time from the root directory defined in the CONFIG.TXT file or
otherwise the current directory defined by the commands "TAP:CD ","TAP:CD\" and LOAD "TAP:CD.."

Note that if the file is not found to open, the command will create one with the indicated name, 
allowing write operations. 

It is important that the file extension is .TAP, otherwise it will generate the error 
REPORT F - INVALID FILE NAME.

If the command is successful and the file exists the results is OK, otherwise
an error occurs REPORT F - INVALID FILE NAME.

================================================================================================================

LOAD "TPI:UTILS.DIR"	Open a Directory

Open a directory to move into or delete it.

Once open, you can use the CD commands to move in the directory tree

If the command is successful and the file exists the results is OK, otherwise
an error occurs REPORT F - INVALID FILE NAME.

================================================================================================================

LOAD "TPI:CD GAMES.DIR"		Change SD Directory from current to the GAMES.DIR Folder                                              

This command is used to change the current directory.

If the directory you want to change to exists, the command is executed correctly, 
otherwise the system will report the error REPORT F - INVALID FILE NAME, indicating that 
the Directory Name is invalid.

The error can also be received if .DIR is not specified as the name termination.

================================================================================================================
								     
LOAD "TPI:CD\"			Change SD Directory to the ROOT (As defined at the SD CONFIG.TXT FILE)

This command is used to change the current directory to the root directory defined in the CONFIG.TXT file.
via the entry "ROOTDIR=\" ; Definition of the Root Directory.

================================================================================================================

LOAD "TPI:CD.."			Change to the Upper Directory ( Move 1 Level UP) 

This command is used to change the current directory up one level in the directory tree.

The command is executed returning an OK, if it is possible to make the change, taking into account that
to perform this task, no open files must be found in the current directory or must not be
positioned in the root directory of the SD defined in the configuration file CONFIG.TXT
If the command fails, an error REPORT R - TAPE LOADING ERROR is returned.

================================================================================================================

SAVE "TPI:TAPP"			Logical Write Protect of the current .TAP File (Default mode af

This command protects against any changes to the .TAP tape image file.

The command is executed successfully if a file was previously selected
with the command LOAD "TAP:<FILENAME>.TAP" otherwise an error is returned
REPORT R - TAPE LOADING ERROR

================================================================================================================

SAVE "TPI:TAPU"			Logical Write Enable  of the current .TAP File                 

This command allows you to modify .TAP files.
Allowing the SAVE function to change the values of the .TAP file from the current position.

================================================================================================================

SAVE "TPI:TAPDIR"		Print .TAP Block Info                                          

Display information on all blocks of the file from the beginning.

================================================================================================================

SAVE "TPI:SDDIR"		Print SD Directory                                             

Display information on all files and directories in the current directory.

File Status: O OPEN
	     P PROTECTED
	     W WRITE ENABLE
	       CLOSE (No Indication)

Example:

Directory: CURRENT_DIRECTORY

Disk: SD-MEMORY
Dir of:\TIMEX\SOFTWARE\TAP
--------------------------------
FILENAME                 SIZE FS
--------------------------------
TIMEX_2048.DIR                 D
UTILS                          D
AUTO.TAP               42.926 OP   
ART.TAP                23.589 
Basic_64.tap           50.280 
Chess.tap              17.295 
Crazy_Bugs.tap          8.419 
Demo.tap               49.112 

Total:  2 Directories 
        6 Files
        Total Bytes   191.621

================================================================================================================

SAVE "TPI:PATH"			Print SD Current Path                                          
       
Print the name of the SD Memory and the Current directory.											     

Disk: SD-MEMORY
Dir of: \TIMEX\SOFTWARE\TAP

================================================================================================================

SAVE "TPI:STATUS"		Print Status of the Current TAP File                           

File: AUTO.TAP			<----	Directory Filename
Blks: 4				<----	Total Blocks in File (Header Blocks + Data Block)
HDRs: 2				<----	Total Header Blocks
Data: 2				<----	Total Data Blocks

PLd: 2 AUTO.SCR   C 16384,6912  <----	File Pointer to Load  [id] [filename] [type] [LOC],[LEN]

[id]		= Block Index on .TAP file
[filename]	= Tape Header Filename
[type]		= A=BASIC AUTOSTART / B=BASIC / C=CODE / D=NUMERIC ARRAY / S=ALPHANUM ARRAY
[PMR1],[PMR2]	= for A[STARTING LINE] for C[LOCATION],[LENGTH] for S o D [VARNAME],[LENGTH]

================================================================================================================

SAVE "TPI:CLOSE"		Close Current .TAP File or .DIR Directory                                         

Close the current File or Directory.

If closing the file fails, it returns the Error Report Q - Parameter error

================================================================================================================

SAVE "TPI:DELETE"		Delete Current TAP File  or .DIR Directory                                       

Delete the current File or directory.

To delete a directory, it must not contain files or subdirectories. 

If deleting the file/directory fails, it returns the Error Report Q - Parameter error

================================================================================================================

SAVE "TPI:REWIND"		Rewind TAP Pointer                                             

Moves the read/write pointer of the .TAP file to the beginning of the file.

If the positioning of the pointer fails, it returns the Error Report Q - Parameter error

================================================================================================================

SAVE "TPI:NEXTP"		Move TAP pointer to next Program Header                        

Moves the read/write pointer of the .TAP file to the next header block.

If the positioning of the pointer fails, it returns the Error Report Q - Parameter error

================================================================================================================

SAVE "TPI:NEXTB			Move TAP pointer to next Block                                 

Moves the read/write pointer of the .TAP file to the next header block or data block.

If the positioning of the pointer fails, it returns the Error Report Q - Parameter error

================================================================================================================

SAVE "TPI:APPEND"		Move TAP Pointer to the End of file                            

Moves the read/write pointer of the .TAP file to the end of the last block of the .TAP file.

If the positioning of the pointer fails, it returns the Error Report Q - Parameter error

================================================================================================================

SAVE "TPI:TAPE"			Force to use Standard Tape Storage                             

Use this command to route the input and output of the SAVE/LOAD commands to the standard output
Ear/Mic of the TS-2068

Returns OK
================================================================================================================

SAVE "TPI:SDCARD"		Force to use SD Storage                                        

Use this command to route the input and output of the SAVE/LOAD commands to the TS-PICO interface.
connected to TS-2068 and use SD as a Mass Storage.

Returns OK
================================================================================================================

SAVE "TPI:STOP"			Force to Stop (Unmount) and Close the current file (if open) on the SD Storage                        

If an error occurred, it returns Report R - Tape loading error

================================================================================================================

SAVE "TPI:MENU"			Display GUI Menu

Shows an interactive menu to navigate and choose the file used by default
as well as see in detail all the information of the .TAP files that are in the
directory.

One file is presented per page, it can be navigated with the following keys:

B = BACK (CHOOSE PREVIOUS FILE INSIDE THE CURRENT DIRECTORY)
F = FORWARD (CHOOSE NEXT FILE  INSIDE THE CURRENT DIRECTORY)
C = CHANGE DIRECTORY (CHOOSING A .DIR)
D = DELETE SELECTED FILE
M = MOVE FILE (ENTER to SELECT the Source File, THEN SEARCH FOR DESTINATION DIRECTORY AND PRESS ENTER ON THE NAME OF THE DIRECTORY .DIR)
E = ENTER (Enter Selection)
x = EXIT (Exit From GUI)

================================================================================================================

SAVE "TPI:MENUOx"		Send GUI Menu Keyboard (x ASCII Letter to CMD Send)            

This command sends from Basic, the letters that are used in the command SAVE "TAP:MENU"

If the command is accepted, it returns OK.

IF not a recognized letter [B,F,C,D,M,E,X], return Report Q - Parameter error

================================================================================================================

SAVE "TPI:MENUX"		Exit from GUI Menu (Internal Use)                              

Ends the GUI session.

If the command is accepted, it returns OK.

IF not a recognized letter, return Report Q - Parameter error

================================================================================================================

TS-2068 REGULAR MASS STORAGE COMMANDS
-------------------------------------

The following native TS2068 commands are used without modifications, please check the 
user manual for the correct use.

LOAD "FILENAME"			LOAD "FILENAME"		Load Program from Storage Media

SAVE "FILENAME"			SAVE "FILENAME"		Save Program from Storage Media

VERIFY "FILENAME"		SAVE "FILENAME"		Verify Program from Storage Media

MERGE "FILENAME"		SAVE "FILENAME"		Merge Program from Storage Media


				END OF DOC



---
PORTS
---------

-------	--------  ------------------ ---------------
I/O	ADDRESS   FUNCTION            NEMONIC
-------	--------  ------------------ ---------------
PORT 31	00011111  /RD JOYSTICK       (JOYSTICK)

PORT 30 00011110  MEMORY CONTROL     (PMEMCTRL1) 

		  BITS B0 - B5 => (MRAM13 - MRAM18)  64 PAGES 8KB (MAPPED ON CHUNK #1 if BOOT FLAG (B7) = 0)
		                  (MAPPED ON CHUNK #1 HOME/EXROM/ROSCS if B7=0)
		       B0 - B2 => (MAPPED ON ROSCS FULL 64K 7 BANK if B7=1)  ( RAM ADDRESS 000000-77FFF)
		       B0 - B3 => (MAPPED ON EXROM FULL 32K TO 64K 15 BANK if B7=1) ( RAM ADDRESS 000000-77FFF)
		       B4 - B5 =>  00 = ROMS REPLACE (USE FLASH IMAGES)  (HOME = FLASH 4000 - 7FFF)
							 		 (EXROM= FLASH 2000 - 3FFF)
		                   01 = HOME ROM EMULATOR		 ( RAM ADDRESS ( 078000-7BFFFF)
				   10 = EXROM ROM EMULATOR		 ( RAM ADDRESS ( 07C000-7DFFFF) or (07C000-7FFFFF if use CHK0 & CHK1)
				   11 = HOME & EXROM EMULATOR		 ( HOME 16K   => 078000-7BFFFF) (EXROM => 07C000-7FFFFF )

		  BIT B6 =>  0/1   RAM WRITE PROTECT BIT (1 = WRITE PROTECTED)
		  BIT B7 =>   0	   BOOT MODE (BOOT=0 PICO ROM BOOT)
			      1	   ROM IN RAM MODE

PORT 29 00011101  PICO CMND/STATUS   (PICMDPT/PISTAPT)

PORT 28 00011100  PICO DATA          (PICOPT)

----------------------------------------------------------
PICO INTERFACE MEMORY MAP CONTROL
------------------------------------------------

For memory mapping control, a 8-bit port is used, where the memory model is defined; at cold start (Z80 Reset) the port must have a value of 0 in all the bits.

At startup, the interface resets this register to 0, and the memory mapping is as follows:


MEMORIES
--------

The pico interface will have the following memories:

1) FLASH MEMORY (32K X 8 BITS)

   The following modules are recorded in this memory:

   ----------------------------------------------------
    ORG -  END  MODULE
   ----------------------------------------------------
   0000 - 1FFF  ROM BOOT
   2000 - 3FFF  ROM EXROM WITH TS-PICO MODIFICATIONS
   4000 - 7FFF  ROM HOME  WITH TS-PICO MODIFICATIONS

This memory is automatically mapped at cold boot or after a hardware reset (Initial Condition) at address 0000 of the Z80, and has priority over any settings found on the bank control registers (0ffh or 0f4h), this is done by using the /BE = 0 signal, which is manifested via BIT 7 of the Memory Port = 0 (BOOT MODE)

BOOT FLAG (B7) = 0
A15 = 0 
A14 = 0 
A13 = 0			ROM ADDRESS( 0000 -> 01FFF )

THE MEMORY MAP AT STARTUP IS DEFINED AS FOLLOWS

-------------------
Z80 MAP 
HOME BANK ADDRESS 
TS2068 CHUNK
-------------------
FFFF ==============
	7	HOME RAM			(/BE=1)
E000 ==============
	6	HOME RAM			(/BE=1)
C000 ==============
	6	HOME RAM			(/BE=1)
A000 ==============
	4	HOME RAM			(/BE=1)
8000 ==============
	3	HOME RAM SCREEN 2 & OS RAM	(/BE=1)
6000 ==============
	2	HOME RAM SCREEN 1 & BASIC VARS	(/BE=1)
4000 ==============
	1	PICO RAM (8 KB)			(/BE=0)	RAM ADDRESS (Def. by Bits B0 -> B5)
2000 ==============
	0	PICO ROM BOOT/OS (8 KB)		(/BE=0) ROM ADDRESS( 0000 -> 01FFF )
0000 ==============


2) STATIC RAM MEMORY (512K X 8 BITS)

Static RAM has a double use, as storage memory and as program memory replacing the ROM memories of the TS2068 by 2 areas defined in the address space of RAM, these areas are defined below:

STORAGE AREA ( RAM ADDRESS 000000-77FFF)

Access to all this storage space can be done by the EXROM or ROSCS Banks, the space is shared, that is, for 2 different accesses, the same block of memory results in RAM.

In the EXROM bank, the space addressed by the CHUNKS 4 to CHUNKS 7 (8000 to FFFF) is accessed by 15 blocks of 32K Maximum (Blocks 1 to 15 defined in bits B0 - B3 of the Memory Control register)

This same memory can also be accessed through the ROSCS bank in its entirety addressable space CHUNKS 0 to CHUNKS 7 (0000 to FFFF) in 7 blocks of 64K Maximum each, defined in bits B0 - B2 of the Memory Control register). A total of 32K remain without addressing using this access mode)
```
