# pyright: reportUndefinedVariable=false

from micropython import const
from rp2 import PIO, StateMachine, asm_pio
from machine import Pin

PORTWR      = const(11)
PORTRD      = const(12)
PORTSEL     = const(14)

PORTWR_PIN  = Pin(PORTWR, Pin.IN, Pin.PULL_UP)
PORTRD_PIN  = Pin(PORTRD, Pin.IN, Pin.PULL_UP)
PORTSEL_PIN = Pin(PORTSEL, Pin.IN, Pin.PULL_UP)

D0_PIN      = Pin(2,  Pin.IN, Pin.PULL_UP)
D1_PIN      = Pin(3,  Pin.IN, Pin.PULL_UP)
D2_PIN      = Pin(4,  Pin.IN, Pin.PULL_UP)
D3_PIN      = Pin(5,  Pin.IN, Pin.PULL_UP)
D4_PIN      = Pin(6,  Pin.IN, Pin.PULL_UP)
D5_PIN      = Pin(7,  Pin.IN, Pin.PULL_UP)
D6_PIN      = Pin(8,  Pin.IN, Pin.PULL_UP)
D7_PIN      = Pin(9,  Pin.IN, Pin.PULL_UP)
DATA_PINBASE= D0_PIN

@asm_pio(
    out_init=(PIO.OUT_LOW,) * 8,
    in_shiftdir=PIO.SHIFT_LEFT,
    out_shiftdir=PIO.SHIFT_RIGHT
    )
def port():
    label("start")
    mov(x, invert(null))                # set busy bit (high order bit) in x
    wait(1, gpio, PORTSEL)              # wait for end of read/write

    wrap_target()
    wait(0, gpio, PORTSEL)              # wait for start of read/write
    jmp(pin, "read")                    # if its a read

    label("write")                      # port write
    in_(null, 32)       [4]             # flush isr
    in_(pins, 8)                        # get data from the port
    push()                              # and push to the queue
    jmp("start")

    label("read")                       # port read
    mov(osr, invert(null))              # set data direction to out
    out(pindirs, 8)
    pull(noblock)                       # pull data to send from the queue, or x if nothing on queue
    mov(x, osr)                         # store the status in x for when there is nothing to send
    mov(isr, null)                      # free the ISR
    out(pins, 8)                        # put data onto the port
    wait(1, gpio, PORTRD)               # wait for end of read
    mov(osr, null)                      # set data direction to in
    out(pindirs, 8)
    wrap()

def begin():
    global PORT

    PORT = StateMachine(0, port, freq=125_000_000, in_base=DATA_PINBASE, out_base=DATA_PINBASE, jmp_pin=PORTWR_PIN)
    PORT.active(1)

def end():
    PORT.active(0)

def writeport(data):
    PORT.put(data)
    while(PORT.tx_fifo() != 0):
        pass

def isidle():
    return PORT.rx_fifo() == 0

def readport():
    return int(PORT.get())
