import utime
import _thread
import time
import gc
import os

from rp2 import StateMachine, asm_pio, PIO
from machine import Pin, freq

from TS.TPI_extcmd import *
import TS.sdcard


@asm_pio(                                       # Bank selection via A15..A18
    out_init=(PIO.OUT_LOW, ) * 4, 
    out_shiftdir=PIO.SHIFT_RIGHT,
    autopull=True,
    pull_thresh=8,
    )
def sel_bank():
    wrap_target()
    pull(noblock)
    mov(x, osr)
    wait (0, gpio, 13)
    jmp(pin, "low")
    out(null, 4)
    out(pins, 4)
    jmp("fin")
    label("low")
    out(pins, 4)
    label("fin")
    wait (1, gpio, 13)
    wrap()
    

@asm_pio(                                       # Control lines: /BE, A14_L, /U10_CE /U10_OE
    set_init=(PIO.OUT_HIGH, ) * 2,
    in_shiftdir=PIO.SHIFT_LEFT,
    out_init=(PIO.OUT_HIGH, ) * 2,
    out_shiftdir=PIO.SHIFT_RIGHT,
    autopull=True,
    pull_thresh=8,
    )
def set_ctrl():
    wrap_target()
# changed 28Aug2023
#    set(pins, 3)
#    mov(y, null)
#    mov(pins, invert(null))
    mov(pins, invert(null))
    mov(y, null)
    set(pins, 3)

    pull(noblock)
    mov(x, osr)
    wait (0, gpio, 13)
    nop()                  [2]
    jmp (pin, "low")
    out(null, 2)
    out(pins, 2)
    jmp("pass")
    label("low")
    in_(pins, 2)
    mov(y, isr)
    mov(isr, null)
    jmp(y_dec, "home")
    set(pins, 2)
    jmp("wait")
    label("home")
    jmp(y_dec, "pass")
    set(pins, 0)
    label("wait")
# added 28Aug2023
#    nop()					[4]
    nop()					[10]
    out(pins, 2)
    label("pass")
    wait (1, gpio, 13)
    wrap()


@asm_pio(                                # This routine adapted from https://github.com/keyvin/docnotes/blob/master/z80/Python/z80io.py
    sideset_init=(PIO.OUT_HIGH),
    out_init=(PIO.OUT_LOW,) * 8, 
    out_shiftdir=PIO.SHIFT_RIGHT,
#     autopull=True,
#     pull_thresh=8,
#     autopush=True,
#     push_thresh=9,
    in_shiftdir=PIO.SHIFT_LEFT,
    )
def TS_IO():
    wait (0, gpio, 14)      .side(1)     # We first wait for GPIO14=/PICOSEL to be low, then
    jmp(pin, "rd")          .side(1)     # ...if GPIO11=1 then it's a READ
    pull(noblock)           .side(0)
    out(pins, 8)            .side(0)     # if not, simply send all 8 bits
    jmp("fin")              .side(0)     # and JUMP to the end of the PIO program
    label("rd")                          # If it's a WRite, ...
    nop()                   .side(0)
    in_(pins, 9)            .side(0) [2] # we sample D0..D7 and A0. Notice the extra 2 cycles for sync
    push(noblock)           .side(0)
    label("fin")
    wait (1, gpio, 14)      .side(0)
    mov(null, osr)


@micropython.native
def blocks(arr: bytearray):                            # Returns all blocks from a .TAP in an array
    
    pos = 0
    blq = []

    while (pos < len(arr)):
        long = arr[pos] + (256*arr[pos+1])
        desde = pos + 2
        hasta = desde + long
        blq.append(arr[desde:hasta])
        
        pos = pos + long + 2
        
    gc.collect()
    print("Finished blocks")
        
    return(blq)


def LD_NOT_IMP(MQ: StateMachine, lista):                                              # Command not implemented
    SEND_MSG(MQ, "CMD OK but not yet implemented", "", 4)


def DIR(MQ: StateMachine, lista):                                                     # Directory listing

    led = Pin(25, Pin.OUT)
    led.value(1)

    if len(lista) <= 672:                                                             # if single screen call message routine with no scroll
        SEND_MSG(MQ, lista, "", 1)
    else:
        SEND_MSG2(MQ, lista, 1)                                                       # if not, call scrolling message routine
    utime.sleep(2)
    
    led.value(0)
   
   
def PATH(MQ: StateMachine, lista):

    SEND_MSG(MQ, "Current working dir is: ", os.getcwd(), 1)
            

