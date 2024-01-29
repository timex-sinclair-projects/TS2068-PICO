# TS-Pico main routines

### ```dir_to_tap.py```

This script generates a TAP file containing four alphanumerical arrays: ```dirinfo0, dirinfo1, dirinfo2``` and ```dirinfo3```. Each array should be read (in this sequence) by a BASIC sentence ```LOAD "" DATA v$()```, where ```v$``` is each array's variable name.


 ```dirinfo0```: this array contains two elements:
 - Total number of items in ```dirinfo1``` array, containing names of directories or subfolders in current directory; we'll refer this number as ```m```
 - Total number of elements in ```dirinfo2``` and ```dirinfo3``` arrays; this number will be referred as number ```n```


 ```dirinfo1```: this is an array of ```m``` elements; one entry for each folder name in current directory.


 ```dirinfo2```: this is an array of ```n``` elements; one entry for each file in the current directory.

```dirinfo3```: this is also an array of ```n``` elements; one entry for each file's length info.


Since the length of each item is fixed, it is not stored in  ```dirinfo0``` array, but rather can be learned by  ```LEN a$(i)``` for instance



### Example

This small program will LOAD the four arrays and display its content on screen
```
10 LOAD "" DATA a$()
20 LOAD "" DATA b$()
30 LOAD "" DATA c$()
40 LOAD "" DATA d$()
45 REM nd will contain # of dirs 
50 LET nd=VAL a$(1)
55 REM and nf will contain # of files 
60 LET nf=VAL a$(2)
70 PRINT "Subdirs in current folder"
80 FOR i=1 TO nd
90 PRINT b$(i)
100 NEXT i
110 PRINT "Files in current folder"
120 FOR i=1 TO nf
130 PRINT c$(i); " ";d$(i) 
140 NEXT i
```
