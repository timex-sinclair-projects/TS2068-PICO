## TS Pico Documentation

### Quick Start

The TS Pico extends the Timex/Sinclair BASIC LOAD and SAVE commands to communicate between the computer and the Pico. TS Pico commands are prefixed with _tpi:_.

#### Power Up

The TS Pico takes longer than the computer to start. As a result, your TS 2068 will look like it's locked up or has a hardware issue. This is normal.

A special circuit on the board holds the RESET line high for about 2-3 seconds, giving the Pico enough time to boot. After the 2-3 seconds, your computer will restart and you should see 3 copyright notices.

### Mounting TAP files and LOADing programs

The TS Pico uses TAP files. TAP files emulate physical tape and contain the same data blocks as tapes.

Loading a program with the TS Pico is a two-step process: first you must load ("mount") the TAP file, then you must load the program(s) within the TAP file.

For instance, to load Frogger, you would type:
1. LOAD "tpi:frogger.tap" - this command prepares the TAP file for your use (mounts is).
2. LOAD "" - this command loads the first program within the TAP file.

### Filename and Directory Limitations and Suggestions

#### Filenames
The Timex/Sinclair has a 10 character limit for filenames. 
* Ensure any filename (TAP files or the files within them) are 10 characters long or less.
* Avoid using non-alphanumeric characters. They tend to make typing the filename more difficult.
* The .tap extension does not count toward the 10 character limit.

#### Directories
The same 10 character limit applies to directory names.

The TS Pico will display directories as pages of 20 lines. If a directory contains more than 17 files, it will be split across multiple screens. You'll be prompted at the end of each screen if you wish to continue to the next.

* Limit directory names to 10 characters or less
* Use subdirectories to manage your programs

##