def SA_NOT_IMP(MQ: StateMachine, ROM: StateMachine, BANK: StateMachine, pre, cmd, lista, files):           # Command not implemented
    
    SEND_MSG(MQ, "CMD OK, but not yet implemented", "", 4)

    return lista, files, False


def CDIR(MQ: StateMachine, ROM: StateMachine, BANK: StateMachine, pre, cmd, lista, files):
            
    SEND_MSG(MQ, "Attempting to CWD to dir: ", cmd[10:], 1)
    
    try:
        os.chdir(cmd[10:])
        lista, files = DIR_FILES()
        
    except OSError:                                                                 # if filesystem error, do nothing. Ignore and continue
        pass
    
    return lista, files, False
                

def UNMOUNT(MQ: StateMachine, ROM: StateMachine, BANK: StateMachine, pre, cmd, lista, files):
    
    global cur_buf
    global nxt_buf
    
    SEND_MSG(MQ, "Unmounting file. ", "", 1)
    
    cur_buf = []
    nxt_buf = []
    
    gc.collect()
            
    return lista, files, False


def MDIR(MQ: StateMachine, ROM: StateMachine, BANK: StateMachine, pre, cmd, lista, files):
    
    SEND_MSG(MQ, "Attempting to create dir: ", cmd[10:], 1)
    
    try:
        os.mkdir(cmd[10:])
        lista, files = DIR_FILES()
        
    except OSError:
        pass
    
    return lista, files, False
     
     
def ZX48(MQ: StateMachine, ROM: StateMachine, BANK: StateMachine, pre, cmd, lista, files):
    
    SEND_MSG(MQ, 'Changing to ZX48 mode. To returnto TS, type: SAVE "OUT 10, 100"', "", 1)
            
    return lista, files, True


def MEMBOOT(MQ: StateMachine, ROM: StateMachine, BANK: StateMachine, pre, cmd, lista, files):
    
    global dead
    dead = 0
    
    _thread.start_new_thread(CHK_STATUS, (MQ, ))
    
    par1 = (pre[4] * 256) + pre[3]
    par2 = (pre[6] * 256) + pre[5]
    
    if (par1 == 0 or par1 > 3 or par2 > 15):
        SEND_MSG(MQ, 'Wrong values, MEM=' + str(par1) + ', PAGE=' + str(par2), "OK values: MEM=1..3, PAGE=0..15", 4)
    else:            
        SEND_MSG(MQ, 'Change ROM to MEM=' + str(par1) + ', PAGE=' + str(par2), "", 1)
        val1 = memmap[0] & 12
        memmap[0] = val1 + par1
        val1 = memmap[1] & 240
        memmap[1] = val1 + par2
        
        ROM.put(memmap[0])
        BANK.put(memmap[1])
        
        while(MQ.tx_fifo() != 0):
            pass
        
        dead = 1
        
    return lista, files, False


def MEMDOCK(MQ: StateMachine, ROM: StateMachine, BANK: StateMachine, pre, cmd, lista, files):

    par1 = (pre[4] * 256) + pre[3]
    par2 = (pre[6] * 256) + pre[5]
    
    if (par1 == 0 or par1 > 3 or par2 > 15):
        SEND_MSG(MQ, 'Wrong values, MEM=' + str(par1) + ', PAGE=' + str(par2), "OK values: MEM=1..3, PAGE=0..15", 4)
    else:            
        SEND_MSG(MQ, 'Change DCK to MEM=' + str(par1) + ', PAGE=' + str(par2), "", 1)
        val1 = memmap[0] & 3
        memmap[0] = val1 + (par1 * 4)
        val1 = memmap[1] & 15
        memmap[1] = val1 + (par2 * 16)
        
        ROM.put(memmap[0])
        BANK.put(memmap[1])
        
    return lista, files, False


@micropython.native
def SEND_MSG(MQ: StateMachine, msg, msg1, st: bytes):                  # Sends a status message back to the TS, once a command is finished

    esc = MQ.put

    esc(64)
    esc(129)
    esc(st)
    esc(13)
    for m in msg:
        esc(m)
    if msg1:
        esc(13)
        for m in msg1:
            esc(m)
    esc(0)
    
    return


