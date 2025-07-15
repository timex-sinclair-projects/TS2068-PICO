# TS-Pico 1.1 Manual

## LOAD "TPI:GAMES.TAP"		

Load .TAP File FILENAME (10 CHARS MAX.)              

This command is used to select a digital tape image file in .TAP format located on the SD.

The file is read the first time from the root directory defined in the CONFIG.TXT file or otherwise the current directory defined by the SAVE "TPI:CD" command.

If the command is successful and the file exists the results is OK, otherwise an error occurs REPORT J.

### Not implemented 

Note that if the file is not found to open, the command will create one with the indicated name, 
allowing write operations. 

It is important that the file extension is .TAP, otherwise it will generate the error 
REPORT F - INVALID FILE NAME.

## SAVE “TPI:TAPE” 				      // Select TAPE port as Default	

## “123.COD”CODE 40000,100 // Load Code Block From TAPE

## SAVE “TPI:SDCARD”  			    // Select SD port as Default

## SAVE “123.COD” CODE 40000,100// Save Code Block to SD into .TAP File

## SAVE "TPI:CLOSE"				      // Close .TAP FIle
## LOAD "TPI:<FILENAME.TAP>" 		Load / Create a .TAP FILE to use.
## LOAD "TPI:TAPDIR" DATA A$
## LOAD "TPI:PATH" DATA A$()		A$=SD Path STRING A$(1) = 
## LOAD "TPI:CONFIG" DATA A$()	A$()=LOAD CONFIG STRING
## SAVE "TPI:CONFIG" DATA A$()	A$()=SAVE CONFIG STRING
## SAVE "TPI:CD  [PATH]" 		  Change Directory
## SAVE "TPI:CD\" 		 	        Change Directory to the ROOT
## SAVE "TPI:CLOSE" 			      Close Current TAP File
## SAVE "TPI:DELETE" 			    Delete Current TAP File & Close File
## SAVE "TPI:REWIND" 			    Rewind Tape Pointer
## SAVE "TPI:NEXT" 			      Move pointer to next Program Block
## SAVE "TPI:APPEND" 			    Move Pointer to the End of file
## SAVE "TPI:TAPE"			      Force to use Standard Tape Storage
## SAVE "TPI:SDCARD"			    Force to use SD Storage
## SAVE "TPI:STOP"			      Stop the SD Storage & Unmount SD
## SAVE "TPI:FRESET"			    Factory Reset Configuration



TS-Pico User Manual - Command Reference
Firmware Version: 1.2
Date: April 22, 2025

# Overview

The TS-Pico is a modern storage interface for Timex Sinclair computers that provides SD card access, Flash memory management, and ZX Spectrum compatibility. Commands are issued using the standard LOAD and SAVE syntax with special "tpi:" prefixes.

# Command Syntax
LOAD Commands: LOAD "tpi:command"
SAVE Commands: SAVE "tpi:command"
File Operations: LOAD "tpi:filename" or LOAD "tpi:&nnn" (where nnn is file index)

## LOAD Commands (File System)

### LOAD "tpi:dir"
Purpose: Display directory listing of current folder
Description: Shows all files and subdirectories in the current path with file sizes. Supports sorted listing and displays SD card space information.

### LOAD "tpi:path"
Purpose: Display current working directory
Description: Shows the current directory path on the SD card.

### LOAD "tpi:tapdir"
Purpose: Display contents of mounted TAP file
Description: Shows all blocks within the currently mounted TAP file, including block numbers, offsets, lengths, header status, and descriptions. Indicates current block pointer position.

### LOAD "tpi:&nnn"
Purpose: Mount file by index number
Description: Quickly mount a file using its index number from the directory listing (where nnn is the file number shown in tpi:dir).

### LOAD "filename"
Purpose: Mount a specific file
Description: Mount a TAP, DCK, ROM, or BIN file for processing.

## SAVE Commands (System Operations)
File and Directory Management

### SAVE "tpi:cd foldername"
Purpose: Change directory
Parameters: Optional CODE 1,0 to show directory after change
Description: Navigate to specified folder. Use ".." to go up one level, "/" to go to root.

### SAVE "tpi:md foldername"
Purpose: Make directory
Description: Create a new folder in the current directory.

### SAVE "tpi:rm foldername"
Purpose: Remove directory
Description: Delete a n empty directory.

## TAP File Navigation
### SAVE "tpi:ffw" or 
### SAVE "tpi:ffw" CODE n,0
Purpose: Fast forward in TAP file
Parameters: n = number of blocks to skip (default: 1)
Description: Move the TAP file pointer forward by specified number of blocks.

### SAVE "tpi:rew" or 
### SAVE "tpi:rew" CODE n,0
Purpose: Rewind in TAP file
Parameters: n = number of blocks to skip backward (default: 1)
Description: Move the TAP file pointer backward by specified number of blocks.

### SAVE "tpi:close"
Purpose: Unmount current file
Description: Close the currently mounted TAP/ROM/DCK file and clear all pointers.

### SAVE "tpi:append"
Purpose: Enable append mode
Description: Set the system to append newly saved files to the currently mounted TAP file.

## System Information

### SAVE "tpi:getinfo"
Purpose: Display system status
Description: Shows firmware version, ROM version, board revision, memory usage, SD card status, current mounted file, and configuration settings.

### SAVE "tpi:gethelp"
Purpose: Display command help
Description: Shows a comprehensive list of all available LOAD and SAVE commands with syntax.

