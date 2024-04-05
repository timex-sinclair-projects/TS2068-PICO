import utime

from rp2 import StateMachine, asm_pio, PIO
from machine import Pin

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


def ACTIVATE_MQ():                                                                                # Re-enable TX/RX SM, after a SDCard access

    MQ = StateMachine(0, TS_IO, freq=15_000_000, out_base=Pin(2, Pin.OUT),
                      in_base=Pin(2, Pin.IN), jmp_pin=Pin(11),
                      sideset_base=Pin(12, Pin.OUT))
    
#     MQ.active(0)
#     utime.sleep(0.01)
    MQ.active(1)
    
    return MQ
    
def SEND_MSG(MQ: StateMachine, msg, msg1, st: bytes, VERBOSE):                                           # Sends one-line status message(s) 
                                                                                                         # back to the TS, once a command is finished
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


def MQ_READY(MQ: StateMachine):

    wrt = MQ.put
    
    wrt(64)
    wrt(1)
    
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
    
    while True:
        
        dead = False

        wrt(13)
        for i in r:
            wrt(msg[i])
        wrt(13)        
        for m in scroll:
            wrt(m)
        
        dead = True
        
        if kill:
            LOG("ERROR: SEND_MSG2 failed! " + str(MQ.tx_fifo()) + " " + str(MQ.rx_fifo()), 2)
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
    
    return