@micropython.native
def SEND_MSG2(MQ: StateMachine, msg, st: bytes):                       # Sends a SCROLLING status message back to the TS, once a command is finished
    
    global dead
    global kill
        
    esc = MQ.put
    r = range(640)
    
    scroll = "press N to stop                "
    
    esc(64)
    esc(134)
    esc(st)
    esc(13)
    
    while True:
        
        dead = 0
        _thread.start_new_thread(CHK_STATUS, (MQ, ))
    
        for i in r:
            esc(msg[i])
        for m in scroll:
            esc(m)
        
        dead = 1
        
        if kill:
            print("DIR failed", MQ.tx_fifo(), MQ.rx_fifo())
            dead = 1
            return
        
        esc(0)
        esc(100)
        MQ.get()    
        
        msg = msg[640:]
        
        if not msg:
            break
        
        if (len(msg) <= 672):
            r = range(len(msg))
            scroll = "--- End of list (N to exit) ---"
            
        else:
            r = range(672)
            
        if (MQ.get() == 78):
            return

    dead = 1
    
    return


@micropython.native
def CHK_STATUS(MQ: StateMachine):                                      # Watchdog that executes on the second thread, 
                                                                       # and kills the IO routine if needed.
    global dead
    global kill
    
    led = Pin(25, Pin.OUT)
    led.value(1)
    
    kill = 0
    
    print("Starting watchdog...")
    
    t_init = time.ticks_us()
    while (time.ticks_us() - t_init) < 5_000_000:
        if dead:
            break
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
        while MQ.tx_fifo() != 0:
            MQ.exec("pull (noblock)")
            MQ.exec("set (osr, null)")
        MQ.active(0)
        utime.sleep(.1)
        MQ.active(1)
        print("TX/RX FIFO successfully cleared. Operation finished")
        
        for i in range(10):
            utime.sleep(.1)
            led.toggle()
    else:
        print("Ending watchdog. Operation ended normally")
        
    kill = 0
    led.value(0)
    
    return


@micropython.native                                                    # Retrieves the next set Header-Block from the mounted TAP file, 
def GET_NXT_BUF():                                                     # starting from the current offset position
    
    global nxt_buf
    global offset
    global totlen
    if (offset >= totlen):
        return
    
    fwd = 0
    long = []
    tmp = bytearray()
    nxt_buf = []

    i = 0
    while i < 2:
        arch.seek(offset)
        long = arch.read(2)
        fwd = long[0] + (256 * long[1])
        tmp = arch.read(fwd)
        nxt_buf.append(tmp)
        offset = offset + fwd + 2
        i += 1
    return


@micropython.native
def SAVE_TS(MQ: StateMachine):                                                           # Implements the SAVE command on the TS side
    
    global kill
    global dead
    
    dead = 0


    r1 = range(21)
    crc_h = 0
    ant = 0
    esc = MQ.put
    
    hdr = bytearray(21)
    blk = bytearray(50000)                   # <---- ojo con tamaño con cuelgues en SAVE
    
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
        return
    
    totbytes = long + len(hdr)
    
    msg = "80 - " + str(totbytes) + " bytes saved OK"
    SEND_MSG(MQ, msg, [], 1)
    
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
    
    gc.collect()
    
    while(MQ.tx_fifo() != 0):
        pass
    
    print("Finished SAVE TS successfully", MQ.tx_fifo(), MQ.rx_fifo())

    return 


@micropython.native
def SAVE_ZX(MQ: StateMachine):                                               # ZX Spectrum-compatible SAVE routine
    
    global kill
    global dead
    
    dead = 0
    
    r1 = range(21)
    crc_h = 0
    ant = 0
    esc = MQ.put
    
    hdr = bytearray(21)
    blk = bytearray(50000)
    
    for i in r1:
        hdr[i] = MQ.get()
        
    long = (256*hdr[15]) + hdr[14] + 4
    r2 = range(long)
    
    MQ.get()
    
    for i in r2:
        blk[i] = MQ.get()
        if kill:
            print("SAVE failed", MQ.tx_fifo(), MQ.rx_fifo())
            dead = 1
            blk = []
            return

    while(MQ.rx_fifo() != 0):
        print(MQ.get())

    blk = blk[:long]
    
    hdr[0] = 19
    
    l_blk = len(blk) - 2
    
    blk1 = int (l_blk / 256)
    blk0 = l_blk - (blk1 * 256)
    
    blk[0] = blk0
    blk[1] = blk1
    
    dead = 1
    
    filename = hdr[4:14].decode()
    filename = filename.strip() + ".tap"         # remove spaces from filename
    filename = cur_path + "/" + filename
    print(filename)
    
    with open(filename, 'wb') as f1:
        f1.write(hdr)
        
    with open(filename, 'ab') as f1:
        f1.write(blk)
        
    hdr = []
    blk = []
    gc.collect()    
    
    while(MQ.tx_fifo() != 0):
        pass
    
    while(MQ.rx_fifo() != 0):
        print(MQ.get())
        
    print("Finished SAVE ZX successfully", MQ.tx_fifo(), MQ.rx_fifo())

    return 