### SAVE "tpi:getlog" or 
### SAVE "tpi:getlog" CODE n,0
Purpose: Display activity log
Parameters: n = number of bytes to display from end of log (0 = entire log)
Description: Shows system activity log with timestamps for debugging and monitoring.

### SAVE "tpi:verbose"
Purpose: Toggle verbose mode
Description: Enable/disable detailed status messages for commands.

## Memory and Flash Management
### SAVE "tpi:memboot" CODE mem,page
Purpose: Change ROM boot slot
Parameters:

mem = Memory type (1-2: 1=Flash, 2=SRAM)
page = Slot number (0-15)
Description: Configure which memory slot contains the boot ROM. Changes take effect after reboot.

### SAVE "tpi:memdock" CODE mem,page
Purpose: Change DCK (cartridge) slot
Parameters:
- mem = Memory type (1-2: 1=Flash, 2=SRAM)
- page = Slot number (0-15)
Description: Configure which memory slot contains the cartridge image.

### SAVE "tpi:blkrcv" or 
### SAVE "tpi:blkrcv" CODE length,offset
Purpose: Receive data block from the TS-Pico for Flash writing (\*)
Parameters:
- length = Number of bytes to write (0 = entire file)
- offset = Starting offset in file

Description: Internal command used for writing ROM/DCK images to Flash memory; however can also be used to receive an arbitrary block of data mounted
(\*.BIN, \*.ROM, etc)

### SAVE "tpi:rompatch"
Purpose: Prepare ROM patch update
Description: Mount the system ROM patch file to update the ROM from v1.0 to v1.2.

## ZX Spectrum Compatibility
### SAVE "tpi:zx48"
Purpose: Enter ZX Spectrum 48K mode
Description: Switch to ZX Spectrum compatibility mode.
Once you get ok, OUT 244,3 to switch to Spectrum mode. 
To return to TS mode, type: OUT 10, 100.

## System Maintenance
### SAVE "tpi:upgrade"
Purpose: Perform firmware upgrade
Description: CRITICAL: Automated firmware upgrade process. DO NOT INTERRUPT once started. Requires UPGRADE folder on SD card with new firmware files.

## File Type Support
Supported File Extensions
.TAP - Timex Sinclair tape files
.DCK - Cartridge/dock images
.ROM - ROM images
.BIN - Binary files

## File Operations
- Mounting: Files must be mounted before use
- Caching: Large files are cached to Flash memory for optimal performance
- Validation: System validates file types and block structures
- Logging: All file operations are logged with timestamps

### Configuration and Logging
Log Levels
0: INFO - General information
1: WARNING - Non-critical issues
2: ERROR - Error conditions
3: CRITICAL - Critical events requiring attention

## Memory Management
Flash Memory: Primary storage for cached files and system data
SRAM: High-speed temporary storage (Upper/Lower banks)
SD Card: External storage for user files
Internal Flash: Pico's internal storage for firmware and logs

## LED Status Indicators
- Solid ON: System activity in progress
- Slow Blink (0.8s): Normal operation/success
- Fast Blink (0.08s): Error condition
Pattern Blinks: Specific operations (file copying, upgrades)

## Error Codes and Status Messages
Status Codes
1: Success/OK
3: Error (J - Invalid I/O device)

## Best Practices
- Always check tpi:getinfo before major operations
- Use tpi:getlog to troubleshoot issues
- Enable verbose mode when learning the system
- Regular backups before firmware upgrades
- Check SD card space with tpi:dir
- Properly unmount files with tpi:close when done


# ROM settings

| Slot | Type | LSB/MSB | Start/Finish Addr | Remarks |
|---|---|---|---|---|
|00 | ROM/DCK | 0000 | 000000h - 007FFh |TS-Pico customized Spectrum ROM |
|01 | ROM | 0001 | 008000h - 00FFFh | TS-Pico customized TS-2068 ROM |
|02 | ROM/DCK| 0010 | 010000h - 017FFFh | Spectrum Diagnostics ROM |
|03 | ROM | 0011 | 010000h - 017FFFh | Rodolfo Guerra's team TK90/95 ROMs |
|04-07 | n/a | 0100-0111 | 020000h - 03FFFFh | Spare space for additional ROMs/DCKs |
|08 | DCK | 1000 | 040000h-04FFFFh | Pinball (LROS) |
|10 | DCK | 1010 | 050000h-05FFFFh | Flight Simulator (AROS)|
|12 | DCK | 1100 | 060000h-06FFFFh | Crazy Bugs (AROS) |
|14 | DCK | 1110 | 070000h-07FFFFh | Casino (AROS) |


For instance default configuration, with Spectrum cartridge and TS-2068 ROM is: 

```ROM.put(10) # binary 1010, Flash access for both DCK and ROM access``` 

```BANK.put(195) # =192 for DCK (Spectrum Emulator DCK) + 03 (Gus ROM)``` 


If we want to use the Spectrum DCK as ROM (not as a DCK), and use the Diagnostics cartridge as DCK instead, we would issue:

```ROM.put(10) # binary 1010, Flash access for both DCK and ROM access``` 

```BANK.put(32) # =32 for DCK (Diagnostics cart DCK) + 00 (Spectrum ROM)``` 


Notice that some images can be used either as a ROM or as a DCK; this is the case of the Spectrum and Diagnostics ROM. In these cases, it is better to store this images in even slots, so they can be accessed both ways. 

# Special Variable

TS-Pico special variable: 6340h