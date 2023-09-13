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
    
@asm_pio(
    sideset_init=(PIO.OUT_HIGH),
    in_shiftdir=PIO.SHIFT_LEFT,
    autopush=True,
    push_thresh=8,
    fifo_join=PIO.JOIN_RX
    )
def leer():
    wait (0, gpio, 10)   .side(1)
    nop()                .side(1) [7]
    nop()                .side(1) [7]
    nop()                .side(1) [7]
    nop()                .side(0) [7]
    nop()                .side(0) [7]
    in_(pins, 8)         .side(1) [7]
    wait (1, gpio, 10)

archivo = open("Penetrator.tap")
arr = bytearray(archivo.read())

gc.collect()
print(gc.mem_free())
print(len(arr))

ldpos = 0
ldlong = 0
ldblq = 0

print("Initialization finished")
       
MQ = StateMachine(1, escribir, freq=100_000_000, out_base=Pin(2, Pin.OUT), sideset_base=Pin(12, Pin.OUT))
MQ.active(1)

while ldpos < len(arr):
    ldblq += 1
    ldlong = (arr[ldpos]) + (256*arr[ldpos+1]) + 2
    desde = ldpos+2
    hasta = ldpos + ldlong
    for ldi in range(desde, hasta):
        MQ.put(arr[ldi])
    ldpos = ldpos + ldlong
    print("Finished loading block" + str(ldblq))

while(MQ.tx_fifo() != 0):
    pass

ldpos = 0
ldlong = 0
ldblq = 0