@micropython.native
def LOAD_TS_LARGE(MQ:StateMachine, pre):                                     # Implements the LOAD command on the TS side; large TAPs

    global dead
    global arch
    global kill
    global cur_buf
    global nxt_buf
    
    dead = 0
    _thread.start_new_thread(CHK_STATUS, (MQ, ))
    
    pres = []
    
    r1 = range(10)
    totbytes = 0
    blq_t = 0
    crc = 0
    status = 1
    
    pres.append(pre)
    
    esc = MQ.put
    i = 0
    
    for ar in cur_buf:
        if (pre[0] != ar[0]):
            print("Block type error! ", ar[0], pre)
            status = 3
            dead = 1
            return
        
        totbytes += len(ar) + 2
        esc(64)
        for el in ar:
            MQ.put(el)
            if kill:                                                              # OJO!!!!!
                break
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

        if i >= 1:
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
            
        i += 1
        pres.append(pre)
        
    msg = str(totbytes) + " bytes loaded OK"
    SEND_MSG(MQ, msg, [], 1)

#     esc(64)
#     esc(1)

    if (offset < totlen):
        GET_NXT_BUF()
    cur_buf = nxt_buf
    
    while(MQ.tx_fifo() != 0):
        pass
    
    dead = 1
    print("Finished LOAD TS LARGE successfully")
    
    return
    
    
@micropython.native
def LOAD_TS_REG(MQ:StateMachine, pre):                                     # Implements the LOAD command on the TS side; regular TAPs 

    global cur_buf
    global nxt_buf
    global dead
    global kill
    global arch
    
    dead = 0
    _thread.start_new_thread(CHK_STATUS, (MQ, ))                                          
    
    pres = []
    
    r1 = range(10)
    totbytes = 0
    blq_t = 0
    crc = 0
    status = 1
    
    pres.append(pre)
    
    esc = MQ.put
    act = 0
    tot_arr = len(cur_buf) - 1
    
    for ar in cur_buf:
        if (pre[0] != ar[0]):
            print("Block type error! ", ar[0], pre)
            status = 3
            dead = 1
            return
        
        totbytes += len(ar) + 2
        esc(64)
        for el in ar:
            esc(el)
            if kill:                             # OJO!!!!!
                break
        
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
    
    msg = str(totbytes) + " bytes loaded OK"
    SEND_MSG(MQ, msg, "", 1)

#     esc(64)
#     esc(1)

    while(MQ.tx_fifo() != 0):
        pass
            
    cur_buf = []
    nxt_buf = []
    gc.collect()
    print(gc.mem_free())

    dead = 1
        
    print("Finished LOAD TS REGULAR successfully")
    
    return


@micropython.native
def LOAD_ZX_LARGE(MQ:StateMachine):                                         # ZX Spectrum-compatible LOAD routine; large TAPs

    global dead
    global kill
    global cur_buf
    global nxt_buf
    global arch
    
    dead = 0

    esc = MQ.put
    i = 0

    for ar in cur_buf:
        for el in ar:
            MQ.put(el)
            if kill:
                break
        
        if kill:
            print("LOAD failed!")
            dead = 1
            return
        
        if i >= 1:
            break
        
        i += 1
    
    dead = 1
    if (offset < totlen):
        GET_NXT_BUF()
    cur_buf = nxt_buf
    
    while(MQ.tx_fifo() != 0):
        pass
    
#     while(MQ.rx_fifo() != 0):
#         print(MQ.get())
        
    print("Finished LOAD ZX LARGE successfully", MQ.tx_fifo(), MQ.rx_fifo())

    return


