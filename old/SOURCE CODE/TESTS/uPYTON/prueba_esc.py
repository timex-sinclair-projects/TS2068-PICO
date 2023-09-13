import gc

from rp2 import PIO, StateMachine, asm_pio
from machine import Pin

@asm_pio(
    sideset_init=(PIO.OUT_HIGH),
    out_init=(PIO.OUT_LOW,) * 8, 
    out_shiftdir=PIO.SHIFT_RIGHT,
    autopull=True,
    pull_thresh=8,
    fifo_join=PIO.JOIN_TX
    )

def escribir():
    wait (0, gpio, 11)   .side(1)
    nop()                .side(1) [7]
    nop()                .side(1) [7]
    nop()                .side(1) [7]
    nop()                .side(0) [7]
    nop()                .side(0) [7]
    out(pins, 8)         .side(0)
    wait (1, gpio, 11)   .side(0)
    mov(pins, null)      .side(0)

@micropython.native
def grabar(arr, WR):
    while True:
        for item in arr:
            WR.put(item)
#             print(item)

archivo = open("Archivos\Penetrator.tap")  # you could a prebuilt block of, say, 16Kb of known data and send it all to the TS in consecutive RAM locations
arr = bytearray(archivo.read())            # Then, you can examine those locations to see if they match what was sent.

gc.collect()
print(gc.mem_free())

print(len(arr))

WR = StateMachine(1, escribir, freq=100_000_000, out_base=Pin(2, Pin.OUT), sideset_base=Pin(12, Pin.OUT))
WR.active(1)

grabar(arr, WR)

WR.active(0)

