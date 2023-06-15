# This script tests bidirectional I/O between TS Pico and TS
# In particular, it implements "unified" routine for sending AND receiving on the same SM

# Use with the following (or any similar) BASIC program on the TS:
# 10 FOR i = 0 TO 30
# 20 OUT 15, (100+i)            # you can also try with OUT 14, n for data port
# 30 PRINT IN 15                # idem for IN on port 14
# 40 NEXT i

import utime, gc
import _thread

from random import randint
import os
from rp2 import PIO, StateMachine, asm_pio
from machine import Pin

from TS.TSPico_IO import TS_IO, set_ctrl, sel_bank, blocks


@micropython.native
def SEND_MSG(MQ: StateMachine, msg, st: bytes):                  # Sends a status message back to the TS, once a command is finished

    esc = MQ.put

    esc(64)
    esc(129)
    esc(st)
    esc(13)
    for m in msg:
        esc(m)
    esc(0)

    return


@micropython.native
def SAVE_HS(MQ: StateMachine):                                   # Implements the SAVE command on the TS side
    
    global dead
    global kill
    
    dead = 0
    
    r1 = range(21)
    crc_h = 0
    ant = 0
    esc = MQ.put
    
    hdr = bytearray(21)
    blk = bytearray(50000)
    
    MQ.put(64)
    for i in r1:
        hdr[i] = MQ.get()
        
    for i in r1:
        if (i == 1) or (i == 2):
            continue
        ant = crc_h
        crc_h = crc_h ^ hdr[i]
        
    if (hdr[i] !=  ant):
        print("CRC ERROR!!!")
        dead = 1
        return
        
    long = (256*hdr[15]) + hdr[14] + 4
    r2 = range(long)
    
    MQ.put(64)
    MQ.put(1)
    for i in r2:
        blk[i] = MQ.get()
    
    if kill:
        print("SAVE failed", MQ.tx_fifo(), MQ.rx_fifo())
        dead = 1
        blk = []
#         gc.collect()
        return
    
    totbytes = long + len(hdr)
    
    msg = "80 - " + str(totbytes) + " bytes saved OK"
    SEND_MSG(MQ, msg, 1)
   
    dead = 1
    
    blk = blk[:long]
#     gc.collect()
    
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
        
    hdr = []
    blk = []
#     gc.collect()    
    
    while(MQ.tx_fifo() != 0):
        pass
    
    print("Finished SAVE successfully", MQ.tx_fifo(), MQ.rx_fifo())

    return 


@micropython.native
def LOAD_HS(MQ:StateMachine, pre, arr):                                     # Implements the LOAD command on the TS side

    global dead
    global kill
    
    dead = 0
    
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
            print("Block type error! ", ar[0], pre[0])
            status = 3
            dead = 1
            return
        
        totbytes += len(ar) + 2
        esc(64)
        for el in ar:
            MQ.put(el)
        
        if kill:
            print("LOAD failed!")
            dead = 1
            return
        
        blq_t = MQ.get()
        crc = MQ.get()
        ant = pre[0]
        
        if (el != crc):
            status = 3
#             print("CRC Error!")
        
        if act >= tot_arr:
            break
        
        pre = [0] * 10
        
        esc(64)
        esc(1)
        for i in r1:
            pre[i] = MQ.get()
            
        esc(1)
        
        if kill:
            print("LOAD failed!")
            dead = 1
            return
        
        act += 1
        print(blq_t, crc, el, ar[0], ant, status)
        pres.append(pre)
        
#     print(blq_t, crc, el, ar[0], ant, status)
    
    msg = str(totbytes) + " bytes loaded OK"
    SEND_MSG(MQ, msg, 1)
        
    while(MQ.tx_fifo() != 0):
        pass
    
    print("Finished LOAD successfully")
    print(pres, totbytes, MQ.tx_fifo(), MQ.rx_fifo())
    
    dead = 1
    
    return
    
    