@micropython.native
def LOAD_ZX_REG(MQ:StateMachine):                                              # ZX Spectrum-compatible LOAD routine; regular TAPs

    global dead
    global kill
    global cur_buf
    global nxt_buf
    global arch
    
    cnt_arr = len(cur_buf) - 1
    
    dead = 0
    esc = MQ.put
    
    for ar in cur_buf:
        for el in ar:
            MQ.put(el)
            if kill:
                break
        if cnt_arr:
            print(MQ.get())
            cnt_arr -= 1
        if kill:
            print("LOAD failed!")
            dead = 1
            return
        
    dead = 1
    
    while(MQ.tx_fifo() != 0):
        pass
    
    while(MQ.rx_fifo() != 0):
        print("Buffer ZX REG:", MQ.get())                                            # Informative; to see whether there's something left on the RX FIFO
        
    cur_buf = []
    nxt_buf = []
    gc.collect()
    print(gc.mem_free())
        
    print("Finished LOAD successfully", MQ.tx_fifo(), MQ.rx_fifo())

    return


@micropython.native
def PRINT_IO(MQ: StateMachine, pre):                                                         # LPRINT and LLIST processing
    
    prn = bytearray(10000)
    end_msg = "File 0001.txt closed OK"
    r1 = range(10)
    esc = MQ.put

    pos = 0
    while True:
        prn[pos] = pre[3]
        pos += 1
        
        esc(64)
        esc(1)
        
        pre = [0] * 10
        for i in r1:
            pre[i] = MQ.get()
        if pre[1] != 5:
            break
    
    esc(64)
    esc(1)
    
    SEND_MSG(MQ, end_msg, "", 1)
    
    while (MQ.tx_fifo() != 0):
        pass
  
    while (MQ.rx_fifo() != 0):
        print(MQ.get())
        
    print(MQ.tx_fifo(), MQ.rx_fifo(), pre)
    prn = prn[:pos]
    
    with open("/PRN/0001.txt", "w") as sal:                                           # PRINT output filename is fixed on this version; can be set up
            sal.write(prn)                                                            # in future version

    return

@micropython.native
def TS2068_IO():                                                        # Main IO loop, for SAVE, LOAD and commands processing
                                                                        # TS 2068 mode
    global dead                                                        # boolean to indicate whether an IO routine is "alive" or not. Used for watchdog CHK_STATUS
    global kill                                                        # boolean set to True when watchdog wants to end a misbehaving IO routine 
    global arch                                                        # string holding the current filename
    global nxt_buf                                                     # array that holds next (ping-pong) buffer to be loaded on a large (multi-blocks) TAP file
    global offset                                                      # integer pointer to current position on a large TAP file
    global totlen                                                      # integer holding total length in bytes, of a large TAP file
    global cur_buf                                                     # array that holds the current buffer in a large TAP file, or the whole TAP of regular size
    global memmap                                                      # array of two bytes: first is 0..15 bitmap for Flash/SRAM activation, 
                                                                       # second is bitmap for DCK/ROM addressing
    memmap = bytearray(2)

    input("Press any key to start ROM/DCK switching")
    
    ROM = StateMachine(4, set_ctrl, freq=150_000_000, in_base=Pin(0, Pin.IN), jmp_pin=Pin(26), set_base=Pin(21, Pin.OUT), out_base=Pin(19, Pin.OUT))
    ROM.active(1)

    BANK = StateMachine(5, sel_bank, freq=150_000_000, jmp_pin=Pin(26), out_base=Pin(15, Pin.OUT))
    BANK.active(1)
    
    memmap[0] = 14         # We save the value used before for Flash/SRAM ROM/DCK activation bitmap
    memmap[1] = 195        # and for DCK/ROM addressing, in the global array memmap

    ROM.put(memmap[0])     # This value is for Flash activation on DCK access (MSB=10), and also for ROM access (LSB=10)
    BANK.put(memmap[0])    # This value is for page 10 DCK (MSB=1010), page 3 ROM (LSB=0011). Change as desired to select ROM/DCK image from Flash
                           # Cart 00 = 128; cart 01 = 160; cart 02 = 192; cart 03 = 224




    
