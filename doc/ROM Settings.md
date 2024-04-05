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