@micropython.native
def PROCESS_CMD(MQ, pre, msg, files):                                      # Processes a command sent by the TS on the TS Pico, and returns a result
    
    global dead
    global kill
    
    dead = 0
    
    status = 1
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
            SEND_MSG(MQ, msg, status)
            
        else:
            f_mnt = cmd_exec[4:]
            if f_mnt in files:
                msg_mnt = "Mounting file: " + f_mnt
            else:
                msg_mnt = "Error! File " + f_mnt + " not found!"
                status = 0
                f_mnt = []
            SEND_MSG(MQ, msg_mnt, status)
            
    else:
        if "TPI:CD " in cmd_exec.upper():
            SEND_MSG(MQ, cmd_exec, 1)
            
        elif cmd_exec.upper() in lista_cmd:
            SEND_MSG(MQ, cmd_exec, 0)
        else:
            SEND_MSG(MQ, msg_err, 5)
        
    MQ.get()
    
    while(MQ.tx_fifo() != 0):
        pass
    
    print(MQ.tx_fifo(), MQ.rx_fifo())
    
    dead = 1
    
    return f_mnt


@micropython.native
def PERFORM_IO():                                                         # Main IO loop, for SAVE, LOAD and commands processing
    
    global dead
    global kill
    
    kill = 0
    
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
        lista = "%-22s" % "File Name" + "%-10s" % "    Size"  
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
            _thread.start_new_thread(CHK_STATUS, (MQ, ))
            print("SAVE")
            SAVE_HS(MQ)
        elif pre[0] == 0 and pre[1] < 10:
            _thread.start_new_thread(CHK_STATUS, (MQ, ))
            print("LOAD/VERIFY/MERGE")
            LOAD_HS(MQ, pre, arr)
        elif pre[0] == 66:
            _thread.start_new_thread(CHK_STATUS, (MQ, ))
            print("COMMAND")
            f_mnt = PROCESS_CMD(MQ, pre, lista, files)
            if f_mnt:
                arr = []
                archivo = open(f_mnt)
                arr = bytearray(archivo.read())
                arr = blocks(arr)
                print("File " + f_mnt + " mounted correctly")

        else:
            print("Unrecognized command", pre[0], pre[1])
            print(MQ.tx_fifo(), MQ.rx_fifo())
            while MQ.rx_fifo() != 0:
                MQ.get()
            MQ.active(0)
            utime.sleep(.01)
            MQ.active(1)
        
        print("Free mem at finish: " + str(gc.mem_free()))
        
    return    
        

@micropython.native
def CHK_STATUS(MQ: StateMachine):                                      # Watchdog that executes on the second thread, 
                                                                       # and kills the IO routine if needed
    global dead
    global kill
    
    kill = 0
    totcount = 0
    
    print("Starting watchdog...")
    while totcount <= 500:
        utime.sleep(.01)
        if dead:
            break
        totcount += 1
    if not dead:
        print("Abnormal termination. Clearing TX/RX FIFO....")
        while not dead:
            MQ.exec("pull (noblock)")
            MQ.exec("set (osr, null)")
            MQ.exec("set (isr, null)")
            MQ.exec("push (noblock)")
            kill = 1
        while MQ.rx_fifo() != 0:
            MQ.get()
        MQ.active(0)
        utime.sleep(.1)
        MQ.active(1)
        print("TX/RX FIFO successfully cleared. Operation finished")
        
    else:
        print("Ending watchdog. Operation ended normally")
        
    kill = 0
    
    return


ROM = StateMachine(4, set_ctrl, freq=75_000_000, in_base=Pin(0, Pin.IN), jmp_pin=Pin(22), set_base=Pin(19, Pin.OUT), sideset_base=Pin(26, Pin.OUT))
ROM.active(1)

BANK = StateMachine(5, sel_bank, freq=75_000_000, jmp_pin=Pin(22), out_base=Pin(15, Pin.OUT))
BANK.active(1)

global dead
global kill

input("Press any key to start ROM/DCK switching")

BANK.put(162)          # This value is for page 10 DCK (MSB=1010), page 3 ROM (LSB=0011). Change as desired to select ROM/DCK image from Flash

input("Press any key to start testing LOAD/SAVE routines...")
    
PERFORM_IO()