#     ROM = StateMachine(4, set_ctrl, freq=200_000_000, in_base=Pin(0, Pin.IN), jmp_pin=Pin(26), set_base=Pin(19, Pin.OUT), sideset_base=Pin(26, Pin.OUT))
#     ROM.active(1)
# 
#     BANK = StateMachine(5, sel_bank, freq=200_000_000, jmp_pin=Pin(26), out_base=Pin(15, Pin.OUT))
#     BANK.active(1)
# 
#     BANK.put(164)          # This value is for page 10 DCK (MSB=1010), page 3 ROM (LSB=0011). Change as desired to select ROM/DCK image from Flash
#                            # Cart 00 = 128; cart 01 = 160; cart 02 = 192; cart 03 = 224

    input("Press any key to start testing LOAD/SAVE routines...")

    led = Pin(25, Pin.OUT)
    led.value(0)
    
    pre = bytearray(10)
    r1 = range(10)
    
    arch = []
    cur_buf = []
    files = []
    lista = ""
    os.chdir("/TAP")
    
    SAVE = SAVE_TS
    LOAD = LOAD_TS_REG
    
    kill = 0
    offset = 0
    totlen = 0
    ld_large = False
    
    MQ = StateMachine(0, TS_IO, freq=15_000_000, out_base=Pin(2, Pin.OUT), in_base=Pin(2, Pin.IN), jmp_pin=Pin(11), sideset_base=Pin(12, Pin.OUT))
    MQ.active(0)
    utime.sleep(0.01)
    MQ.active(1)
    
    esc = MQ.put
    dead = 1
    kill = 0
    
    LD_funct = {
        "TPI:DIR": DIR,
        "TPI:PATH" : PATH,
        "TPI:TAPDIR" : LD_NOT_IMP,
        "TPI:CONFIG" : LD_NOT_IMP,
        "TPI:LIST" : LD_NOT_IMP,
        }
    
    SA_funct = {
        "TPI:CD " : CDIR,
        "TPI:MD " : MDIR, 
        "TPI:CLOSE": UNMOUNT,
        "TPI:ZX48" : ZX48,
        "TPI:MEMBOOT" : MEMBOOT,
        "TPI:MEMDOCK" : MEMDOCK,
        "TPI:DELETE" : SA_NOT_IMP ,
        "TPI:REW" : SA_NOT_IMP ,
        "TPI:FFW" : SA_NOT_IMP ,
        "TPI:APPEND" : SA_NOT_IMP ,
        "TPI:STOP" : SA_NOT_IMP ,
        "TPI:FRESET" : SA_NOT_IMP ,
        "TPI:OPPRINT" : SA_NOT_IMP ,
        "TPI:CLPRINT" : SA_NOT_IMP ,
        "TPI:PRNSZ" : SA_NOT_IMP ,
        "TPI:AUTOPG" : SA_NOT_IMP ,
        "TPI:AUTOLF" : SA_NOT_IMP ,
        "TPI:NOAUTOLF" : SA_NOT_IMP ,
        "TPI:BMP" : SA_NOT_IMP ,
        }
    
#     EXT_SA_funct = TPI_extcmd.EXT_SA_funct
#     EXT_LD_funct = TPI_extcmd.EXT_LD_funct

    lista, files = DIR_FILES()
    a = time.ticks_us()
    
    while True:
        if (MQ.rx_fifo()) != 0:
            
            esc(1)
            for i in r1:
                pre[i] = MQ.get()
                                                                                                      # pre(header)[0] is a command
            if pre[0] == 0 and pre[1] == 0:                                                           # pre[1] specifies which: if 0 -> SAVE   
                print("SAVE")
                _thread.start_new_thread(CHK_STATUS, (MQ, ))
                SAVE(MQ)
                lista, files = DIR_FILES()
            elif pre[0] == 0 and pre[1] < 10:                                                         # pre[1] 1->LOAD; 2->VERIFY; 3->MERGE
#                 dead = 0
#                 _thread.start_new_thread(CHK_STATUS, (MQ, ))
                print("LOAD/VERIFY/MERGE")                                                            # for simplicity if 0 < pre[1] < 10: call LOAD routine 
                LOAD(MQ, pre)
                
            elif pre[0] == 66 and pre[1] == 5:                                                        # commands are pre[0] == 66. PRINT commands are pre[1] == 5
                print("PRINT")                                                                        # and dealt with here. The rest with the COMMANDS routine below
                PRINT_IO(MQ, pre)
                lista, files = DIR_FILES()
                
            elif pre[0] == 66:
                print("COMMAND")
                zx48, f_name, lista, files = PROCESS_CMD(MQ, ROM, BANK, pre, lista, files, LD_funct, SA_funct)
                    
                if zx48:
