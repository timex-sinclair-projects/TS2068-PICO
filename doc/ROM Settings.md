# ROM settings

| Slot | Type | LSB/MSB | Offset | Remarks |
|---|---|---|---|---| 
|00 | Spec 1 | 0000 | 00000h | |
|01 | 02.05 | 0001 | 08000h | |
|02 | 24.05 | 0010 | 10000h | |
|03 | 15.09 | 0011 | 18000h | Gus latest version |
|04 | 25.07 | 0100 | 20000h | | 
|05 | 08.09 |> 0101 | 28000h|  Gus prev version 
|06 | Crazy | 0110 | 30000h | DCK |
|08 | Horace | 1000 | 40000h | DCK |
|10 | Gyruss | 1010 | 50000h | DCK |
|12 | DCK Emul | 1100 | 60000h | DCK |
|13 | ROM SP1 | 1101 | 70000h | |
|14 | ROM SP2 | 1110 | 78000h | |

ROM versions dates on the Copyright messages are in DD.MM format 
(sorry, it's for internal use only).To use, please set 

ROM.put(10) # binary 1010, Flash access for both DCK and ROM access 
BANK.put(195) # =192 for DCK (Spectrum Emulator DCK) + 03 (Gus ROM) 
