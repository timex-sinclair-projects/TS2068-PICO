### LOAD "TAP:GAMES.TAP"
Load or Create .TAP File FILENAME (20 CHARS MAX.)              

Selects the digital tape image file in .TAP format located on the SD.

Note that if the file is not found to open, the command will create one with the indicated name, allowing write operations. 

It is important that the file extension is .TAP, otherwise it will generate the error 
__REPORT F - INVALID FILE NAME.__

If the command is successful and the file exists the results is OK, otherwise
an error occurs __REPORT F - INVALID FILE NAME.__