#                     cur_buf = []
#                     nxt_buf = []
#                     gc.collect()
#                     
                    ZX48_IO(ld_large)
                
                if f_name:                                                                      # f_name is set upon return if command was MOUNT
                    cur_buf = []
                    nxt_buf = []
                    gc.collect()
                    offset = 0
                    totlen = os.stat(f_name)[6]
                    arch = open(f_name, "rb")
                    if (totlen > 55000):                                                         # Criteria to select LARGE vs REGULAR LOAD routine: totlen > 55k
                        LOAD = LOAD_TS_LARGE                                                     # of course could be modified, or configured in a config file
                        GET_NXT_BUF()
                        cur_buf = nxt_buf
                        ld_large = True
                    else:                    
                        LOAD = LOAD_TS_REG
                        cur_buf = bytearray(arch.read())
                        cur_buf = blocks(cur_buf)
                        ld_large = False
                        
                    print("File " + f_name + " mounted correctly")
                    
            else:
                print("Unrecognized command", pre)
                while MQ.rx_fifo() != 0:
                    MQ.get()
                while MQ.tx_fifo() != 0:
                    MQ.exec("pull (noblock)")
                    MQ.exec("set (osr, null)")
                MQ.active(0)
                utime.sleep(.01)
                MQ.active(1)
                
                for i in range(10):
                    utime.sleep(.1)
                    led.toggle()

                print(MQ.tx_fifo(), MQ.rx_fifo())
        
        else:
            if time.ticks_us() - a < 2_000_000:
                continue
            elif time.ticks_us() - a < 2_100_000:
                led.value(1)
            else:
                led.value(0)
                a = time.ticks_us()
                

@micropython.native
def ZX48_IO(ld_large):                                                              # Main IO loop, for SAVE, LOAD and commands processing
                                                                                    # ZX Spectrum mode
    global cur_buf
    global arch
    
    led = Pin(25, Pin.OUT)
    led.value(0)
    
    MQ = StateMachine(0, TS_IO, freq=15_000_000, out_base=Pin(2, Pin.OUT), in_base=Pin(2, Pin.IN), jmp_pin=Pin(11), sideset_base=Pin(12, Pin.OUT))
    MQ.active(0)
    
    utime.sleep(0.01)
    MQ.active(1)
    
    if ld_large:
        LOAD = LOAD_ZX_LARGE
    else:
        LOAD = LOAD_ZX_REG

    a = time.ticks_us()
    
    print("Starting ZX Mode")
    while True:
        
        if (MQ.rx_fifo()) != 0:
            
            a = MQ.get()
            
            if a == 76:                                                    # ASCII 'L' - for LOAD
                _thread.start_new_thread(CHK_STATUS, (MQ, ))
                LOAD_ZX_REG(MQ)
                
            elif a == 83:                                                  # ASCII 'S' - for SAVE
                _thread.start_new_thread(CHK_STATUS, (MQ, ))
                SAVE_ZX(MQ)
                print("Finished ZX SAVE")
                      
            elif a == 100:                                                  # ASCII 'X' - for EXIT. David, change this to whatever you thing suits better
                print("Ending ZX mode")
                gc.collect()
                print("Free mem: " + str(gc.mem_free()))
                break
            
            else:
                print("Unrecognized command")
                while MQ.rx_fifo() != 0:
                    MQ.get()
                while MQ.tx_fifo() != 0:
                    MQ.exec("pull (noblock)")
                    MQ.exec("set (osr, null)")
                MQ.active(0)
                utime.sleep(.01)
                MQ.active(1)
                print(MQ.tx_fifo(), MQ.rx_fifo())

        else:
            if time.ticks_us() - a < 2_000_000:
                continue
            elif time.ticks_us() - a < 2_100_000:
                led.value(1)
            else:
                led.value(0)
                a = time.ticks_us()

@micropython.native
def DIR_FILES():                                                         # Get all files and directories from current directory
                                                                         # and returns them in the arrays files[] and lista[]
    files = []
    lista = ""
    header = ""
    
    for dirs in os.ilistdir():

        if dirs[1] == 16384:
            lista += "%-22s" % ("<" + dirs[0] + ">") + "%10s" % "0 b"
    i = 0
    for archs in os.ilistdir():
        if archs[1] == 32768:
            nom = "%-22s" % archs[0]
            nom = nom[:22]
            size = int(archs[3])
            if size >= 1024:
                size = size / 1024
                size_txt = "%.2f" % (size) + " Kb"
            else:
                size_txt = str(size) + " b"
            lista += nom + "%10s" % (size_txt)
            files.append(archs[0])
            i += 1
            
    header = "Path:" + os.getcwd()
    header = header[:32]
    header = "%-32s" % (header)
    header += "%-22s" % "File Name" + "%-10s" % "    Size"  
    header += "--------------------------------"
    if not lista:
        lista = "%-32s" % ("Directory is empty")
    lista = header + lista

    return lista, files


