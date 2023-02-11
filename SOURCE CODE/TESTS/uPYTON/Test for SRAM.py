# WIRING:

# =======
# INPUT:
# /EXR    -> GPIO0
# /ROSCS  -> GPIO1   WARNING!!!! THIS NEEDS TO BE CHANGED ON THE PRODUCTION BOARD!!!
# /MREQ   -> GPIO13
# /RDROM  -> GPIO22  WARNING!!!! THIS NEEDS TO BE CHANGED ON THE PRODUCTION BOARD!!!

# OUTPUT
# A16     -> GPIO16
# A17     -> GPIO17
# A18     -> GPIO18
# /BE     -> GPIO20
# /U10_CS -> GPIO21

import gc
from utime import sleep

from rp2 import PIO, StateMachine, asm_pio
from machine import Pin

@asm_pio(
    set_init=(PIO.OUT_HIGH, ), 
        )
def mreq():            # This SM only simulates a MREQ cycle. It is clocked at aprox 600 ns to simulate two clock cycles where MREQ is active
    wrap_target()
    set(pins, 0)
    set(pins, 1)
    wrap()

@asm_pio(
    out_init=(PIO.OUT_LOW, ) * 3,       # OUPUT pins GPIO16-18 correspond to A16-A18 on the SRAM
    out_shiftdir=PIO.SHIFT_RIGHT,       # direction of bit shifting
    autopull=True,                      # we will auto-pull 9 bits, 3 for each bank assigned to DCK/EXROM/HOME respectively
    pull_thresh=9,                      # from MSB to LSB, left to right
    in_shiftdir=PIO.SHIFT_LEFT,         # shift in the poper direction
    sideset_init=(PIO.OUT_HIGH, ) * 2,  # SIDESET bits are /BE_L and /U10_CS respectively
    )
def prueba3():
    wrap_target()                       # loop restarts
    pull(noblock)                       # pull whatever we sent as the 9 bits configuration, which is in the OSR now
    mov(x, osr)                         # ...and move it to the X scratch register. This updates the OUTPUT bits immediately
    out(pins, 3)                        # we preload the OUTPUT bits with the first three, corresponding to HOME ROM
    wait (0, gpio, 13)                  # wait for MREQ to go low....
    nop()                      [2]      # ... and wait for the bus to stabilize. Should be adjusted (removed?) when in production
    in_(pins, 2)                        # ... and read the status of both /EXR and /ROSCS
    mov(y, isr)                         # To do so, move it to the Y scratch register. Notice the possible combinations are 01, 10 and 11. 
    jmp(y_dec, "sigue")                 # 00 is not allowed (/EXR=/ROSCS=0) First, we decrement by one and jump forward
    label("sigue")                      # ...to here.....
    jmp(y_dec, "dck")                   # ...where we decrement once more. If we can't jump, we've read '01' = /ROSCS low, /EXR high.
    out(pins, 3)                        # ...so we OUT three more bits (we've already OUT three before the WAIT) 
    out(pins, 3)           .side(1)     # ...and OUT the last three. We also set the SIDE pins to 01 = /BE low, /U10_CS high
    jmp("fin")             .side(0)     # ...and finally set both /BE=/U10_CS=0, before JUMP to the end of the cycle
    label("dck")                        # we got here because Y reg > 01, so this means 10 =  /ROSCS high, /EXR low
    jmp(y_dec, "home")                  # we decrement once more, to check for /EXR=/ROSCS=1
    out(pins, 3)           .side(1)     # if not, we OUT the next three bits, that correspond to EX-ROM
    jmp("fin")             .side(0)     # and set /BE and /U10_CS properly
    label("home")                       # we got here bc /EXR=/ROSCS=1
    jmp(pin,"fin")                      # so we check A14+A15 to see if we're accessing HOME rom. If not, just wait for the next /MREQ cycle
    nop()                  .side(1)     # if so, we only need to set /BE and /U10_CS. 
    nop()                  .side(0)     # Remember we've already OUT the first 3 bits for the HOME 
    label("fin")                        # Now all we've got to do is prepare all signals for the next cycle
    wait (1, gpio, 13)                  # ....wait for /MREQ to go high.... 
    mov(isr, null)         .side(3)     # ....reset the ISR, and set /BE=/U10_CS=1, thus disabling them....
    set(y, 0)                           # ...and reset the Y scratch register 
    wrap()                              # ....and here we go again!

TEST = StateMachine(0, prueba3, freq=125_000_000, in_base=Pin(0, Pin.IN), out_base=Pin(16, Pin.OUT),
                    sideset_base=Pin(20, Pin.OUT), jmp_pin=Pin(22))

MREQ = StateMachine(1, mreq, freq=1_800_000, set_base=Pin(13, Pin.OUT))   # clocked at 1.80Mhz = aprox 600ns/cycle

TEST.active(1)
MREQ.active(1)

TEST.put(135)                           # select any 9-bits number. 3 MSB=DCK, next 3 bits=EX-ROM, 3 LSB=HOME ROM block # (0..7)

i = input("Press any key to finish...")  

TEST.active(0)
MREQ.active(0)
