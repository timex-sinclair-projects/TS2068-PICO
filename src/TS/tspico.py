#############
# CHANGELOG #
#############

# - BIG NEWS: Implement Flash update, both to the SRAM and/or the Flash memory
# - Cleared TMP directory on the Pico Flash at startup (lines 1582-1586)
# - Option for sorting DIR (lines lines 1814, 1819)
# - Added new function FILL_BUF common to to REW, FWD, LOAD_TS and LOAD_ZX. Reworked all buffers fillings
# - Added logging function to 'activity.log' w/ 4 levels: INFO, WARNING, ERROR and FATAL ERROR
# - LOAD routine now validates block type, to avoid error on LOAD "" CODE for a BASIC pgm for instance
# - Implemented append newly SAVEd file to currently mounted TAP
# - Fixed small errors on mounting file and tap_idx references. Now mounting an already mounted file (remounting?)
#   behaves correctly, i.e. goes to the first block of the TAP
# - New, proper MOUNT_FILE() routine
# - Fixed LOADing non-existent filename from .TAP
# - Fixed special characters in filename
# - Added SAVE "tpi:getlog" CODE nn, 0 to retrieve the last nn bytes of activity.log, or all of it (w/o CODE...)
# - Incorporated some try..except blocks in troublesome, failing parts
# - Small cleanup here and there

# TO DO:
#=======
# primary support for TZX files
# Implement array for I/O 
# Debug LPRINT, LLIST, etc
# Disabling ROM and DCK mapping. New StateMachines
# Add descriptive of each slot in the Flash in config.ini
# Error codes on functions
# Implement EXT_CMD
# STATUS function


import utime
import _thread
import time
import gc
import os
import json

from rp2 import StateMachine, asm_pio, PIO
from machine import Pin, freq, SPI

from TS.sdcard import *
from TS.extcmd import *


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
    nop()                  [10]
    out(pins, 2)
    label("pass")
    wait (1, gpio, 13)
    wrap()