@micropython.native
def PROCESS_CMD(MQ, ROM, BANK, pre, lista, files, LD_funct, SA_funct):             # Processes a command sent by the TS on the TS Pico, and returns 
                                                                                   # a boolean for Spectrum mode, a filename, and updated 
    global dead                                                                    # files[] and lista[] arrays
    zx48 = False
    
    esc = MQ.put
    cmd = bytearray(100)
    
    load_cmd = pre[1]
    f_name = []
    
    r1 = range(10)
    
    long = pre[7] + 256*pre[8] + 3
    rl = range(long)
    
    esc(64)
    esc(1)
    
    for l in rl:
        cmd[l] = MQ.get()
    
    cmd = cmd[:long].decode()
    cmd_exec = cmd[3:].upper()
    print(cmd_exec)
    rest_cmd = cmd[7:]
    
    f_name = []
    
    if load_cmd:                                                                   # Is it a "LOAD:tpi:..." command.....?
        if cmd_exec in  LD_funct:
            EXEC = LD_funct[cmd_exec]
            EXEC(MQ, lista)
            
        elif cmd_exec in  EXT_LD_funct:
            EXEC = EXT_LD_funct[cmd_exec]
            EXEC(MQ)
            
        elif rest_cmd in files:
            SEND_MSG(MQ, "Mounting file: ", rest_cmd, 1)
            f_name = rest_cmd
            
        else:
            SEND_MSG(MQ, "Error! File does not exists! ", rest_cmd, 0)
                
    else:                                                                                    # ...or it's a "SAVE:tpi:..." command
        if cmd_exec[:7] in SA_funct:
            cmd_exec = cmd_exec[:7]
            EXEC = SA_funct[cmd_exec]
            lista, files, zx48 = EXEC(MQ, ROM, BANK, pre, cmd, lista, files)
            
        elif cmd_exec in  SA_funct:
            EXEC = SA_funct[cmd_exec]
            lista, files, zx48 = EXEC(MQ, ROM, BANK, pre, cmd, lista, files)
            
        elif cmd_exec in  EXT_SA_funct:
            EXEC = EXT_SA_funct[cmd_exec]
            EXEC(MQ)
            
        else:
            SEND_MSG(MQ, "81 - Unrecognized command: ", cmd_exec, 5)
    
    while(MQ.tx_fifo() != 0):
        pass
    
    while MQ.rx_fifo() != 0:
        print(MQ.get())
        
    print("Exiting CMD processing", MQ.tx_fifo(), MQ.rx_fifo())
    
    return zx48, f_name, lista, files


# @asm_pio(                                       # Bank selection via A15..A18
#     out_init=(PIO.OUT_LOW, ) * 4, 
#     out_shiftdir=PIO.SHIFT_RIGHT,
#     autopull=True,
#     pull_thresh=8,
#     )
# def sel_bank():
#     wrap_target()
#     pull(noblock)
#     mov(x, osr)
#     wait (0, gpio, 13)
#     jmp(pin, "low")
#     out(null, 4)
#     out(pins, 4)
#     jmp("fin")
#     label("low")
#     out(pins, 4)
#     label("fin")
#     wait (1, gpio, 13)
#     wrap()
#     
# 
# @asm_pio(                                       # Control lines: /BE, A14_L, /U10_CE /U10_OE
#     set_init=(PIO.OUT_HIGH, ) * 3,
#     sideset_init=(PIO.OUT_HIGH),
#     in_shiftdir=PIO.SHIFT_LEFT,
#     )
# def set_ctrl():
#     wrap_target()
#     set(pins, 7)           .side(1)
#     wait (0, gpio, 13)     .side(1)
#     nop()                  .side(1) [2]
#     jmp (pin, "low")       .side(1)
#     set(pins, 4)           .side(1)
#     nop()                  .side(0)
#     jmp("wait")            .side(0)
#     label("low")
#     in_(pins, 2)           .side(1)
#     mov(x, isr)            .side(1)
#     mov(isr, null)         .side(1)
#     jmp(x_dec, "home")     .side(1)
#     set(pins, 1)           .side(1)
#     nop()                  .side(0)
#     jmp("wait")            .side(0)
#     label("home")
#     jmp(x_dec, "pass")     .side(1)
#     set(pins, 0)           .side(1)
#     nop()                  .side(0)
#     label("wait")
#     wait (1, gpio, 13)     .side(0)
#     jmp("again")           .side(1)
#     label("pass")
#     wait (1, gpio, 13)     .side(1)
#     label("again")
#     wrap()
