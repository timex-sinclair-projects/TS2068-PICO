# WIRING:

# =======
# INPUT:
# /MREQ   -> GPIO13
# /EXR    -> GPIO0
# /RDROM  -> GPIO1
# /ROSCS  -> GPIO22

# OUTPUT
# A14     -> GPIO19
# /BE     -> GPIO20  WARNING!!! THIS WILL CHANGE ON THE SCHEMATICS!!!!
# /U10_E  -> GPIO21  WARNING!!! THIS WILL CHANGE ON THE SCHEMATICS!!!!
# /U10_OE -> GPIO26

import gc, utime

from rp2 import PIO, StateMachine, asm_pio
from machine import Pin

# This SM controls U10_OE and U10_E
# side = /U10_E; output pins = /U10_OE; input pin = /RDROM; jmp pin = /ROSCS_L

@asm_pio(
    sideset_init=PIO.OUT_HIGH, 
    out_init=PIO.OUT_HIGH,            # we define only one input bit, /RDROM
    autopull=True,
    pull_thresh=1,
    )
def U10_both():
    wrap_target()
    wait(0, gpio, 13)        .side(1)
    jmp(pin, "ROM")          .side(1)  # if this is not a /ROSCS access, jump forward. Notice side line, or /U10_E is still up
    nop()                    .side(0)  # we now lower U10_E, and also wait one cycle with /U10_OE high to allow synchronization with /BE_L that just fell down...
    mov(pins, null)          .side(0)  # now we mov nulls to output pin /U10_OE, ...
    wait(1, gpio, 13)        .side(0)  # ...keeping these two lines down until /MREQ goes high again ...
    jmp("fin")               .side(1)  # ...and jump to the end where we'll loop for another cycle
    label("ROM")
    nop()                    .side(0) # If a ROM access with /ROMCSC high, we first take down /U10_E and wait one cycle, again to synch with /BE_L that just fell down...
    mov(pins, pins)          .side(0) # ... and simply move input pin /RDROM to /U10_OE. IF it's a 1, nothing happens, if it's a 0, output is enabled.
    wait(1, gpio, 13)        .side(0) # .... again keeping the two lines down until /MREQ goes high again
    label("fin")
    mov(pins, invert(null))  .side(1) # At the end of the cycle, we restore our lines to 1
    wrap()

# ...and this one controls /BE_L y A14
# input pins = /EXR_L y /RDROM_L; output pins = /A14 y /BE_L; jmp pin = /ROSCS_L

@asm_pio(
    out_init=(PIO.OUT_LOW,) * 2, 
    out_shiftdir=PIO.SHIFT_RIGHT,
    )
def BE_A14_both_D():
    wrap_target()
    wait(0, gpio, 13)
    jmp(pin, "ROM")     # JUMP if /ROSCS=1
    jmp("fin")          # If /ROSCS=0 do nothing, as it doesn't affect A14 and /BE_L status
    label("ROM")
    mov(pins, pins)     # if not a /ROSCS access, simply move input pins to output pins! This way
                        # value of /RDROM goes to /BE_L which (if 0) will fall in this cycle, and the value of /EXROM will go to /A14_B,
                        # thus selecting page 0 or 1 of the 32Kb block in SRAM/Flash
    label("fin")                                
    wait(1, gpio, 13)   # the rest is pretty straightforward
    mov(pins, invert(null))
    wrap()

@asm_pio(
    set_init=PIO.OUT_HIGH, 
    )
def MREQ():
    wrap_target()       # this machine only emulates the behavior of /MREQ line, going up and down at the frequency specified at startup 
    set(pins, 1)        # by default, 3 Mhz.
    set(pins, 0)
    wrap()

SM2 = StateMachine(2, BE_A14_both_D, freq=125_000_000, in_base=Pin(0, Pin.IN), out_base=Pin(19, Pin.OUT), jmp_pin=Pin(22))

SM3 = StateMachine(3, U10_both, freq=125_000_000, in_base=Pin(1, Pin.IN), out_base=Pin(26, Pin.OUT), 
                   jmp_pin=Pin(22), sideset_base=Pin(21, Pin.OUT))

MREQ = StateMachine(4, MREQ, freq=3_000_000, set_base=Pin(13, Pin.OUT))

MREQ.active(1)
SM2.active(1)
SM3.active(1)

i = input("Press <ENTER> to finish testing: ")

MREQ.active(0)
SM2.active(0)
SM3.active(0)


# =============================================================
# The following code is not required for testing. Once we're sure
# the new commutation scheme works, it can be uncommented and activated again

# @asm_pio(
#     sideset_init=(PIO.OUT_HIGH),
#     out_init=(PIO.OUT_LOW,) * 8, 
#     out_shiftdir=PIO.SHIFT_RIGHT,
#     autopull=True,
#     pull_thresh=8,
#     fifo_join=PIO.JOIN_TX
#     ) 
# def escribir():
#     wait (0, gpio, 11)   .side(1)
#     nop()                .side(1) [7]
#     nop()                .side(1) [7]
#     nop()                .side(1) [7]
#     nop()                .side(0) [7]
#     nop()                .side(0) [7]
#     out(pins, 8)         .side(0)
#     wait (1, gpio, 11)   .side(0)
#     mov(pins, null)      .side(0)

# U10_E = Pin(20, Pin.OUT, Pin.PULL_DOWN)
# U10_E.value(0)

# U6_EN = Pin(12, Pin.OUT, Pin.PULL_DOWN)
# 
# # A14 = Pin(19, Pin.OUT, Pin.PULL_DOWN)
# A15 = Pin(15, Pin.OUT, Pin.PULL_DOWN)
# A16 = Pin(16, Pin.OUT, Pin.PULL_DOWN)
# A17 = Pin(17, Pin.OUT, Pin.PULL_DOWN)
# A18 = Pin(18, Pin.OUT, Pin.PULL_DOWN)
# 
# # A14.value(0)
# A15.value(1)
# A16.value(0)
# A17.value(0)
# A18.value(0)
# 
# ROM.active(1)
# 
# archivo = open("Archivos/Penetrator.tap")
# # archivo = open("Archivos/Cyber Zone.tap")
# 
# arr = bytearray(archivo.read())
# 
# gc.collect()
# print(gc.mem_free())
# print(len(arr))
# 
# ldblq = 0
# ldpos = 0
# 
# print("Inicialización terminada")
#         
# MQ = StateMachine(1, escribir, freq=100_000_000, out_base=Pin(2, Pin.OUT), sideset_base=Pin(12, Pin.OUT))
# MQ.active(1)
# 
# while ldpos < len(arr):
#     ldblq += 1
#     ldlong = (arr[ldpos]) + (256*arr[ldpos+1]) + 2
#     desde = ldpos+2
#     hasta = ldpos + ldlong
#     for ldi in range(desde, hasta):
#         MQ.put(arr[ldi])
#     ldpos = ldpos + ldlong
#     print("Fin carga bloque " + str(ldblq))
# 
# while(MQ.tx_fifo() != 0):
#     pass
#     
# print("Operación LOAD terminada")
# MQ.active(0)
# ROM.active(0)
# 
# U6_EN.value(0)
