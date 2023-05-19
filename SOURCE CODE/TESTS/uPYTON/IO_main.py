# This script tests bidirectional I/O between TS Pico and TS
# In particular, it implements "unified" routine for sending AND receiving on the same SM

# Use with the following (or any similar) BASIC program on the TS:
# 10 FOR i = 0 TO 30
# 20 OUT 15, (100+i)            # you can also try with OUT 14, n for data port
# 30 PRINT IN 15                # idem for IN on port 14
# 40 NEXT i

import utime, gc

from random import randint
import os
from rp2 import PIO, StateMachine, asm_pio
from machine import Pin

from TS.additional import TS_IO, set_ctrl, sel_bank


@micropython.native
def bloques(arr: bytearray):                            # Extract all blocks from a TAP file and returns an array of arrays of the blocks
    
    pos = 0
    blq = []

    while (pos < len(arr)):
        long = arr[pos] + (256*arr[pos+1])
        desde = pos + 2
        hasta = desde + long
        blq.append(arr[desde:hasta])
        
        pos = pos + long + 2
        
    gc.collect()
    print("Finished processing blocks")
        
    return(blq)


@micropython.native
def SAVE_HS(MQ: StateMachine):
    
    r1 = range(21)
    crc_h = 0
    ant = 0
    esc = MQ.put
    
    hdr = bytearray(21)
    blk = bytearray(65535)
    
    MQ.put(64)
    for i in r1:
        hdr[i] = MQ.get()
        
    for i in r1:
        if (i == 1) or (i == 2):
            continue
        ant = crc_h
        crc_h = crc_h ^ hdr[i]
        
    if (hdr[i] !=  ant):
        MQ.active(0)
        print("CRC ERROR!!!")
        MQ.active(1)
        
    long = (256*hdr[15]) + hdr[14] + 4
    r2 = range(long)
    
    MQ.put(64)
    MQ.put(1)
    for i in r2:
        blk[i] = MQ.get()
        
    msg = "81 - CRC Error!"
    totbytes = long + len(hdr)
    
    stat = 1
    
    if stat:
        msg = "80 - " + str(totbytes) + " bytes saved OK"

        MQ.put(64)
        esc(129)
        esc(1)
        esc(13)
        for m in msg:
            esc(m)
        esc(0)
    else:
        msg = "81 - CRC Error in header"
        MQ.put(64)
        esc(129)
        esc(0)
        esc(13)
        for m in msg:
            esc(m)
        esc(0)
        
#     print("we got this far....")
    
    gc.collect()
    blk = blk[:long]
    gc.collect()
    
    l_hdr = len(hdr) - 2
    hdr1 = int(l_hdr / 256)
    hdr0 = l_hdr - (hdr1 * 256)
    
    l_blk = len(blk) - 2
    blk1 = int (l_blk / 256)
    blk0 = l_blk - (blk1 * 256)
    
    hdr[2] = hdr[0]
    hdr[0] = hdr0
    hdr[1] = hdr1
    
    blk[2] = blk[0]
    blk[0] = blk0
    blk[1] = blk1
    
    filename = hdr[4:14].decode() + ".tap"
    print(filename)
    
    with open(filename, 'wb') as f1:
        f1.write(hdr)
        
    with open(filename, 'ab') as f1:
        f1.write(blk)
        
    gc.collect()    
    
    while(MQ.tx_fifo() != 0):
        pass
    
    print(MQ.tx_fifo(), MQ.rx_fifo())
#     print("Finished SAVE successfully")
    
    return 


@micropython.native
def LOAD_HS(MQ:StateMachine, pre, arr):

    pres = []
    r1 = range(10)
    totbytes = 0
    blq_t = 0
    crc = 0
    status = 1
    
    pres.append(pre)
    
    esc = MQ.put
    act = 0
    tot_arr = len(arr) - 1
    
    for ar in arr:
        if (pre[0] != ar[0]):
            status = 3
            print("Block type error! ", ar[0], pre[0])
            ar[0] = pre[0]
        totbytes += len(ar) + 2
        esc(64)
        for el in ar:
            MQ.put(el)
        
        blq_t = MQ.get()
        crc = MQ.get()
        ant = pre[0]
        
        if (el != crc):
            status = 3
#             print("CRC Error!")
        
        if act >= tot_arr:
            break
        
        esc(64)
        esc(1)
        
        pre = [0] * 10
        
        for i in r1:
            pre[i] = MQ.get()
        
        esc(1)
        act += 1
        print(blq_t, crc, el, ar[0], ant, status)
        pres.append(pre)
        
#     print(blq_t, crc, el, ar[0], ant, status)
    
    msg = str(totbytes) + " bytes loaded OK"
    esc(64)                         # Final message here
    esc(129)
    esc(1)
    for m in msg:
        esc(m)
    esc(0)
        
    while(MQ.tx_fifo() != 0):
        pass
    
    print("Finished LOAD successfully")
    print(pres, totbytes, MQ.tx_fifo(), MQ.rx_fifo())
    
    return
    
    