This new interface was developed for the [Timex Sinclair 2068 computer](https://www.timexsinclair.com/computers/timex-sinclair-2068/). It is a user-extensible interface to the Raspberry Pi Pico and a digital file storage solution.

Programmed in MicroPython, the TS Pico allows you to save and load programs from TAP files on an SD card. It features 512k of Flash memory, some of which holds its advanced operating system and some of which is available to you, as well as 512K of static RAM, all of which is available to you.

The TS Pico is difficult, but not impossible, to break. We do not recommend to making electronic or programming modifications if you do not have sufficient technical knowledge. It is possible to cause irreparable damage to the interface or to your computer.

The TS Pico extends standard BASIC SAVE, LOAD, VERIFY and MERGE commands. The commands start with _tpi:_ and they are only interpreted as extended commands if the TS Pico is connected and operational to the TS-2068.

## What are TAP Files?

[TAP files](https://sinclair.wiki.zxnet.co.uk/wiki/TAP_format) are the digital equivalent of a cassette tape. Like cassette tapes, they can hold one or more individual files.
The advantage of the TAP file format is that it behaves exactly like a tape, so programs written for use with a cassette tape will behave as expected.

Frogger, for instance, is actually several files on a cassette tape: a loader, a screen file that displays while the actual program loads. The Frogger TAP file contains all three of those programs.

## File and Directory Management
 
The TS 2068 has less on-screen display space than some other computers of the same time. As a result, we recommend the following file and directory management practices.

File Management
We recommend using your personal computer to manage files on the SD card.

Consistent with the TS 2068 filename restrictions, limit TAP filenames to 10 characters or less, not including the .TAP extension.

Directory Management
While there’s no enforced limit on the number of files you can have in a directory, it’s a good practice to not overload the directory.

Instead, use subdirectories to manage your TAP files. Use whatever organization method that makes sense for you. Keep in mind how subdirectories will affect the display of the directory listing.

## Troubleshooting

It’s bound to happen. You type in a command and the TS Pico or your TS 2068 throws up its digital hands and says “what the heck?”

While we’ve tried to make the TS Pico as bulletproof as possible, it’s a community project and we’re still learning.

If you encounter an error message, try the directory command to see if the TS Pico is still fully there:

LOAD “tpi:dir”

If you get a response, chances are you can just keep going.

If not, try:

**SAVE “tpi:close” **

If it takes a long time to respond, the watchdog timer in the TS Pico is waiting and will eventually do a soft reset. It’ll clear some internal variables and try to get back to a usable state.

We can’t guarantee that always works, so next try the TS Reset button. It pulls the RESET line on the Z80 down, causing a restart of the computer. You’ll see the three copyright messages and you should be able to continue.

And if that doesn’t work, turn your computer off and back on. That will definitely clear any issues and restore everything back to working order.

## Using the TS Pico

The TS Pico uses extended versions of the TS 2068 LOAD and SAVE commands to perform its operations.

All TS Pico commands are prefixed with _tpi:_, to signal that a command will follow.

## LOAD: The Basics
The TS Pico uses the LOAD command to perform the following operations:
* [Load (“mount”) a TAP file](#load-mount-a-tap-file)
* [Print the contents of the current working directory](#dir-get-a-directory)
* [Print the contents of a mounted TAP file](#tapdir-list-files-inside-a-tap)
* [Print the path to the current working directory](#path-display-the-path)

## SAVE: Sending Commands
The TS Pico uses the SAVE command for instructions that aren’t directly related to loading files:
* [Changing the working directory](#cd-change-working-directory)
* [Creating a new subdirectory](#md-create-a-subdirectory)
* [Deleting a subdirectory](#rm-remove-a-subdirectory)
* [Navigate through files in a TAP file](#ffw-and-rew)
* [Unmounting a TAP file](#close-unmount-a-tap-file)
* [Switch between physical tape and TS Pico](#sdcard-use-the-ts-pico)

***

### LOAD: Mount a TAP File
**LOAD “tpi:filename.tap”**

The first and most basic thing you can do with your TS Pico is to LOAD a TAP file.

This command instructs the TS Pico to “mount” the TAP file. It is the equivalent of inserting a cassette tape into your tape player.

To mount a TAP file, enter: 

**LOAD “tpi:filename.tap”** and press Enter.

Replace filename.tap with the name of the TAP file to mount.  Filenames are case-sensitive: frogger.tap and Frogger.tap are different files.

If the TS Pico finds the TAP file in the current working directory, it will load the file and report **0 OK, 0:1**.

Once you’ve mounted the TAP file, you can load any file or program in the TAP file with the appropriate commands.

To load the first file in the TAP file, type:

**LOAD “”**

Your TS 2068 will load the first file within the TAP file and report the type and its filename, just as if it were loading from actual tape, only loads faster.

***

### DIR: Get a Directory

**LOAD “tpi:dir”**

Chances are good that you won’t remember all the TAP files on your SD card. That’s where the tpi:dir command comes in handy.

When you send the directory request to the TS Pico, it’ll scan the current working directory and report its contents back to you.

If there are more than 20 files in the directory, you’ll see a prompt at the bottom of the screen to "Press N to stop:".

If you press any other key, the directory will continue to scroll through the items until all have been displayed.

#### Interpreting the Directory Output

The directory listing starts by printing the current working directory, or Path.

Subsequent lines display an index number for the file, the file name and file size.

Subdirectories are enclosed in <>. In the example to the left, <TAP0>, <SPEC>, <profile>, <forth> and <bad> are subdirectories.

***

### PATH: Display the Path

**LOAD “tpi:path”**

When you turn your TS 2068 on, the TS Pico will mount the /TAP folder on the SD card as the root, or base, folder.

Using the CD command, you can navigate to child directories.

While you can use DIR to see the current working directory and its files, there may be times when you only want to know what directory you are in. The PATH command will display just the current working directory.

***

### TAPDIR: List files inside a TAP

**LOAD “tpi:tapdir”**

Once you’ve mounted a TAP file with LOAD “tpi:filename.tap”, you can use TAPDIR to see the files inside it.

It’s important to note that TAP files can contain a number of individual files, but the minimum is usually two. TAP files are organized in blocks.

Almost every TAP file contains two files per program or data file within it: the header and the file itself. This format duplicates how the TS 2068 actually stores files on cassette tape.

The header holds information about the program or data file, including the file name, if there is one. The header is usually 19 bytes long and has a type of 00.

The program or data file does not have a filename, so you’ll see “n/a” in the filename column. It will have a variable file length and the type will be FF.

Some programs used “headerless” files as a way of copy protection, so you may see a program or data file that does not have a header file listed before it.

TAPDIR will tell you which block the “pointer” is on in a message and with a > next to the block. The pointer is where the next LOAD command will start. 

***

### CD: Change Working Directory
**SAVE “tpi:cd path”**

The TS Pico supports subdirectories on your SD card. We recommend using subdirectories to manage your TAP files, especially if you have a lot.

The CD command will tell the TS Pico to change to that directory.

The TS Pico will check if the directory exists before changing. It will ignore the command if the directory does not exist.

You can move “back up” to the parent directory with:

**SAVE “tpi:cd ..”**

You can only move up one directory level at a time. The TS Pico will not let you move above the root directory.

You can move to the root (top level) directory with:

**SAVE “tpi:cd /”**

***

### MD: Create a Subdirectory

**SAVE “tpi:md directory”**

The MD command will tell the TS Pico to create a subdirectory in the current working directory.

**Directory names are limited to 10 characters.** 

The TS Pico will check if the directory already exists before creating a directory. It will ignore the command if the directory exists.

You can create a subdirectory with the same name as a TAP file without harm.

You can move “back up” to the parent directory with:

**SAVE “tpi:cd ..”**

You can only move up one directory level at a time. The TS Pico will not let you move above the root directory.

***

### RM: Remove a Subdirectory

**SAVE “tpi:rm directory”**

The RM command will tell the TS Pico to remove a subdirectory in the current working directory.

The TS Pico will check if the directory already exists before creating a directory. It will ignore the command if the directory does not exist.

***

### FFW and REW

**SAVE “tpi:ffw”**

**SAVE “tpi:rew”**

Once you’ve mounted a TAP File, you can use the tpi:ffw and tpi:rew commands to move the LOAD pointer to different blocks in the TAP file.

In most cases, you’ll want to simply LOAD the contents of a TAP file. Sometimes, you may want to skip ahead an load a specific file.

You can do that either by specifying the name of the file within the TAP file or by moving the LOAD pointer to a specific block.

Keep in mind that your TS 2068 wants load a file starting with the header, so in most cases, you’ll want to FFW or REW to a header block (type 00; header blocks also show the file name).

***

### CLOSE: Unmount a TAP File

**SAVE “tpi:close”**

You must close, or unmount, the TAP file before you mount another TAP file.

Also, if you’d like to remove the SD card from your TS Pico, you should first close any open TAP files.

Once you get the “ok” from the TS 2068, you can safely mount another TAP file or remove the SD card.

***

### TAPE: Use the Cassette

**SAVE “tpi:tape”**

Use this command to route SAVE/LOAD commands to the TS 2068’s cassette interface ports (EAR/MIC).

You can use this command to load a file from a physical tape into memory or save the current memory contents to tape.

***

### SDCARD: Use the TS Pico

**SAVE “tpi:sdcard”**

If you’ve switched to the physical tape interface, use this command to switch back to using the TS Pico.

You can use this command to save a program you’ve loaded from tape to the TS Pico or to save a program loaded from the TS Pico to tape.

***

### TP_MODE System Variable
TP_MODE, a variable at 5DDBh (24027 decimal), controls whether SAVE/LOAD/VERIFY/MERGE commands go to cassette or the TS Pico.

* SAVE “tpi:tape” sets TP_MODE to 0
* SAVE “tpi:sdcard” sets TP_MODE to 1
You can read this variable via PEEK and use it in your programs.