@asm_pio(                                # This routine adapted from https://github.com/keyvin/docnotes/blob/master/z80/Python/z80io.py
    sideset_init=(PIO.OUT_HIGH),
    out_init=(PIO.OUT_LOW,) * 8, 
    out_shiftdir=PIO.SHIFT_RIGHT,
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
    mov(null, osr)          .side(1)


def BLINK_FAST():                                               # This routine...well...blinks the onboard LED fast!
                                                                # Used by the CACHE_FILE routine
    global dead
    
    led = Pin(25, Pin.OUT)
    utime.sleep(.2)
    
    while not dead:
        led.toggle()
        utime.sleep(.05)
        
    return    


def BLINK_ERROR():                                             # Again, an onboard LED-blinking routine. This for an error condition

    led = Pin(25, Pin.OUT)
    led.value(1)

    for i in range(10):
        utime.sleep(.1)
        led.toggle()
    
    led.value(0)
        
    return


def SAVE_LOG():                                                                  # Saves log_entries to the 'activity.log' file in flash
    
    global log_entries
    
    with open("/activity.log", "a") as logfile:
        logfile.write(log_entries)
        
    log_entries = ""

    return


def LOG(msg, level):                                                                    # Adds a timestamped new entry to log_entries
    
    global log_entries
    global LOG_LEVEL
    
    if level < LOG_LEVEL:
        return
    
    log_entries += "[" + str(time.ticks_us()) + "] "
    log_entries += msg + "\n"
    
    return


def LD_NOT_IMP(MQ: StateMachine, lista):                                              # Output for not implemented LOAD Command 
    
    SEND_MSG(MQ, "CMD OK but not yet implemented", "", 4)
    
    return


def DIR(MQ: StateMachine, lista):                                                     # Directory listing

    global VERBOSE

    led = Pin(25, Pin.OUT)
    led.value(1)
    
    if len(lista) <= 672:                                                                # if single screen call message routine with no scroll
        prev_VERBOSE = VERBOSE
        VERBOSE = True
        SEND_MSG(MQ, lista, "", 1)
        VERBOSE = prev_VERBOSE
    else:
        SEND_MSG2(MQ, lista, 1)                                                                    # if not, call scrolling message routine
        
    led.value(1)
    utime.sleep(2)
    led.value(0)
   
   
def PATH(MQ: StateMachine, lista):                                                                             # Show current directory
    
    global cur_path
    global VERBOSE
    
    prev_VERBOSE = VERBOSE
    VERBOSE = True
    SEND_MSG(MQ, "Current working dir is: ", public_path(), 1)
    VERBOSE = prev_VERBOSE
    
    return
    

def TAPDIR(MQ: StateMachine, lista):                                                        # Display contents of currently mounted TAP file
    
    global offset
    global offset_tbl
    global VERBOSE
    global tap_idx
    
    if offset_tbl:
        nom = "File :" + f_name
        
        if len(nom) > 32:
            nom = nom[:15] + ".." + nom[-15:]
        else:
            nom = "%-32s" % (nom)
        nom += "Pointer now on block: %02d        " % tap_idx
        nom += " #  Offset   Len  Hdr?   Desc.  "
        nom += "--------------------------------"
        
        idx = 0

        for el in offset_tbl:
            if idx == tap_idx:
                nom += ">%02d " % idx
            else:            
                nom += " %02d " % idx
                
            nom += "%6s  " % el[0]
            nom += "%5s " % el[1]
            nom += el[2] + "  "
            nom += "%-10s" % el[3]
            
            idx += 1
            
    else:
        nom = " --  No .TAP file mounted!  --  "
        LOG("WARNING: no file mounted in TAPDIR", 1)
        
    if len(nom) <= 672:                                                             # if single screen call message routine with no scroll
        prev_VERBOSE = VERBOSE
        VERBOSE = True
        SEND_MSG(MQ, nom, "", 1)
        VERBOSE = prev_VERBOSE
    else:
        SEND_MSG2(MQ, nom, 1)                                                               # if not, call scrolling message routine

    return


def SA_NOT_IMP(MQ: StateMachine,ROM: StateMachine,                                                      # Output for not implemented SAVE Command 
               BANK: StateMachine, pre, cmd, lista, files):
    
    SEND_MSG(MQ, "CMD OK, but not yet implemented", "", 4)

    return lista, files, False


def dir_exists(filename):                                                                   # Checks whether filename's directory exists or not
    try:
        return (os.stat(filename)[0] & 0x4000) != 0
    except OSError:
        return False
        
        
def file_exists(filename):                                                                             # Checks whether filename exists or not
    try:
        return (os.stat(filename)[0] & 0x4000) == 0
    except OSError:
        return False
    
    
def public_path():                                                                                     # Returns the public version of the path
    
    global cur_path
    
    try:
        #cur_path = os.getcwd()
        return ("/" + cur_path[8:])
    
    except OSError:
        return "OS Error"
    

def APPEND(MQ: StateMachine, ROM: StateMachine,                                                # Start appending each newly SAVEd file to currently mounted TAP
         BANK: StateMachine, pre, cmd, lista, files):

    global append
    global f_name
    
    if f_name:
        append = True
        SEND_MSG(MQ, "Append new file to: ", f_name, 1)
    else:
        SEND_MSG(MQ, "No file mounted. Append failed", "", 4)

    return lista, files, False


def CDIR(MQ: StateMachine, ROM: StateMachine,                                                         # Changes path to specified DIRectory
         BANK: StateMachine, pre, cmd, lista, files):
    
    global cur_path
    
    ACTIVATE_SD()
    
    potential_new_path = cmd[10:]
    if potential_new_path == ".." and cur_path.count("/") > 2:
        # remove the last element from the current path
        # unless the last element is TAP
        #print("attempt to move up one directory")
        path_list = list(cur_path.split("/"))       # convert current path to a list
        path_list.pop(0)  # remove the first element, which is blank
        path_list.pop()   # remove the last element
        new_path = "/".join(path_list)
        
    elif potential_new_path == "/":
        # move to the top
        new_path = "/sd/TAP"
          
    elif dir_exists(cur_path + "/" + potential_new_path):
        # it's a valid path
        new_path = cur_path + "/" + potential_new_path
    else:
        # no changes bc it doesn't meet any of the tests above
        new_path = cur_path
    
    
    #new_path = cur_path + "/" + cmd[10:]
    #print (cur_path,new_path)
    #os.chdir(cur_path)

    #message = "Changed dir to: "  + cmd[10:]
    #status = 1
    
    try:
        os.chdir(new_path)
        cur_path = os.getcwd()
        message = "Changed dir to: "  + cmd[10:]
        status = 1
        gc.collect()
        lista, files = DIR_FILES()
        
    except OSError:                                                                 # if filesystem error, do nothing. Ignore and continue
        
        message = "OS error changing to: "  + cmd[10:]
        status = 3
    
    os.umount("/sd")
    
    MQ = ACTIVATE_MQ()
    
    SEND_MSG(MQ, message, "Current: " + cur_path, status)
    
    return lista, files, False
                

def UNMOUNT(MQ: StateMachine, ROM: StateMachine,                                                     # Unmount currently mounted file 
            BANK: StateMachine, pre, cmd, lista, files):
    
    global cur_buf
    global f_name
    global tap_idx
    global offset_tbl
    global append
    
    SEND_MSG(MQ, "Unmounting file. ", "", 1)
    
    cur_buf = []
    f_name = []
    offset_tbl = []
    tap_idx = 0
    append = False
    
    try:
        os.remove("/TMP/dckimage.tap")    
        os.remove("/TMP/temp.tap")    
    except:
        pass
    
    gc.collect()
            
    return lista, files, False


def MDIR(MQ: StateMachine, ROM: StateMachine,                                                          # MAKE DIRectory in the current path                         
         BANK: StateMachine, pre, cmd, lista, files):
    
    global cur_path
    
    ACTIVATE_SD()
    os.chdir(cur_path)
    
    message = "Created dir: "  + cmd[10:]
    status = 1
    
    try:
        os.mkdir(cmd[10:])
        lista, files = DIR_FILES()
        
    except OSError:
        
        message = "OS error creating: "  + cmd[10:]
        status = 3
    
    os.umount("/sd")
    MQ = ACTIVATE_MQ()
    
    SEND_MSG(MQ, message, "", status)
    
    return lista, files, False
                

def RMDIR(MQ: StateMachine, ROM: StateMachine,                                                       # Output for not implemented SAVE Command 
          BANK: StateMachine, pre, cmd, lista, files):
    
    global cur_path
    
    ACTIVATE_SD()
    os.chdir(cur_path)
    
    message = "Removed dir: "  + cmd[10:]
    status = 1
    
    try:
        os.rmdir(cmd[10:])
        lista, files = DIR_FILES()
        
    except OSError:
        
        message = "OS error removing: "  + cmd[10:]
        status = 3
    
    os.umount("/sd")
    MQ = ACTIVATE_MQ()
    
    SEND_MSG(MQ, message, "", status)
    
    return lista, files, False
                

def ZX48(MQ: StateMachine, ROM: StateMachine,                                                          # Changes to ZX Spectrum 48 compat mode 
         BANK: StateMachine, pre, cmd, lista, files):
    
    SEND_MSG(MQ, 'Changing to ZX48 mode. To returnto TS, type: SAVE "OUT 10, 100"', "", 1)
            
    return lista, files, True


def MEMBOOT(MQ: StateMachine, ROM: StateMachine,                                          # Changes ROM slot to boot from; either SRAM or Flash
            BANK: StateMachine, pre, cmd, lista, files):
    
    global ROM_SM
    global BANK_SM
    
    par1 = (pre[4] * 256) + pre[3]
    par2 = (pre[6] * 256) + pre[5]
    
    if (par1 == 0 or par1 > 3 or par2 > 15):
        SEND_MSG(MQ, 'Wrong values, MEM=' + str(par1) + ', PAGE=' + str(par2), "OK values: MEM=1..3, PAGE=0..15", 4)
    else:            
        SEND_MSG(MQ, 'Change ROM to MEM=' + str(par1) + ', PAGE=' + str(par2), "", 1)
        val1 = ROM_SM & 12
        ROM_SM = val1 + par1
        val1 = BANK_SM & 240
        BANK_SM = val1 + par2
        
        with open("config.ini", "r") as f:                                                    # As sometimes this change can hang the machine,
            init_values = json.load(f)                                                        # we modify the init values for next startup
                                                                                              # so changes will take effect next reboot
        init_values["ROM_SLOT"] = par2
        
        with open("config.ini", "w") as f:
            json.dump(init_values, f)
        
        ROM.put(ROM_SM)
        BANK.put(BANK_SM)
        
#         while(MQ.tx_fifo() != 0):
#             pass
        
    return lista, files, False


def MEMDOCK(MQ: StateMachine, ROM: StateMachine,                                                   # Changes DCK slot; either SRAM or Flash
            BANK: StateMachine, pre, cmd, lista, files):

    global ROM_SM
    global BANK_SM
    
    par1 = (pre[4] * 256) + pre[3]
    par2 = (pre[6] * 256) + pre[5]
    
    if (par1 == 0 or par1 > 3 or par2 > 15):
        SEND_MSG(MQ, 'Wrong values, MEM=' + str(par1) + ', PAGE=' + str(par2), "OK values: MEM=1..3, PAGE=0..15", 4)
    else:            
        SEND_MSG(MQ, 'Change DCK to MEM=' + str(par1) + ', PAGE=' + str(par2), "", 1)
        val1 = ROM_SM & 3
        ROM_SM = val1 + (par1 * 4)
        val1 = BANK_SM & 15
        BANK_SM = val1 + (par2 * 16)
        
        ROM.put(ROM_SM)
        BANK.put(BANK_SM)
        
    return lista, files, False


def FWD(MQ: StateMachine, ROM: StateMachine,                                          # Moves pointer to next block in TAP file; also 
        BANK: StateMachine, pre, cmd, lista, files):                                  # can skip 'CODE n' # of blocks forward
    
    global tap_idx
    global offset
    global cur_buf
    global offset_tbl
    global WAIT_SD
    
    num_blks = len(offset_tbl) - 1
    
    if pre[3] != 0:
        forth = pre[3]
    else:
        forth = 1
    
    if tap_idx >= num_blks:
        
        msg = "Can't FWD. Already on last block"
        st = 4
        
    else:
        tap_idx += forth
        if tap_idx >= num_blks:
            tap_idx = num_blks
            
        offset = offset_tbl[tap_idx][0]
        cur_buf = []
        gc.collect()

        MQ = FILL_BUF(MQ)
    
        msg = "Moved ahed to block # " + str(tap_idx)
        st = 1

    SEND_MSG(MQ, msg, "", st)
    
    return lista, files, False


def REW(MQ: StateMachine, ROM: StateMachine,                                                 # Moves pointer to next block in TAP file; also 
        BANK: StateMachine, pre, cmd, lista, files):                                         # can skip 'CODE n' # of blocks backwards
    
    global tap_idx
    global offset
    global cur_buf
    global offset_tbl
    
    if pre[3] != 0:
        back = pre[3]
    else:
        back = 1
    
    if tap_idx <= 0:
        msg = "Can't REW. Already on 1st block"
        st = 4
        
    else:
        tap_idx -= back
        if tap_idx <= 0:
            tap_idx = 0
            
        offset = offset_tbl[tap_idx][0]
        cur_buf = []
        gc.collect()
        
        MQ = FILL_BUF(MQ)

        msg = "Moved back to block # " + str(tap_idx) 
        st = 1
        
    SEND_MSG(MQ, msg, "", st)

    return lista, files, False

    
def BITSTREAM(MQ: StateMachine, ROM: StateMachine,                                   # 'Internal' command to send block to be written to Flash
              BANK: StateMachine, pre, cmd, lista, files):
    
    global cur_buf
    
    wrt = MQ.put
    
    led = Pin(25, Pin.OUT)
    led.value(1)
    
    wrt(64)
    wrt(1)
        
    if f_name[-4:].upper() == ".DCK":
        
        buf = bytearray(32768)
        
        with open("/TMP/dckimage.tap", "rb") as file:
        
            for i in range(2):
                file.readinto(buf)
                for el in range(32768):
                        wrt(buf[el])
        del buf
        gc.collect()
        
        LOG("INFO: DCK image write successfully completed", 0)
        
    elif f_name[-4:].upper() in [".BIN", ".ROM"]:
        
        par1 = (pre[4] * 256) + pre[3]
        
        if (par1 != 0) and (len(cur_buf[-1]) > par1):
                cur_buf[-1] = cur_buf[-1][:par1]

        for el in cur_buf[-1]:
                wrt(el)
                
        cur_buf = []
        gc.collect()
        
        LOG("INFO: ROM image write successfully completed", 0)
        
    led.value(0)
    
    return lista, files, False


def GETHELP(MQ: StateMachine, ROM: StateMachine,                                                # Shows TS-Pico internal status
              BANK: StateMachine, pre, cmd, lista, files):
    
    global VERBOSE

    nl = chr(13)
    
    msg = 'LOAD "tpi" commands:' + nl
    msg += '--------------------' + nl
    msg += '"tpi:dir"' + nl
    msg += '"tpi:path"' + nl
    msg += '"tpi:tapdir"' + nl + nl
    
    msg += 'SAVE "tpi" commands:' + nl
    msg += '--------------------' + nl
    msg += '"tpi:bitstream" CODE nn, 0' + nl
    msg += '"tpi:cd <name>"' + nl
    msg += '"tpi:close"' + nl
    msg += '"tpi:ffw" [CODE nn, 0]' + nl
    msg += '"tpi:gethelp"' + nl
    msg += '"tpi:getinfo"' + nl
    msg += '"tpi:getlog" [CODE nn,0]' + nl
    msg += '"tpi:md ": ' + nl
    msg += '"tpi:memboot" CODE n,yy' + nl
    msg += '"tpi:memdock" CODE n,yy' + nl
    msg += '"tpi:rm <name>"' + nl
    msg += '"tpi:rew" [CODE nn,0]' + nl
    msg += '"tpi:zx48": Start ZX Spec mode'
    
    prev_verbose = VERBOSE
    VERBOSE = True

    SEND_MSG(MQ, msg, "", 1)

    VERBOSE = prev_verbose

    return lista, files, False


def GETINFO(MQ: StateMachine, ROM: StateMachine,                                                # Shows TS-Pico internal status
              BANK: StateMachine, pre, cmd, lista, files):

    global VERBOSE
    global f_name
    global cur_path
    
    prev_VERBOSE = VERBOSE
    VERBOSE = True
    
    cop = chr(127)
    nl = chr(13)
    sd_stat = lista[32:63]
    
    fl_block = os.statvfs("")[0]
    fl_tot = os.statvfs("")[2]
    fl_free = os.statvfs("")[3]

    fl_free = (fl_free * fl_block) / 1_048_576
    fl_tot = (fl_tot * fl_block) / 1_048_576
    
    fl_stat = ">Flash: " + '%02.2f' % (fl_tot ) + "MB; free " + '%02.2f' % (fl_free) + "MB"
    fl_stat = "%-32s" % (fl_stat)

    memfree = '%06.2f' % (gc.mem_free() / 1024)
    
    msg = " * TS-Pico interface status *" + nl
    msg += cop + " 2023, 2024 TS Pico Dev Team" + nl
    msg += "--------------------------------"
    msg += ">FW Rev.: 1.10; uPython: 1.20.0" + nl
    msg += ">Pico Free RAM: " + memfree + " Kb." + nl
    msg += fl_stat
    msg += ">Mounted file: " 
        
    if f_name:
        filename = f_name.split('/')
        filename = filename[-1]
        
        if public_path() == '/':
            filename = '/' + filename
        else:
            filename = public_path() + '/' + filename
            
        msg += filename + nl
    else:
        msg += "none" + nl
    
    msg += ">" + sd_stat
    msg += ">Current path: " + public_path() + nl
    msg += ">Files in dir: " + str(len(files)) + nl
    
    SEND_MSG(MQ, msg, "", 1)

    VERBOSE = prev_VERBOSE

    return lista, files, False


def GETLOG(MQ: StateMachine, ROM: StateMachine,                                                # Shows the last nn bytes of the events log file 
              BANK: StateMachine, pre, cmd, lista, files):

    global VERBOSE
    
    led = Pin(25, Pin.OUT)
    led.value(1)
    
    log_fname = "/activity.log"
    
    file_seek = 0
    log_content = ''
    
    len_cmd = (pre[4] * 256) + pre[3]
    len_file = os.stat(log_fname)[6]
    
    if len_cmd != 0 and (len_cmd <= len_file):
        len_read = len_cmd
        file_seek = len_file - len_cmd
    else:    
        len_read = len_file

    msg = bytearray(len_read)

    with open(log_fname, "r") as logfile:
        
        if file_seek:
            logfile.seek(file_seek)
            
        logfile.readinto(msg)
            
    for i in range(len(msg)):
        if msg[i] == 0x0A:
            msg[i] = 0x0D
    
#     print("getlog")

#     msg = 'GETCONFIG isnt defined. FATAL ERROR!!!:Traceback (most recent call last)'
    
    if len(msg) <= 672:                                                                # if single screen call message routine with no scroll
        prev_VERBOSE = VERBOSE
        VERBOSE = True
        SEND_MSG(MQ, msg, "", 1)
        VERBOSE = prev_VERBOSE
    else:
        SEND_MSG2(MQ, msg, 1)                                                                    # if not, call scrolling message routine
        
    led.value(0)
    
    return lista, files, False


def SEND_MSG(MQ: StateMachine, msg, msg1, st: bytes):                                           # Sends one-line status message(s) 
                                                                                                # back to the TS, once a command is finished
    global VERBOSE
    
    wrt = MQ.put
    
    if VERBOSE:
    
        wrt(64)
        wrt(129)
        wrt(st)
        wrt(13)
        for m in msg:
            wrt(m)
        if msg1:
            wrt(13)
            for m in msg1:
                wrt(m)
        wrt(0)
        
    else:
        
        wrt(64)
        wrt(st)
        
    while(MQ.tx_fifo() !=0):
        pass
    
    return


def SEND_MSG2(MQ: StateMachine, msg, st: bytes):                                              # Sends a SCROLLING status message back to the TS,
                                                                                              # once a command is finished    
    global kill
    global dead
        
    wrt = MQ.put
    r = range(640)
    
    scroll = "press N to stop: "
    
    wrt(64)
    wrt(134)
    wrt(st)
    wrt(13)
    
    fff = MQ.get()
    
    # print(MQ.get())
    
    while True:
        
        dead = False

#         while busy:
#             pass
#         _thread.start_new_thread(CHK_STATUS, (MQ, 5))

        wrt(13)
        for i in r:
            wrt(msg[i])
        wrt(13)        
        for m in scroll:
            wrt(m)
        
        dead = True
        
        if kill:
            LOG("ERROR: SEND_MSG2 failed! " + str(MQ.tx_fifo()) + " " + str(MQ.rx_fifo()), 2)
#             print("DIR failed", MQ.tx_fifo(), MQ.rx_fifo())
            return
            
        wrt(0)
        wrt(100)
        
        if (MQ.get() == 78):
            return
        
        msg = msg[640:]
        
        if not msg:
            break
        
        if (len(msg) <= 672):
            r = range(len(msg))
            scroll = "--- End of list (N to exit) ---"
            
        else:
            r = range(672)
        
        LOG("INFO: SEND_MSG2 finished. " + str(MQ.tx_fifo()) + " " + str(MQ.rx_fifo()), 0)
#         print(len(msg), MQ.tx_fifo(), MQ.rx_fifo())        
    
    return


def ACTIVATE_MQ():                                                                                # Re-enable TX/RX SM, after a SDCard access

    MQ = StateMachine(0, TS_IO, freq=15_000_000, out_base=Pin(2, Pin.OUT),
                      in_base=Pin(2, Pin.IN), jmp_pin=Pin(11),
                      sideset_base=Pin(12, Pin.OUT))
    
#     MQ.active(0)
#     utime.sleep(0.01)
    MQ.active(1)
    
    return MQ
    

def ACTIVATE_SD():                                                                              # Enable SD-Card access SM, after TX/RX operation
    
    U3_CS       = Pin(28, Pin.OUT, Pin.PULL_UP)
    D0          = Pin(2,  Pin.IN)
    D1          = Pin(3,  Pin.IN)
    D2          = Pin(4,  Pin.IN)

    spi = SPI(0, sck=D0, mosi=D1, miso=D2)
    sd = SDCard(spi, U3_CS)

    try:
        os.mount(sd, "/sd")
    except:
        LOG("ERROR: Mounting SD Card failed in ACTIVATE_SD!", 2)
#         print("Error mounting SD")
        spi = -99
        pass
    
    return spi


def CHK_STATUS(MQ: StateMachine, secs):                                      # Watchdog that executes on the second thread, 
                                                                             # and kills the IO routine if needed.
    global kill
    global dead
    
    led = Pin(25, Pin.OUT)
    
    kill = False
    
    LOG("INFO: Starting watchdog...", 0)
#     print("Starting watchdog...")
    secs = secs * 1_000_000
    
    t_init = time.ticks_us()
    while (time.ticks_us() - t_init) < secs:
        if dead:
            break
    if not dead:
        LOG("ERROR: Abnormal termination. Clearing TX/RX FIFO....", 2)
#         print("Abnormal termination. Clearing TX/RX FIFO....")
        while not dead:
            MQ.exec("pull (noblock)")
            MQ.exec("mov (osr, null)")
            MQ.exec("mov (isr, null)")
            MQ.exec("push (noblock)")
            kill = True
             
        while MQ.rx_fifo() != 0:
            MQ.get()
        while MQ.tx_fifo() != 0:
            MQ.exec("pull (noblock)")
            MQ.exec("set (osr, null)")
        MQ.active(0)
        
        LOG("INFO: TX/RX FIFO successfully cleared. Operation finished", 0)
#         print("TX/RX FIFO successfully cleared. Operation finished")
        
        BLINK_ERROR()
        
        MQ.active(1)
        
#    else:
        LOG("INFO: Ending watchdog. Operation ended normally", 0)
#         print("Ending watchdog. Operation ended normally")
        
    kill = False
    
    return


def FILL_BUF(MQ):                                                        # This routine calls the appropiate buffer filling routine, 
                                                                         # according to the file caching setting
    global CACHE_LARGE_FILES
    global WAIT_SD
    
    try:
        ACTIVATE_SD()
    except:
        LOG("ERROR: While trying to ACTIVATE_SD in FILL_BUF", 2)
        pass
    
    if CACHE_LARGE_FILES:
        GET_FULL_BUF()
    else:
        ACTIVATE_SD()
        utime.sleep(WAIT_SD)
        GET_NXT_BUF()
        
    try:
        os.umount("/sd")
    except:
        pass

    MQ = ACTIVATE_MQ()
    utime.sleep(WAIT_SD)
    
    return MQ


def GET_FULL_BUF():                                                                    # Routine used to populate cur_buf with the full .TAP file
                                                                                       # if it is <= BUF_SIZE
    global offset
    global cur_buf
    global totlen
    global f_name
    
    cur_buf = []
    local_buf = []
    
    gc.collect()
    
    if (offset >= totlen):
        return
    
    size_rd = totlen - offset
    
    if (size_rd >= BUF_SIZE):
        size_rd = BUF_SIZE
    rd_bytes = bytearray(size_rd)
    
    arch = open(f_name, "rb")

    arch.seek(offset)
    
    try:
        arch.readinto(rd_bytes)
    except:
        LOG("ERROR: while reading file!", 2)
#         print("Read error while reading file!!!")
        return
    
    arch.close()
    
    try:
        os.umount("/sd")
    except:
        pass
    
    offset = offset + len(rd_bytes)
    
    while (rd_bytes):
        gc.collect()
        long = rd_bytes[0] + (256*rd_bytes[1])
        
        if (long > len(rd_bytes)):
            offset = offset - len(rd_bytes)
            break
        hasta = long + 2

        local_buf.append(rd_bytes[2:hasta])
        gc.collect()

        rd_bytes = rd_bytes[hasta:]
        gc.collect()
        
    long_ult = len(local_buf[-1])
    typ_ult = local_buf[-1][0]
    
    if (long_ult == 19) and (typ_ult == 0):
        del local_buf[-1]
        offset = offset - 21
        
#     print(offset, totlen, len(local_buf))
    del rd_bytes
    gc.collect()
    
    cur_buf = local_buf
    del local_buf
    gc.collect()
    
    return


def GET_NXT_BUF():                                                                      # Fetch only the next block. Used if NOT caching
                                                                                        # large files 
    global offset
    global cur_buf
    global totlen
    global f_name
    
    U3_CS = Pin(28, Pin.OUT, Pin.PULL_UP)
    
    if (offset >= totlen):
        return
    
    size_rd = totlen - offset
    
    if (size_rd >= BUF_SIZE):
        size_rd = BUF_SIZE
        
    rd_bytes = bytearray(size_rd)
    gc.collect()
    
    arch = open(f_name, "rb")
    arch.seek(offset) 
    arch.readinto(rd_bytes)
    
    arch.close()
   
    try:
        os.umount("/sd")
    except:
        pass
    
    U3_CS.value(1)
    
    long = rd_bytes[0] + (256*rd_bytes[1])
    hasta = long + 2
    
    cur_buf.append(rd_bytes[2:hasta])
    offset = offset + hasta
    
    rd_bytes = rd_bytes[hasta:]
    
    if (long <= 20 and rd_bytes[2] == 0):                     # First block is header?
        
        long = rd_bytes[0] + (256*rd_bytes[1])
        hasta = long + 2
        cur_buf.append(rd_bytes[2:hasta])
    
        offset = offset + hasta
        
    del rd_bytes
    gc.collect()
    
    return


def CACHE_FILE(filename):                                                                    # Copy the large .TAP file to Pico's internal flash
                                                                                             # best compatibility and performance
    global cur_buf
    global BUF_SIZE
    global dead
    
    dead = False
    
    cur_buf = []
    buf = bytearray(BUF_SIZE)
    bytes_rd = 0
    
    gc.collect()
    
    try:
        os.remove("/TMP/temp.tap")
    except:
        pass
    
    _thread.start_new_thread(BLINK_FAST, ())                                          

    with open(filename, 'rb') as src_file:
        with open("/TMP/temp.tap", 'wb') as dst_file:
            
            while True:
                bytes_rd = src_file.readinto(buf)
                
                if bytes_rd > 0:
                    dst_file.write(buf)
                else:
                    break
    dead = True
    gc.collect()
    
    return


def DCK_IMAGE():                                                                              # Generates a full 64Kb image from a .DCK file
                                                                                              # This will be used by the Flash write pgm
    global f_name

    header = bytearray(9)
    chunk_len = 8192
    empty = bytearray(chunk_len)
    cur_chunk = bytearray(chunk_len)
    
    LOG("INFO: Start processing DCK file", 0)
    
    try:
        os.remove("/TMP/dckimage.tap")
    except:
        pass

    f_in = open(f_name, "rb")
    f_out = open("/TMP/dckimage.tap", "wb")

    f_in.readinto(header)

    if header[0] != 0x00:
        LOG("FATAL ERROR! Not a DOCK image; aborting...", 3)
        
        return

    LOG("INFO: DCK header:" + str(header), 0)

    for el in range(1, 9):
        if header[el] == 0x02:
            f_in.readinto(cur_chunk)
            f_out.write(cur_chunk)
        elif header[el] ==0x00:
            f_out.write(empty)
        else:
            LOG("FATAL ERROR! Not a DOCK image; aborting...", 3)
            return

    LOG("INFO: Image of DCK file generated succesfully", 0)
    
    f_in.close()
    f_out.close()
    
    return


def OFF_TABLE():                                                             # Builds an offset table of segments, from the current .TAP file
    
    global offset_tbl
    global offset
    global totlen
    global f_name
    
    arch = open(f_name, "rb")
    offset_tbl = []
    
    blks = ['Program', 'Number arr.', 'Char arr.', 'Code blk']
    
    while offset < totlen:
    
        rd_bytes = bytearray(30)    
        arch.seek(offset)
        arch.readinto(rd_bytes)
        long = rd_bytes[0] + (256*rd_bytes[1])
        
        code_blk = rd_bytes[2]

        if (code_blk == 0):
            hdr = " Y"
            try:
                name = rd_bytes[4:14].decode()
                blk_type = blks[rd_bytes[3]]
            except:
                name = "??????????"
                blk_type = "undefined"
        else:
            hdr = " N"
            name = blk_type
            
        values = [offset, long, hdr, name]
        offset_tbl.append(values)
            
        long += 2
        offset += long
    
    offset = 0        
    del rd_bytes
    
    arch.close()
    gc.collect()
    
    return


def MOUNT_FILE():                                                                            # Mount file from a LOAD "tpi:..." command 
                                                                                             # and performs actions according to file type
    global cur_buf
    global totlen
    global f_name
    global BUF_SIZE
    global CACHE_LARGE_FILES
    global offset
    global tap_idx
    global append
    
    led = Pin(25, Pin.OUT)
    led.value(1)
    
    img = []
    cur_buf = []
    gc.collect()
    offset = 0
    tap_idx = 0
    append = False
    
    try:
        os.remove("/TMP/dckimage.tap")    
        os.remove("/TMP/temp.tap")    
    except:
        pass

    msg = "INFO: File " + f_name + " mounted correctly"
    err_level = 0
    
    ACTIVATE_SD()
    
    totlen = os.stat(f_name)[6]
    
    if f_name[-4:].upper() in [".DCK", ".BIN", ".ROM"]:
        
        tmp_fname = f_name
        file_len = os.stat(f_name)[6]
        
        len_hi = int(file_len / 256)
        len_lo = file_len - (len_hi * 256)

        if f_name[-4:].upper() == ".DCK":
            DCK_IMAGE()
            
            f_name = "/TS/dckupdate.tap"                                  # Special 'seudo' TAP that contains Flash/SRAM DCK update program
            
        else:
                    
            with open(f_name, "rb") as file:
                
                size_rd = file_len if file_len <= 32768 else 32768
                img = bytearray(file.read(size_rd))
                
            f_name = "/TS/romupdate.tap"                                  # Same for updating ROM images
            
            with open(f_name, "rb") as f_in:                              # We open the seudo TAP, we need to update it
                buf = bytearray(f_in.read())
            
            buf[2187] = len_lo                                           # We update the TAP file ML routine, with the length of the block
            buf[2188] = len_hi                                           # to be written to the Flash/SRAM
            
            buf[2387] = len_lo                                           # Same to the second part of the ML routine (Update LOWER block)
            buf[2388] = len_hi
            
            with open(f_name, "rb") as f_out:                            # And we update the seudo TAP
                f_out.write(buf)
                
        MQ = ACTIVATE_MQ()
        
        totlen = os.stat(f_name)[6]                                       # We mount this file as a regular TAP to perform Flash write
        
        GET_FULL_BUF()
        
        if img:
            cur_buf.append(img)
        
        f_name = tmp_fname
        
    elif f_name[-4:].upper() == ".TAP":

        OFF_TABLE()
        
        if (totlen > BUF_SIZE):
            if CACHE_LARGE_FILES:
                CACHE_FILE(f_name)
                f_name = "/TMP/temp.tap"                            # This file contains a large .TAP cached in Pico's internal flash
                GET_FULL_BUF()
            else:                        
                GET_NXT_BUF()
        else:
            GET_FULL_BUF()
            
        try:
            os.umount("/sd")
        except:
            pass

    else:
        msg = "ERROR!: Wrong filename while mounting: " + f_name
        err_level = 2
#     print("File " + f_name + " mounted correctly")
    LOG(msg, err_level)
    led.value(0)
    
    return
        

def SAVE_TS(MQ: StateMachine):                                                                         # Performs SAVE command on the TS side
    
    global kill
    global dead
    global f_name
    global BUF_SIZE
    global append
    
    dead = False

    r1 = range(21)
    crc_h = 0
    ant = 0
    wrt = MQ.put
    
    hdr = bytearray(21)
    blk = bytearray(BUF_SIZE)
    
    wrt(64)
    for i in r1:
        hdr[i] = MQ.get()
        
    for i in r1:
        if (i == 1) or (i == 2):
            continue
        ant = crc_h
        crc_h = crc_h ^ hdr[i]
        
    if (hdr[i] !=  ant):
        LOG("ERROR: Bad CRC in SAVE_TS!", 2)
#         print("CRC ERROR!!!")
        dead = True
        return
        
    long = (256*hdr[15]) + hdr[14] + 4
    r2 = range(long)
    
    wrt(64)
    wrt(1)
    for i in r2:
        blk[i] = MQ.get()
    
    if kill:
        LOG("ERROR: SAVE_TS failed!" + str(MQ.tx_fifo()) + " " + str(MQ.rx_fifo()), 2)
#         print("SAVE failed", MQ.tx_fifo(), MQ.rx_fifo())
        dead = True
        blk = []
        return
    
    totbytes = long + len(hdr)
    
    msg = "80 - " + str(totbytes) + " bytes saved OK"
    SEND_MSG(MQ, msg, [], 1)
    
    dead = True
    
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
    
    if f_name and append:
        filename = f_name
        mode = "ab"
        
    else:
        filename = hdr[4:14].decode()
        
        clean_fname = ''.join(l for l in filename if (l.isalpha() or l.isdigit()))
        if not clean_fname:
            clean_fname = "noname"
            
        filename = clean_fname.strip() + ".tap"
        filename = cur_path + "/" + filename
        mode = "wb"
    
    ACTIVATE_SD()
    os.chdir(cur_path)
    
    with open(filename, mode) as f1:
        f1.write(hdr)
        
    with open(filename, 'ab') as f1:
        f1.write(blk)
        
    hdr = []
    blk = []
    
#     gc.collect()
    
    while(MQ.tx_fifo() != 0):
        pass
    
    LOG("INFO: Finished SAVE TS successfully" +str(MQ.tx_fifo()) + " " + str(MQ.rx_fifo()), 0)
#     print("Finished SAVE TS successfully", MQ.tx_fifo(), MQ.rx_fifo())

    return 


def SAVE_ZX(MQ: StateMachine):                                                                           # ZX Spectrum-compatible SAVE routine
    
    global kill
    global dead
    global BUF_SIZE
    
    dead = False
    
    r1 = range(21)
    crc_h = 0
    ant = 0
    wrt = MQ.put
    
    hdr = bytearray(21)
    blk = bytearray(BUF_SIZE)
    
    for i in r1:
        hdr[i] = MQ.get()
        
    long = (256*hdr[15]) + hdr[14] + 4
    r2 = range(long)
    
    MQ.get()
    
    for i in r2:
        blk[i] = MQ.get()
        if kill:
            LOG("ERROR: SAVE_ZX failed! " + str(MQ.tx_fifo()) + " " + str(MQ.rx_fifo()), 2)
#             print("SAVE failed", MQ.tx_fifo(), MQ.rx_fifo())
            dead = True
            blk = []
            return

    while(MQ.rx_fifo() != 0):
        fff = MQ.get()
        # print(MQ.get())

    blk = blk[:long]
    
    hdr[0] = 19
    
    l_blk = len(blk) - 2
    
    blk1 = int (l_blk / 256)
    blk0 = l_blk - (blk1 * 256)
    
    blk[0] = blk0
    blk[1] = blk1
    
    dead = True
    
    filename = hdr[4:14].decode() + ".tap"
    filename = filename.strip() + ".tap"
    filename = cur_path + "/" + filename
#     print(filename)
    
    ACTIVATE_SD()
    os.chdir(cur_path)
    
    with open(filename, 'wb') as f1:
        f1.write(hdr)
        
    with open(filename, 'ab') as f1:
        f1.write(blk)
        
    hdr = []
    blk = []
#     gc.collect()    
    
    while(MQ.tx_fifo() != 0):
        pass
    
    while(MQ.rx_fifo() != 0):
        fff = MQ.get()
#         print(MQ.get())
    
    LOG("INFO: Finished SAVE ZX successfully " + str(MQ.tx_fifo()) + " " + str(MQ.rx_fifo()), 0)
#     print("Finished SAVE ZX successfully", MQ.tx_fifo(), MQ.rx_fifo())

    return 


def LOAD_TS(MQ:StateMachine, pre):                                                                       # Performs LOAD command on the TS side

    global cur_buf
    global dead
    global f_name
    global offset
    global offset_tbl
    global tap_idx
    global totlen
    
    led = Pin(25, Pin.OUT)
    led.value(1)
    
#     print("Long bloque: ", len(cur_buf[0]), len(cur_buf))
    
    totbytes = 0
    blq_t = 0
    crc = 0
    status = 1
    
    null_hdr = [0x00, 0x00, 0x4E, 0x6F, 0x20, 0x66, 0x69, 0x6C, 0x65, 0x21,
                0x20, 0x20, 0x16, 0x00, 0x00, 0x80, 0x16, 0x00, 0xA6]
    
    null_blk = [0xFF, 0x00, 0x0A, 0x12, 0x00, 0xEA, 0x4E, 0x6F, 0x20, 0x66,
                0x69, 0x6C, 0x65, 0x20, 0x6D, 0x6F, 0x75, 0x6E, 0x74, 0x65,
                0x64, 0x21, 0x0D, 0x6A]
    
    if not cur_buf:
        f_name = []
        tap_idx = 0
        cur_buf.append(null_hdr)
        cur_buf.append(null_blk)
        LOG("WARNING: no file mounted in LOAD_TS", 1)
        
    if (pre[0] != cur_buf[0][0]):
        LOG("ERROR: wrong BLQ_TYP in LOAD_TS!", 2)
#         print("Error in blq request!")

        del cur_buf[0]
        gc.collect()
        
        tap_idx += 1
            
        if f_name and not cur_buf:
            if offset < totlen:
                gc.collect()
                MQ = FILL_BUF(MQ)
            else:
                
                LOG("ERROR: EOF reached while searching in LOAD_TS; filename doesn't exist", 2)
                
                tap_idx = 0
                offset = 0
                MQ = FILL_BUF(MQ)
                
                return
            
        BLINK_ERROR()
    
    totbytes = len(cur_buf[0]) + 2
    
    wrt = MQ.put
    wrt(64)
    
    dead = False
    
    while busy:
        pass
    
    _thread.start_new_thread(CHK_STATUS, (MQ, 3))
    
    for el in cur_buf[0]:
        wrt(el)
        
        if kill:
            LOG("ERROR: LOAD_TS failed!", 2)
#             print("LOAD failed!")
            dead = True
            return
        
#     while(MQ.tx_fifo() != 0):
#         pass
        
    blq_t = MQ.get()
    crc = MQ.get()
        
    del cur_buf[0]
    
    gc.collect()
    
    if f_name and f_name[-4:].upper() == ".TAP":
        
        if not cur_buf and offset < totlen:
            MQ = FILL_BUF(MQ)
            
        if tap_idx < len(offset_tbl) - 1:
            tap_idx += 1
        else:    
            tap_idx = 0
            offset = 0
            MQ = FILL_BUF(MQ)
    
        msg = str(totbytes) + " bytes loaded OK"
    else:
        msg = "No file mounted!"
        
    SEND_MSG(MQ, msg, "", 1)

    dead = True
    
#     wrt(64)
#     wrt(1)
    
#     while(MQ.tx_fifo() != 0):
#         pass

    return


def LOAD_ZX(MQ:StateMachine):                                                                            # Performs ZX Spectrum-compatible LOAD 

    global cur_buf
    global offset
    global totlen
    global f_name
    global dead
    global tap_idx
    global offset_tbl
    
    led = Pin(25, Pin.OUT)
    led.value(1)
    
#     print("Long bloque: ", len(cur_buf[0]), len(cur_buf))
    
    wrt = MQ.put
    
    if not cur_buf:
        LOG("WARNING: no file mounted in LOAD_ZX", 1)
        BLINK_ERROR()
        
        return
    
    dead = False
    
    while busy:
        pass
    
#     _thread.start_new_thread(CHK_STATUS, (MQ, 3))

    r = range(len(cur_buf))
    while cur_buf:
    
        for i in r:
            for el in cur_buf[i]:
                wrt(el)
                
            tap_idx += 1
            
            while MQ.rx_fifo() != 0:
                print(MQ.get())
                
    #         if kill:
    #             LOG("ERROR: LOAD_ZX failed!", 2)
    #             print("LOAD failed!")
    #             dead = True
    #             return
            
    #     while(MQ.tx_fifo() != 0):
    #         pass
            
            
        cur_buf = []
        gc.collect()
        
        if f_name:
            if not cur_buf and offset < totlen:
                MQ = FILL_BUF(MQ)
                
    dead = True
    
#     wrt(64)
#     wrt(1)
    
#     while(MQ.tx_fifo() != 0):
#         pass

    return


def PRINT_IO(MQ: StateMachine, pre):                                                                             # LPRINT and LLIST processing
    
    prn = bytearray(10000)
    end_msg = "File 0001.txt closed OK"
    r1 = range(10)
    wrt = MQ.put

    pos = 0
    while True:
        prn[pos] = pre[3]
        pos += 1
        
        wrt(64)
        wrt(1)
        
        pre = [0] * 10
        for i in r1:
            pre[i] = MQ.get()
        if pre[1] != 5:
            break
    
    wrt(64)
    wrt(1)
    
    SEND_MSG(MQ, end_msg, "", 1)
    
    while (MQ.tx_fifo() != 0):
        pass
  
    while (MQ.rx_fifo() != 0):
        fff = MQ.get()
#         print(MQ.get())

#     print(MQ.tx_fifo(), MQ.rx_fifo(), pre)
    prn = prn[:pos]
    
    with open("/PRN/0001.txt", "w") as sal:                                           # PRINT output filename is fixed on this version; can be set up
            sal.write(prn)                                                            # in future version

    return


def TS2068_IO():                                                       # Main IO loop, for SAVE, LOAD and commands processing
                                                                       # in TS 2068 mode
    global kill                                                        # boolean set to True when watchdog wants to end a misbehaving IO routine 
    global dead                                                        # boolean to indicate whether an IO routine is "alive" or not. Used for watchdog CHK_STATUS
    global cur_path                                                    # string holding the current path
    global offset                                                      # integer pointer to current position on a large TAP file
    global totlen                                                      # integer holding total length in bytes, of a large TAP file
    global f_name                                                      # string of current filename
    global cur_buf                                                     # array that holds the current buffer in a large TAP file, or the whole TAP of regular size
    global offset_tbl                                                  # table of offsets for each segment in a .TAP file
    global tap_idx                                                     # pointer to position of next block to be LOADed in the mounted TAP 
    global busy                                                        # whether 2nd core is busy
    global append                                                      # whether or not append new SAVEd file to currently mounted TAP file
    global log_entries                                                 # log entries to be saved during next loop
    
    log_entries = ""
    busy = False
    append = False

# Following the initial configuration values
# This values should be retrieved from a .ini file in production
# and saved when modified

    global VERBOSE                                                     # send (or not) status messages back to the TS
    global CACHE_LARGE_FILES                                           # cache large TAPs to the Pico flash
    global BUF_SIZE                                                    # Max RAM buffer for TAPs; also defines a large TAP file
    global WAIT_SD                                                     # Seconds to wait for switching D0..D2 from SDCard to I/O use
    global ROM_SM                                                      # initial value for the ROM StateMachine
    global BANK_SM                                                     # initial value for the BANK StateMachine
    global LOG_LEVEL                                                   # Logging: 0-all, 1-warnings and up, 2-errors and up, 3-fatal errors only
    
    try:
        with open("config.ini", "r") as f:       # We first try to load config values from config.ini file
            init_values = json.load(f)
            
            VERBOSE = init_values["VERBOSE"]
            CACHE_LARGE_FILES = init_values["CACHE_LARGE_FILES"]
            BUF_SIZE = init_values["BUF_SIZE"]
            WAIT_SD = init_values["WAIT_SD"]
            ROM_SM = init_values["ROM_SM"]
            ROM_SLOT = init_values["ROM_SLOT"]
            DCK_SLOT = init_values["DCK_SLOT"]
            LOG_LEVEL = init_values["LOG_LEVEL"]
            
            if init_values["ROM_SLOT"] != 1:             # If we started with a non-default ROM slot, we use it on this run,
                                                         # but reverse back to default hard-wired 1 for next boot (after power-cycle the Pico)
                init_values["ROM_SLOT"] = 1
                
                try:
                    json.dump(init_values, f)
                except:
                    LOG("ERROR: while updating config.ini!", 2)
        #             pass
        #             print("Error while updating config.ini!")

    except:                                      # If fails, we load default hard-wired values
        
        VERBOSE = True
        CACHE_LARGE_FILES = False
        BUF_SIZE = 51200                         # equals 100x 512 blocks
        WAIT_SD = 3                              # recommended value: 3 seconds. Can be a decimal
        ROM_SM = 10                              # Flash/SRAM activation pattern bitmap for DCK access (MSB=10) and ROM access (LSB=10)
        ROM_SLOT = 0                             # Slot in Flash for ROM image at startup
        DCK_SLOT = 1                             # Slot in Flash for DCK image at startup
        LOG_LEVEL = 2                            # Only log errors and up
        
        LOG("WARNING: Failed to load initial values from config.ini. Using default values instead", 1)
        
    if (ROM_SM <= 4) or (ROM_SM in [8, 12]):
        LOG("ERROR: Incorrect initial ROM_SM value. Using default values instead", 2)
        ROM_SM = 10

    try:
        log_len = os.stat("/activity.log")[6]
    except:
        log_len = 0
        
    if log_len >= 128_000:                                            # If log >= 128K generate a new log file
        
        try:
            os.remove("/activity.old")
        except:
            pass
        
        os.rename("/activity.log", "/activity.old")
        LOG("INFO: Starting new log file", 3)
    
    LOG("INFO: Starting TS Pico. Memory at startup: " + str(gc.mem_free()), 0)
        
    ROM = StateMachine(4, set_ctrl, freq=150_000_000, in_base=Pin(0, Pin.IN), jmp_pin=Pin(26), set_base=Pin(21, Pin.OUT), out_base=Pin(19, Pin.OUT))
    ROM.active(1)

    BANK = StateMachine(5, sel_bank, freq=150_000_000, jmp_pin=Pin(26), out_base=Pin(15, Pin.OUT))
    BANK.active(1)

    ROM.put(ROM_SM)
    
    BANK_SM = (DCK_SLOT * 16) + ROM_SLOT
    
    BANK.put(BANK_SM)
    
    led = Pin(25, Pin.OUT)
    led.value(0)
    
    pre = bytearray(10)
    r1 = range(10)
    
    arch = []
    cur_buf = []
    files = []
    offset_tbl = []
    tap_idx = 0
    
    os.chdir('TMP')
    
    for file in os.ilistdir():
        if file[1] == 32768:
            os.remove(file[0])
    
    os.chdir('/')
    
    lista = ""
    cur_path = '/sd/TAP'
    f_name = []

    SAVE = SAVE_TS
    
    kill = False
    dead = True
    offset = 0
    totlen = 0

    LD_funct = {
        "TPI:DIR": DIR,
        "TPI:PATH" : PATH,
        "TPI:TAPDIR" : TAPDIR,
        "TPI:CONFIG" : LD_NOT_IMP,
        "TPI:LIST" : LD_NOT_IMP,
        }
    
    SA_funct = {
        "TPI:APPEND" : APPEND,
        "TPI:BITSTREAM": BITSTREAM,
        "TPI:CD " : CDIR,
        "TPI:CLOSE": UNMOUNT,
        "TPI:FFW" : FWD,
        "TPI:GETHELP" : GETHELP,
        "TPI:GETINFO" : GETINFO,
        "TPI:GETLOG" : GETLOG, 
        "TPI:MD " : MDIR,
        "TPI:MEMBOOT" : MEMBOOT,
        "TPI:MEMDOCK" : MEMDOCK,
        "TPI:RM " : RMDIR, 
        "TPI:REW" : REW,
        "TPI:ZX48" : ZX48,
        "TPI:AUTOLF" : SA_NOT_IMP,
        "TPI:AUTOPG" : SA_NOT_IMP,
        "TPI:BMP" : SA_NOT_IMP,
        "TPI:CLPRINT" : SA_NOT_IMP,
        "TPI:CONFIG" : SA_NOT_IMP,
        "TPI:DELETE" : SA_NOT_IMP,
        "TPI:FRESET" : SA_NOT_IMP,
        "TPI:GETCONFIG" : SA_NOT_IMP, 
        "TPI:MEMINFO" : SA_NOT_IMP,
        "TPI:NOAUTOLF" : SA_NOT_IMP,
        "TPI:OPPRINT" : SA_NOT_IMP,
        "TPI:PRNSZ" : SA_NOT_IMP,
        "TPI:STOP" : SA_NOT_IMP,
        }
    
    ACTIVATE_SD()
    
    os.chdir(cur_path)
    lista, files = DIR_FILES()
    
    os.umount("/sd")
    MQ = ACTIVATE_MQ()
    
    wrt = MQ.put
    
    LOG("INFO: TS Pico initialized OK. Waiting for commands...", 0)
    SAVE_LOG()
    
    a = time.ticks_us()
    while True:

        if (MQ.rx_fifo()) != 0:
            
            a = time.ticks_us()
            
            wrt(1)
            for i in r1:
                pre[i] = MQ.get()
                                                                                                      # pre(header)[0] is a command
            if pre[0] == 0 and pre[1] == 0:                                                           # pre[1] specifies which: if 0 -> SAVE   
                LOG("INFO: Starting SAVE TS", 0)
#                 print("SAVE")
                led.value(1)
                
                while busy:
                    pass
                _thread.start_new_thread(CHK_STATUS, (MQ, 5))
                
                SAVE(MQ)
                lista, files = DIR_FILES()
                
                try:
                    os.umount("/sd")
                    MQ = ACTIVATE_MQ()
                    
                except:
                    pass
                
                led.value(0)
                
            elif (pre[0] == 0 or pre[0] == 255) and pre[1] < 10:                                      # pre[1] 1->LOAD; 2->VERIFY; 3->MERGE
                LOG("INFO: Starting TS LVM", 0)
#                 while busy:
#                     pass
#                 print("LOAD/VERIFY/MERGE")                                                          # for simplicity if 0 < pre[1] < 10: call LOAD routine 
                LOAD_TS(MQ, pre)
                
            elif (pre[0] == 0 or pre[0] == 255):                                                      # Headerless LOAD
                LOG("INFO: Starting TS LVM - Headerless LOAD", 0)
#                 while busy:
#                     pass
#                 print("LOAD/VERIFY/MERGE")                                                          # for simplicity if 0 < pre[1] < 10: call LOAD routine 
                LOAD_TS(MQ, pre)
                
            elif pre[0] == 66 and pre[1] == 5:                                                        # commands are pre[0] == 66. PRINT commands are pre[1] == 5
                LOG("INFO: Starting PRINT", 0)
#                 print("PRINT")                                                                      # and dealt with here. The rest with the COMMANDS routine below
                PRINT_IO(MQ, pre)
                lista, files = DIR_FILES()
                
            elif pre[0] == 66:
                LOG("INFO: Starting TS COMMAND", 0)
#                 print("COMMAND")
                
                try:
                    zx48, lista, files = PROCESS_CMD(MQ, ROM, BANK, pre, lista, files, LD_funct, SA_funct)
                except:
                    LOG("ERROR: Invalid data received from PROCESS_CMD", 2)
                    break
                
                if zx48:
                    ZX48_IO()
                    
            else:
                try:
                    LOG("WARNING: Unrecognized command! " +  pre, 1)
                except:
                    LOG("WARNING: Unrecognized command! Cannot get pre[] data", 1)
                
#                 print("Unrecognized command", pre)
                while MQ.rx_fifo() != 0:
                    MQ.get()
                while MQ.tx_fifo() != 0:
                    MQ.exec("pull (noblock)")
                    MQ.exec("set (osr, null)")
                MQ.active(0)
                utime.sleep(.01)
                MQ.active(1)
                
                BLINK_ERROR()
                
                LOG("INFO: Cleared TX/RX FIFO after unrecognized cmd: " + str(MQ.tx_fifo()) + " " + str(MQ.rx_fifo()), 0)
#                 print(MQ.tx_fifo(), MQ.rx_fifo())
                
        else:
            if time.ticks_us() - a < 2_000_000:
                continue
            elif time.ticks_us() - a < 2_100_000:
                led.value(1)
            else:
                if log_entries:
                    busy = True
                    _thread.start_new_thread(SAVE_LOG, ())
                    busy = False
    
                led.value(0)
                a = time.ticks_us()
                

def ZX48_IO():                                                                      # Main IO loop, for SAVE, LOAD and commands processing
                                                                                    # ZX Spectrum mode
    global cur_buf
    global log_entries
    
    led = Pin(25, Pin.OUT)
    led.value(0)
    
    MQ = StateMachine(0, TS_IO, freq=15_000_000, out_base=Pin(2, Pin.OUT), in_base=Pin(2, Pin.IN), jmp_pin=Pin(11), sideset_base=Pin(12, Pin.OUT))
    MQ.active(0)
    
    utime.sleep(0.01)
    MQ.active(1)
    
    a = time.ticks_us()
    
    LOG("INFO: Starting ZX Mode...", 0)
#     print("Starting ZX Mode")
    while True:
        
        if (MQ.rx_fifo()) != 0:
            
            a = MQ.get()
            
            if a == 76:                                                    # ASCII 'L' - for LOAD

#                 while busy:
#                     pass
#                 _thread.start_new_thread(CHK_STATUS, (MQ, 5))

                LOG("INFO: Starting ZX LOAD", 0)
                LOAD_ZX(MQ)
                
            elif a == 83:                                                  # ASCII 'S' - for SAVE
                
                while busy:
                    pass
                _thread.start_new_thread(CHK_STATUS, (MQ, 5))
                
                LOG("INFO: Starting ZX SAVE", 0)
                SAVE_ZX(MQ)
#                 print("Finished ZX SAVE")
                      
            elif a == 100:                                                  # ASCII 'X' - for EXIT. David, change this to whatever you thing suits better
                LOG("INFO: Ending ZX mode. Free mem: " + str(gc.mem_free()) + ". Returning to TS processing.", 0)
#                 print("Ending ZX mode")
#                 gc.collect()
#                 print("Free mem: " + str(gc.mem_free()))
                break
            
            else:
                LOG("WARNING: Unrecognized ZX command", 0)
#                 print("Unrecognized command")
                while MQ.rx_fifo() != 0:
                    MQ.get()
                while MQ.tx_fifo() != 0:
                    MQ.exec("pull (noblock)")
                    MQ.exec("set (osr, null)")
                MQ.active(0)
                utime.sleep(.01)
                MQ.active(1)
                
                LOG("INFO: Cleared TX/RX FIFO after unrecognized ZX command: " + str(MQ.tx_fifo()) + " " + str(MQ.rx_fifo()), 0)
#                 print(MQ.tx_fifo(), MQ.rx_fifo())

        else:
            if time.ticks_us() - a < 2_000_000:
                continue
            elif time.ticks_us() - a < 2_100_000:
                led.value(1)
            else:
                
                if log_entries:
                    SAVE_LOG()
                    log_entries = ""
                    
                led.value(0)
                a = time.ticks_us()


def DIR_FILES():                                                                             # Get all files and directories from current path
    
    files = []
    lista = ""
    header = ""
    
    ext = ['TAP', 'TZX', 'DCK', 'ROM', 'BIN']                                                 # extensions to be included 
    starts = ['.']                                                                            # first characters of files to be excluded
    
    ordered = True
    
    if ordered:
        listing = sorted(os.ilistdir(), key=lambda fname: fname[0].lower())
    else:
        listing = [item for item in os.ilistdir()]
    
    sd_block = os.statvfs("")[0]
    sd_tot = os.statvfs("")[2]
    sd_free = os.statvfs("")[3]
    
    sd_free = (sd_free * sd_block) / 1_073_741_824
    sd_tot = (sd_tot *sd_block) / 1_073_741_824
    
    sd_stat = "SD: " + '%02.4f' % (sd_tot ) + "GB; free: " + '%02.4f' % (sd_free) + "GB"
    sd_stat = "%-32s" % (sd_stat)

    for dirs in listing:
        if dirs[1] == 16384:
            nom = dirs[0][:20]
            lista += "%-22s" % ("<" + nom + ">") + "%10s" % "0 b"
    i = 0
    for archs in listing:
        if archs[1] == 32768:
            if (archs[0][-3:].upper() not in ext) or (archs[0][0] in starts):
                continue
            
            nom = "%03d" % i
            nom = nom + ' ' + "%-18s" % archs[0]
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
            
    header = "Path:" + public_path()
    header = header[:32]
    header = "%-32s" % (header)
    header += sd_stat 
    header += "%-22s" % "File Name" + "%-10s" % "    Size"  
    header += "--------------------------------"
    if not lista:
        lista = "%-32s" % ("Directory is empty")
    lista = header + lista
   
    return lista, files


def PROCESS_CMD(MQ, ROM, BANK, pre, lista, files, LD_funct, SA_funct):             # Processes commands sent by the TS and returns a boolean
                                                                                   # for Spectrum mode and updated files[] and lista[] arrays
    global dead
    global f_name
    
    zx48 = False
    cur_fname = f_name
    
    wrt = MQ.put
    cmd = bytearray(100)
    
    load_cmd = pre[1]
    
    r1 = range(10)
    
    long = pre[7] + 256*pre[8] + 3
    rl = range(long)
    
    wrt(64)
    wrt(1)
    
    for l in rl:
        cmd[l] = MQ.get()
    
    try:
        cmd = cmd[:long].decode()
    except:
        LOG("ERROR: Unrecognized string in PROCESS_CMD: FIFO Status:" + str(MQ.tx_fifo()) + " " + str(MQ.rx_fifo()), 0)
        return

    cmd_exec = cmd[3:].upper()
#     print(cmd_exec)
    rest_cmd = cmd[7:]

    gc.collect()

    if load_cmd:                                                                                    # Is it a "LOAD:tpi:..." command.....?
        if cmd_exec in  LD_funct:                                                                   # is it valid? i.e. exists in the dictionary?
            EXEC = LD_funct[cmd_exec]
            EXEC(MQ, lista)
            MQ = ACTIVATE_MQ()
            
#         elif cmd_exec in  EXT_LD_FUNCT:                                                           # Is it an external cmd?
#             EXEC = EXT_LD_FUNCT[cmd_exec]
#             EXEC(MQ)

        elif rest_cmd[0] == '*':                                                                    # Is it a shortcut (LOAD "tpi:*nn")
            try:
                index = int(rest_cmd[1:])
            except:
                index = 1000
#             print("Index: " + str(index))
#             print(files)
            if files[index]:
#                 print("Mounting file: " + cur_path + "/" +files[index], "", 1)
                SEND_MSG(MQ, "Mounting file: " + files[index], "", 1)
                f_name = cur_path + "/" + files[index]
                MOUNT_FILE()
                MQ = ACTIVATE_MQ()

            else:
#                 print("Index mount error: " + str(index), "", 3)
                SEND_MSG(MQ, "Index mount error: " + str(index), "", 3)

        elif rest_cmd in files:                                                                                  # Is rest_cmd a valid file? 
#             print("Mounting file: ", rest_cmd, 1)
            SEND_MSG(MQ, "Mounting file: ", rest_cmd, 1)
            f_name = cur_path + "/" + rest_cmd
            MOUNT_FILE()
            MQ = ACTIVATE_MQ()
        
        else:
#             print("Error! File does not exists! ", rest_cmd, 0)
            SEND_MSG(MQ, "Error! File does not exists! ", rest_cmd, 0)                                       # If none of the above, raise error
                
    else:                                                                                                 # ...or it's a "SAVE:tpi:..." command
        if cmd_exec[:7] in SA_funct:                                                                      # Is valid, i.e. exists in dictionary?
            cmd_exec = cmd_exec[:7]
            EXEC = SA_funct[cmd_exec]
            lista, files, zx48 = EXEC(MQ, ROM, BANK, pre, cmd, lista, files)
            
        elif cmd_exec in  SA_funct:                                                                               # Again, is a valid function? 
            EXEC = SA_funct[cmd_exec]
            lista, files, zx48 = EXEC(MQ, ROM, BANK, pre, cmd, lista, files)
            
        elif cmd_exec in EXT_SA_FUNCT:                                                                                # Is an external cmd?
            EXEC = EXT_SA_FUNCT[cmd_exec]
            EXEC(MQ, pre, cmd)
            
        else:
            SEND_MSG(MQ, "81 - Unrecognized command: ", cmd_exec, 5)                                         # If none of the above, raise error
    
    while(MQ.tx_fifo() != 0):
        pass
    
    while MQ.rx_fifo() != 0:
        fff = MQ.get()
#         print(MQ.get())
        
    LOG("INFO: Exiting CMD processing: " + str(MQ.tx_fifo()) + " " + str(MQ.rx_fifo()), 0)
#     print("Exiting CMD processing", MQ.tx_fifo(), MQ.rx_fifo())
    
    return zx48, lista, files