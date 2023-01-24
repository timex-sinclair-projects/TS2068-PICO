
import utime
from random import randint

from rp2 import PIO, StateMachine, asm_pio
from machine import Pin

# Wiring:
# /EXROM:    GPIO 0
# /RDROM:    GPIO 1
# /MREQ:     GPIO 13
# A15:       GPIO 15
# A16:       GPIO 16
# A17:       GPIO 17
# A18:       GPIO 18
# A14:       GPIO 19
# /U2_CE:    GPIO 20 ANTES 22
# /BE:       GPIO 21
# /ROSCS:    GPIO 22 ANTES 14
# /U2_OE:    GPIO 26 ANTES 20
# /WE:       GPIO 27 ANTES 26

# 
# @asm_pio(
#     set_init=(PIO.OUT_HIGH),
#     )
# def mreq():
#     set(pins, 0)
#     set(pins, 1)

@asm_pio(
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
    
@asm_pio(
    set_init=(PIO.OUT_HIGH, ) * 3,
    sideset_init=(PIO.OUT_HIGH),
    in_shiftdir=PIO.SHIFT_LEFT,
    )

def set_ctrl():
    wrap_target()
    set(pins, 7)           .side(1)
    wait (0, gpio, 13)     .side(1) 
    nop()               [2].side(1)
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

# U10_OE = Pin(26, Pin.OUT, Pin.PULL_DOWN)
# U10_OE.value(0)

input("Press any key to start ROM/DCK switching")

BANK = StateMachine(1, sel_bank, freq=125_000_000, jmp_pin=Pin(22), out_base=Pin(15, Pin.OUT))
BANK.active(1)

ROM = StateMachine(2, set_ctrl, freq=125_000_000, jmp_pin=Pin(22), in_base=Pin(0, Pin.IN),
                   set_base=Pin(19, Pin.OUT), sideset_base=Pin(26, Pin.OUT))
ROM.active(1)


for i in range(30):
    i = int(input("Please select ROM bank image (0-7): "))
    j = int(input("Please select DCK bank image (8, 10, 12 ó 14): "))
    
    print("ROM bank: ", i, "DCK bank: ", j)

    j = j << 4
    
    print("Value to send to R-Pico: ", (i+j))
    BANK.put(i+j)

