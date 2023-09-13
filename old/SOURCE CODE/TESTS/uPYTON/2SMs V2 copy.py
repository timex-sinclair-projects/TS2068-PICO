# pyright: reportUndefinedVariable=false

# This script tests bidirectional I/O between TS Pico and TS
# In particular, it implements "unified" routine for sending AND receiving on the same SM

# Use with the following (or any similar) BASIC program on the TS:
# 10 FOR i = 0 TO 30
# 20 OUT 15, (100+i)            # you can also try with OUT 14, n for data port
# 30 PRINT IN 15                # idem for IN on port 14
# 40 NEXT i


import utime, gc
from random import randint

from rp2 import PIO, StateMachine, asm_pio
from machine import Pin


@asm_pio(
    out_init=(PIO.OUT_LOW, ) * 4,
    out_shiftdir=PIO.SHIFT_RIGHT,
    autopull=True,
    pull_thresh=8,
    )
def sel_bank():               # Bank selection via A15..A18
    wrap_target()
    pull(noblock)
    mov(x, osr)
    wait (0, gpio, MREQ)
    jmp(pin, "low")
    out(null, 4)
    out(pins, 4)
    jmp("fin")
    label("low")
    out(pins, 4)
    label("fin")
    wait (1, gpio, MREQ)
    wrap()


# in_base=Pin(0, Pin.IN),           EXROM (EXROM select), RDROM, D0-D7, A0
# jmp_pin=Pin(22),                  ROSCS (Dock select)
# set_base=Pin(19, Pin.OUT),        A14,U10E (ENABLE ROM),BE (disable ROMCS and EXROM)
# sideset_base=Pin(26, Pin.OUT)     OE,WE

@asm_pio(
    set_init=(PIO.OUT_HIGH, ) * 3,
    sideset_init=(PIO.OUT_HIGH),
    in_shiftdir=PIO.SHIFT_LEFT,
    )
def set_ctrl():                         # Control lines: /BE, A14_L, /U10_CE /U10_OE
    wrap_target()
    set(pins, 7)           .side(1)     # A14 high, disable ROM, enable TS
    wait (0, gpio, MREQ)   .side(1)     # wait for MREQ
    nop()                  .side(1) [2]
    jmp (pin, "low")       .side(1)     # if dock select
    set(pins, 4)           .side(1)     # A14 high, enable ROM, disable TS
    nop()                  .side(0)
    jmp("fin")             .side(0)
    label("low")                        # do dock select
    in_(pins, 2)           .side(1)     # get EXROM and RDROM
    mov(x, isr)            .side(1)
    mov(isr, null)         .side(1)
    jmp(x_dec, "home")     .side(1)     # if home
    set(pins, 1)           .side(1)     # else exrom, A14 low, enable ROM, enable TS
    nop()                  .side(0)
    jmp("fin")             .side(0)
    label("home")                       # enable home
    jmp(x_dec, "fin")      .side(1)
    set(pins, 0)           .side(1)
    nop()                  .side(0)
    label("fin")
    wait (1, gpio, MREQ)   .side(0)
    wrap()


@asm_pio(
    sideset_init=(PIO.OUT_HIGH),
    out_init=(PIO.OUT_LOW,) * 8,
    out_shiftdir=PIO.SHIFT_RIGHT,
    in_shiftdir=PIO.SHIFT_LEFT,
    )
def TS_IO():                             # This routine adapted from https://github.com/keyvin/docnotes/blob/master/z80/Python/z80io.py
    wait (0, gpio, 14)      .side(1)
    nop()                   .side(0)     # Enable U6
    jmp(pin, "rd")          .side(0)     # If GPIO11=1 then it's a READ
    mov(osr,invert(null))   .side(0)     # If not, we need to set OSR=all 1's ...
    out(pindirs,8)          .side(0)     # ...and then set pin direction of IO pins to 1=OUT (since we're WRITEing
    pull(noblock)           .side(0)     # We then fetch data from te TX FIFO...
    out(pins, 8)            .side(0)     # ......and OUT it to the pins
    mov(osr,null)           .side(0)     # set OSR=all 0's...
    out(pindirs,8)          .side(0)     # ...thus setting pins directions to 0=IN again
    jmp("fin")              .side(1)     #....then finish, and disable U6
    label("rd")
    mov(osr,null)           .side(0)     # to READ, We need to set GPIOs to INput. Thus, we set OSR=0
    out(pindirs,8)          .side(0)     # ...and pins direction to all 0's=IN
    in_(pins, 9)            .side(0)     # now we sample D0..D7 and A0
    push(noblock)           .side(1)     # and PUSH the 9 bits to RX FIFO. We also disable U6
    label("fin")
    wait (1, gpio, 14)      .side(1)     # and that's it. In either case, PINDIRS remain as IN, or tristate.


@micropython.native
def transf():

    r = range(200)
    arr = [0] * 200

    MQ = StateMachine(0, TS_IO, freq=20_000_000, out_base=Pin(2, Pin.OUT), in_base=Pin(2, Pin.IN), jmp_pin=Pin(11), sideset_base=Pin(12, Pin.OUT))
    MQ.active(1)

    gc.collect()

    j=0
    for i in range(200):
        arr[i] = MQ.get()
        if arr[i]==100:
            j +=1
            if j >= 3:
                break
#         MQ.put(200-i)

    MQ.active(0)
    return arr


def traza(dat):

    with open("salida.txt", "w") as o:
        print('%-10s%-10s%-10s%-10s%-10s' % ("COUNT", "WR-15", "RD-15","WR-14", "RD-14"), file=o)
        print("===============================================", file=o)
        i = 0
        rd15 = " "
        rd14 = " "
        for item in dat:
            if item >= 256:
                wr15 = hex(item-255).upper()
                wr14 = " "
            else:
                wr15 = "  "
                wr14 = hex(item).upper()
            print('%04d%10s%10s%10s%10s' % (i, wr15, rd15, wr14, rd14), file=o)
            i +=1

ROM = StateMachine(4, set_ctrl, freq=75_000_000, in_base=Pin(0, Pin.IN), jmp_pin=Pin(22), set_base=Pin(19, Pin.OUT), sideset_base=Pin(26, Pin.OUT))
ROM.active(1)

BANK = StateMachine(5, sel_bank, freq=75_000_000, jmp_pin=Pin(22), out_base=Pin(15, Pin.OUT))
BANK.active(1)

input("Press any key to start ROM/DCK switching")

BANK.put(160)          # This value is for page 0 ROM (LSB=0000) , page 10 DCK (MSB=1010). Change as desired to select ROM/DCK image from Flash


input("Press any key to start recording...")

arr = transf()
traza(arr)

arch = open("salida.txt", "r")
prn = arch.read()
print(prn)