@micropython.native
def PROCESS_CMD(MQ, pre, msg, files):
    
    esc = MQ.put
    cmd = bytearray(100)
    lista_cmd = ['TPI:CDIR', 'TPI:MOUNT']
    msg_err = "81 - Command not supported"
    
    load_cmd = pre[1]
    f_mnt = []
    msg_mnt = []
    
    r1 = range(10)
    pre1 = bytearray(10)
    
    long = pre[7] + 256*pre[8] + 3
    rl = range(long)
    
    esc(64)
    esc(1)
    for l in rl:
        cmd[l] = MQ.get()
        
    cmd = cmd[:long]
    cmd_exec = cmd[3:].decode()
#     print(pre, cmd, cmd_exec)
    
    if load_cmd:
        
        if cmd_exec.upper() == "TPI:DIR":

            esc(64)
            esc(129)
            esc(1)
            for m in msg:
                esc(m)
            esc(0)
            
        else:
            
            f_mnt = cmd_exec[4:]
            msg_mnt = "Mounting file: " + f_mnt
            esc(64)
            esc(129)
            esc(1)
            for m in msg_mnt:
                esc(m)
            esc(0)

#             esc(64)
#             esc(1)
        
    else:
        
        if cmd_exec.upper() in lista_cmd:
            esc(64)
            esc(129)
            esc(0)
            for m in cmd_exec:
                esc(m)
            esc(0)
            
        else:    
            esc(64)
            esc(129)
            esc(5)
            for m in msg_err:
                esc(m)
            esc(0)
        
    MQ.get()
    
    while(MQ.tx_fifo() != 0):
        pass
    
    print(MQ.tx_fifo(), MQ.rx_fifo())
    
    return f_mnt


@micropython.native
def PERFORM_IO():
    
    MQ = StateMachine(0, TS_IO, freq=15_000_000, out_base=Pin(2, Pin.OUT), in_base=Pin(2, Pin.IN), jmp_pin=Pin(11), sideset_base=Pin(12, Pin.OUT))
    MQ.active(0)
    utime.sleep(0.01)
    MQ.active(1)
    
    pre = bytearray(10)
    r1 = range(10)
    esc = MQ.put

    os.chdir("TAP")
    arr = []
    f_mnt = []
    
    while True:
        
        files = []
        lista = "%-22s" % "File Name" + "%-10s" % "Size"  
        lista = lista + "--------------------------------"
        for dirs in os.ilistdir():

            if dirs[1] == 16384:
                lista += "%-22s" % ("<" + dirs[0] + ">") + "%10s" % "0 b"
        i = 0
        for archs in os.ilistdir():
            if archs[1] == 32768:
                nom = "%-22s" % archs[0]
                nom = nom[:22]
                lista += nom + "%10s" % (str(archs[3]) + ' b')
                files.append(archs[0])
                i += 1
        gc.collect()
        print("Free mem at start: " + str(gc.mem_free()))
    
        esc(1)
        for i in r1:
            pre[i] = MQ.get()
            
        if pre[0] == 0 and pre[1] == 0:
            print("SAVE")
            SAVE_HS(MQ)
        elif pre[0] == 0 and pre[1] < 10:
            print("LOAD/VERIFY/MERGE")
            LOAD_HS(MQ, pre, arr)
        elif pre[0] == 66:
            print("COMMAND")
            f_mnt = PROCESS_CMD(MQ, pre, lista, files)
            if f_mnt:
                archivo = open(f_mnt)
                arr = bytearray(archivo.read())
                arr = bloques(arr)
                print("File " + f_mnt + " mounted correctly")

        else:
            print("Unrecognized command", pre[0], pre[1])
            MQ.active(0)
            utime.sleep(.01)
            MQ.active(1)
        
        print("Free mem at finish: " + str(gc.mem_free()))
        
    return    
        

ROM = StateMachine(4, set_ctrl, freq=75_000_000, in_base=Pin(0, Pin.IN), jmp_pin=Pin(22), set_base=Pin(19, Pin.OUT), sideset_base=Pin(26, Pin.OUT))
ROM.active(1)

BANK = StateMachine(5, sel_bank, freq=75_000_000, jmp_pin=Pin(22), out_base=Pin(15, Pin.OUT))
BANK.active(1)

input("Press any key to start ROM/DCK switching")

# archivo = open("TAP/Basic 64.tap")
# arr = bytearray(archivo.read())
# arr = bloques(arr)
# for ar in arr:
#     print(len(ar))

BANK.put(163)          # This value is for page 0 ROM (LSB=0000) , page 10 DCK (MSB=1010). Change as desired to select ROM/DCK image from Flash

a = 0

input("Press any key to start testing LOAD/SAVE routines...")
    
PERFORM_IO()
    

