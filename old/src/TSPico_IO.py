import gc
from utime import sleep
from rp2 import PIO, StateMachine, asm_pio
from machine import Pin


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
    set_init=(PIO.OUT_HIGH, ) * 3,
    sideset_init=(PIO.OUT_HIGH),
    in_shiftdir=PIO.SHIFT_LEFT,
    )
def set_ctrl():
    wrap_target()
    set(pins, 7)           .side(1)
    wait (0, gpio, 13)     .side(1)
    nop()                  .side(1) [2]
    jmp (pin, "low")       .side(1)
    set(pins, 4)           .side(1)
    nop()                  .side(0)
    jmp("fin")             .side(0)
    label("low")
    in_(pins, 2)           .side(1)
    mov(x, isr)            .side(1)
    mov(isr, null)         .side(1)
    jmp(x_dec, "home")     .side(1)
    set(pins, 1)           .side(1)
    nop()                  .side(0)
    jmp("fin")             .side(0)
    label("home")
    jmp(x_dec, "fin")      .side(1)
    set(pins, 0)           .side(1)
    nop()                  .side(0)
    label("fin")
    wait (1, gpio, 13)     .side(0)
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


def trace(dat):
    
    with open("output.txt", "w") as o:
        print('%-10s%-10s%-10s%-10s%-10s%-10s' % ("COUNT", "WR-15", "RD-15","WR-14", "RD-14", "RAW"), file=o)
        print("======================================================", file=o)
        i = 0
        rd15 = " "
        rd14 = " "
        for item in dat:
            if item >= 256:
                wr15 = '0x%02X' % (item-256)
                wr14 = " "
            else:
                wr15 = "  "
                wr14 = '0x%02X' % item
            print('%04d%10s%10s%10s%10s%10s' % (i, wr15, rd15, wr14, rd14, item), file=o)
            i +=1


