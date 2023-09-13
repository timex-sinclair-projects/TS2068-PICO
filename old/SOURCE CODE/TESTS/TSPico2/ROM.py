# pyright: reportUndefinedVariable=false

from micropython import const
from rp2 import PIO, StateMachine, asm_pio
from machine import Pin

MREQ        = const(13)

EXROM_PIN   = Pin(0, Pin.IN)
ROMSEL_PIN  = Pin(1, Pin.IN)
ROSCS_PIN   = Pin(22, Pin.IN)
MREQ_PIN    = Pin(MREQ, Pin.IN)
WRROM_PIN   = Pin(16, Pin.OUT, value=1)

WAIT_PIN    = Pin(15, Pin.OUT, value=1)
RAMCE_PIN   = Pin(20, Pin.OUT, value=1)
BE_PIN      = Pin(21, Pin.OUT, value=1)
A16_PIN     = Pin(18, Pin.OUT, value=0)
A17_PIN     = Pin(19, Pin.OUT, value=0)

@asm_pio(
    set_init=(PIO.OUT_HIGH,) * 2,       # /RAMCE and /BE_L
    sideset_init=(PIO.OUT_LOW,) * 2,    # A16 and A17
    in_shiftdir=PIO.SHIFT_LEFT,         # we shift the bits to the left, so first is the MSB
    push_thresh=8,
    fifo_join=PIO.JOIN_RX
    )
def rom():
    label("next")
    wait(1, gpio, MREQ)                 # wait for end of /MREQ
    set(pins, 3)                        # disabled /RAMCE and /BE_L
    wait(0, gpio, MREQ)                 # wait for start of /MREQ

    mov(x, y)                    [1]    # wait for the read or write...2+(y+1)*2 clocks...
    label("delay")                      # so when y=2 then 8 clocks, and y=17 then 38 clocks
    jmp(x_dec,"delay")           [1]

    in_(pins, 2)                        # get /ROMSEL_L (GPIO1) and /EXROM_L (GPIO0)
    mov(x, isr)                         # ...into the X register as bits 1 and 0 respectively
    mov(isr, null)                      # free the ISR

    jmp(x_dec, "notexrom")              # if we can decrement X it's not for the EXROM

    label("exrom")                      # else it's for the EXROM
    set(pins, 0)         .side(1)       # ...so enable /RAMCE and /BE_L (with A16 high, A17 low)
    jmp("next")

    label("notexrom")
    jmp(x_dec, "next")                  # if we can decrement X it's not for the HOMEROM either, so ignore

    label("homerom")                    # else it's for the HOMEROM
    set(pins, 0)         .side(0)       # ...so enable /RAMCE and /BE_L (with A16 low, A17 low)

def begin():
    global ROM

    ROM = StateMachine(4, rom, freq=125_000_000, in_base=EXROM_PIN, jmp_pin=ROSCS_PIN, set_base=RAMCE_PIN, sideset_base=A16_PIN)

def ramOn():
    ROM.exec("set(y,17)")   # Write happens later
    ROM.active(1)
    WRROM_PIN.value(0)

def romOn():
    ROM.exec("set(y,2)")    # Execute happens earlier
    ROM.active(1)
    WRROM_PIN.value(1)

def romOff():
    ROM.active(0)
    WRROM_PIN.value(1)

